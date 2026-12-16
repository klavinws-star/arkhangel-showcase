"""STAR 02: authored volumetric field, independent editable Blender scene.
A 3-D density atlas is sampled in real space, not a billboard or view-dependent painting."""
import bpy, numpy as np, math, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
N=180; COLS=14; EXT=5.5
rng=np.random.default_rng(20261216)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24
scene.cycles.volume_step_rate=.55
scene.cycles.volume_max_steps=2048
scene.cycles.use_denoising=True;scene.cycles.volume_bounces=2;scene.cycles.max_bounces=5
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
 for d in p.devices:d.use=d.type=='CUDA'
 if any(d.use for d in p.devices):scene.cycles.device='GPU'
except Exception as e: print('CUDA',e)
scene.render.resolution_x=960;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=-.25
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
# Curl of a scalar vector potential A=(0,psi,0), in x/z plane.
# This is a spatial coordinate warp, not a time-integrated fluid simulation.
dz,dy,dx=np.gradient(n0.astype(np.float32),float(a[1]-a[0]))
cx=-dz;cz=dx
mag=np.sqrt(cx*cx+cz*cz)+.65
XX=X+.18*cx/mag;ZZ=Z+.18*cz/mag
R=np.sqrt(XX*XX+ZZ*ZZ);A=np.arctan2(ZZ,XX)
del dx,dy,dz,cx,cz,mag,XX,ZZ
# six unequal arms. Long broad left and lower arms, shorter curled upper arms.
petals=[(-.20,4.60,1.30,.82,.12),(.94,3.65,1.07,1.18,-.65),(2.02,5.05,1.35,.39,.82),(3.12,5.38,1.56,.38,-.42),(4.17,4.76,1.30,.93,.48),(5.36,3.90,.88,.68,-.52)]
rho=np.zeros_like(X);hot=np.zeros_like(X);haze=np.zeros_like(X)
for j,(ang,length,width,twist,depth) in enumerate(petals):
 t=sat(R/length); taper=np.maximum(0.,np.sin(np.pi*t))**.57
 theta=ang+twist*t**1.55+.08*np.sin(t*5+j)
 delta=np.arctan2(np.sin(A-theta),np.cos(A-theta))
 lat=R*delta+(nx-.5)*.35*taper
 ycenter=depth+(.40+.19*np.sin(j))*np.sin(t*np.pi)*np.sin(t*4+j)+lat*.31
 dep=Y-ycenter+(nz-.5)*.32*taper
 w=.09+width*taper;h=.075+.67*taper
 u=lat/w;v=dep/h
 # rotate the cross-section along the arm: helical cavity and nested sheets
 phi=t*2.4+j*.71;U=u*np.cos(phi)-v*np.sin(phi);V=u*np.sin(phi)+v*np.cos(phi)
 rr=np.sqrt(U*U+V*V+.0001);alpha=np.arctan2(V,U)
 ends=smooth(.008,.09,t)*(1-smooth(.84,1.,t))
 contour=.78+.095*np.sin(alpha*3+t*14+j)+.095*np.sin(alpha*5-t*8)+.12*(n0-.5)
 shell=np.exp(-((rr-contour)/(.045+.050*n1))**2)*ends
 inner=np.exp(-((rr-contour*.64)/.070)**2)*ends
 # advected rib structure follows the helix, not arbitrary isotropic speckle.
 phase=alpha*5-t*17+4*(n0-.5)+1.3*np.sin(t*25+alpha*2)
 rib=(.5+.5*np.sin(phase))**8
 fibre=(.5+.5*np.sin(alpha*19-t*41+6*(n1-.5)))**16
 eddy=smooth(.27,.78,.41*n0+.32*n1+.19*n2+.08*n3)
 lace=smooth(.28,.86,.23*n0+.36*n1+.26*n2+.15*n3)
 rim=shell*(.35+.75*eddy+.12*rib)
 sheet=inner*(.12+.48*lace)*(.20+.80*rib)
 broad=np.exp(-rr*rr*2.0)*ends
 # dark inner cavities, emission concentrated at folded edges.
 rho+=rim*.92+sheet*.40+broad*.27
 gate=smooth(.39,.80,.70*n1+.30*n2);
 hot+=(shell*(.075+.36*lace+.40*rib*gate+1.35*fibre*gate)+sheet*(.035+.16*rib))*ends*(.58+.32*(1-t))
 haze+=np.exp(-rr*rr*.62)*ends*smooth(.48,.84,n1)*(.035+.09*n2)
# bright compact heart with turbulent accretion spiral around it
core=np.exp(-(D/.31)**1.75)
corona=np.exp(-(D/.72)**2)*(.12+.88*n1)*smooth(.26,.74,n0)
spiral=np.exp(-((D-.77-.18*np.sin(A*3+R*4))/.105)**2)*smooth(.29,.79,n1)*np.exp(-(Y/.54)**2)
rho+=core*.22+corona*.31+spiral*.22
hot+=core*2.4+corona*.16+spiral*.37
# A compact anisotropic flare and radial jets, all in spatial density.
flare=np.exp(-((X/.70)**2+(Y/.19)**2+(Z/.075)**2))*np.exp(-D/.85)
flare+=.65*np.exp(-((Z/.52)**2+(Y/.16)**2+(X/.055)**2))*np.exp(-D/.65)
hot+=flare*.85
# three spatially separated cloud streams, behind and between the arms.
for j,(cy,rad,phase) in enumerate([(1.65,3.9,.3),(2.65,4.5,2.2),(-1.4,4.95,4.1)]):
 cloud=np.exp(-((R-rad-.72*np.sin(A*2+phase))/.85)**2)*np.exp(-((Y-cy-.55*np.sin(A*3+R))/.62)**2)
 cloud*=smooth(.30,.78,.60*n0+.30*n1+.10*n2)
 haze+=cloud*(.24 if j<2 else .13)
 rho+=cloud*.11
rho=sat(rho*.91+haze*.39);hot=sat(hot*.98+haze*.025);haze=sat(haze)
assert all(np.isfinite(v).all() for v in (rho,hot,haze)), "Nonfinite field"
print("FIELD_FINITE",float(rho.max()),float(hot.max()),flush=True)
# pack scalar fields into tiled RGB slices with one-pixel replicated border for bilinear sampling
S=N+2; W=COLS*S; H=COLS*S
atlas=np.zeros((H,W,4),dtype=np.float32);atlas[:,:,3]=1
for z in range(N):
 tile=np.stack([rho[z],hot[z],haze[z]],axis=-1)
 tile=np.pad(tile,((1,1),(1,1),(0,0)),mode='edge')
 ty,tx=divmod(z,COLS);atlas[ty*S:(ty+1)*S,tx*S:(tx+1)*S,:3]=tile
img=bpy.data.images.new('STAR05 density / heat / haze • 180 cubed',width=W,height=H,alpha=True,float_buffer=False)
img.colorspace_settings.name='Non-Color';img.pixels.foreach_set(atlas.ravel());img.update()
img.filepath_raw=os.path.join(ROOT,'star05-field.png');img.file_format='PNG';img.save();img.pack()
print('FIELD_SAVED',W,H,flush=True)
# Blender material performs two interpolated volume atlas reads in actual object space.
m=bpy.data.materials.new('STAR05 • spatial density and energy');m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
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
fine=node('ShaderNodeTexNoise','Fine turbulent plasma');fine.noise_dimensions='3D';fine.inputs['Scale'].default_value=125;fine.inputs['Detail'].default_value=2.4;fine.inputs['Roughness'].default_value=.72;l.new(tex.outputs['Generated'],fine.inputs['Vector'])
mod=mathnode('ADD',.14,mathnode('MULTIPLY',mathnode('POWER',fine.outputs['Fac'],2.6),3.1))
l.new(mathnode('MULTIPLY',mathnode('MULTIPLY',density,mod),5.1),v.inputs['Density'])
ramp=node('ShaderNodeValToRGB','Energy spectrum');cr=ramp.color_ramp;cr.elements[0].position=.0;cr.elements[0].color=(.035,.006,.15,1);cr.elements[1].position=1;cr.elements[1].color=(1,.84,.98,1)
for p,c in [(.08,(.045,.009,.17)),(.24,(.23,.06,.58)),(.46,(.69,.25,.92)),(.69,(1,.59,.91))]:cr.elements.new(p).color=(*c,1)
l.new(heat,ramp.inputs[0]);l.new(ramp.outputs[0],v.inputs['Emission Color'])
strength=mathnode('ADD',mathnode('MULTIPLY',mathnode('MULTIPLY',mathnode('POWER',heat,1.48),mod),16.0),mathnode('MULTIPLY',dust,1.15));l.new(strength,v.inputs['Emission Strength'])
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
hero=camera('Hero 05 / broad silhouette',(.4,-14,1.05),10.1);hero.data.shift_x=-.12;hero.data.shift_y=.015;second=camera('Oblique 05 / depth',(8,-12,4.2),11.0);detail=camera('Detail 05 / folds',(.4,-14,1.05),5.8);scene.camera=hero
scene.use_nodes=True;n=scene.node_tree.nodes;n.clear();l=scene.node_tree.links;r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=2.8;g.size=7;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
scene.render.filepath=os.path.join(ROOT,'star05-hero.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'arkhangel-star-05.blend'))
print('STAR05_SAVED',flush=True)
bpy.ops.render.render(write_still=True)
scene.camera=second;scene.render.filepath=os.path.join(ROOT,'star05-oblique.png');bpy.ops.render.render(write_still=True)
print('STAR05_TWO_VIEWS',flush=True)
scene.camera=detail;scene.render.filepath=os.path.join(ROOT,'star05-detail.png');bpy.ops.render.render(write_still=True)
print('STAR05_RENDERED',flush=True)
# Identical camera and shader for two low-resolution step-rate checks.
scene.render.resolution_percentage=50;scene.cycles.samples=12
for rate in (1.0,.55):
 scene.cycles.volume_step_rate=rate;scene.render.filepath=os.path.join(ROOT,'star05-step-'+str(rate)+'.png');bpy.ops.render.render(write_still=True)
print('STAR05_STEP_TEST_COMPLETE',flush=True)
