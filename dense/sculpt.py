"""Render the cover sculpture. From project root: blender -b -t 4 -P dense/sculpt.py -- final"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prism_art import *
from math import sin,pi
import json
scene.render.resolution_x=1600
scene.render.resolution_y=820
scene.render.resolution_percentage=36 if test else 100
scene.cycles.samples=4 if test else 24
scene.view_settings.exposure=.21
cam.location=(8,-16,9)
track(cam,(0,0,.87))
cam.data.ortho_scale=10.65
points=json.load(open("data/bench.json"))['points']
slab('Stand',8.4,3,.24,-.12,.20,silver,.059)
slab('Stand',8.32,2.96,.22,-.015,.06,chrome,.012)
slab('Stand',8.45,3,.24,.09,.165,white,.05)
slab('Stand',8.04,2.68,.15,.163,.052,steel,.025)
for j in range(20):
 p=points[j]
 h=p['a']['p95']*.454+.18
 r=j/19
 m=mat('Tint',(.014+.42*(1-r)**2,.20+.61*(1-r),1),.23,.14,.43,.48,.16)
 cap=mat('Glass edge',(.3+.48*(1-r),.63+.24*(1-r),1),.3,.19,.22,.4,.21)
 x=(j-9.5)*.396
 slab('Blade',.337,2.57,.064,h*.5+.2,h,m,.023,x)
 slab('Rim',.337,2.57,.064,h+.2,.041,cap,.017,x)
 slab('Base',.373,2.62,.063,.227,.095,silver,.025,x)
 slab('Baseline',.315,.047,.021,.2+p['b']['p95']*.454+.18,.041,white,.009,x,-1.285)
 for k in [0,1,2]:slab('Registration',.021,.108 if k==0 else .059,.008,.177,.01,steel,0,x+.12*(k-1),-1.398)
for x in (-4.098,4.098):
 for y in (-1.33,1.33):pin(x,y,.174,.052,chrome)
scene.render.filepath=str(Path('checks/dense/wave.png').absolute())
B.ops.render.render(write_still=True)
