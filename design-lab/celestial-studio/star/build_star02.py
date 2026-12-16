"""STAR 02: authored volumetric field, independent editable Blender scene.
A 3-D density atlas is sampled in real space, not a billboard or view-dependent painting."""
import bpy, numpy as np, math, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
N=144; COLS=12; EXT=4.65
rng=np.random.default_rng(20261216)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32
scene.cycles.use_denoising=True;scene.cycles.volume_bounces=2;scene.cycles.max_bounces=5
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
 for d in p.devices:d.use=d.type=='CUDA'
 if any(d.use for d in p.devices):scene.cycles.device='GPU'
except Exception as e: print('CUDA',e)
scene.render.resolution_x=960;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.35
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
n0=noise(X,Y,Z,.83,19);n1=noise(X,Y,Z,2.5,71);n2=noise(X,Y,Z,6.1,92)
nx=noise(X+1.4,Y,Z,1.3,29);nz=noise(X,Y-1.2,Z,1.15,43)
# six individually composed vortices; radial lengths, twist, widths, depth and tilt differ.
petals=[(.05,3.65,.91,.85,.25),(.99,3.85,.80,.63,-.17),(2.03,3.55,1.03,.74,.28),(3.15,4.02,.91,.84,-.12),(4.14,3.80,1.02,.98,.15),(5.30,3.62,.84,.62,-.25)]
rho=np.zeros_like(X); hot=np.zeros_like(X); haze=np.zeros_like(X)
for j,(ang,length,width,twist,depth) in enumerate(petals):
 t=sat(R/length); taper=np.maximum(0.,np.sin(np.pi*t))**.65
 theta=ang+twist*t**1.4+.16*np.sin(t*5+j*.7)
 delta=np.arctan2(np.sin(A-theta),np.cos(A-theta))
 lat=R*delta+(nx-.5)*.48*taper
 ycenter=depth+(.37+.13*np.sin(j))*np.sin(t*np.pi)*np.sin(t*5+j*.8)+lat*.24
 dep=Y-ycenter+(nz-.5)*.50*taper
 w=.09+width*taper; h=.09+.55*taper
 q=(lat/w)**2+(dep/h)**2
 ends=smooth(.025,.15,t)*(1-smooth(.84,1.0,t))
 # fluctuating boundary makes the apparent contour irregular and diffuse.
 edge=np.exp(-q*(2.1+.85*n0))*ends
 curl=np.sin(13*lat/(w+.001)+t*12+9*(n0-.5)+2*np.sin(dep*6+t*9))
 folded=np.exp(-((np.sqrt(q+.0001)-.64-.13*np.sin(t*8+j))/.17)**2)
 threads=(.5+.5*curl)**10
 turbulence=smooth(.25,.75,.56*n0+.30*n1+.14*n2)
 knots=smooth(.45,.86,.54*n1+.30*n2+.16*n0)
 density=edge*(.21+.70*turbulence+.36*threads)+folded*ends*.12
 energy=edge*(.13+.49*knots+.62*threads*folded)*(1.15-.46*t)
 # longer, irregular tenuous wisps outside the main body.
 fringe=np.exp(-q*.70)*ends*smooth(.43,.86,n1)*(.11+.08*n2)
 rho+=density*.74;hot+=energy*.83;haze+=fringe
# inner chaotic corona, diffuse unbounded edge; thin turbulent swirl around the shared center.
core=np.exp(-(D/.62)**1.6)
corona=np.exp(-(D/1.22)**2)*(.24+.76*n1)*smooth(.26,.70,n0)
spiral=np.exp(-((D-1.28-.18*np.sin(A*4+R*3))/.23)**2)*smooth(.44,.78,n0)*np.exp(-(Y/.76)**2)
rho+=core*.44+corona*.46+spiral*.15
hot+=core*.92+corona*.36+spiral*.24
# background dust is a real low-density 3-D halo, not a screen overlay.
haze+=np.exp(-(D/3.75)**2)*smooth(.48,.82,n0)*(.09+.10*n1)
rho=sat(rho*.84+haze*.36);hot=sat(hot*.90+haze*.11);haze=sat(haze)
assert all(np.isfinite(v).all() for v in (rho,hot,haze)), "Nonfinite field"
print("FIELD_FINITE",float(rho.max()),float(hot.max()),flush=True)
# pack scalar fields into tiled RGB slices with one-pixel replicated border for bilinear sampling
S=N+2; W=COLS*S; H=COLS*S
atlas=np.zeros((H,W,4),dtype=np.float32);atlas[:,:,3]=1
for z in range(N):
 tile=np.stack([rho[z],hot[z],haze[z]],axis=-1)
 tile=np.pad(tile,((1,1),(1,1),(0,0)),mode='edge')
 ty,tx=divmod(z,COLS);atlas[ty*S:(ty+1)*S,tx*S:(tx+1)*S,:3]=tile
img=bpy.data.images.new('STAR02 density / heat / haze • 144 cubed',width=W,height=H,alpha=True,float_buffer=False)
img.colorspace_settings.name='Non-Color';img.pixels.foreach_set(atlas.ravel());img.update()
img.filepath_raw=os.path.join(ROOT,'star02-field.png');img.file_format='PNG';img.save();img.pack()
print('FIELD_SAVED',W,H,flush=True)
# Blender material performs two interpolated volume atlas reads in actual object space.
m=bpy.data.materials.new('STAR02 • spatial density and energy');m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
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
l.new(mathnode('MULTIPLY',density,1.75),v.inputs['Density'])
ramp=node('ShaderNodeValToRGB','Energy spectrum');cr=ramp.color_ramp;cr.elements[0].position=.0;cr.elements[0].color=(.035,.006,.15,1);cr.elements[1].position=1;cr.elements[1].color=(1,.84,.98,1)
for p,c in [(.12,(.10,.018,.38)),(.31,(.31,.062,.89)),(.56,(.76,.29,1.)),(.76,(1,.64,.97))]:cr.elements.new(p).color=(*c,1)
l.new(heat,ramp.inputs[0]);l.new(ramp.outputs[0],v.inputs['Emission Color'])
strength=mathnode('ADD',mathnode('MULTIPLY',mathnode('POWER',heat,1.35),13.0),mathnode('MULTIPLY',dust,.48));l.new(strength,v.inputs['Emission Strength'])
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
hero=camera('Hero 02 / broad silhouette',(.60,-13,1.8),8.9);second=camera('Oblique 02 / depth',(8,-10,4.2),9.2);scene.camera=hero
scene.use_nodes=True;n=scene.node_tree.nodes;n.clear();l=scene.node_tree.links;r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=.8;g.size=8;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
scene.render.filepath=os.path.join(ROOT,'star02-hero.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'arkhangel-star-02.blend'))
print('STAR02_SAVED',flush=True)
bpy.ops.render.render(write_still=True)
scene.camera=second;scene.render.filepath=os.path.join(ROOT,'star02-oblique.png');bpy.ops.render.render(write_still=True)
print('STAR02_RENDERED',flush=True)
