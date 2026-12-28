import sys,math,re,csv,json
sys.path.insert(0,'deps')
import shapely as sh
from shapely.ops import nearest_points,substring
from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape
A=Path('E:/RenpyProject/ReMemorial/docs/map-study-20261213')
V=A/'spreli-v15'
D=A/'neighborhoods-v15'
def read(n):
 with (V/(n+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.reader(f))
def sxy(p):return tuple(p.coords[0])
def ring(t):return [tuple(map(float,w.split(','))) for w in t.split()]
def brief(g):
 return ' / '.join(' '.join(f'{x:.0f},{y:.0f}'for x,y in part.simplify(2).coords)for part in sh.get_parts(g))
def xml(name):return ET.fromstring((V/(name+'.svg')).read_text(encoding='utf-8').replace(' xmlns="http://www.w3.org/2000/svg"',''))
def group(root,name):return next(t for t in root if t.get('id')==name)
s=xml('city')
rings=group(s,'water')[-1].get('d').strip('Z').split('ZM')
water=sh.Polygon(ring(rings[0][1:]), [ring(r)for r in rings[1:]]).buffer(0)
roads={n:(c,sh.from_wkt(path))for n,c,_,_,path in read('roads')[1:]}
rt=[sh.box(887,709,1271,1000),sh.box(1336,470,1730,845)]
if __name__=='__main__':
 for n in ['roads','local-roads','stations','places','lines']:print(n,read(n)[0],str(read(n)[1])[:138])
 for rec in rt:
  print('AREA',rec.bounds)
  for n,(c,g) in roads.items():
   if g.intersects(rec):print(n,c,brief(g.intersection(rec))) 
  print([r[:4]for r in read('places')[1:]if rec.contains(sh.Point(*map(float,r[1:3])))])
  print([r[0:1]+r[3:5]+r[6:8] for r in read('stations')[1:]if rec.contains(sh.Point(*map(float,r[6:8])))])
  print('local')
  for k,width,w in read('local-roads')[1:]:
   g=sh.from_wkt(w)
   if g.intersects(rec):print(k,brief(g.intersection(rec)))
