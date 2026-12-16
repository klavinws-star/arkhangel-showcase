"""STAR06: editable sculpted closed petal meshes, native volume and surface shaders.
No voxel atlas, no image planes. One-petal test before assembly."""
import bpy, math, os, random, sys
from mathutils import Vector, noise
from math import sin,cos,pi
ROOT=os.path.dirname(os.path.abspath(__file__))
random.seed(6)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32
scene.cycles.use_denoising=True
if hasattr(scene.cycles,'denoising_use_gpu'):scene.cycles.denoising_use_gpu=False
scene.cycles.volume_step_rate=.8;scene.cycles.volume_max_steps=1024
scene.cycles.max_bounces=6;scene.cycles.transparent_max_bounces=12;scene.cycles.volume_bounces=1
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
 for d in p.devices:d.use=d.type=='CUDA'
 if any(d.use for d in p.devices):scene.cycles.device='GPU'
except Exception as e:print(e)
scene.render.resolution_x=800;scene.render.resolution_y=800
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.20
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.008,.005,.018,1);bg.inputs[1].default_value=.25
def coll(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
sculpt=coll('01 • EDITABLE PETAL SCULPTURES');optics=coll('02 • LIGHT AND CAMERA');env=coll('03 • VOLUMETRIC CONTEXT')
def node_material(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.clear();return m
def petal_mat(name,seed):
 m=node_material(name);n=m.node_tree.nodes;l=m.node_tree.links
 def node(t,label):
  q=n.new(t);q.label=label;return q
 def setin(q,i,v):
  if isinstance(v,(int,float,tuple)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 def op(o,a,b):
  q=node('ShaderNodeMath',o);q.operation=o;setin(q,0,a);setin(q,1,b);return q.outputs[0]
 def vec(o,a,b):
  q=node('ShaderNodeVectorMath',o);q.operation=o;setin(q,0,a);setin(q,1,b);return q.outputs['Vector']
 def tex(v,scale,detail,rough):
  q=node('ShaderNodeTexNoise','Turbulence');setin(q,'Vector',v);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough;return q
 def ramp(v,stops,label):
  q=node('ShaderNodeValToRGB',label);r=q.color_ramp;r.elements[0].position=stops[0][0];r.elements[0].color=stops[0][1];r.elements[1].position=stops[-1][0];r.elements[1].color=stops[-1][1]
  for x,c in stops[1:-1]:r.elements.new(x).color=c
  l.new(v,q.inputs[0]);return q.outputs[0]
 t=node('ShaderNodeTexCoord','Independent surface and volume coordinates')
 u=vec('MULTIPLY',t.outputs['UV'],(15.,2.0,1.))
 u=vec('ADD',u,(seed*.8,seed*1.3,0.))
 warp=tex(u,1.6,3,.68)
 u=vec('ADD',u,vec('SCALE',warp.outputs['Color'],(.0,.0,.0))) if False else u
 w=node('ShaderNodeVectorMath','Directional coordinate warping');w.operation='SCALE';l.new(warp.outputs['Color'],w.inputs[0]);w.inputs['Scale'].default_value=.68
 u=vec('ADD',u,w.outputs[0])
 f=tex(u,2.7,4,.74);grain=tex(u,12.5,2,.75)
 ridge=node('ShaderNodeTexVoronoi','Broken luminous creases');ridge.feature='DISTANCE_TO_EDGE';ridge.inputs['Scale'].default_value=3.1;l.new(u,ridge.inputs['Vector'])
 line=op('POWER',op('SUBTRACT',1.,op('MINIMUM',1.,op('MULTIPLY',ridge.outputs['Distance'],12.5))),3.0)
 sep=node('ShaderNodeSeparateXYZ','UV flow');l.new(t.outputs['UV'],sep.inputs[0]);edge=op('POWER',op('ABSOLUTE',op('COSINE',op('MULTIPLY',sep.outputs[0],6.283185),0.),0.),6.0)
 mask=op('MULTIPLY',op('POWER',line,1.8),op('POWER',f.outputs['Fac'],2.8))
 fleck=op('POWER',grain.outputs['Fac'],6.0)
 energy=op('ADD',op('MULTIPLY',mask,4.0),op('ADD',op('MULTIPLY',op('MULTIPLY',edge,op('POWER',f.outputs['Fac'],2.0)),8.5),op('MULTIPLY',fleck,1.4)))
 color=ramp(f.outputs['Fac'],[(.18,(.012,.006,.045,1)),(.39,(.017,.008,.06,1)),(.56,(.075,.024,.21,1)),(.73,(.31,.14,.53,1)),(.9,(.75,.49,.90,1))],'Amethyst strata')
 ec=ramp(mask,[(0,(.12,.026,.45,1)),(.16,(.52,.21,.93,1)),(.48,(.97,.70,1,1))],'Ionization color')
 bs=node('ShaderNodeBsdfPrincipled','Dense translucent plasma skin')
 l.new(color,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.42;bs.inputs['Metallic'].default_value=.17
 l.new(ec,bs.inputs['Emission Color']);l.new(energy,bs.inputs['Emission Strength'])
 bump=node('ShaderNodeBump','Micro-fold relief');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.055;l.new(f.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],bs.inputs['Normal'])
 # Patchy thin skin reveals the true participating volume behind the folds.
 tr=node('ShaderNodeBsdfTransparent','Gaps in ionized skin')
 opacity=op('MINIMUM',.90,op('ADD',.09,op('ADD',op('MULTIPLY',f.outputs['Fac'],.32),op('MULTIPLY',edge,.46))))
 mix=node('ShaderNodeMixShader','Porous skin');l.new(opacity,mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(bs.outputs[0],mix.inputs[2])
 q=vec('MULTIPLY',t.outputs['Generated'],(1.1,2.8,1.1));g=tex(q,7.,4,.73);g2=tex(q,23.,2,.71)
 den=op('ADD',.08,op('MULTIPLY',op('POWER',g.outputs['Fac'],2.4),2.4))
 vol=node('ShaderNodeVolumePrincipled','Plasma interior / absorption and emission')
 vol.inputs['Color'].default_value=(.18,.06,.40,1);vol.inputs['Anisotropy'].default_value=.18
 l.new(den,vol.inputs['Density'])
 vc=ramp(g.outputs['Fac'],[(.1,(.026,.004,.10,1)),(.46,(.15,.026,.48,1)),(.73,(.68,.31,1,1)),(.93,(1,.78,1,1))],'Volume ion spectrum')
 l.new(vc,vol.inputs['Emission Color']);l.new(op('MULTIPLY',op('POWER',op('MULTIPLY',g.outputs['Fac'],g2.outputs['Fac']),1.65),4.5),vol.inputs['Emission Strength'])
 out=node('ShaderNodeOutputMaterial','Hybrid output');l.new(mix.outputs[0],out.inputs['Surface']);l.new(vol.outputs[0],out.inputs['Volume'])
 return m
# Hand-defined Bézier control points form an asymmetric curled, cupped petal.
designs=[
 ([(0.,0.,0.),(-1.9,-.15,-.33),(-5.4,.27,.68),(-3.62,.81,3.38)],1.54,.23,.92,0.),
 ([(0.,0.,0.),(.10,-.36,1.0),(.52,-.40,3.1),(-.56,.65,4.2)],.84,.30,.68,1.7),
 ([(0.,0.,0.),(.92,.20,-.40),(2.35,.68,-1.9),(3.25,.06,-2.95)],1.01,.30,-.42,3.2)]
def bez(c,t):
 return c[0]*(1-t)**3+c[1]*3*(1-t)**2*t+c[2]*3*(1-t)*t*t+c[3]*t**3
def sculpt_petal(spec,i):
 points,width,thick,twist,seed=spec;c=[Vector(x) for x in points]
 N=190;K=96;verts=[];faces=[];uvs=[]
 for a in range(N+1):
  t=.003+.994*a/N;center=bez(c,t);tangent=(bez(c,min(1,t+.002))-bez(c,max(0,t-.002))).normalized()
  side=tangent.cross(Vector((0,1,0))).normalized();normal=side.cross(tangent).normalized()
  # rotating cupped cross section with unequal lips and tapered tips
  angle=twist*sin(pi*t)+.17*sin(t*6+seed)
  s=side*cos(angle)+normal*sin(angle);v=-side*sin(angle)+normal*cos(angle)
  envelope=max(.002,sin(pi*t))**.74;w=width*envelope*(.82+.18*sin(t*8+seed))
  for j in range(K):
   phi=j/K*2*pi;u=cos(phi);q=sin(phi)
   cup=(.84*u*u-.39+.22*sin(u*5+t*8+seed)+.15*u*sin(t*11))*envelope
   pleat=.09*sin(u*12+t*9+seed)+.036*sin(u*29+t*17+seed)
   p=center+s*(u*w)+v*(cup+q*thick*envelope+pleat*envelope)
   nv=noise.noise_vector(p*8+Vector((seed,0,0)))
   p+=v*(nv.x*.055*envelope)+s*(nv.y*.035*envelope)
   verts.append(tuple(p))
 for a in range(N):
  for j in range(K):
   x=a*K+j;y=a*K+(j+1)%K;faces.append((x,y,y+K,x+K))
 faces.extend([tuple(reversed(range(K))),tuple(N*K+j for j in range(K))])
 me=bpy.data.meshes.new('Closed sculpt / %02d'%i);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new('Petal %02d • authored spline and folds'%i,me);sculpt.objects.link(ob)
 # Recalculate normals to assure proper inside/outside for volume boundaries.
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 uv=me.uv_layers.new(name='Flow along folds')
 for poly in me.polygons:
  poly.use_smooth=True
  ids=[me.loops[k].vertex_index%K for k in poly.loop_indices];seam=min(ids)==0 and max(ids)==K-1
  for k in poly.loop_indices:
   idx=me.loops[k].vertex_index;j=idx%K;uv.data[k].uv=((K if seam and j==0 else j)/K,(idx//K)/N)
 me.materials.append(petal_mat('Petal %02d / native hybrid plasma'%i,seed))
 return ob
petals=[sculpt_petal(s,i) for i,s in enumerate(designs)]
for ob in petals[1:]:ob.hide_render=True
def light(name,pos,color,power,size,target):
 d=bpy.data.lights.new(name,'AREA');d.color=color;d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);optics.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('Soft violet key',(-1,-4,4),(.64,.42,1),430,3,(-2,0,1))
light('Cold backlight',(-3,3,2),(.45,.54,1),620,2,(-2,0,1))
light('Warm core light',(.15,-1,-.2),(1,.50,.85),110,1,(-1,0,1))
def cam(name,pos,target,scale):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);optics.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;return o
hero=cam('PETAL / hero',(-2.0,-10,2.4),(-2.0,0,1.25),6.5)
side=cam('PETAL / oblique',(-5,-7,4.4),(-2.0,0,1.25),6.5)
scene.camera=hero
scene.use_nodes=True;n=scene.node_tree.nodes;n.clear();l=scene.node_tree.links
r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=2.3;g.size=7;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
scene.render.filepath=os.path.join(ROOT,'star06-fold.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'arkhangel-star-06-fold.blend'))
print('STAR06_SCULPT_SAVED',flush=True)
bpy.ops.render.render(write_still=True)
scene.camera=side;scene.render.filepath=os.path.join(ROOT,'star06-fold-oblique.png');bpy.ops.render.render(write_still=True)
print('STAR06_FOLD_COMPLETE',flush=True)
