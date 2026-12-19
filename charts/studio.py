"""Original chart sculptures. Run blender -b -t 4 -P charts/studio.py -- preview plume."""
import sys, math,json,csv,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prism_art import *
from math import sin,cos,pi,radians
output=Path('checks/charts')
output.mkdir(parents=True,exist_ok=True)
name=sys.argv[-1]
scene.render.resolution_percentage=30 if test else 100
scene.render.resolution_x=1800
scene.render.resolution_y=1600
scene.cycles.samples=4 if test else (55 if name=="plume" else 32)
scene.cycles.adaptive_threshold=.05
scene.view_settings.exposure=.22

def finish():
 scene.render.filepath=str((output/(name+'.png')).absolute())
 B.ops.render.render(write_still=True)

def polish(o,amount=.01):
 if amount:
  mod=o.modifiers.new('Polish','BEVEL');mod.width=amount;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.4;mod.harden_normals=True
  o.modifiers.new('Weighted','WEIGHTED_NORMAL')
 return o

def shade(stops,t):
 for (a,x),(b,y) in zip(stops,stops[1:]):
  if t<=b:return tuple(p+(q-p)*(t-a)/(b-a) for p,q in zip(x,y))
 return stops[-1][1]

def plume():
 cam.location=(4,-11,12);track(cam,(0,0,.05));cam.data.ortho_scale=10.45
 scene.render.resolution_y=1510
 scene.view_settings.exposure=.42
 with open('data/raw.csv') as f:
  series=[int(p['ivf8_ns'])/1e6 for p in csv.DictReader(f) if int(p['size'])==100000]
 scores=[statistics.median(series[i:i+4]) for i in range(0,len(series),4)]
 palette=[(0,(.08,.53,1)),(.16,(.15,.94,1)),(.29,(.92,1,.65)),(.43,(1,.59,.16)),(.58,(1,.22,.135)),(.73,(1,.32,.6)),(.86,(.62,.39,1)),(1,(.08,.53,1))]
 for i,v in enumerate(scores):
  t=i/120
  u=t*2*pi
  rgb=shade(palette,t)
  m=mat('Porcelain',rgb,.28,.28,0,.25,.067)
  edge=mat('Edge',tuple(.19+.81*x for x in rgb),.26,.21,0,.38,.17)
  center=2.68+.41*cos(3*u)
  rad=1.19+.87*(v-.68)
  verts=[]
  for j in range(96):
   a=j*pi/48
   x=rad*cos(a)
   h=1.46*sin(a)
   rr=center+x
   zz=1.15*sin(2*u-.5)+h+.43*cos(u)*x
   angle=u+.24*x+.16*h
   verts.append((rr*cos(angle),rr*sin(angle),zz))
  verts.append((center*cos(u),center*sin(u),1.15*sin(2*u-.5)))
  o=mesh('Vane %03d'%i,verts[:96]+[verts[-1]],[(j,(j+1)%96,96) for j in range(96)],m)
  o.data.materials.append(edge)
  for f in o.data.polygons:f.use_smooth=True
  mod=o.modifiers.new('Edge','SOLIDIFY');mod.thickness=.026;mod.material_offset_rim=1
  polish(o,.008)
 finish()
if name=='plume':plume()

def ring(z,ro,ri,d,material,bevel=.012,n=144):
 v=[]; f=[]
 for i in range(n):
  a=i*pi*2/n
  for r,h in [(ri,-.5),(ro,-.5),(ro,.5),(ri,.5)]:
   v.append((r*cos(a),r*sin(a),z+h*d))
  for j in range(4):
   k=(j+1)%4
   f.append((4*i+j,4*((i+1)%n)+j,4*((i+1)%n)+k,4*i+k))
 o=mesh('Turned ring',v,f,material)
 for i,face in enumerate(o.data.polygons):face.use_smooth=(i%2==1)
 return polish(o,bevel)

def stud(x,y,z,r,h,material):
 B.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=h,location=(x,y,z))
 return polish(apply(B.context.object,material),min(.01,h/3))

def cylinder_ticks(z,n,r,radial,w,h,material):
 for i in range(n):
  a=2*pi*i/n
  B.ops.mesh.primitive_cube_add(size=1,location=(r*cos(a),r*sin(a),z))
  o=apply(B.context.object,material)
  o.scale=(radial,w,h)
  o.rotation_euler[2]=a

def optical():
 cam.location=(8,-14,5.7);cam.data.ortho_scale=9.28;track(cam,(0,0,.02))
 scene.render.resolution_x=1060;scene.render.resolution_y=1780
 gold=mat('Contacts',(.96,.52,.1),.8,.21)
 black=mat('Ceramic black',(.006,.006,.006),.48,.27)
 satin=mat('Titanium satin',(.52,.53,.53),.76,.29)
 foil=mat('Foil',(.10,.10,.10),.69,.27)
 cyan=mat('Coated glass',(.08,.55,.97),.32,.07,.52,.45,.085)
 rainbow=mat('Sensor',(.14,.79,.97),.65,.14,0,.55,.19)
 red=mat('Alignment',(.99,.12,.012),.3,.16,0,.2,.2)
 mint=mat('Printed board',(.28,.72,.61),.46,.40)
 # The threaded retaining ring and its engraved bezel
 ring(3.69,2.03,1.46,.3,silver,.035)
 ring(3.55,1.89,1.49,.09,black)
 ring(3.82,2.025,1.92,.075,chrome)
 ring(3.84,1.868,1.51,.045,satin)
 cylinder_ticks(3.68,192,2.028,.04,.03,.235,steel)
 cylinder_ticks(3.868,96,1.685,.116,.014,.01,ink)
 cylinder_ticks(3.868,12,1.65,.228,.035,.01,black)
 ring(3.83,1.57,1.465,.05,chrome)
 stud(.32,-1.773,3.87,.075,.018,red)
 # Coated biconvex lens and modeled edge
 B.ops.mesh.primitive_uv_sphere_add(segments=144,ring_count=64,location=(0,0,2.02))
 o=apply(B.context.object,cyan);o.scale=(1.68,1.68,.47)
 B.ops.object.shade_smooth()
 ring(2.0,1.68,1.595,.135,glass)
 ring(2.046,1.68,1.64,.02,chrome)
 # Iris diaphragm and blade pivots
 ring(.24,1.92,1.41,.17,black)
 ring(.15,1.854,1.793,.038,silver)
 ring(.32,1.91,1.787,.075,satin)
 for i in range(12):
  ang=i*pi/6
  xy=[(.55,0),(.55,.45),(.68,.89),(1.0,1.15),(1.34,1.04),(1.58,.25),(1.45,-.26)]
  blade=mesh('Iris leaf',[(u*cos(ang)-v*sin(ang),u*sin(ang)+v*cos(ang),.286+.035*v) for u,v in xy],[tuple(range(len(xy)-1,-1,-1))],foil if i%2 else steel)
  blade.modifiers.new('foil','SOLIDIFY').thickness=.012
  stud(1.658*cos(ang),1.658*sin(ang),.341,.049,.069,chrome)
 # Sensor package and cover glass
 slab('Sensor frame',2.96,2.44,.14,-1.52,.25,white,.06)
 slab('Contacts',2.77,2.23,.08,-1.378,.06,gold,.018)
 slab('Chip frame',2.65,2.11,.08,-1.33,.06,black)
 slab('Photosites',2.37,1.82,.03,-1.293,.043,rainbow)
 for i in range(37):
  slab('Chip pad',.032,.115,.003,-1.65,.044,gold,0,-1.33+i*.074,-1.222)
 for i in range(15):
  slab('Chip pad',.14,.025,.003,-1.65,.044,gold,0,1.48,-1.02+i*.145)
 for i in range(23):
  slab('Pixel',.005,1.8,.001,-1.268,.005,cyan,0,-1.1+.1*i,0)
 for i in range(18):
  slab('Pixel',2.37,.005,.001,-1.268,.005,cyan,0,0,-.85+.1*i)
 # Logic board
 slab('Logic',3.78,3.44,.22,-3.36,.17,mint,.032)
 slab('Shield',3.78,3.44,.21,-3.48,.10,satin)
 slab('BGA',2.22,1.85,.04,-3.26,.065,ink,.021)
 for i in range(16):
  for j in range(12):
   stud(-.99+i*.132,-.71+j*.129,-3.205,.031,.023,gold)
 for x in [-1.65,1.65]:
  for y in [-1.45,1.45]:
   stud(x,y,-3.24,.14,.085,gold)
   stud(x,y,-3.18,.106,.085,chrome)
   slab('Slot',.027,.136,.006,-3.133,.01,black,0,x,y)
 for s in (-1,1):
  for i in range(8):
   x=-1.22+i*.34
   slab('Resistor',.21,.17,.018,-3.2,.122,black if i%3 else silver,.01,x,1.42*s)
   for d in (-1,1):slab('Pad',.046,.184,.006,-3.2,.126,chrome,.008,x+d*.112,1.42*s)
   slab('Track',.019,.45,.003,-3.268,.014,gold,0,x,1.105*s)
  for i in range(3):
   slab('BGA',.43,.57,.046,-3.16,.17,steel,.02,s*1.53,(i-1)*.8)
   for j in range(6):slab('Pin',.61,.038,.005,-3.239,.032,gold,0,1.53*s,(i-1)*.8+j*.085-.206)
 finish()
if name=='optical':optical()
def matrix():
 cam.location=(8,-11,16.5);cam.data.ortho_scale=13.05;track(cam,(0,0,.4))
 scene.render.resolution_x=1550;scene.render.resolution_y=1360
 scene.cycles.samples=4 if test else 22
 trace=json.load(open('data/bench.json'))['traces'][0]
 chosen=trace['group'][:8]
 ceram=mat('Pearl',(.9,.89,.87),.3,.31)
 apricot=mat('Signal',(1,.23,.045),.19,.23,.09,.43,.11)
 rim=mat('Gold',(1,.52,.17),.72,.16,.06,.4)
 aluminium=mat('Brushed titanium',(.49,.50,.52),.83,.31)
 slab('Foot',8.42,8.42,.32,-.68,.27,aluminium,.087)
 slab('Gasket',8.36,8.36,.31,-.51,.08,ink,.03)
 slab('Tray',8.56,8.56,.35,-.36,.27,silver,.089)
 slab('Inset',8.26,8.26,.27,-.207,.07,steel,.031)
 for i in range(64):
  x,y=(i%8-3.5),(i//8-3.5)
  rise=1.15 if i in chosen else 0
  if rise:
   slab('Plunger',.63,.63,.09,.43,1.23,apricot,.08,x,y)
   slab('Step',.88,.88,.103,1.05,.15,rim,.035,x,y)
  slab('Switch',.96,.96,.13,.118+rise,.55,apricot if rise else ceram,.081,x,y)
  if rise:
   stud(x,y,.4+rise,.146,.022,white)
   stud(x,y,.412+rise,.089,.02,rim)
  else:
   stud(x,y,.400,.051,.01,silver)
 for i in range(24):
  slab('Port',.06,.08,.015,-.36,.11,ink,.015,i*.124-1.52,-4.25)
 finish()
if name=='matrix':matrix()
