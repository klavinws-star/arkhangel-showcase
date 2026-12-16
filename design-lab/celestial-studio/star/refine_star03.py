"""Art-directed, discontinuous ion filaments and depth accents, layered over STAR03."""
import bpy, math, os, random
from mathutils import Vector, noise
from math import sin,cos,pi
ROOT=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
random.seed(39)
c=bpy.data.collections.new('Fine ion structures / STAR03');scene.collection.children.link(c)
def em(name,col,strength):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=strength;o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
mats=[em('Ion / amethyst',(.41,.10,1),1.3),em('Ion / pale lavender',(.82,.47,1),2.1),em('Ion / hot white',(.95,.78,1),3.4)]
petals=[(-.13,4.35,1.28,1.10,.29),(.91,3.90,.97,.83,-.37),(1.97,4.58,1.21,.92,.34),(3.10,4.30,1.36,.77,-.23),(4.29,3.87,1.12,1.19,.32),(5.36,4.10,.83,.68,-.40)]
def pt(j,t,u,v,phase):
 a,L,w,twist,d=petals[j];R=t*L;taper=max(0,sin(pi*t))**.62
 th=a+twist*t**1.45+.10*sin(t*7+j*.7)
 lat=u*(.075+w*taper);th+=lat/max(R,.16)
 y=d+(.45+.18*sin(j))*sin(pi*t)*sin(t*5+j*.8)+lat*.33+v*(.075+.69*taper)
 x=R*cos(th);z=R*sin(th);n=noise.noise_vector(Vector((x*2.6,y*2.6,z*2.6+phase)))
 return (x+n.x*.09*taper,y+n.y*.12*taper,z+n.z*.09*taper)
def strand(name,points,mat,r):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=1;d.bevel_depth=r;d.bevel_resolution=1
 s=d.splines.new('POLY');s.points.add(len(points)-1)
 for i,p in enumerate(s.points):
  t=i/(len(points)-1);p.co=(*points[i],1);p.radius=max(.03,max(0,sin(pi*t))**.7*(.6+.4*sin(t*20+1)**2))
 o=bpy.data.objects.new(name,d);c.objects.link(o);d.materials.append(mat)
for j in range(6):
 for k in range(19):
  # No evenly spaced parallel wires. Sparse broken ribbons trace the twisted shell.
  start=random.uniform(.06,.67);end=min(.99,start+random.uniform(.13,.38));phase=random.uniform(0,6.28);base=random.choice([-1,1])*random.uniform(.37,.94)
  pts=[]
  for h in range(86):
   t=start+(end-start)*h/85
   u=base+.14*sin(t*13+phase)+.06*sin(t*35+phase)
   v=-.56+.26*sin(t*9+phase)
   pts.append(pt(j,t,u,v,phase))
  strand('P%02d / fractured ridge %02d'%(j,k),pts,mats[2 if k%9==0 else 1 if k%3==0 else 0],random.uniform(.0012,.0034))
# Asymmetric small core flare, not a large sphere.
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.045,location=(.06,-.06,.02));o=bpy.context.object;o.name='Compact energy point';o.data.materials.append(em('Core spark',(1,.78,.96),9))
# Preserve two source views, render final refinement and oblique view.
scene.camera=bpy.data.objects['Hero 03 / broad silhouette'];scene.render.filepath=os.path.join(ROOT,'star03-refined.png')
scene.cycles.samples=24
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'arkhangel-star-03-refined.blend'))
bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects['Oblique 03 / depth'];scene.render.filepath=os.path.join(ROOT,'star03-refined-oblique.png');bpy.ops.render.render(write_still=True)
print('STAR03_REFINED_COMPLETE',flush=True)
