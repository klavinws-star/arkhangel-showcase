"""STAR 07: three physical material studies of a single curled plasma complex.
No atlas, glossy BSDF, or image planes. Native mesh volumes and Geometry Nodes.
"""
import bpy, math, os, random
from mathutils import Vector, noise
from math import sin,cos,pi
ROOT=os.path.dirname(os.path.abspath(__file__))
random.seed(701)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=16
scene.cycles.use_denoising=True
if hasattr(scene.cycles,'denoising_use_gpu'):scene.cycles.denoising_use_gpu=False
scene.cycles.volume_step_rate=.75;scene.cycles.volume_max_steps=1024;scene.cycles.volume_bounces=1;scene.cycles.max_bounces=4
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
 for d in p.devices:d.use=d.type=='CUDA'
 if any(d.use for d in p.devices):scene.cycles.device='GPU'
except Exception as e:print('CUDA',e,flush=True)
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.1
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.002,.001,.006,1);bg.inputs[1].default_value=.25
def coll(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
main=coll('A | folded dark plasma');ridges=coll('B | discontinuous hot shock fronts');gncoll=coll('C | Geometry Nodes sparse volume');ctx=coll('Cameras and lights')
def material(name,role,seed,grid=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
 def new(t,label):
  q=n.new(t);q.label=label;return q
 def put(q,i,v):
  if isinstance(v,(float,int,tuple)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 def op(o,a,b=0):
  q=new('ShaderNodeMath',o);q.operation=o;put(q,0,a);put(q,1,b);return q.outputs[0]
 def vec(o,a,b):
  q=new('ShaderNodeVectorMath',o);q.operation=o;put(q,0,a);put(q,1,b);return q.outputs[0]
 def tex(v,scale,detail,rough):
  q=new('ShaderNodeTexNoise','Spatial turbulence');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough;put(q,'Vector',v);return q
 def ramp(v,stops,label):
  q=new('ShaderNodeValToRGB',label);r=q.color_ramp;r.elements[0].position=stops[0][0];r.elements[0].color=stops[0][1];r.elements[1].position=stops[-1][0];r.elements[1].color=stops[-1][1]
  for x,c in stops[1:-1]:r.elements.new(x).color=c
  l.new(v,q.inputs[0]);return q.outputs[0]
 tc=new('ShaderNodeTexCoord','True 3D sample position');p=tc.outputs['Object']
 p=vec('ADD',p,(seed*.7,seed*.2,seed*.8))
 # Different spatial scales; elongate in the dominant flow direction and bend the domain.
 w=tex(p,1.25,3,.67);q=new('ShaderNodeVectorMath','Domain warp');q.operation='SCALE';l.new(w.outputs['Color'],q.inputs[0]);q.inputs['Scale'].default_value=.65
 p=vec('ADD',p,q.outputs[0]);flow=vec('MULTIPLY',p,(2.1,5.4,1.7))
 coarse=tex(p,2.0,4,.72);f=tex(flow,4.0,4,.75);micro=tex(flow,19,2.8,.72)
 densityMask=ramp(coarse.outputs['Fac'],[(.23,(0,0,0,1)),(.43,(.04,.04,.04,1)),(.66,(.78,.78,.78,1)),(.85,(1,1,1,1))],'Fragmented absorbing matter')
 heatMask=ramp(f.outputs['Fac'],[(.25,(0,0,0,1)),(.48,(.015,.015,.015,1)),(.62,(.42,.42,.42,1)),(.80,(1,1,1,1))],'Uneven excitation')
 fineMask=op('POWER',micro.outputs['Fac'],3.2)
 hot=op('MULTIPLY',heatMask,op('ADD',.25,op('MULTIPLY',fineMask,3.7)))
 # Sparse emissive knots separated from absorption.
 den=op('MULTIPLY',densityMask,2.9 if role=='dark' else .43)
 energy=op('MULTIPLY',hot,1.7 if role=='dark' else 18.0)
 if grid:
  a=new('ShaderNodeAttribute','OpenVDB density');a.attribute_name='density'
  # Principled density attribute already samples density; do not apply it twice.
  energy=op('MULTIPLY',energy,a.outputs['Fac'])
 vol=new('ShaderNodeVolumePrincipled','Participating medium only')
 vol.inputs['Color'].default_value=(.12,.055,.24,1);vol.inputs['Anisotropy'].default_value=.1
 vol.inputs['Density Attribute'].default_value='density' if grid else ''
 l.new(den,vol.inputs['Density'])
 spectrum=ramp(f.outputs['Fac'],[(.20,(.023,.006,.10,1)),(.44,(.20,.035,.64,1)),(.63,(.53,.17,.94,1)),(.78,(.95,.63,1,1)),(.94,(1,.9,.98,1))],'Ion spectrum')
 l.new(spectrum,vol.inputs['Emission Color']);l.new(energy,vol.inputs['Emission Strength'])
 out=new('ShaderNodeOutputMaterial','No surface shader');l.new(vol.outputs[0],out.inputs['Volume'])
 return m
# Hand-authored curved spine and individually positioned folds. All pieces are closed 3D volumes.
P=[Vector(p) for p in [(0,0,0),(-2.3,-.25,-.78),(-5.0,.40,.52),(-3.65,.76,3.25)]]
def bez(t):return P[0]*(1-t)**3+P[1]*3*(1-t)**2*t+P[2]*3*(1-t)*t*t+P[3]*t**3
def frame(t):
 c=bez(t);d=(bez(min(1,t+.001))-bez(max(0,t-.001))).normalized();s=d.cross(Vector((0,1,0))).normalized();v=s.cross(d).normalized()
 a=.71*sin(pi*t)+.18*sin(t*7)
 return c,s*cos(a)+v*sin(a),-s*sin(a)+v*cos(a)
def form(name,start,end,offset,width,thickness,bow,seed,collection,mat):
 N=112;K=48;verts=[];faces=[]
 for i in range(N+1):
  u=.004+.992*i/N;t=start+(end-start)*u;c,s,v=frame(t)
  env=max(.001,sin(pi*u))**.63;overall=max(.001,sin(pi*t))**.52
  wave=offset*overall+.13*sin(t*13+seed)*env
  c=c+s*wave+v*(bow*overall+.17*sin(t*8+seed)*env)
  for j in range(K):
   ph=2*pi*j/K;x=cos(ph);y=sin(ph)
   # Torn scalloped boundaries, warped cups and irregular folds.
   w=width*env*(.82+.18*sin(t*17+seed)+.07*sin(t*41+seed))
   lip=(.54*x*x-.22+.13*sin(x*7+t*14+seed))*env
   p=c+s*(x*w)+v*(lip+y*thickness*env)
   nv=noise.noise_vector(p*5.8+Vector((seed,0,0)))
   p+=v*(nv.x*.15*env)+s*(nv.y*.12*env)
   verts.append(tuple(p))
 for i in range(N):
  for j in range(K):
   a=i*K+j;b=i*K+(j+1)%K;faces.append((a,b,b+K,a+K))
 faces.extend([tuple(reversed(range(K))),tuple(N*K+j for j in range(K))])
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(name,me);collection.objects.link(ob);me.materials.append(mat);return ob
dark=[]
for i,s in enumerate([(0.01,.995,-.62,.72,.25,-.12),(.04,.87,.68,.69,.31,.16),(.15,.76,-.12,.33,.20,.22),(.33,.98,.95,.28,.18,-.08),(.37,.86,-1.0,.27,.16,.12)]):
 dark.append(form('Dark fold %02d'%i,*s,i+1,main,material('Absorbing fold %02d'%i,'dark',i+1)))
# Emissive edges are broken sections of broad physical folds, not bevelled curves.
bright=[]
for i,s in enumerate([(.10,.60,-.98,.23,.12,-.14),(.47,.94,-.86,.20,.13,.12),(.07,.49,.88,.21,.09,.24),(.49,.98,1.04,.26,.11,.14),(.23,.67,-.18,.16,.10,.32),(.66,.95,.45,.20,.12,.20),(.22,.45,-1.30,.16,.09,.12)]):
 bright.append(form('Ion shock %02d'%i,*s,i+11,ridges,material('Ion shock %02d'%i,'hot',i+11)))
def cam(name,pos,target,scale):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);ctx.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;return o
hero=cam('Hero',(-1.7,-10,2.4),(-2.15,0,1.05),6.7);oblique=cam('Oblique',(-6.9,-6.2,4.7),(-2.15,0,1.05),6.8)
scene.camera=hero
scene.use_nodes=True;n=scene.node_tree.nodes;n.clear();l=scene.node_tree.links
r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=2.4;g.size=7;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
def render(name,camera=hero):
 scene.camera=camera;scene.render.filepath=os.path.join(ROOT,name+'.png');bpy.ops.render.render(write_still=True);print('RENDER',name,flush=True)
def save(name):
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,name+'.blend'))
ridges.hide_render=True
save('arkhangel-star-07-a');render('star07-a-dark')
ridges.hide_render=False
save('arkhangel-star-07-b');render('star07-b-shocks');render('star07-b-oblique',oblique)
# Actual Geometry Nodes pipeline: one mesh → sparse volume → material.
# The independent test uses the most prominent fold only.
source=dark[0].copy();source.data=dark[0].data.copy();gncoll.objects.link(source);source.name='GN sparse fog / editable source'
tree=bpy.data.node_groups.new('STAR07 sculpt to sparse volume','GeometryNodeTree')
tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
a=tree.nodes.new('NodeGroupInput');b=tree.nodes.new('NodeGroupOutput');v=tree.nodes.new('GeometryNodeMeshToVolume');m=tree.nodes.new('GeometryNodeSetMaterial')
if hasattr(v,'resolution_mode'):v.resolution_mode='VOXEL_SIZE'
elif v.inputs.get('Resolution Mode'):v.inputs['Resolution Mode'].default_value='Size'
v.inputs['Voxel Size'].default_value=.045;v.inputs['Density'].default_value=1.0;v.inputs['Interior Band Width'].default_value=.18
m.inputs['Material'].default_value=material('GN sparse volume / ionization','hot',3,True)
tree.links.new(a.outputs['Geometry'],v.inputs['Mesh']);tree.links.new(v.outputs['Volume'],m.inputs['Geometry']);tree.links.new(m.outputs['Geometry'],b.inputs['Geometry'])
a.location=(-300,0);v.location=(-100,0);m.location=(130,0);b.location=(350,0)
mod=source.modifiers.new('Sculpt to native fog','NODES');mod.node_group=tree
main.hide_render=True;ridges.hide_render=True
scene.camera=hero
save('arkhangel-star-07-c');render('star07-c-geometry-nodes')
print('STAR07_COMPLETE',flush=True)
