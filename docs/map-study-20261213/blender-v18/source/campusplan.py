from blocks import *
import northside
from math import sin,cos,radians
# Campus uses the same north-up registration as V15, with a separate drawing for architecture and for destinations.
def toplan(n):
 return translate(faces[n],-1041,-790)
def line(*pts):return sh.LineString(pts)
def flat(pts):return sh.Polygon(pts)
def walkway(pts,w):
 return line(*pts).buffer(w/2,quad_segs=6,join_style='round')
def atstreet(x):
 r=roads['大学北街'][1];return r.interpolate(r.project(sh.Point(1041+x,812))).y-790
def geometry():
 return [('仓库',warehouse)]+northside.cluster()
def cross_center(n,p):
 r=northside.R(n)
 t=r.project(sh.Point(*p))
 a,b=r.interpolate(t-.4),r.interpolate(t+.4)
 return r.interpolate(t),math.degrees(math.atan2(b.y-a.y,b.x-a.x))
def plan(axis_width):
 z=[]
 def shape(g,c,edge='none',w=0,more=''):z.append(path(g,c,w,edge,more))
 def stroke(g,c,w,more=''):shape(g,'none',c,w,more)
 def mark(x,y,label,sz=1.78,fg='#f3f5f6',wt=600,halo=.52,rot=0):
  z.append(text(x,y+sz*.34,label,sz,fg,wt,rot,halo=halo,hcol='#242a32'))
 def row(a,b,m,rad=.54):
  x,y=a;u,v=b
  for i in range(m):
   t=i/max(1,m-1);r=rad*(1+sin(i*37+x)*.115)
   cx,cy=x+(u-x)*t,y+(v-y)*t
   z.append(dot(cx+.1,cy+.18,r+.07,'#263534'))
   z.append(dot(cx,cy,r,['#455e58','#4a625c','#4c6660'][i%3]))
 def walk(points,s=.72,c='#545c62'):
  stroke(line(*points),c,s)
 def stairs(x,y,w,h,m=4):
  for i in range(m):walk([(x-w/2,y+i*h/m),(x+w/2,y+i*h/m)],.085,'#a8b1b1')
 def patch(g,c='#3c514c'):
  shape(g.buffer(-.33,join_style='mitre').buffer(.33,quad_segs=4),c)
 def neutral(g,hi='#616b76',low='#39424c',rise=.42):
  shape(translate(g,.17,rise),low)
  shape(g,hi)
 def surface(g,hi,low):
  neutral(g,hi,low)
  shape(g.intersection(translate(g,.15,.23).symmetric_difference(g)),'#e6ebea',more='fill-opacity=".17"')
 northside.district(shape,stroke,walk,mark,row,neutral,surface,stairs,patch)
 def crossing(n,p,width,span,num):
  pt,angle=cross_center(n,p)
  def tile(length,depth,off,c):
   g=translate(rotate(rect(-length/2,off-depth/2,length/2,off+depth/2),angle,origin=(0,0)),pt.x,pt.y)
   shape(g,c)
  tile(width+.9,span,0,'#202830')
  for i in range(num):tile(width,.53*span/num,(i-(num-1)/2)*span/num,'#dee3df')
 # The school forecourt and main avenue. Unmarked space between the buildings is walkable.
 shape(poly((.45,28.32),(14.4,26.83),(27.4,25.79),(46.94,24.84),(46.94,27.8),(27.44,28.31),(25.2,31.2),(13.88,31.2),(.45,29.88)),'#6e7779')
 shape(campus_bounds,'#3e494b')
 gaps=merge((14,29.6,25,32),(45,53.15,48,56.79),(68.9,76.9,71,79.91),(18,93,21,95))
 wall=campus_bounds.exterior.difference(gaps)
 stroke(wall,'#192328',.91)
 stroke(wall,'#9eaeaa',.32)
 shape(poly((9.05,27.35),(30.13,25.68),(25.2,31.25),(13.8,31.25)),'#788584')
 for x in (12.53,23.36):
  neutral(rect(x,30.35,x+3.11,31.61),'#c5cfca','#46504f',.32)
  shape(rect(x+.19,30.47,x+2.91,30.75),'#e4e9e1')
 for y in (52.69,56.78):neutral(rect(46.41,y,47.49,y+.48),'#c6d0ca')
 for y in (76.48,79.74):neutral(rect(69.42,y,70.48,y+.49),'#c6d0ca')
 for x in (18.07,20.65):neutral(rect(x,93.49,x+.43,94.81),'#c6d0ca')
 # A single constant-width north-south strand. No secondary outlines around the buildings.
 z.append('<g data-layer="campus-axis">')
 stroke(line((19.5,31.02),(19.5,95.75)),'#7d8986',axis_width,'stroke-linecap="butt"')
 z.append('</g>')
 def lawn(g):
  shape(g,'#49685b')
 def grove(x,y,n,step,rad=.88):
  for i in range(n):
   xx=x+step*i
   z.append(dot(xx+.09,y+.16,rad+.06,'#293d38'))
   z.append(dot(xx,y,rad,'#537669'))
 def seat(x,y,w=2.56,rot=0):
  neutral(strip(x,y,w,.36,rot),'#bcafa0','#3a4341',.12)
 # The square is defined by continuous stone and a pair of shaded edges. The pale surface stops at the court.
 z.append('<g data-layer="school-square">')
 shape(rect(3.87,50.19,43.85,59.83),'#626e6d')
 shape(rect(4.37,50.69,43.35,59.33),'#828b87')
 for y in [51.28,58.74]:
  for xa,xb in [(3.87,14.48),(24.5,43.85)]:
   lawn(rect(xa,y-1.09,xb,y+1.09))
   grove(xa+1.39,y,3 if xa<12 else 6,(xb-xa-2.78)/(2 if xa<12 else 5),.86)
  for x in [7.24,11.19,27.55,34.18,40.81]:seat(x,y+(1.48 if y<55 else -1.48))
 mark(10.01,55.02,'校园广场',1.85,'#f1f2ee',550,.36)
 z.append('</g>')
 # Allée breaks line up with the west-facing and east-facing doors.
 z.append('<g data-layer="campus-gardens">')
 for xx in [16.86,22.14]:
  for yy in (33.51,36.14,38.77,42.62,45.25,47.88,62.6,65.23,67.86,70.49,74.47,77.1,79.73,82.36,84.99,90.25):
   grove(xx,yy,1,0,.72)
 # Shaded seating west of the square and a terrace beside the music rooms.
 lawn(rect(3.87,46.2,14.48,50.3))
 grove(5.26,47.89,3,3.915,.96)
 lawn(rect(54.05,79.66,66.97,91.66))
 for yy in (81.24,90.09):grove(55.62,yy,4,3.24,.95)
 for yy in (84.44,86.92):
  seat(55.62,yy,1.9,90);seat(65.34,yy,1.9,90)
 # Coffee hatch and shaded tables beside the dining hall.
 lawn(rect(56.13,65.34,66.97,75.17))
 for yy in (66.79,70.25,73.71):grove(65.36,yy,1,0,.95)
 shape(rect(56.13,65.34,63.43,75.17),'#626c65')
 for xx in (58.07,61.48):
  for yy in (67.11,70.25,73.39):
   shape(rect(xx-.66,yy-.41,xx+.66,yy+.41),'#c0b49d')
 lawn(rect(45.15,65.34,53.75,67.79))
 grove(46.47,66.55,3,2.98,.8)
 z.append('</g>')
 surface(warehouse,'#606e78','#293339')
 mark(9.175,85.665,'仓库',2.07,'#e0e8eb',600,.46)
 # One reading garden shared between the two halls; leave the east-gate desire line unobstructed.
 for x1,x2 in [(51.35,61.19),(68.91,78.75)]:
  lawn(rect(x1,50.6,x2,53.12))
  grove(x1+1.48,51.86,3,(x2-x1-2.96)/2,.81)
 lawn(rect(51.35,57.35,78.75,59.42))
 grove(52.86,58.39,8,3.48,.7)
 lawn(poly((87.53,69.48),(88.34,69.48),(90.78,91.43),(87.53,91.43)))
 for y in (72.32,75.22,78.12,81.02,83.92,86.82,89.72):
  grove(87.98+(y-72.32)*.064,y,1,0,.53)
 # The two halves of the sports park are north and south of a single, unmarked approach.
 for xa,xb,ct in [(94.1,103.63,3),(107.97,123.12,5),(127.46,147.32,6)]:
  lawn(rect(xa,42.06,xb,43.34))
  grove(xa+1.36,42.7,ct,(xb-xa-2.72)/(ct-1),.56)
 shape(poly((93.68,73.34),(94.51,73.24),(94.95,76.62),(94.03,76.71)),'#697779')
 crossing('大学北街',(19.5,23.42),5.65,4.75,6)
 crossing('大学北街',(65.05,21),3.66,4.75,6)
 crossing('大学北街',(95.39,20),3.7,4.75,6)
 crossing('学院南街',(87.25,42.67),3.25,3.52,5)
 crossing('学院南街',(92,75.32),3.26,3.52,5)
 crossing('159',(120.71,59),3.28,2.06,3)
 mark(6.5,24.67,'大学北街',1.96,'#e2e8ea',600,.42,-6)
 mark(19.5,28.26,'柏林大学 · 正门',2.17,'#fafbf8',600,.52,-3.8)
 mark(46.97,51.03,'东门',1.55,'#dce7df',600,.46)
 mark(65.05,26.22,'三校共享区',2.1,'#cee8ee',600,.48,-2)
 def sports():
  shape(track,'#4c6669','#202b2e',.15,'class="site"')
  for i in range(5):stroke(track.buffer(-.44-.325*i),'#a8b9b4',.085)
  shape(rect(97.14,28.07,114.46,38.15),'#42685b','#b0c6ba',.11)
  for x1,x2 in [(97.14,99.35),(112.25,114.46)]:stroke(rect(x1,30.58,x2,35.64),'#b0c6ba',.105)
  stroke(line((105.8,28.07),(105.8,38.15)),'#adbfbb',.1)
  stroke(sh.Point(105.8,33.11).buffer(1.32).boundary,'#afc4bc',.1)
  mark(105.8,33.11,'田径场',2.23,'#f1f6f3',600,.51)
  for court in courts:
   x1,y1,x2,y2=court.bounds
   cx=(x1+x2)/2;cy=(y1+y2)/2
   shape(court,'#4c666d','#a1b8bd',.11,'class="site"')
   stroke(line((x1,cy),(x2,cy)),'#b1c5c8',.096)
   stroke(sh.Point(cx,cy).buffer(.69).boundary,'#adc4c9',.105)
   for y0 in (y1,y2-1.9):stroke(rect(cx-1.03,y0,cx+1.03,y0+1.9),'#b1c5c8',.1)
  mark(135.71,33.11,'露天球场',2.17,'#f1f6f5',600,.48)
  for xx,yy in [track_door,court_door]:z.append(dot(xx,yy,.45,'#b1d5ec','#1d262a',.15))
 for k,n,*_,t,desc in items:
  if k!='campus':continue
  g=toplan(n);xx,yy=entrances[n];x,y=xx-1041,yy-790
  fx,fy,sz=positions[n];c={'计划':'#ffdb76','建议':'#d5bef0','规划':'#b1d5ec','原型':'#8be2d1'}[t]
  cols={'日巴克咖啡':'#8d7d68','822便利店':'#9d8b6d','文印店':'#8896a2','旧天堂书店':'#8896a2','教学楼':'#959fa6','市立图书馆':'#829fa2','行政楼':'#87939c','大学城体育馆':'#8095a5','活动中心':'#818e98','大学城小吃街':'#817966','庭院餐厅':'#938780'}
  color=cols.get(n,'#788591' if y>24 else '#67727c')
  z.append(f'<g data-place="{n}" data-kind="{t}">')
  shape(g,color,'#202a30',.14,'class="site"')
  shape(g.difference(translate(g,0,-.66)),'#37444b',more='opacity=".69"')
  shape(g.difference(translate(g,.21,.26)),'#c5cdd2',more='opacity=".55"')
  if n=='教学楼':
   shape(rect(38.06,32.98,43.65,47.73),'#82919c')
   shape(rect(32.36,37.28,37.9,44.06),'#425d51')
   for yy in (39.1,42.15):grove(35.11,yy,1,0,1.06)
   mark(40.85,40.68,'实验室',1.49,'#e1ebef',600,.33)
  if n=='大学城体育馆':
   for xx in [95.48,98.02,100.56,140.23,142.77,145.31]:
    shape(rect(xx,45.38,xx+.9,53.98),'#a4b5bf')
   shape(rect(103.73,45.38,137.69,53.98),'#8b9eab')
   shape(rect(116.47,54.4,124.95,55.1),'#c0c9cd')
   sports()
  if n=='市立图书馆':
   shape(rect(52.64,30.43,77.46,47.63),'#8faaa9')
   for y0 in (31.92,44.64):
    for x0 in (54.14,62.13,70.12):shape(rect(x0,y0,x0+5.86,y0+1.25),'#627e85')
   shape(rect(61.06,47.63,69.04,48.62),'#c3d2cd')
   shape(south_lib,color,'#202a30',.14,'class="site"')
   shape(south_lib.difference(translate(south_lib,0,-.66)),'#394d51')
   shape(rect(74.39,64.34,85.28,89.82),'#8faaa9')
   for y0 in (65.71,68.31,85.56,88.16):shape(rect(76.14,y0,83.53,y0+1.02),'#627e85')
   mark(79.84,75.69,'图书馆',2.03,'#f5f8f8',600,.46)
   mark(79.84,78.62,'南馆',2.03,'#f5f8f8',600,.46)
   z.append(dot(*south_door,.48,c,'#1d262a',.16))
  if n=='大学城小吃街':
   for xa,xb in [(16.66,17.44),(21.56,22.34)]:
    for i in range(6):shape(rect(xa,-5.78+2.82*i,xb,-3.29+2.82*i),'#d9b985')
   shape(rect(10.15,1.08,28.85,4.42),'#242d31',more='opacity=".92"')
  if n=='大学艺术中心':
   shape(gallery,'#5b686e')
   shape(office,'#8b96a2')
   shape(music,'#909da2')
   for j in range(3):shape(rect(41.5+j*2.89,72.67+art_shift,43.76+j*2.89,75.44+art_shift),'#788793')
   mark(45.72,66.4+art_shift,'CAC',1.72,'#edf3f1',600,.36)
   row((41.56,70.26+art_shift),(47.74,70.26+art_shift),4,.51)
  if n in shop_angles:
   angle=shop_angles[n]
   for (block,r,col),(tenant,cell) in bays.items():
    if tenant!=n:continue
    a,b,cc,d=cell.bounds
    if r==1:
     shape(frontage_geom(block,rect(a+.09,-.44,cc-.09,-.09)),'#dfcd9e')
    # Show the old bay seams within a larger shop, while its outer outline stays continuous.
    if bays.get((block,r,col+1),(None,))[0]==n:
     stroke(frontage_geom(block,line((cc,b+.09),(cc,d-.09))),'#35434c',.099,'opacity=".58"')
    if r==0 and bays[block,1,col][0]==n:
     stroke(frontage_geom(block,line((a+.09,d),(cc-.09,d))),'#35434c',.099,'opacity=".58"')
   if n=='822便利店':
    mark(fx-.11,fy-1.21,'822',1.98,'#fffdf6',600,.37,angle)
    mark(fx+.08,fy+.93,'便利店',1.75,'#fffdf6',600,.37,angle)
   elif n=='文印店':
    # Label the one-bay shop in the open lane without enlarging the unit.
    tip=frontage_geom(0,sh.Point(frontages[0][2]*.9,-frontages[0][3]/2))
    leader=line((tip.x,tip.y+.28),(tip.x-.19,14.68),(tip.x-1.17,13.5))
    stroke(leader,'#222d34',.32)
    stroke(leader,'#dfccee',.14)
    mark(tip.x-1.56,12.63,n,1.79,'#fffdf6',600,.39,-2)
   else:mark(fx,fy-.12,n,1.77,'#fffdf6',600,.36,angle)
  elif n=='日巴克咖啡':
   mark(fx,fy-.09,n,1.61,'#fffdf6',600,.37)
  else:
   size={'教学楼':1.81,'活动中心':2.06,'大学城体育馆':1.94,'大学艺术中心':1.92}.get(n,max(sz*1.17,2.02))
   mark(fx,fy,n,2.51 if n=='大学城体育馆' else size,'#f6f7f5',600,.52)
  z.append(dot(x,y,.48,c,'#1d262a',.16))
  z.append('</g>')
 z.append('<g data-layer="empty">')
 for g in reserve['campus']:shape(translate(g,-1041,-790).buffer(-.48,join_style='mitre'),'none','#bdcbd1',.115,'stroke-dasharray=".5 .32"')
 z.append('</g>')
 return '<g transform="translate(1041 790)">'+''.join(z)+'</g>'

