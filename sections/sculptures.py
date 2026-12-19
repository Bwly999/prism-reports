"""Render both original cover studies with Blender's Cycles renderer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prism_art import *
from math import sin,cos,pi
scene.render.resolution_x=1500
scene.render.resolution_y=1240
scene.render.resolution_percentage=32 if test else 100
scene.cycles.samples=5 if test else 64
scene.cycles.use_denoising=False
scene.cycles.transparent_max_bounces=16
scene.cycles.transmission_bounces=16
scene.cycles.max_bounces=20
scene.view_settings.exposure=.16

def finish(name):
 scene.render.filepath=str(Path(f'checks/sections/{name}.png').absolute())
 B.ops.render.render(write_still=True)

if 'silver' in sys.argv:
 # Parallel rounded strips exchanging their positions on a twisted band.
 cam.data.ortho_scale=8.6
 cam.location=(10,-7,13.5)
 track(cam)
 metal=mat('Satin platinum',(.76,.77,.79),.98,.151)
 for rib in range(9):
  N=384
  points=[]
  offset=(rib-4)*.26
  for i in range(N):
   a=2*pi*i/N
   twist=a+.36*sin(2*a)-.65
   for width,height in [(-.105,-.193),(.105,-.193),(.105,.193),(-.105,.193)]:
    across=offset+width
    r=2.21+.09*sin(3*a)+across*cos(twist)+height*sin(twist)
    points.append((r*cos(a),r*sin(a),.58*sin(2*a+.7)+across*sin(twist)-height*cos(twist)))
  faces=[(i*4+j,i*4+(j+1)%4,((i+1)%N)*4+(j+1)%4,((i+1)%N)*4+j)for i in range(N)for j in range(4)]
  obj=mesh('Ribbon',points,faces,metal)
  for poly in obj.data.polygons:poly.flip();poly.use_smooth=True
  mod=obj.modifiers.new('Fillet','BEVEL');mod.width=.069;mod.segments=5;mod.limit_method='ANGLE';mod.angle_limit=.35;mod.harden_normals=True
  obj.modifiers.new('Weighted','WEIGHTED_NORMAL')
 finish('silver')
else:
 cam.location=(8,-12,6.9)
 track(cam);cam.data.ortho_scale=8.35
 scene.view_settings.exposure=.25
 scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.72
 light((-6,0,-3),4,6,480,(.3,.75,1))
 light((3,7,2),3,7,470,(.9,.5,1))
 light((5,-4,3),2,5,300,(1,.78,.4))
 palette=[(.62,.38,1),(.75,.5,1),(.98,.63,.94),(1,.89,.75),(.5,.92,1),(.19,.67,1),(.26,.83,1),(.61,.95,1)]
 for i,col in enumerate(palette):
  material=mat('Dichroic',col,.036,.055,.92,.47,.035)
  obj=slab('Optic',4.15,4.15,.57,(i-3.5)*.502,.295,material,.105)
  obj.rotation_euler[2]=(i-3.5)*.215
 finish('glass')
