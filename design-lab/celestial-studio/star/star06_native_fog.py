"""Native OpenVDB-backed Mesh to Volume experiment on sculpted petals.
Run with Blender 4.5 -b arkhangel-star-06-fold.blend --python star06_native_fog.py.
No texture atlas, no external assets."""
import bpy, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
scene.cycles.samples=16
scene.render.resolution_percentage=75
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
 for dev in p.devices:dev.use=dev.type=='CUDA'
 if any(dev.use for dev in p.devices):scene.cycles.device='GPU'
except Exception as ex:print(ex)
scene.cycles.volume_step_rate=.7
if hasattr(scene.cycles,'denoising_use_gpu'):scene.cycles.denoising_use_gpu=False
petals=sorted([o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Petal ')],key=lambda o:o.name)
assert len(petals)==3
c=bpy.data.collections.new('04 • NATIVE MESH TO VOLUME');scene.collection.children.link(c)
def volume_for(p,index):
 source=p.copy();source.data=p.data.copy();c.objects.link(source);source.name='Fog source %02d'%index;source.hide_render=True
 # Slightly expanded sculpt to carry an irregular halo beyond the denser material.
 normals=[v.normal.copy() for v in source.data.vertices]
 for v,n in zip(source.data.vertices,normals):
  v.co+=n*.13
 source.data.update()
 vdata=bpy.data.volumes.new('Sparse density %02d'%index)
 ob=bpy.data.objects.new('Native ion fog %02d'%index,vdata);c.objects.link(ob)
 mod=ob.modifiers.new('Sculpt → native fog grid','MESH_TO_VOLUME')
 mod.object=source;mod.resolution_mode='VOXEL_SIZE';mod.voxel_size=.035;mod.density=1.0;mod.interior_band_width=.15
 mat=bpy.data.materials.new('Fractured vapor %02d'%index);mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();l=mat.node_tree.links
 def op(name,a,b):
  x=n.new('ShaderNodeMath');x.operation=name
  for i,val in enumerate((a,b)):
   if isinstance(val,(int,float)):x.inputs[i].default_value=val
   else:l.new(val,x.inputs[i])
  return x.outputs[0]
 tex=n.new('ShaderNodeTexCoord')
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.8;noise.inputs['Detail'].default_value=4.2;noise.inputs['Roughness'].default_value=.75;l.new(tex.outputs['Object'],noise.inputs['Vector'])
 detail=n.new('ShaderNodeTexNoise');detail.inputs['Scale'].default_value=18;detail.inputs['Detail'].default_value=2.8;l.new(tex.outputs['Object'],detail.inputs['Vector'])
 a=n.new('ShaderNodeAttribute');a.attribute_name='density'
 mask=op('MULTIPLY',op('POWER',noise.outputs['Fac'],2.2),op('ADD',.18,op('MULTIPLY',detail.outputs['Fac'],1.1)))
 vol=n.new('ShaderNodeVolumePrincipled');vol.inputs['Color'].default_value=(.16,.055,.37,1);vol.inputs['Anisotropy'].default_value=.28
 l.new(op('MULTIPLY',mask,.72),vol.inputs['Density'])
 vol.inputs['Emission Color'].default_value=(.34,.095,.85,1)
 l.new(op('MULTIPLY',op('MULTIPLY',mask,a.outputs['Fac']),2.1),vol.inputs['Emission Strength'])
 out=n.new('ShaderNodeOutputMaterial');l.new(vol.outputs[0],out.inputs['Volume']);vdata.materials.append(mat)
 return ob
fog=volume_for(petals[0],0)
# Use less flat skin, retain sharp irregular highlights.
for m in petals[0].data.materials:
 for n in m.node_tree.nodes:
  if n.bl_idname=='ShaderNodeBsdfPrincipled':
   n.inputs['Roughness'].default_value=.64;n.inputs['Metallic'].default_value=.035
  if n.bl_idname=='ShaderNodeMath':
   for x in n.inputs[:2]:
    if not x.is_linked:
     for a,b in [(0.46,.26),(.32,.20),(8.5,6.8),(4.5,6.0)]:
      if abs(x.default_value-a)<.0001:x.default_value=b;break
scene.camera=bpy.data.objects['PETAL / hero'];scene.render.filepath=os.path.join(ROOT,'star06-native-fog.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'arkhangel-star-06-native-fog.blend'))
print('NATIVE_FOG_MODIFIER',mod.type if False else fog.modifiers[0].type,flush=True)
bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects['PETAL / oblique'];scene.render.filepath=os.path.join(ROOT,'star06-native-fog-oblique.png');bpy.ops.render.render(write_still=True)
# Independently inspect the second authored shape, not an assembled star.
petals[0].hide_render=True;fog.hide_render=True;petals[1].hide_render=False
cam=bpy.data.objects['PETAL / hero'];cam.location=(.15,-10,2.3);cam.rotation_euler=(Vector((0.,0.,2.0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=5.7
scene.camera=cam;scene.render.filepath=os.path.join(ROOT,'star06-second-sculpt.png');bpy.ops.render.render(write_still=True)
print('STAR06_NATIVE_FOG_COMPLETE',flush=True)
