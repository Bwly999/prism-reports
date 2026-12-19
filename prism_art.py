"""Run with blender -b -t 4 -P prism_art.py -- preview or final"""
import bpy as B, math as M, mathutils as V, os, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
B.ops.wm.read_factory_settings(use_empty=True)
scene=B.context.scene;scene.render.engine='CYCLES'
test='preview' in sys.argv
scene.cycles.samples=6 if test else 60
scene.cycles.use_denoising=False
scene.cycles.max_bounces=10;scene.cycles.transmission_bounces=8
scene.cycles.sample_clamp_indirect=7
scene.render.resolution_x=1680;scene.render.resolution_y=1000
scene.render.resolution_percentage=45 if test else 100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.24
scene.world=B.data.worlds.new('Soft studio')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.86,.88,.92,1)
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.72
loc=V.Vector((9,-12,6.15))
def track(o,target=(0,0,0)):o.rotation_euler=(V.Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
B.ops.object.camera_add(location=loc)
cam=B.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=9.3;track(cam);scene.camera=cam
def mat(n,rgb,metallic=0,rough=.23,transmit=0,coat=.2,emit=0):
 m=B.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF')
 for key,val in [('Base Color',(*rgb,1)),('Metallic',metallic),('Roughness',rough),('Transmission Weight',transmit),('Coat Weight',coat),('Coat Roughness',.11),('IOR',1.47),('Emission Color',(*rgb,1)),('Emission Strength',emit)]:bs.inputs[key].default_value=val
 return m
def apply(o,m):o.data.materials.append(m);return o
def mesh(name,verts,faces,m):
 data=B.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
 obj=B.data.objects.new(name,data);B.context.collection.objects.link(obj);return apply(obj,m)
def slab(name,w,d,r,z,th,m,bv=.015,x=0,y=0):
 edge=[]
 for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for j in range(17):
   t=M.pi*.5*(i+j/16)
   edge.append((a*(w/2-r)+r*M.cos(t)+x,b*(d/2-r)+r*M.sin(t)+y))
 n=len(edge);points=[(a,b,z+c*th*.5) for c in [-1,1] for a,b in edge]
 faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 o=mesh(name,points,faces,m)
 if bv:
  mod=o.modifiers.new('Soft machining','BEVEL');mod.width=bv;mod.segments=5;mod.harden_normals=True
  o.modifiers.new('Weighted','WEIGHTED_NORMAL')
 return o
def light(p,s,t,power,rgb=(1,1,1)):
 B.ops.object.light_add(type='AREA',location=p);o=B.context.object
 o.data.shape='RECTANGLE';o.data.size=s;o.data.size_y=t;o.data.energy=power;o.data.color=rgb
 track(o);return o
def strip(p,x,y,tone):
 B.ops.mesh.primitive_plane_add(size=1,location=p);o=B.context.object
 o.scale=(x,y,1);track(o)
 o.visible_camera=False;o.visible_diffuse=False;o.visible_shadow=False
 m=B.data.materials.new('Reflector');m.use_nodes=True
 bs=m.node_tree.nodes.new('ShaderNodeEmission');bs.inputs[0].default_value=(tone,tone,tone,1)
 m.node_tree.links.new(bs.outputs[0],m.node_tree.nodes['Material Output'].inputs[0]);apply(o,m)
light((-5,-4,8),7,6,530);light((1,7,4),6,1.2,440);light((7,-2,6),2,5,300,(.92,.97,1))
light((-5,2,1),3,1,100)
strip((-6,6,2.5),2,14,.08);strip((6,4,1),1,10,.015);strip((6,6,-1),4,9,2)
strip((4,-7,-3),5,13,.05);strip((-4,-7,-2),5,9,.16);strip((-2,8,6),4,6,2.4)
strip((8,4,4),.6,14,.09);strip((-7,-2,-1),.8,9,.13)
silver=mat('Titanium',(.76,.8,.86),.83,.21)
chrome=mat('Mirror',(.86,.89,.93),.97,.083)
white=mat('Ceramic',(.87,.89,.92),.42,.255)
steel=mat('Inset',(.28,.29,.30),.92,.20)
ink=mat('Etch',(.012,.012,.012),.55,.34)
glass=mat('Opal',(.63,.9,1),.04,.088,.92,.48)
water=mat('Light blue',(.32,.73,1),.03,.085,.81,.35,.17)
ice=mat('Ice core',(.23,.66,1),.12,.18,.32,.26,.43)
tile=mat('Cell',(.78,.92,1),.26,.2,.15)
def pin(x,y,z,rad,m):
 B.ops.mesh.primitive_cylinder_add(vertices=40,radius=rad,depth=.006,location=(x,y,z))
 apply(B.context.object,m)
if __name__=='__main__':
 slab('Foundation',4.88,4.55,.39,-1.12,.245,silver,.075)
 slab('Line',4.91,4.58,.385,-.999,.054,chrome,.024)
 slab('Base',4.89,4.56,.39,-.916,.115,white,.046)
 for i in range(8):
  for j in range(8):
   slab('Index',.463,.432,.051,-.836,.083,chrome if (i+j)%5 else silver,.024,(i-3.5)*.52,(j-3.5)*.495)
 slab('Glass',4.87,4.54,.36,-.435,.175,glass,.065)
 slab('Lens',4.86,4.53,.39,-.03,.26,water,.064)
 for i in range(8):
  for j in range(8):
   slab('Bin',.468,.445,.047,.145,.104,ice if (i*8+j) in (56,40,58,22,10,21,45,34) else tile,.022,(i-3.5)*.522,(j-3.5)*.5)
 slab('Glow',4.82,4.49,.38,.26,.136,glass,.04)
 slab('Socket',4.61,4.28,.37,.868,.115,chrome,.035)
 slab('Wafer',4.89,4.56,.395,.992,.174,silver,.07)
 slab('Lid',4.885,4.555,.395,1.095,.119,white,.044)
 for x in (-2.083,2.083):
  for y in (-1.913,1.913):
   pin(x,y,1.156,.066,chrome);pin(x,y,1.159,.040,steel)
 for i in range(23):
  slab('Ridges',.019,.124 if i%5 else .2,.007,1.157,.006,steel,0,1.76-.051*i,-1.842)
 for i in range(3):
  pts=[[(.6,34.5),(17.5,3),(29.5,3),(12.4,34.5)],[(16,34.5),(28,12.2),(33.4,22.2),(26.8,34.5)],[(29.6,34.5),(34.8,25.1),(39.8,34.5)]][i]
  mesh('Prism', [((u-20)*.035,(20-v)*.035,1.158) for u,v in pts], [tuple(range(len(pts)-1,-1,-1))], ink)
 scene.render.filepath=str(Path('checks/chip.png' if test else 'assets/chip.png').absolute())
 B.ops.render.render(write_still=True)
