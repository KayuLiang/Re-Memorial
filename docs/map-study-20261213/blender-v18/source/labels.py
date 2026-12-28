from plan import *
from shapely.ops import polylabel
import itertools
out={}
for view,objs in data('visible').items():
 pts={}
 for title,ds in objs.items():
  loops=[]
  for ring in re.findall('M([^Z]+)Z',ds):
   pts0=[tuple(map(int,s.split(',')))for s in ring.split()]
   if len(pts0)>2:loops.append(sh.Polygon(pts0).buffer(0))
  geom=sh.symmetric_difference_all(loops)
  if title=='喷泉广场':
   key,az,w,x,y,z,level,deg=data('specs')[view]
   dx,dy=2293-x,1028-y
   az,deg=radians(az),radians(deg)
   px=960+(dx*cos(az)-dy*sin(az))*1920/w
   py=540+((dx*sin(az)+dy*cos(az))*sin(deg)-(4.1-z)*cos(deg))*1920/w
   geom=geom.intersection(sh.Point(px,py).buffer(8*1920/w))
  poly=max(parts(geom),key=lambda p:p.area)
  center=polylabel(poly,tolerance=1)
  pts[title]=tuple(round(a) for a in center.coords[0])
 out[view]={}
 rects=[];links=[]
 fs=23 if len(pts)>14 else 26 if len(pts)>7 else 29
 h=fs+19
 for name,(a,b) in sorted(pts.items(),key=lambda item:sum(math.dist(item[1],other)<190 for other in pts.values()),reverse=True):
  title=name.replace('·第十二街店','').replace('·苏活店','')
  w=round(sum(1 if ord(c)>127 else .65 for c in title)*fs+26)
  def positions():
   for distance in [76,111,152,197,249,319,409]:
    for dx in [0,-.71,.71,-1,1,-.4,.4,-.925,.925]:
     for sign in [-1,1]:
      x=int(min(1900-w/2,max(20+w/2,a+dx*distance)))
      y=int(min(1060-h/2,max(20+h/2,b+sign*math.sqrt(1-dx*dx)*distance)))
      rect=B(x-w/2-7,y-h/2-6,x+w/2+7,y+h/2+6)
      if any(rect.intersects(r)for r in rects):continue
      line=sh.LineString([(a,b),(x,y)])
      score=abs(y-b+(154 if view=='kiosk' else 82))*.45+abs(x-a)*.38+distance*.28
      for px,py in pts.values():
       if abs(px-x)<w/2+13 and abs(py-y)<h/2+11:score+=1200
      score+=sum(line.intersects(r) for r in rects)*700+sum(line.crosses(l) or rect.intersects(l)for l in links)*470
      yield (score,x,y,rect,line)
  score,x,y,rect,line=min(positions(),key=lambda a:a[0])
  rects.append(rect);links.append(line)
  if score>400:print('check',view,title,score)
  out[view][name]=f'<g data-key="{escape(name)}" cursor="pointer"><line x1="{a}" y1="{b}" x2="{x}" y2="{y}" stroke="#192027" stroke-width="4"/><line x1="{a}" y1="{b}" x2="{x}" y2="{y}" stroke="#f6f7f8" stroke-width="1.7"/><circle cx="{a}" cy="{b}" r="5.4" fill="#fff" stroke="#1d252c" stroke-width="3"/><rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="5" fill="#151b22" fill-opacity=".94" stroke="#d7dce2" stroke-width="1.3"/><text x="{x}" y="{round(y+fs*.34)}" font-family="Microsoft YaHei, sans-serif" text-anchor="middle" font-weight="bold" fill="#fff" font-size="{fs}">{escape(title)}</text></g>'
(here/'labels.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')

