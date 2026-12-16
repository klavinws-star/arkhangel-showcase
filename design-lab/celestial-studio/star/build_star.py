"""ARKHANGEL / STAR 01. Original Blender scene, art-directed from owner reference."""
import bpy, math, random, os
from mathutils import Vector, noise
from math import sin,cos,pi,sqrt
ROOT=os.path.dirname(os.path.abspath(__file__))
random.seed(27)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name!='Collection': bpy.data.collections.remove(c)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=16
try:
    prefs=bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type="CUDA"
    prefs.get_devices()
    for d in prefs.devices:d.use=(d.type=="CUDA")
    if any(d.use for d in prefs.devices):scene.cycles.device="GPU"
except Exception as ex: print("CUDA unavailable",ex,flush=True)
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.cycles.volume_bounces=1
scene.render.resolution_x=720
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world.use_nodes=True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.001,.0005,.003,1)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.15
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.0
# Collections for exportable forms versus offline volumetric and photographic context.
def coll(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
solid=coll('01 | sculpted photospheric structures')
volumes=coll('02 | true participating plasma')
filaments=coll('03 | magnetic filaments')
context=coll('04 | deep field and optics')
def link(obj,col):
    col.objects.link(obj)
    for c in list(obj.users_collection):
        if c!=col:c.objects.unlink(obj)
    return obj
def emission(name,color,strength):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
    o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');e.inputs['Color'].default_value=(*color,1);e.inputs['Strength'].default_value=strength;m.node_tree.links.new(e.outputs[0],o.inputs['Surface']);return m
def plasma(name,scale,density,energy,offset=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links
    o=n.new('ShaderNodeOutputMaterial');v=n.new('ShaderNodeVolumePrincipled');v.inputs['Anisotropy'].default_value=.25;v.inputs['Color'].default_value=(.25,.12,.58,1)
    tex=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(1.0,1.0,2.7);l.new(tex.outputs['Generated'],mapping.inputs[0])
    f=n.new('ShaderNodeTexNoise');f.noise_dimensions='4D';f.inputs['Scale'].default_value=scale;f.inputs['Detail'].default_value=4.5;f.inputs['Roughness'].default_value=.72;f.inputs['W'].default_value=offset;l.new(mapping.outputs[0],f.inputs['Vector'])
    d=n.new('ShaderNodeValToRGB');d.color_ramp.elements[0].position=.46;d.color_ramp.elements[0].color=(0,0,0,1);d.color_ramp.elements[1].position=.82;d.color_ramp.elements[1].color=(1,1,1,1);l.new(f.outputs['Fac'],d.inputs[0])
    mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=density;l.new(d.outputs['Color'],mul.inputs[0]);l.new(mul.outputs[0],v.inputs['Density'])
    c=n.new('ShaderNodeValToRGB');c.color_ramp.elements.remove(c.color_ramp.elements[1]);e=c.color_ramp.elements[0];e.position=.25;e.color=(.025,.002,.095,1)
    for p,rgb in [(.42,(.13,.015,.55)),(.57,(.23,.025,.78)),(.72,(.71,.22,1.)),(.87,(1.,.86,1.))]:c.color_ramp.elements.new(p).color=(*rgb,1)
    l.new(f.outputs['Fac'],c.inputs[0]);l.new(c.outputs['Color'],v.inputs['Emission Color'])
    em=n.new('ShaderNodeMath');em.operation='MULTIPLY';em.inputs[1].default_value=energy;l.new(d.outputs['Color'],em.inputs[0]);l.new(em.outputs[0],v.inputs['Emission Strength']);l.new(v.outputs['Volume'],o.inputs['Volume'])
    return m
# Hand-shaped individual petals. X/Z is the main composition plane; Y is true depth.
# angle, length, width, forward bow, twist, depth
design=[(0.02,3.85,.96,.46,.63,.08),(1.04,3.34,.76,.62,.29,.40),(1.98,3.62,1.03,.66,.43,-.22),(3.12,3.94,.83,.48,.44,.12),(4.24,3.45,1.11,.79,.59,-.32),(5.34,3.52,.74,.57,.24,.28)]
def profile(spec,t,u,v,seed):
    a,L,W,bow,twist,depth=spec
    # tapered crescent with asymmetric spine, turbulent lobes and longitudinal curling
    radius=.13+L*(t**.86)
    theta=a+twist*(t**1.35)+.08*sin(2*pi*t+seed)
    w=W*(sin(pi*t)**.73)*(.88+.12*sin(7*t+seed))
    thick=(.12+.48*sin(pi*t)**.8)*(.80+.20*sin(t*9+seed))
    lateral=u*w
    zdepth=depth*sin(pi*t)+bow*sin(pi*t)*sin(1.6*pi*t+.5)+.45*u*sin(pi*t)+v*thick
    x=radius*cos(theta)-lateral*sin(theta)
    z=radius*sin(theta)+lateral*cos(theta)
    # small coherent distortions, not random spikes
    wob=noise.noise_vector(Vector((x*1.1,z*1.1,t*3+seed)))
    return (x+wob.x*.10*sin(pi*t),zdepth+wob.y*.12*sin(pi*t),z+wob.z*.10*sin(pi*t))
def envelope(spec,idx):
    verts=[];faces=[];N=110;K=40
    for i in range(N+1):
        t=.008+.984*i/N
        for j in range(K):
            a=2*pi*j/K;verts.append(profile(spec,t,cos(a),sin(a),idx*.91))
    for i in range(N):
        for j in range(K):
            a=i*K+j;b=i*K+(j+1)%K;faces.append((a,b,b+K,a+K))
    faces.extend([tuple(reversed(range(K))),tuple(N*K+j for j in range(K))])
    m=bpy.data.meshes.new('Plume closed shell %02d'%idx);m.from_pydata(verts,[],[tuple(reversed(f)) for f in faces]);m.update()
    o=bpy.data.objects.new('Petal %02d | participating volume'%idx,m);volumes.objects.link(o);m.materials.append(plasma('Petal %02d | turbulent violet'%idx,6.4+idx*.42,.90,4.2+idx*.35,idx*.7))
    for poly in m.polygons:poly.use_smooth=True
    return o
def strand(name,pts,mat,radius,col=filaments):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=radius;c.bevel_resolution=1
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for j,(pt,p) in enumerate(zip(pts,s.points)):
        p.co=(*pt,1);p.radius=max(.025,max(0.,sin(pi*j/(len(pts)-1)))**.72)
    o=bpy.data.objects.new(name,c);col.objects.link(o);c.materials.append(mat);return o
purple=emission('Cool field / violet',(.20,.025,.75),.55)
pink=emission('Ion filament / lavender',(.65,.22,1.0),1.3)
white=emission('Hot magnetic thread',(.93,.72,1.0),2.4)
for idx,spec in enumerate(design):
    envelope(spec,idx)
    # Nested long ion filaments, fading from the bright shared center. Drawn on actual 3D curves.
    for j in range(16):
        u=-.92+1.84*j/15;phase=random.random()*6.28;pts=[]
        for k in range(125):
            t=.025+.95*k/124
            uu=u+.085*sin(t*14+phase)*sin(pi*t)
            vv=.68*sin(phase+t*4)+.12*sin(t*17+phase)
            pts.append(profile(spec,t,uu,vv,idx*.91))
        strand('P%02d / filament %02d'%(idx,j),pts,white if j in (7,12) else pink if j%4==0 else purple,.0018 if j%4 else .0031)
    # Folded, smaller return currents.
    for j in range(3):
        pts=[]
        for k in range(100):
            t=.02+.72*k/99;u=.65*sin(pi*k/99+j*.8);v=.85*cos(pi*k/99+j)
            pts.append(profile(spec,t,u,v,idx*.91))
        strand('P%02d / return %d'%(idx,j),pts,pink,.006)
# Core is compact and predominantly luminous, not a planet.
def sphere(name,r,loc,mat,col,scale=(1,1,1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=r,location=loc);o=bpy.context.object;o.name=name;link(o,col);o.scale=scale;o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o
sphere('White-hot heart',.115,(0,0,0),emission('Heart / nearly white',(.96,.68,1.),18),solid)
sphere('Inner corona',.48,(0,0,0),plasma('Inner corona / turbulent',6,.75,3.5,8),volumes,(1,.67,1))
sphere('Outer ion cloud',.82,(0,0,0),plasma('Outer corona',4.8,.25,.85,4),volumes,(1,.72,1))
# Long return arcs, deliberately sparser than petals.
for i in range(9):
    a=i*2*pi/9+.12;pts=[]
    for k in range(145):
        t=k/144;rr=.21+(2.9+.28*sin(i*2))*sin(pi*t)**.83;th=a+.95*t
        pts.append((rr*cos(th),.32*sin(2*pi*t+i)*sin(pi*t),rr*sin(th)))
    strand('Corona return %02d'%i,pts,purple,.0027)
# Small real points scattered in depth, not composited backdrop.
dustmat=emission('Distant cool starlight',(.55,.55,.9),1.4)
verts=[];faces=[]
for i in range(520):
    x=random.uniform(-12,12);y=random.uniform(3.5,9);z=random.uniform(-12,12);r=random.uniform(.006,.020)*(2 if i%49==0 else 1)
    j=len(verts);verts.extend([(x-r,y,z),(x,y,z+r),(x+r,y,z),(x,y,z-r)]);faces.append((j,j+1,j+2,j+3))
m=bpy.data.meshes.new('Distant point field');m.from_pydata(verts,[],faces);m.materials.append(dustmat);o=bpy.data.objects.new('Distant stars',m);context.objects.link(o)
# Render composition in 3D, with subtle glare and second angle ready in the scene.
def camera(name,loc,target,scale):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);context.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;return o
scene.camera=camera('HERO / Reference composition',(.7,-11.0,1.7),(0,0,0),8.9)
camera('SECOND / Proof of depth',(8,-8,4.1),(0,0,0),9.0)
scene.use_nodes=True;n=scene.node_tree.nodes;n.clear();l=scene.node_tree.links
r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='MEDIUM';g.threshold=1.;g.size=8;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
# Save the editable source before attempting rendering.
scene.render.filepath=os.path.join(ROOT,'star-hero.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'arkhangel-star-01.blend'))
print('STAR_SCENE_SAVED',len(bpy.data.objects),flush=True)
# Separate browser geometry test: export luminous curves and core as real meshes only.
# Blender volume node networks are not portable glTF. No claim of visual parity.
bpy.ops.object.select_all(action='DESELECT')
for c in (solid,filaments):
    for obj in c.objects:obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'star-geometry-probe.glb'),export_format='GLB',use_selection=True)
print('STAR_GLB_SAVED',flush=True)
bpy.ops.render.render(write_still=True)
print('STAR_RENDER_COMPLETE',flush=True)
