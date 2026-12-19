"""blender -b -t 3 -P case_art.py -- calendar [preview] or bundle [preview]"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from prism_art import *
name='calendar' if 'calendar' in sys.argv else 'bundle'
scene.render.resolution_x=1400
scene.render.resolution_y=1050
scene.render.resolution_percentage=40 if test else 100
scene.cycles.max_bounces=6
scene.cycles.samples=6 if test else 96
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.view_settings.exposure=-.34
cam.location=V.Vector((7,-15,6))
cam.data.ortho_scale=7.6
track(cam)
textblack=mat('Black',(.002,.002,.002),0,.9,0,0)
grey=mat('Grey',(.19,.19,.19),0,.8,0,0)
paper=mat('Paper',(.93,.93,.90),.01,.72,0,0)
yellow=mat('Sun',(.99,.72,.025),.05,.33,0,.23)
pale=mat('Pale',(.99,.85,.22),.06,.38,0,.14)
def label(st,x,y,z,w,mt=textblack,extrude=.003):
 B.ops.object.text_add(location=(x,y,z));o=B.context.object
 o.data.font=B.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf')
 o.data.body=st;o.data.align_x='CENTER';o.data.align_y='CENTER'
 o.data.space_character=.92
 B.context.view_layer.update();o.scale=(w/o.dimensions.x,)*3
 o.data.extrude=extrude;o.data.bevel_depth=extrude*.36;o.data.bevel_resolution=3
 return apply(o,mt)
def link(x,y,z,major,minor,mt):
 B.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=72,minor_segments=16,location=(x,y,z),rotation=(0,M.pi/2,0))
 o=B.context.object;B.ops.object.shade_smooth();return apply(o,mt)
def mount(a,delta,fn):
 old=set(B.context.scene.objects)
 fn()
 for o in set(B.context.scene.objects)-old:
  o.matrix_world=V.Matrix.Translation(delta) @ V.Matrix.Rotation(a,4,'X') @ V.Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4() @ V.Matrix.Diagonal((*o.scale,1))
if name=='calendar':
 cam.location=V.Vector((7.7,-15,6.2));track(cam,(0,0,.05))
 cam.data.ortho_scale=7.55
 ang=M.radians(69);y=2*M.cos(ang)
 slab('Stand',5.01,y*4+.13,.095,-1.88,.108,yellow,.036)
 mount(M.pi-ang,(0,y,0),lambda:slab('Back',5.02,4,.12,0,.11,yellow,.035))
 def front():
  slab('Backing',5.04,4.02,.11,0,.14,yellow,.043)
  for i in range(9):
   z=.085+i*.026
   slab('Leaves',4.86,3.8-.026*i,.108,z,.024,paper,.006,.006*i,.013*i)
  slab('Leaf',4.91,3.61,.12,.324,.04,paper,.015,0,.085)
  slab('Top',4.915,.69,.103,.347,.024,pale,.009,0,1.547)
  slab('Top edge',4.915,.28,.012,.348,.024,pale,.009,0,1.34)
  for x in [-1.84,-1.23,-.62,0,.62,1.23,1.84]:
   pin(x,1.61,.365,.11,grey)
   pin(x,1.61,.368,.082,textblack)
  label('24',-.69,-.19,.355,2.53)
  label('W E E K',1.49,.63,.352,.93)
  slab('Rule',1.14,.021,.007,.354,.008,textblack,.003,1.49,.295)
  label('J U N',1.49,-.048,.354,.67)
  for i in range(7):
   for j in range(5):
    if (j==4 and i>1):continue
    pin(1.0+i*.165,-.44-j*.166,.35,.049,grey if j!=1 else yellow)
 mount(ang,(0,-y,0),front)
 for x in [-1.84,-1.23,-.62,0,.62,1.23,1.84]:
  link(x,-.136,1.854,.509,.056,chrome)
else:
 cam.location=V.Vector((9,-13,9.6));track(cam)
 cam.data.ortho_scale=8.3
 lilac=mat('Lilac',(.62,.50,.99),.13,.23,0,.45)
 violet=mat('Violet glass',(.78,.71,1),.11,.12,.47,.36,.09)
 frost=mat('Frost',(.89,.80,1),.08,.25,.11,.45)
 slab('Bottom',4.9,3.65,.38,-.945,.31,violet,.113)
 for i in range(3):
  z=-.61+i*.51
  slab('Frame',4.76,3.47,.27,z-.08,.305,lilac if i==1 else frost,.089)
  slab('Inlay',4.79,3.51,.28,z+.091,.064,chrome,.026)
  slab('Letter',4.68,3.43,.27,z+.147,.077,white,.022)
 slab('Top',4.91,3.66,.34,.916,.54,lilac,.137)
 slab('Topcoat',4.9,3.65,.37,1.167,.135,violet,.052)
 for x in [-1.43,1.43]:
  slab('Belt',.46,3.84,.108,.07,2.43,silver,.064,x)
  slab('Reflection',.39,3.845,.105,.078,2.441,chrome,.063,x)
  slab('Satin',.3,3.85,.10,.087,2.434,white,.046,x)
  for j in range(7):slab('Grip',.18,.023,.009,1.308,.01,steel,.002,x,-1.36+j*.078)
 label('GZ',0,.10,1.25,1.71,textblack,.013)
 for i in range(19):slab('Bars',.028 if i%3 else .05,.23,.01,1.237,.015,ink,.002,-.65+.071*i,-.82)
scene.render.filepath=str(Path('checks' if test else 'assets',name+'.png').absolute())
B.ops.render.render(write_still=True)
