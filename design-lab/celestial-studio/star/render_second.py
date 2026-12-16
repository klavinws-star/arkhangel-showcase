import bpy, os
root=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
scene.camera=bpy.data.objects['SECOND / Proof of depth']
scene.render.filepath=os.path.join(root,'star-second.png')
scene.render.resolution_x=720
scene.render.resolution_y=720
bpy.ops.render.render(write_still=True)
print('SECOND_VIEW_COMPLETE',flush=True)
