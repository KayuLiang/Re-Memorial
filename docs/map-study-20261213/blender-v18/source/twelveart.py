from twelve import *
from math import sin
# Local vector drawing: the same building faces feed the plate, the hit areas and the schedule.
groundtone='#333d44'
slate=('#63717c','#586673','#616e79','#5c6976','#66727c')
parks='十二号公园'
def shape(g,fill,edge='none',w=0,more=''):return path(g,fill,w,edge,more)
def ln(pts,c,w,more=''):return path(L(pts),'none',w,c,more)
def note(x,y,s,size=1.7,color='#f1f5f5',rot=0,weight=600,halo=.38):
 return text(x,y+size*.34,s,size,color,weight,rot,halo=halo,hcol='#202932')
def canopy(x,y,r=.7,idx=0):
 return dot(x+.1,y+.17,r+.04,'#293e3c')+dot(x,y,r,['#517363','#5b796d','#537366','#486c60'][idx%4],'#365448',.068)
def trees(x,y,u,v,num,r=.64):
 return ''.join(canopy(x+(u-x)*j/(num-1),y+(v-y)*j/(num-1),r*(1+.085*sin(31*j+x+y)),j)for j in range(num))
def grass(x,y,u,v,c='#415e53',r=.29):
 return shape(B(x+r,y+r,u-r,v-r).buffer(r,quad_segs=5),c)
def bench(x,y,a=0):
 return ''.join(shape(rotate(B(x-.93,y+o-.06,x+.93,y+o+.06),a,origin=(x,y)),'#b4ac9b')for o in [-.09,.09])
def roof(g,i):
 a,b,c,d=g.bounds
 z=shape(g,slate[i%5],'#303b45',.17)
 inside=g.buffer(-.285,join_style='mitre')
 z+=shape(inside,'none','#8996a0',.061)
 z+=shape(g.difference(translate(g,.08,.19)),'#95a2a9',more='opacity=".53"')
 # Discreet roof ridges and courtyards distinguish attached town houses from large civic buildings.
 x,y=sxy(g.centroid)
 if i%4 in [0,1,3]:
  vertical=(d-b)>(c-a)
  ends=[(x,b+1.65),(x,d-1.65)]if vertical else [(a+1.62,y),(c-1.62,y)]
  ridge=L(ends).intersection(inside)
  z+=shape(ridge,'none','#788690',.105)
  for side in (0,1):
   for e in (-1,1):
    u,v=ends[side]
    ray=L([(u,v),(u+(e*6 if vertical else (2*side-1)*6),v+((2*side-1)*6 if vertical else e*6))])
    z+=shape(ray.intersection(inside),'none','#788690',.078)
 else:
  for xx in [x-.88,x+.88]:
   cap=B(xx-.48,y-.35,xx+.48,y+.35)
   if inside.contains(cap):z+=shape(cap,'#7e8a92','#45535d',.095)
 return z
def street_layer():
 z=shape(frame,groundtone)
 # Only the mapped roadway corridors receive pavement. Corners turn around the junctions.
 paving=public.buffer(.54).buffer(-.54)
 lane=carriage.buffer(.6).buffer(-.6)
 z+=shape(paving,'#798388')+shape(lane,'#29333e','#a5afae',.104)
 secondary=sh.union_all([g for n,g in axes.items() if n not in local]).buffer(1.8)
 z+=shape(secondary,'#202b37')
 # Keep the centreline clear of zebra crossings and road-name lettering.
 cut=sh.union_all([P(vx('第十二街',y),y).buffer(r)for y,r in [(27.95,5.2),(11.5,5.55),(61,5.9)]])
 for n in ['苏活街','第十二街','街心路','社区街']:
  g=axes[n].difference(cut)
  if n=='街心路': g=g.difference(P(5.28,hy(n,5.28)).buffer(4.15)).difference(P(16.6,hy(n,16.6)).buffer(1.14)).difference(P(84.73,hy(n,84.73)).buffer(1.1))
  if n=='苏活街': g=g.difference(P(vx(n,16.5),16.5).buffer(4.35))
  if n=='社区街': g=g.difference(P(9.5,hy(n,9.5)).buffer(4.35))
  z+=shape(g,'none','#828c94',.105,'stroke-dasharray="1.19 1.03" stroke-linecap="butt"')
 return z
def zebra(n,xy,span=1.39):
 x,y,angle=point_along(n,xy)
 count=8 if n not in local else 6
 pitch=(half[n]*2-.24)/count
 z='<g data-crossing="'+n+'">'
 for j in range(count):
  dy=(j-(count-1)*.5)*pitch
  bar=rotate(B(x-span/2,y+dy-pitch*.267,x+span/2,y+dy+pitch*.267),angle,origin=(x,y))
  z+=shape(bar,'#e0e4df')
 return z+'</g>'
crossings=[('第十二街',(56.26,cross_y)),('第十二街',(56.12,30.94)),
           ('281',(53.35,27.61)),('205',(59.13,28.7)),('281',(6.93,27.12)),('281',(21.34,27.28)),('281',(25.5,27.31)),
           ('282',(23.5,29.53)),('街心路',(84.73,hy('街心路',84.73))),('第十二街',(54.65,60.79)),('街心路',(16.6,hy('街心路',16.6)))]
def street_marks():
 z=''
 for n,xy in crossings:
  z+=zebra(n,xy,1.48 if n not in local else 1.26)
 for n,xy in [('第十二街',(56.66,11.5)),('街心路',(5.28,58.45)),('社区街',(9.51,-3.0)),('苏活街',(-9.2,16.5))]:
  x,y,a=point_along(n,xy)
  if a< -80:a+=180
  z+=f'<g transform="translate({x:.3f} {y:.3f}) rotate({a:.3f})">'+note(0,0,n,1.99,'#d5dee4',0,600,.36)+'</g>'
 return z
def yards():
 # One community forecourt is open on the east, between the hall and the gym.
 z=grass(2.19,9.91,8.4,16.51)+grass(9.89,14.98,21.05,16.64)
 z+=trees(3.46,11.12,7.14,11.12,3,.75)+trees(3.46,15.41,7.14,15.41,3,.75)
 z+=trees(10.85,15.72,20.06,15.72,5,.67)
 z+=shape(B(9.15,11.08,21.75,14.42),'#717c7b')
 z+=bench(11.43,13.76)+bench(16.32,13.76)
 z+=grass(30.99,4.59,49,9.99)
 z+=trees(32.16,5.73,47.87,5.73,6,.78)+trees(32.16,8.7,47.87,8.7,6,.77)
 # Long gaps and single tree rows instead of repeated central gardens.
 z+=shape(ne.intersection(B(67.3,-10,68.74,28)),'#606d70')
 z+=shape(ne.intersection(B(77.91,-10,79.86,28)),'#405e52')
 z+=trees(78.88,-6.52,78.88,24.97,12,.72)
 for y in (-.38,13.12,21.4):
  z+=shape(B(79.93,y,81.12,y+1.21),'#818686')
 z+=grass(26.03,36.24,41.94,38.28)+grass(26.03,47.96,41.94,50.21)
 z+=trees(27.13,37.23,40.93,37.23,6,.69)+trees(27.13,49.01,40.93,49.01,6,.71)
 z+=shape(B(42.82,35.76,43.79,50.72),'#6d7c7a')
 z+=shape(B(64.78,36.23,66.35,54.94),'#637171')
 z+=shape(B(66.35,43.85,90.34,45.44),'#637171')
 z+=trees(67.25,47.02,67.25,54.22,4,.58)
 z+=trees(103.9,-7.29,103.9,23.19,11,.74)
 z+=trees(110.52,32.8,110.52,64.83,10,.69)
 for y in [74.88,88.75,101.54]:
  z+=trees(26.8,y,46,y,7,.71)
 return z+inner_yard()
def base():
 z=street_layer()+street_marks()
 for site in [nw,mid,ne,south,se]:z+=shape(site,'#4c5759')
 z+=yards()
 for i,g in enumerate(fringe):
  z+=shape(g,'#53606d','#35414a',.15)
  z+=shape(g.buffer(-.29,join_style='mitre'),'none','#798a94',.062)
  if i<3:
   for yy in [-.7,7.65,16.87,23.74,39.35,47.47,56.04,65.57]:
    z+=shape(g.intersection(L([(-33,yy),(125,yy)])),'none','#394651',.14)
   for xx in [-2.5,7.5,15.32,29.35,36.22,44.67,60.12,71.85,85.61,103.1,111.23]:
    z+=shape(g.intersection(L([(xx,-21),(xx,85)])),'none','#394651',.14)
 for i,g in enumerate(lots):
  if g not in unit.values():z+=roof(g,i)
 z+=residential_wings()
 return z
def garden():
 z=shape(park,'#3c5d50','#2b423a',.16,'class="site"')
 z+=shape(park.buffer(-.27,join_style='mitre'),'none','#789989',.095)
 # North garden. A clear lawn and a shelter face the gym. Path exits meet the north and east gates.
 gardenwalk='M-3.69 36.05 Q-3.69 31.78 .47 31.78 L13.91 31.92 Q18.74 31.94 18.74 36.58 L18.62 50.17 Q18.51 54.66 14.53 54.07 L-.15 52.47 Q-3.74 52.08 -3.74 48.26 Z'
 z+=shape(gardenwalk,'#527760','#344f46',1.04)+shape(gardenwalk,'none','#a5b39f',.7)
 z+=shape('M-1.78 36 Q-1.73 33.59 .53 33.59 L13.79 33.84 Q16.72 33.94 16.7 36.27 L16.58 40.29 Q16.55 42.24 13.67 42.43 L1.17 44.44 Q-1.83 44.77 -1.83 41.83Z','#5a8066')
 for d,w in [('M6.93 29.04 L6.93 31.88',1.11),('M21.5 39.42 L18.69 39.42',1.13),('M-6.52 46.02 H-3.74 Q2.37 45.9 8.69 44.38 Q17.66 42.13 18.69 39.42',.64),('M16.16 54.16 L16.87 57.07',1.12),('M8.69 44.38 Q10.49 47.25 9.54 53.56',.49)]:z+=shape(d,'none','#a8b29c',w)
 # An inset play area, the pergola and a pair of benches flank the internal path.
 z+='<g transform="translate(1.38 .09)">'
 z+=grass(-1.76,46.61,6.76,51.51,'#a49177',.79)
 z+=grass(-.85,47.41,2.3,49.99,'#bfa987',.32)
 for y in (47.59,48.67,49.74):z+=ln([(3.83,y),(5.65,y)],'#776751',.2)
 z+='</g>'
 z+=shape(B(11.37,45.8,16.54,48.09),'#7b8b82','#364b48',.12)
 for j in range(8):
  x=11.64+j*.66
  z+=ln([(x,45.85),(x,48.05)],'#b1b6a9',.21)
 for pts in [(-4.96,30.36,5.12,30.48,6,.68),(8.77,30.54,19.82,30.67,6,.69),(-5.22,32.62,-5.22,44.39,6,.73),(-5.22,47.52,-5.22,52.91,3,.77),(20.14,32.57,20.14,37.62,3,.71),(20.07,41.27,19.92,54.55,7,.72),(-2.55,53.83,13.93,55.62,8,.72),(1.71,34.26,12.79,34.42,5,.85),(11.41,50.9,16.17,51.26,3,.86)]:
  z+=trees(*pts)
 for x,y,a in [(3.35,32.79,0),(11.37,32.83,0),(17.45,37.97,90),(-2.54,38.42,90),(5.13,45.69,-11),(13.89,49.02,0)]:z+=bench(x,y,a)
 # South garden. The lake narrows with the site. The two walks meet at the crossing.
 walk='M.59 69.94 C4 66.37 13.85 66.72 15.68 71.45 C17.2 75.41 15.49 80.66 14.33 84.75 C13.02 89.32 14.82 94.09 9.73 96.34 C4.83 98.56 -2.83 94.8 -3.06 88.38 Q-3.49 76.17 .59 69.94Z'
 shore='M1.12 73.39 C2.53 69.97 7.04 69.19 10.27 70.02 C14.72 71.22 14.62 75.52 13.29 78.65 C11.4 83.07 10.97 84.74 11.58 88.8 C12.16 92.6 9.29 95.02 5.84 94.48 C.82 93.83 -2.16 89.56 -.28 85.31 C2.13 79.79 -.29 76.82 1.12 73.39Z'
 z+=shape(walk,'#55765e','#334e45',1.01)+shape(walk,'none','#a6b5a0',.69)
 z+=shape(shore,'#42798d','#a2b8af',.4)+shape(shore,'#477d92','#72a1ad',.18)
 z+=shape('M2.42 74.44 C3.99 70.7 9.12 70.55 11.41 72.45 C13.38 74.06 12.14 77.37 11.23 79.47 C9.34 83.85 10.09 86.61 10.03 89.24 C9.98 92.09 7.98 93.67 4.55 92.45 C1.25 91.24 .37 88.48 1.37 85.67 C3.27 80.82 1.29 77.56 2.42 74.44 Z','#386980')
 z+=shape('M16.34 62.18 Q16.02 66.31 13.52 69.08','none','#b2b9a1',1.05)
 z+=shape('M-6.39 79.65 H-2.73 M15.13 81.54 L18.85 81.51 M9.67 96.36 C12.91 97.61 14.2 99.39 14.13 103.47 L14.03 107.29 Q13.91 109.06 11.92 108.85 L-.14 107.54 Q-2.31 107.34 -2.32 104.96 L-2.32 100.58 Q-2.32 96.62 .59 94.63','none','#a9b4a2',.62)
 z+=shape(B(10.04,80.47,15.16,82.41),'#bba584','#3c5856',.11)
 for j in range(12):
  x=10.25+.422*j
  z+=ln([(x,80.58),(x,82.31)],'#827361',.059)
 for pts in [(-4.67,61.59,14.35,63.56,10,.68),(-3.44,65.49,5.36,66.37,5,.8),(-2.22,68.12,-3.74,72.52,3,.81),(16.03,66.36,17.85,67.79,2,.7),(1.18,98.16,10.68,99.09,5,.71)]:
  z+=trees(*pts)
 for j in range(22):
  y=65.32+2.05*j
  if abs(y-81.55)>1.53:z+=canopy(vx('284',y)-3.15,y,.68,j)
  if abs(y-79.65)>1.6:z+=canopy(vx('苏活街',y)+3.88,y,.72,j+1)
 z+=grass(-.74,100.01,12.59,106.98,'#466973',.46)
 z+=shape(B(-.31,100.47,12.16,106.55),'none','#afbfbd',.092)
 z+=ln([(5.93,100.47),(5.93,106.55)],'#afbfbd',.093)+shape(P(5.93,103.51).buffer(.98),'none','#afbfbd',.093)
 for x,y,a in [(7.61,66.36,0),(-3.82,77.08,90),(15.42,84.88,110),(14.87,90.49,91),(3.03,95.03,17)]:z+=bench(x,y,a)
 return z
def site(n):
 g=places[n];x,y=doors[n];cx,cy=sxy(g.centroid)
 label,sz={branch:('822便利店',1.37),'泡泡自助洗衣房':('泡泡洗衣房',1.31),'铁熊健身房':(n,1.82),'老橡树餐厅':(n,1.8),'社区活动中心':(n,1.83),'四郎河粉':(n,1.74),'地下铁餐吧':(n,1.46),'圣唐纳德面包房':(n,1.351),'家':(n,2.17),parks:(n,2.12)}[n]
 state=next(t for name,_,_,t,_ in details if name==n)
 tone={'规划':'#abcde4','建议':'#d8bdf0','计划':'#ffdb74','正文':'#ffdb74'}[state]
 z=f'<g data-place="{n}" data-kind="{state}">'
 if n==parks:
  z+=garden()
  cx,cy=7.1,38.65
 else:
  fill={'家':'#968256',branch:'#9a8769','社区活动中心':'#8395a0','泡泡自助洗衣房':'#8598a1','铁熊健身房':'#87939f','老橡树餐厅':'#96785f','四郎河粉':'#987f6d','地下铁餐吧':'#958870','圣唐纳德面包房':'#a08a70'}[n]
  z+=shape(g,fill,'#28343e',.17,'class="site"')
  z+=shape(g.difference(translate(g,0,-.46)),'#35434b',more='opacity=".56"')
  z+=shape(g.difference(translate(g,.18,.21)),'#d0d5d1',more='opacity=".61"')
  if n=='家':
   z+=shape(g.buffer(-.15,join_style='mitre'),'none','#ffdc75',.28)
  if n in (branch,'泡泡自助洗衣房','四郎河粉','地下铁餐吧','圣唐纳德面包房'):
   facing=next(side for name,side,*_ in details if name==n)
   dx=.47 if facing=='W' else -.47
   cx+=.43*dx
   z+=shape(g.difference(translate(g,dx,0)),'#acc3cd' if n=='泡泡自助洗衣房' else '#e2c99e')
   # Recessed doorway in the street-facing fascia.
   z+=shape(g.intersection(B(x-.54,y-.725,x+.54,y+.725)),'#5c5145')
  if n=='老橡树餐厅':
   # Follow the diagonal frontage along Community Street.
   z+=shape(g.difference(translate(g,0,.49)),'#e5c799')
   z+=shape(g.intersection(Box(x,y,1.52,1.19,-6.14)),'#594b40')
   cy+=.18
  if n=='社区活动中心':
   z+=shape(sh.Polygon([(10.36,.98),(20.58,-.12),(20.58,1.4),(10.36,2.5)]),'#697d84')
   z+=shape(B(10.36,8.36,20.58,9.68),'#697d84')
  cy-=.06
 if n=='老橡树餐厅':
  z+=note(cx,cy-.66*sz,label[:3],sz,halo=.43)+note(cx,cy+.66*sz,label[3:],sz,halo=.43)
 else:
  z+=note(cx,cy,label,sz,'#ffdf87' if n=='家'else '#f6f7f4',0,600,.43)
 if n=='家':z+=shape(B(cx-.95,20.80,cx+.95,21.10),'#ffe598')
 z+=dot(x,y,.349,tone,'#202831',.127)
 return z+'</g>'
def draw(include_empty=False):
 z=base()
 z+='<g data-layer="empty"'+('' if include_empty else ' display="none"')+'>'
 for g in unused:z+=shape(g.buffer(-.58,join_style='mitre'),'none','#becad0',.113,'stroke-dasharray=".51 .32"')
 z+='</g>'
 for n in doors:z+=site(n)
 return '<g transform="translate(1471 594)">'+z+'</g>'

def walk_render(route):
 # The two sidewalk pieces meet at a striped crossing. Keep every stripe visible.
 line=here(route).difference(carriage)
 z=shape(line,'none','#252e35',.46)+shape(line,'none','#ffe07b',.275,'stroke-dasharray=".61 .39"')
 return '<g data-layer="route" transform="translate(1471 594)" pointer-events="none">'+z+'</g>'

# The property has one postal address. Unit markers refer to the stairs on the inside edge.
def inner_yard():
 z=shape(B(left,inner_top,right,inner_bottom),'#63716e')
 z+=shape(mid.intersection(passage),'#858b86')
 for x in [25.74,29.88,49.63,53.65]:
  z+=ln([(x,17.54),(x,18.96)],'#b4bcb1',.084)
 for x in [34.905,44.575]:
  z+=shape(B(x-.77,15.42,x+.77,21.04),'#8b928a')
 for x in [30.07,48.64]:
  z+=shape(B(x,15.74,x+.77,17.53),'#8b928a')
 # Low planting frames a clear path between the two passages.
 for top_ in [15.89,19.39]:
  z+=grass(36.12,top_,43.3,top_+1.28,'#455f50',.26)
  z+=canopy(37,top_+.59,.54,1)+canopy(42.41,top_+.59,.54,3)
  z+=bench(39.72,top_+(.92 if top_<18 else .34))
 z+=grass(31.1,15.89,33.68,17.12,'#435f51')+grass(45.86,15.89,48.34,17.12,'#435f51')
 z+=trees(31.78,16.41,33.02,16.41,2,.45)+trees(46.45,16.41,47.67,16.41,2,.45)
 # Section through the screened bin store with hinged lids, beside the west service passage.
 z+=shape(B(30.57,19.45,33.57,20.78),'#4b5555')
 for j,c in enumerate(['#8a9899','#7b9fb3','#b6aa71','#a58773']):
  x=30.68+j*.716
  z+=shape(B(x,19.55,x+.62,20.49),c,'#2e3b43',.073)
  z+=ln([(x+.095,19.76),(x+.525,19.76)],'#d4d6d1',.064)
 z+=ln([(30.47,19.45),(30.47,20.78),(33.64,20.78),(33.64,19.45)],'#2e4243',.13)
 # A clear roof over bicycle stands opposite the bins.
 z+=shape(B(45.85,19.42,48.93,20.78),'#566d76','#9baeb0',.11)
 for j in range(6):
  x=46.13+j*.504
  z+=ln([(x,19.57),(x,20.63)],'#a6b9bc',.07)
 return z
def residential_wings():
 z=''
 for i,(u,g) in enumerate(unit.items()):
  z+=shape(g,slate[(i+2)%5],'#2b3841',.153)
  z+=shape(g.buffer(-.21,join_style='mitre'),'none','#8796a0',.065)
  z+=shape(g.difference(translate(g,.09,.12)),'#a8b4b9',more='opacity=".68"')
  x,y=lobbies[u]
  if u in 'CF':
   z+=shape(g.intersection(B(x-2.42 if u=='C' else x+1.92,10,x-1.92 if u=='C' else x+2.42,27)),'#6b7a86')
   z+=shape(B(x-.14,y-.45,x+.14,y+.45),'#c0cbca')
  else:
   z+=shape(g.intersection(B(x-.92,10,x+.92,27)),'#71818b')
   z+=shape(B(x-.49,y-.14,x+.49,y+.14),'#d0d6d0')
  # Roofs continue above the gate passages. The section shows where people walk underneath.
 for g in [mid.intersection(passage).intersection(B(22,17,left,19.5)),mid.intersection(passage).intersection(B(right,17,56,19.5))]:
  z+=shape(g,'#2d3942',more='opacity=".31"')
  x0,y0,x1,y1=g.bounds
  for y in [y0+.11,y1-.11]:
   z+=ln([(x0+.08,y),(x1-.08,y)],'#c0c6c2',.058,'stroke-dasharray=".29 .21"')
 return z

def court_sheet():
 # A ground plan with third-floor room pairs carried on the six footprints.
 z=shape(B(20,7,60,30),'#1c242d')
 z+=shape(B(24.55,10.12,54.94,26.23),'#818989')
 z+=shape(mid.intersection(B(20,9.98,55,26)),'#495860')
 z+=inner_yard()+residential_wings()
 for u,g in unit.items():
  x,y=lobbies[u]
  if u in 'CF':
   cx=27.77 if u=='C' else 51.65
   z+=note(cx,13.95,u,1.46,'#f6f8f6',weight=600,halo=.22)
   z+=note(cx,22.36,' · '.join(map(str,rooms[u])),.78,'#e2e9ea',weight=600,halo=.18)
  else:
   cy=23.26 if u in 'AB' else 13.28
   if u=='A':
    z+=shape(g.buffer(-.066,join_style='mitre'),'#8c7852','#ffda7a',.154)
    z+=shape(B(x-.73,20.87,x+.73,21.11),'#ffdc73')
   z+=note(x-3.14,cy,u,1.39,'#ffdf7c' if u=='A' else '#fff',halo=.2)
   z+=ln([(x-2.03,cy-.72),(x-2.03,cy+.72)],'#d1d6d4',.065)
   for j,num in enumerate(rooms[u]):
    z+=note(x-.27+3.14*j,cy,str(num),1.13,'#ffe696' if num==301 else '#f4f7f8',weight=700 if num==301 else 500,halo=.2)
   if u=='A':z+=ln([(x-1.26,cy+.88),(x+.71,cy+.88)],'#ffdc73',.12)
 for x,lab in [(27.77,'西门'),(51.65,'东门'),(39.74,'共用庭院')]:
  z+=note(x,18.25,lab,.84,'#f7f5ec',halo=.18)
 for x,lab in [(32.07,'分类垃圾桶'),(47.4,'自行车棚')]:
  z+=note(x,18.91,lab,.665,'#fff',halo=.17)
 z+=note(56.36,18.22,'第十二街',1.08,'#afbdc9',90,500,.16)
 z+=text(24.62,9.22,'第十二街 210 号院',1.22,'#f3f7f7',600,anchor='start')
 z+=text(54.9,9.17,'三楼房号   /   每梯两户',.85,'#b0c2ce',500,anchor='end')
 z+=text(24.62,27.82,'弗洛住在 301 室',.96,'#ffdf84',600,anchor='start')
 z+=text(54.9,27.82,'从东门进院，左手边第一处楼梯上三楼。',.83,'#d3dce1',400,anchor='end')
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="22.35 7.15 35.7 21.84" width="1785" height="1092" stroke-linejoin="round" stroke-linecap="round" font-family="Microsoft YaHei,Noto Sans CJK SC,sans-serif">'+z+'</svg>'
