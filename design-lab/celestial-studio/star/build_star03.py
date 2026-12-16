"""STAR 02: authored volumetric field, independent editable Blender scene.
A 3-D density atlas is sampled in real space, not a billboard or view-dependent painting."""
import bpy, numpy as np, math, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
N=168; COLS=13; EXT=5.0
rng=np.random.default_rng(20261216)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24
scene.cycles.use_denoising=True;scene.cycles.volume_bounces=2;scene.cycles.max_bounces=5
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
 for d in p.devices:d.use=d.type=='CUDA'
 if any(d.use for d in p.devices):scene.cycles.device='GPU'
except Exception as e: print('CUDA',e)
scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.12
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.0015,.0006,.004,1);bg.inputs[1].default_value=.22
# sample centers; axes are z,y,x in memory, actual space x,y,z
a=np.linspace(-EXT+EXT/N,EXT-EXT/N,N,dtype=np.float32)
Z,Y,X=np.meshgrid(a,a,a,indexing='ij')
R=np.sqrt(X*X+Z*Z); A=np.arctan2(Z,X); D=np.sqrt(X*X+Y*Y+Z*Z)
def sat(v):return np.clip(v,0,1)
def smooth(a,b,v):
 t=sat((v-a)/(b-a));return t*t*(3-2*t)
def noise(x,y,z,f,seed):
 # isotropic trilinear 3D lattice, deterministic, smoothly interpolated
 g=np.random.default_rng(seed).random((64,64,64),dtype=np.float32)
 x=x*f+31;y=y*f+31;z=z*f+31
 ix=np.floor(x).astype(np.int32);iy=np.floor(y).astype(np.int32);iz=np.floor(z).astype(np.int32)
 u=x-ix;v=y-iy;w=z-iz;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w)
 ix%=64;iy%=64;iz%=64; jx=(ix+1)%64;jy=(iy+1)%64;jz=(iz+1)%64
 return ((g[iz,iy,ix]*(1-u)+g[iz,iy,jx]*u)*(1-v)+(g[iz,jy,ix]*(1-u)+g[iz,jy,jx]*u)*v)*(1-w)+((g[jz,iy,ix]*(1-u)+g[jz,iy,jx]*u)*(1-v)+(g[jz,jy,ix]*(1-u)+g[jz,jy,jx]*u)*v)*w
print('FIELD_BEGIN',flush=True)
n0=noise(X,Y,Z,.83,19);n1=noise(X,Y,Z,2.5,71);n2=noise(X,Y,Z,6.1,92);n3=noise(X,Y,Z,13.1,121)
nx=noise(X+1.4,Y,Z,1.3,29);nz=noise(X,Y-1.2,Z,1.15,43)
# six individually composed vortices; radial lengths, twist, widths, depth and tilt differ.
petals=[(-.13,4.35,1.28,1.10,.29),(.91,3.90,.97,.83,-.37),(1.97,4.58,1.21,.92,.34),(3.10,4.30,1.36,.77,-.23),(4.29,3.87,1.12,1.19,.32),(5.36,4.10,.83,.68,-.40)]
rho=np.zeros_like(X); hot=np.zeros_like(X); haze=np.zeros_like(X)
for j,(ang,length,width,twist,depth) in enumerate(petals):
 t=sat(R/length); taper=np.maximum(0.,np.sin(np.pi*t))**.62
 theta=ang+twist*t**1.45+.10*np.sin(t*7+j*.7)
 delta=np.arctan2(np.sin(A-theta),np.cos(A-theta))
 lat=R*delta+(nx-.5)*.74*taper+(n1-.5)*.20
 ycenter=depth+(.45+.18*np.sin(j))*np.sin(t*np.pi)*np.sin(t*5+j*.8)+lat*.33
 dep=Y-ycenter+(nz-.5)*.67*taper
 w=.075+width*taper; h=.075+.69*taper
 u=lat/w; v=dep/h; q=u*u+v*v
 ends=smooth(.01,.10,t)*(1-smooth(.78,1.,t))
 envelope=np.exp(-q*1.9)*ends
 # hollow interior and irregular compressed edge, inspired by a turbulent shock front
 rr=np.sqrt(q+.0001)
 fold=.72+.15*np.sin(t*12+j)+.12*np.sin(u*7+v*5+t*9)+.16*(n0-.5)
 shell=np.exp(-((rr-fold)/(.12+.10*n1))**2)*ends
 fold2=np.exp(-((v-.32*np.sin(u*6+t*11+j)-.18*np.sin(t*5))/.115)**2)*np.exp(-u*u*1.8)*ends
 shear=13*u+18*t+6*(n0-.5)+2.4*np.sin(v*7+t*12)+2*(n1-.5)
 strands=(.5+.5*np.sin(shear))**18
 streak=np.exp(-((u-.46*np.sin(t*8+j)-.28*(n0-.5))/.085)**2)*np.exp(-v*v*2)*ends
 turbulent=smooth(.27,.77,.42*n0+.30*n1+.18*n2+.10*n3)
 fine=smooth(.40,.82,.23*n0+.30*n1+.30*n2+.17*n3)
 density=(envelope*(.10+.35*turbulent)+shell*(.18+.65*turbulent)+fold2*.18)
 energy=(shell*(.10+.58*fine+.56*strands)+fold2*(.08+.36*strands)+streak*(.12+.42*fine)+envelope*.065)*(.83+.23*(1-t))
 fringe=np.exp(-q*.60)*ends*smooth(.39,.83,n1)*(.07+.10*n2)
 rho+=density*.74;hot+=energy*.78;haze+=fringe
# compact heart, turbulent surrounding layers, extensive outer clouds.
core=np.exp(-(D/.26)**1.75)
corona=np.exp(-(D/.93)**2)*(.18+.82*n1)*smooth(.30,.72,n0)
spiral=np.exp(-((D-.92-.25*np.sin(A*3+R*3))/.14)**2)*smooth(.33,.78,n1)*np.exp(-(Y/.76)**2)
rho+=core*.27+corona*.24+spiral*.18
hot+=core*.84+corona*.17+spiral*.23
outer=np.exp(-((R-3.7-.62*np.sin(A*3+.5))/.96)**2)*np.exp(-((Y-.46*np.sin(A*2+R))/.94)**2)
haze+=outer*smooth(.39,.84,.62*n0+.38*n1)*(.16+.08*n2)
rho=sat(rho*.92+haze*.40);hot=sat(hot*.96+haze*.12);haze=sat(haze)
assert all(np.isfinite(v).all() for v in (rho,hot,haze)), "Nonfinite field"
print("FIELD_FINITE",float(rho.max()),float(hot.max()),flush=True)
# pack scalar fields into tiled RGB slices with one-pixel replicated border for bilinear sampling
S=N+2; W=COLS*S; H=COLS*S
atlas=np.zeros((H,W,4),dtype=np.float32);atlas[:,:,3]=1
for z in range(N):
 tile=np.stack([rho[z],hot[z],haze[z]],axis=-1)
 tile=np.pad(tile,((1,1),(1,1),(0,0)),mode='edge')
 ty,tx=divmod(z,COLS);atlas[ty*S:(ty+1)*S,tx*S:(tx+1)*S,:3]=tile
img=bpy.data.images.new('STAR03 density / heat / haze • 168 cubed',width=W,height=H,alpha=True,float_buffer=False)
img.colorspace_settings.name='Non-Color';img.pixels.foreach_set(atlas.ravel());img.update()
img.filepath_raw=os.path.join(ROOT,'star03-field.png');img.file_format='PNG';img.save();img.pack()
print('FIELD_SAVED',W,H,flush=True)
# Blender material performs two interpolated volume atlas reads in actual object space.
m=bpy.data.materials.new('STAR03 • spatial density and energy');m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
def node(typ,label):
 q=n.new(typ);q.label=label;return q
def mathnode(op,a,b=None):
 q=node('ShaderNodeMath',op);q.operation=op
 for i,v in enumerate([a,b]):
  if v is None:continue
  if isinstance(v,(int,float)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 return q.outputs[0]
def combine(a,b,c=0):
 q=node('ShaderNodeCombineXYZ','Atlas coordinate')
 for i,v in enumerate([a,b,c]):
  if isinstance(v,(int,float)):q.inputs[i].default_value=v
  else:l.new(v,q.inputs[i])
 return q.outputs[0]
tex=node('ShaderNodeTexCoord','Object volume bounds');sep=node('ShaderNodeSeparateXYZ','Normalized XYZ');l.new(tex.outputs['Generated'],sep.inputs[0])
x=mathnode('ADD',mathnode('MULTIPLY',sep.outputs['X'],N-1),1.5)
y=mathnode('ADD',mathnode('MULTIPLY',sep.outputs['Y'],N-1),1.5)
z=mathnode('MULTIPLY',sep.outputs['Z'],N-1);z0=mathnode('FLOOR',z);z1=mathnode('MINIMUM',mathnode('ADD',z0,1),N-1);f=mathnode('SUBTRACT',z,z0)
def sample(k):
 tx=mathnode('MODULO',k,COLS);ty=mathnode('FLOOR',mathnode('DIVIDE',k,COLS))
 u=mathnode('DIVIDE',mathnode('ADD',mathnode('MULTIPLY',tx,S),x),W)
 v=mathnode('DIVIDE',mathnode('ADD',mathnode('MULTIPLY',ty,S),y),H)
 t=node('ShaderNodeTexImage','Volume slice');t.image=img;t.interpolation='Linear';t.extension='EXTEND';l.new(combine(u,v),t.inputs['Vector']);return t.outputs['Color']
mix=node('ShaderNodeMixRGB','Trilinear z interpolation');l.new(f,mix.inputs[0]);l.new(sample(z0),mix.inputs[1]);l.new(sample(z1),mix.inputs[2])
channels=node('ShaderNodeSeparateColor','Density • heat • haze');l.new(mix.outputs[0],channels.inputs[0])
density=channels.outputs[0];heat=channels.outputs[1];dust=channels.outputs[2]
v=node('ShaderNodeVolumePrincipled','True volume');v.inputs['Color'].default_value=(.26,.075,.55,1);v.inputs['Anisotropy'].default_value=.20
# Higher-frequency native 3D shading supplements the portable atlas; independent absorption and emission.
fine=node('ShaderNodeTexNoise','Fine turbulent plasma');fine.noise_dimensions='3D';fine.inputs['Scale'].default_value=88;fine.inputs['Detail'].default_value=2.4;fine.inputs['Roughness'].default_value=.72;l.new(tex.outputs['Generated'],fine.inputs['Vector'])
mod=mathnode('ADD',.40,mathnode('MULTIPLY',fine.outputs['Fac'],1.25))
l.new(mathnode('MULTIPLY',mathnode('MULTIPLY',density,mod),2.4),v.inputs['Density'])
ramp=node('ShaderNodeValToRGB','Energy spectrum');cr=ramp.color_ramp;cr.elements[0].position=.0;cr.elements[0].color=(.035,.006,.15,1);cr.elements[1].position=1;cr.elements[1].color=(1,.84,.98,1)
for p,c in [(.09,(.13,.024,.39)),(.28,(.46,.13,.89)),(.52,(.83,.44,1.)),(.72,(1,.72,.94))]:cr.elements.new(p).color=(*c,1)
l.new(heat,ramp.inputs[0]);l.new(ramp.outputs[0],v.inputs['Emission Color'])
strength=mathnode('ADD',mathnode('MULTIPLY',mathnode('MULTIPLY',mathnode('POWER',heat,1.12),mod),6.5),mathnode('MULTIPLY',dust,.36));l.new(strength,v.inputs['Emission Strength'])
o=node('ShaderNodeOutputMaterial','Volume output');l.new(v.outputs[0],o.inputs['Volume'])
bpy.ops.mesh.primitive_cube_add(size=EXT*2);cube=bpy.context.object;cube.name='ARKHANGEL / full 3D field';cube.data.materials.append(m)
# physically positioned sparse sparks, not dense evenly spaced wire lines
def emissive(name,color,energy):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*color,1);e.inputs[1].default_value=energy;o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
spark=emissive('Ion sparks',(.80,.48,1.),3.2);star=emissive('Distant stars',(.46,.53,.83),1.3)
verts=[];faces=[]
for i in range(980):
 x,y,z=rng.uniform(-12,12),rng.uniform(5.0,14.0),rng.uniform(-12,12);r=rng.uniform(.004,.018)
 k=len(verts);verts.extend([(x-r,y,z),(x,y,z+r),(x+r,y,z),(x,y,z-r)]);faces.append((k,k+1,k+2,k+3))
me=bpy.data.meshes.new('Stars');me.from_pydata(verts,[],faces);me.materials.append(star);ob=bpy.data.objects.new('Deep field stars',me);scene.collection.objects.link(ob)
def camera(name,pos,scale):
 d=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;return ob
hero=camera('Hero 03 / broad silhouette',(.45,-13,1.35),9.2);second=camera('Oblique 03 / depth',(8,-10,4.2),9.5);scene.camera=hero
scene.use_nodes=True;n=scene.node_tree.nodes;n.clear();l=scene.node_tree.links;r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=1.5;g.size=7;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
scene.render.filepath=os.path.join(ROOT,'star03-hero.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'arkhangel-star-03.blend'))
print('STAR03_SAVED',flush=True)
bpy.ops.render.render(write_still=True)
scene.camera=second;scene.render.filepath=os.path.join(ROOT,'star03-oblique.png');bpy.ops.render.render(write_still=True)
print('STAR03_RENDERED',flush=True)
