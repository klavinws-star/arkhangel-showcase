"""STAR 05 art-directed environment study, with real volumetric clouds and rocky foreground.
The isolated stellar asset remains separate."""
import bpy, os, random, math
from mathutils import Vector, noise
ROOT=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
random.seed(73)
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
 for d in p.devices:d.use=d.type=='CUDA'
 if any(d.use for d in p.devices):scene.cycles.device='GPU'
except Exception as ex:print(ex)
# Balance the dark study: lift midtone plasma without increasing the core peak.
for m in bpy.data.materials:
 if m.name.startswith('STAR05') and m.use_nodes:
  for n in m.node_tree.nodes:
   if n.bl_idname=='ShaderNodeMath':
    for x in n.inputs[:2]:
     if not x.is_linked:
      a=x.default_value
      for before,after in [(0.14,0.29),(3.1,2.1),(1.48,1.15),(16.0,12.5),(5.1,4.2)]:
       if abs(a-before)<.0001:x.default_value=after;break
if hasattr(scene.cycles,'denoising_use_gpu'):scene.cycles.denoising_use_gpu=False
scene.cycles.use_denoising=True
c=bpy.data.collections.new('Cinematic context / separate from stellar asset');scene.collection.children.link(c)
def move(o):
 c.objects.link(o)
 for a in list(o.users_collection):
  if a!=c:a.objects.unlink(o)
def cloudmat(name,color,energy,density):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
 def mathop(op,a,b):
  x=n.new('ShaderNodeMath');x.operation=op
  for i,v in enumerate((a,b)):
   if isinstance(v,(int,float)):x.inputs[i].default_value=v
   else:l.new(v,x.inputs[i])
  return x.outputs[0]
 t=n.new('ShaderNodeTexCoord')
 s=n.new('ShaderNodeVectorMath');s.operation='DISTANCE';s.inputs[1].default_value=(.5,.5,.5);l.new(t.outputs['Generated'],s.inputs[0])
 fall=mathop('MAXIMUM',0.,mathop('SUBTRACT',1.,mathop('MULTIPLY',s.outputs['Value'],2.0)))
 f=n.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=4.8;f.inputs['Detail'].default_value=5.;f.inputs['Roughness'].default_value=.71;l.new(t.outputs['Generated'],f.inputs['Vector'])
 z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=21.;z.inputs['Detail'].default_value=3.;l.new(t.outputs['Generated'],z.inputs['Vector'])
 a=mathop('MULTIPLY',mathop('POWER',fall,.65),mathop('POWER',f.outputs['Fac'],2.5))
 a=mathop('MULTIPLY',a,mathop('ADD',.35,mathop('MULTIPLY',z.outputs['Fac'],1.1)))
 v=n.new('ShaderNodeVolumePrincipled');v.inputs['Color'].default_value=(*color,1);v.inputs['Emission Color'].default_value=(*color,1)
 l.new(mathop('MULTIPLY',a,density),v.inputs['Density']);l.new(mathop('MULTIPLY',a,energy),v.inputs['Emission Strength'])
 o=n.new('ShaderNodeOutputMaterial');l.new(v.outputs['Volume'],o.inputs['Volume']);return m
# Diffuse, blue-slate cloud banks with selective illumination, behind the star.
for i,(pos,scale,rot,col,e,d) in enumerate([
 ((-4,5.6,2.6),(4.9,1.8,2.3),(.18,.35,-.12),(.16,.19,.31),.68,1.45),
 ((3.5,6.0,-2.8),(5.0,2.0,2.4),(.2,-.38,.18),(.19,.16,.33),.65,1.25),
 ((-2.0,3.5,-4.8),(4.2,1.2,1.7),(.3,.20,.15),(.30,.23,.42),.55,1.5),
 ((4.8,6.8,4.0),(3.9,1.2,2.4),(.3,.3,-.35),(.20,.12,.34),.48,1.35)]):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=pos)
 o=bpy.context.object;o.name='Deep cloud bank %02d'%i;o.scale=scale;o.rotation_euler=rot;move(o);o.data.materials.append(cloudmat(o.name,col,e,d))
# Small irregular foreground rocks establish scale and parallax; only at the frame edges.
mat=bpy.data.materials.new('Dark basalt / edge of frame');mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links
bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.025,.020,.044,1);bs.inputs['Roughness'].default_value=.92
t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=6.0;t.inputs['Detail'].default_value=5.0
b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.5;b.inputs['Distance'].default_value=.16;l.new(t.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal'])
for i,(pos,scale) in enumerate([((-5.7,-3.4,-4.7),(1.45,.9,.46)),((-4.65,-3.1,-4.85),(.69,.48,.28)),((2.5,-2.8,-5.0),(1.1,.65,.37)),((3.7,-2.4,-5.3),(.8,.52,.30))]):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1,location=pos)
 ob=bpy.context.object;ob.name='Foreground basalt %d'%i
 for v in ob.data.vertices:
  p=v.co.copy();v.co*=.80+.32*noise.noise_vector(p*3+Vector((i,0,0))).x+.13*noise.noise_vector(p*9).y
 ob.scale=scale;ob.rotation_euler=(.2,.2+i*.4,.15);ob.data.materials.append(mat);move(ob)
# Grazing highlights on the rocky silhouettes, not a flat backdrop.
def light(name,pos,col,power,size,target):
 data=bpy.data.lights.new(name,'AREA');data.color=col;data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);c.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('Lavender rim',(0,-.5,-1.8),(.55,.32,1),250,3,(-3,-3,-5))
scene.camera=bpy.data.objects['Hero 05 / broad silhouette'];scene.render.resolution_percentage=100
scene.render.resolution_x=840;scene.render.resolution_y=840;scene.cycles.samples=20;scene.cycles.volume_step_rate=.65
scene.render.filepath=os.path.join(ROOT,'star05-context.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'arkhangel-star-05-context.blend'))
bpy.ops.render.render(write_still=True)
print('STAR05_CONTEXT_COMPLETE',flush=True)
