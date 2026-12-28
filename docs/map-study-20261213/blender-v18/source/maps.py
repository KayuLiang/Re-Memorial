from pathlib import Path
import sys,os,math,random,json,re,collections
HERE=Path(__file__).resolve().parent
src=HERE
os.chdir(src);sys.path.insert(0,str(src))
from nbmap import *
from math import sin,cos,pi
from collections import defaultdict
from shapely.affinity import scale
B,P,L=sh.box,sh.Point,sh.LineString
t=twelve;q=shopplan;c=campusplan
def parts(g):
 if g.is_empty:return
 if g.geom_type=='Polygon':yield g
 elif hasattr(g,'geoms'):
  for j in g.geoms: yield from parts(j)
def lines(g):
 if g.is_empty:return
 if g.geom_type in ['LineString','LinearRing']:yield g
 elif hasattr(g,'geoms'):
  for j in g.geoms: yield from lines(j)
records=[]
def sync(k,frame):
 records.clear()
 global objects,clip,rng,key,eps
 key=k;objects=defaultdict(lambda:[[],[]]);clip=frame; rng=random.Random(27);eps=.13 if key=='city' else .0075
def storefile():
 a,b,d,e=clip.bounds
 (HERE/(key+'-geo.json')).write_text(json.dumps(records,ensure_ascii=False),'utf8')
 data=[[list(k),v,f]for k,(v,f) in objects.items()if f]
 print(key,len(data),sum(len(i[-1])for i in data),flush=True)
 with open(HERE/(key+'.json'),'w',encoding='utf8')as h:json.dump([[a,b,d,e],data],h,separators=(',',':'),ensure_ascii=False)
def mesh(name,mat,v,f):
 verts,faces=objects[(name,mat)]
 n=len(verts);verts.extend([[round(float(x),5),round(float(y),5),round(float(z),5)]for x,y,z in v])
 faces.extend([[n+i for i in face]for face in f])
def solid(name,g,z,top,mat='white',crop=True):
 if g.is_empty or top<=z:return
 if not g.is_valid:g=g.buffer(0)
 if crop and not clip.covers(g):g=g.intersection(clip)
 for p in parts(g.simplify(eps,preserve_topology=True)):
  if p.area<eps**2:continue
  p=sh.orient_polygons(p,exterior_cw=True)
  records.append((name,mat,round(z,3),round(top,3),sh.to_wkt(p,rounding_precision=4)))
  loops=[list(e.coords)[:-1]for e in [p.exterior,*p.interiors]]
  xy=[pt for loop in loops for pt in loop];n=len(xy)
  if n<3:continue
  v=[(x,y,h)for h in (z,top)for x,y in xy];f=[];off=0
  for loop in loops:
   for j in range(len(loop)):
    a=off+j;b=off+(j+1)%len(loop);f.append((a,b,b+n,a+n))
   off+=len(loop)
  if not p.interiors and n<55 and p.equals(p.convex_hull):
   f.extend([list(reversed(range(n))),list(range(n,2*n))])
  else:
   lookup={pt:i for i,pt in enumerate(xy)}
   for tri in sh.get_parts(sh.constrained_delaunay_triangles(p)):
    ids=[lookup[pt] for pt in list(tri.exterior.coords)[:-1]]
    if tri.exterior.is_ccw:ids.reverse()
    f.extend([ids[::-1],[n+i for i in ids]])
  mesh(name,mat,v,f)
def bank(g,r):return g.buffer(r,join_style='mitre',mitre_limit=2)
def rim(name,g,z,h,w,mat='white'):
 solid(name,g-bank(g,-w),z,z+h,mat)
def rect3(n,x,y,u,v,z,h,m='white'):solid(n,B(x,y,u,v),z,z+h,m)
def disk(n,x,y,r,z,h,m='white',sides=16):
 solid(n,P(x,y).buffer(r,quad_segs=sides//4),z,z+h,m)
def cone(n,x,y,r,z,h,m='white',num=10,ratio=.4):
 v=[(x+r*rr*cos(i*2*pi/num),y+r*rr*sin(i*2*pi/num),z+hh)for rr,hh in [(1,0),(ratio,h)]for i in range(num)]
 f=[(i,i+num,(i+1)%num+num,(i+1)%num)for i in range(num)]+[list(range(num)),list(reversed(range(num,2*num)))]
 mesh(n,m,v,f)
def cap(n,x,y,r,z,h,m='white',num=12):
 for i in range(4):
  a,b=i*pi/8,(i+1)*pi/8
  cone(n,x,y,r*cos(a),z+h*sin(a),h*(sin(b)-sin(a)),m,num,max(.012,cos(b)/cos(a)))
def tree(x,y,r,z=.17,conifer=False,n='07 绿化/行道树'):
 if not clip.contains(P(x,y)):return
 if key=='campus' and 3<x<46 and 50<y<60:return
 if key=='home' and 29<x<50 and 15.6<y<21 and z<.2:return
 records.append((n,'tree',z,z+r*2,sh.to_wkt(P(x,y).buffer(r,quad_segs=2),rounding_precision=3)))
 cone(n,x,y,r*.148,z,r*1.28,'tree',6,.88)
 if conifer:
  cone(n,x,y,r*.91,z+r*.67,r*2.32,'tree',7,.05)
 else:
  f=rng.uniform(.86,1.16);m=rng.choice(['tree','tree','leaf'])
  cone(n,x,y,r*.64,z+r*.87,r*.66,m,8,1.56)
  cone(n,x,y,r,z+r*1.53,r*.99*f,m,8,.52)
def building(n,g,h,z=.15,mat='white',roof=True,step=False,glass=True):
 if not g.is_valid:g=g.buffer(0)
 for u in parts(g.intersection(clip)):
  if u.area<.16 or min(u.bounds[2]-u.bounds[0],u.bounds[3]-u.bounds[1])<.87:continue
  residential=any(word in n for word in ['公寓','北侧街廓','住宅','单元','街屋'])
  retail=any(word in n for word in ['商业街','步行街','沿街与社区','苏活市场','新天地','日巴克咖啡'])
  institution=any(word in n for word in ['教学楼','行政楼','活动中心','大学','公学','食堂','办公楼','琴房','仓库','礼堂'])
  typ='窗' if residential else '厂' if any(a in n for a in ['体育馆','仓库','礼堂','超市','家具城']) else '带窗' if institution else '店'
  if residential and h>5.8 and u.area>32 and '单元' not in n:
   low=h-1.16
   mass(n,u,z,low,mat,typ,max(1,round((low-z)/1.16)))
   a,b,d,e=u.bounds
   u=u-B(a-.1,b-.1,a+(d-a)*.42,b+(e-b)*.43)
   mass(n,u,low,h,mat,typ,1)
  elif step and h>2.6 and z<1:
   base=bank(u,-.035)
   mass(n,base,z,z+1.15,'ivory','店' if retail else typ,1)
   solid(n,bank(u,-.14),z+1.15,z+1.28,'glass')
   mass(n,u,z+1.28,h,mat,typ if not retail or institution else '带窗',max(1,round((h-z-1.28)/1.16)))
  else:
   rows=1 if typ in ('厂','店') else max(1,round((h-z)/1.16))
   mass(n,u,z,h,mat,typ,rows)
  if roof and u.area>6:
   solid(n,bank(u,-.12),h,h+.046,'roof')
   rim(n,u,h,.136,.11)
   if (roof and u.area>20 and ('公寓'in n or '住宅'in n or '街屋'in n or '活动中心'in n or '行政楼'in n or '餐厅'in n)):
    a,b= sxy(u.centroid)
    top=bank(u,-.57)&Box(a,b, min(3.4,(u.bounds[2]-u.bounds[0])*.38),min(2.14,(u.bounds[3]-u.bounds[1])*.31))
    if top.area>1:
     solid(n,top,h+.04,h+.36,'ivory')
     solid(n,bank(top,-.135),h+.36,h+.39,'roof')
def roofridge(n,g,z,h,m='ivory',vertical=None):
 a,b,d,e=g.bounds
 if (vertical if vertical!=None else d-a<e-b):
  pts=[(a,b,z),(a,e,z),(d,e,z),(d,b,z),((a+d)/2,b,z+h),((a+d)/2,e,z+h)]
 else:
  pts=[(d,b,z),(a,b,z),(a,e,z),(d,e,z),(d,(b+e)/2,z+h),(a,(b+e)/2,z+h)]
 mesh(n,m,pts,[(3,2,1,0),(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)])
def stripe(n,g,w,z,m='paint',depth=.02):
 solid(n,g.buffer(w/2,quad_segs=3,join_style='round'),z,z+depth,m)
def surface(n,g,z,m='pave',start=.02):solid(n,g,start,z,m)
def streetfloor(road,sidewalk,land,void=None):
 a='01 街道/'
 solid(a+'石墨底盘',clip,-1.0,-.03,'base')
 solid(a+'路面',clip,-.03,.02,'road')
 global asphalt
 asphalt=road
 # Dedicated continuous walks, with a small fillet at the intersection and raised kerbs.
 walkway=(clip-road).buffer(-.32,quad_segs=4).buffer(.32,quad_segs=4)
 surface(a+'人行道',walkway,.135,'walkway')
 surface(a+'路缘石',walkway&road.buffer(.095),.153,'kerb')
 surface(a+'街块',land if void is None else land-void,.158,'slab')
def front(n,x,y,w,side,z=1.0):
 vert=side in ['E','W']
 def piece(a,b):return Box(x,y,b,a)if vert else Box(x,y,a,b)
 solid(n,piece(w,.92),z,z+.135,'white')
 solid(n,piece(w*.86,.16),.16,z,'glass')
 solid(n,piece(w*1.12,1.2),.13,.265,'ivory')
 for delta in [-w*.436,w*.436]:rect3(n,x-.06+(0 if vert else delta),y-.06+(delta if vert else 0),x+.06+(0 if vert else delta),y+.06+(delta if vert else 0),.15,z-.15)
def svg(k):
 return ET.parse(V.parent/'neighborhoods-v15'/(k+'.svg')).getroot()
def decode(d):
 # Original v15 local paths are M/L/Q/C in the unrotated engineering grid.
 tok=re.findall(r'[A-Z]|-?(?:\d*\.\d+|\d+)',d)
 i=0;paths=[];seq=[];cmd=''
 def pt2():
  nonlocal i
  x,y=float(tok[i]),float(tok[i+1]);i+=2;return x,y
 while i<len(tok):
  if tok[i].isalpha():cmd=tok[i];i+=1
  if cmd=='M':
   if len(seq)>1:paths.append(seq)
   seq=[pt2()];cmd='L'
  elif cmd=='L':seq.append(pt2())
  elif cmd in 'HV':
   a,b=seq[-1];v=float(tok[i]);i+=1;seq.append((v,b)if cmd=='H'else(a,v))
  elif cmd in 'QC':
   line=[seq[-1]]+[pt2()for _ in range(2 if cmd=='Q' else 3)]
   for j in range(1,13):
    u=j/12;steps=line
    while len(steps)>1:steps=[((1-u)*x+u*v,(1-u)*y+u*w)for (x,y),(v,w)in zip(steps,steps[1:])]
    seq.append(steps[0])
  elif cmd=='Z':
   if len(seq)>1:paths.append(seq+[seq[0]])
   seq=[]
  else:break
 if len(seq)>1:paths.append(seq)
 return paths
def polystr(d):
 a=decode(d)
 if not a:return sh.Polygon()
 g=sh.Polygon()
 for x in a:
  if len(x)>2:g=g.symmetric_difference(sh.Polygon(x).buffer(0))
 return g
def landscape(k):
 for e in svg(k).iter():
  col=e.get('fill');stroke=e.get('stroke');d=e.get('d','')
  if e.tag.endswith('circle') and col in ['#517363','#486c60','#537366','#5b796d','#4a625c','#537669','#4c6660','#455e58']:
   tree(float(e.get('cx')),float(e.get('cy')),float(e.get('r'))*.96)
  if not d:continue
  if col in ('#dee3df','#e0e4df','#dfe5e3'):
   solid('01 街道/人行横道',polystr(d)&asphalt,.02,.032,'paint')
  if col in ['#49685b','#415e53','#40564f','#455f54','#435f51','#455f50','#3d4b50','#405e52']:
   solid('07 绿化/种植池',polystr(d),.14,.26,'grass')
  if col=='#b4ac9b' or col=='#bcafa0':
   solid('07 绿化/木凳',polystr(d),.19,.36,'white')
  if stroke in ['#a5b39f','#a8b29c','#a6b5a0','#a9b4a2','#b2b9a1'] and k=='home':
   for ln in decode(d):stripe('06 十二号公园/步道',L(ln),float(e.get('stroke-width')),.237,'pave')
def dotted(n,g,dist,gap,width,z,avoid):
 for line in lines(g.intersection(clip)):
  for j in range(int(line.length/(dist+gap))+1):
   start=j*(dist+gap)
   if start>=line.length:continue
   seg=substring(line,start,start+dist)-avoid
   if seg.length>.14:stripe(n,seg,width,z,'paint',.012)
def court(n,g,sport=False,z=.20):
 a,b,d,e=g.bounds;x,y=(a+d)/2,(b+e)/2
 solid(n,g,.15,z,'sport')
 r=bank(g,-.19);rim(n,r,z,.025,.078,'paint')
 if d-a>e-b:
  stripe(n,L([(x,b+.23),(x,e-.23)]),.07,z,'paint')
  for X,k1 in [(a+.2,1),(d-.2,-1)]:
   rim(n,B(X,y-1.96,X+k1*1.95,y+1.96),z,.03,.07,'paint')
   rect3(n,X-.075,y-1.08,X+.075,y+1.08,z,.42,'white')
 else:
  stripe(n,L([(a+.23,y),(d-.23,y)]),.07,z,'paint')
  for Y,k1 in [(b+.2,1),(e-.2,-1)]:
   rim(n,B(x-1.23,Y,x+1.23,Y+k1*1.33),z,.021,.07,'paint')
   rect3(n,x-.32,Y-.06,x+.32,Y+.06,z,.84,'white')
 rim(n,P(x,y).buffer(min(d-a,e-b)*.126,quad_segs=10),z,.025,.07,'paint')
def neighbourhood():
 sync('home',B(-12,-11.8,94,66.8))
 # The southern garden continues out of the main camera, with its own full model.
 global clip
 camera=clip;clip=sh.union_all([camera,B(-12,61,51,114.8),B(47,60,94,78.8),sh.Polygon([(50,72),(56.75,72),(56.5,79),(52.97,114.8),(47,114.8)])])
 shore=next(polystr(e.get('d')) for e in svg(key).iter()if e.get('fill')=='#477d92')
 streetfloor(t.ribbons({k:v*.89 for k,v in t.half.items()}),t.public,t.land,shore)
 solid('06 十二号公园/人工湖',shore,.113,.177,'water')
 z=0.16
 for site in [t.nw,t.mid,t.ne,t.south,t.se]:
  solid('02 庭院/内院',site,.14,.174,'slab')
 n='06 十二号公园/'
 solid(n+'园地',t.park-shore,.15,.229,'grass')
 rim(n+'湖岸',shore.buffer(.20),.18,.065,.25,'pave')
 solid(n+'儿童沙地',B(-.38,46.70,8.14,51.60).buffer(-.83).buffer(.83),.225,.26,'ivory')
 rect3(n+'木平台',10.04,80.47,15.16,82.41,.18,.19,'ivory')
 for i in range(8):
  a=i*pi/4;disk(n+'水榭',13.26+1.38*cos(a),81.45+1.38*sin(a),.078,.17,1.7)
 disk(n+'水榭',13.26,81.45,1.67,.18,.23,'white',8)
 cone(n+'水榭',13.26,81.45,1.99,1.86,1.13,'white',8,.14)
 for y in [47.03,49.09]:
  for x in [10.94,12.3,13.66]:rect3(n+'花架',x,y,x+.12,y+.12,.23,1.17)
 for i in range(9):rect3(n+'花架',10.78+i*.374,46.85,10.88+i*.374,49.47,1.4,.14)
 court(n+'球场',B(-.74,100.01,12.59,106.98),z=.25)
 for y in [47.91,48.81,49.71]:
  rect3(n+'游乐场',4.9,y,6.7,y+.19,.26,.38)
 landscape(key)
 for n1 in ['第十二街','苏活街','社区街','街心路']:
  dotted('01 街道/车道线',t.axes[n1],1.26,1.01,.10,.021,union([g.buffer(t.half[j]+1.6)for j,g in t.axes.items() if j!=n1]))
 # Loosen only the secondary frontages. The existing shop doors stay on their street axes.
 def garden(g,i):
  inner=bank(g,-.55)
  if inner.area<1:return
  solid('02 庭院/宅间花园 %02d'%i,inner,.15,.205,'park')
  a,b,d,e=inner.bounds
  for x in [a+.76,d-.76]:
   for y in [b+.88,e-.88]:
    if inner.contains(P(x,y).buffer(.38)):tree(x,y,.67,.19)
  yn=(b+e)/2
  solid('02 庭院/花园步道',g&B(a-1,yn-.39,d+1,yn+.39),.17,.226,'walkway')
  for x in [a+1.14,d-1.14]:
   solid('02 庭院/花园长椅',inner&Box(x,yn-.73,1.46,.27),.19,.44,'ivory')
 for i,g in enumerate(t.fringe):
  if i in [21,24]:garden(g,i+100);continue
  if i<=18:
   continue
  if i==20:
   g=g-P(51.75,65.73).buffer(3.05,quad_segs=1)
  building('05 街景/住宅 %02d'%i,bank(g,-.45),3.65 if i==20 else [4.81,5.97,5.97,4.81,5.97,4.81][i%6],mat='mid')
 solids=[]
 for i,g in enumerate(t.lots):
  if any(g.equals(u)for u in t.unit.values()):continue
  if i in [3,11,12,25,26,34,37,48,49,51,54]:
   garden(g,i)
   continue
  name=next((k for k,v in t.places.items()if v.equals(g)),None)
  if name:
   h={'铁熊健身房':3.68,'社区活动中心':4.82,'老橡树餐厅':2.54,'四郎河粉':4.81,'822便利店·第十二街店':5.97,'泡泡自助洗衣房':7.13,'圣唐纳德面包房':4.81}.get(name,3.65)
   n='04 沿街与社区/'+name
   # Chamfer only exposed street corners and keep the entrance connected.
   lot=bank(g,-.059)
   if i in [23,33,41]:
    lot=lot-P(*{23:(58.93,26.8),33:(53.59,29.45),41:(58.55,30.6)}[i]).buffer(1.52,quad_segs=1)
    h=3.65 if i!=23 else 4.81
   building(n,lot,h,step=True)
   x,y=t.doors[name];a,b,j,l=g.bounds
   side=min(zip([abs(x-a),abs(x-j),abs(y-b),abs(y-l)],'WENS'))[1]
   front(n,x,y,2.6,side,1.08)
   if name=='社区活动中心':
    mass(n,bank(g,-1.36)&B(9,-1,21,4),h,h+1.32,'ivory','带窗',1)
    solid(n,B(10.04,4.79,20.95,10.03),h+.05,h+.12,'grass')
    for xx in [12.03,15.37,18.47]:
     disk(n,xx,5.66,.74,h+.12,.23);tree(xx,5.66,.76,h+.36)
    for j in range(5):
     solid(n,Box(15.51,7.51+j*.44,5.4,.22),h+.17,h+.31,'ivory')
   if name in ['822便利店·第十二街店','圣唐纳德面包房','四郎河粉','地下铁餐吧']:
    for step in range(-3,4):
     solid(n,Box(x,y+step*.63,1.12,.63),1.16,1.32 if step%2 else 1.39,'ivory' if step%2 else 'white')
    if name.startswith('822'):
     disk(n,x+2.14,y,1.47,h+.04,.51,'white')
     disk(n,x+2.14,y,1.28,h+.55,.12,'glass2')

   continue
  # North perimeter and the boulevard carry the greater height; courtyards step down.
  levels=[5,5,4,4,6,4,3,7,7,8,8,5,5,4,4,4,4,4,4,7,7,6,5,5,6,6,7,6,8,8,7,4,4,4,4,4,5,6,5,4,4,4,4,5,6,4,6,6,6,5,4,6,5,5,6,5,4][i]
  if i in (31,32,36,38,42,45,46,47,53,55,56):levels=4
  h=.16+levels*1.16
  g=g-bank(t.public,.44)
  if i in (38,53,55,56,31):
   a,b,j,k=g.bounds
   g=g-P(j if i in (38,56) else a,b if i==31 else k).buffer(2,quad_segs=1)
  building('05 街景/公寓 %02d · %dF'%(i,levels),bank(g,-.067),h,mat='ivory',step=False)
 for letter,g in t.unit.items():
  n='03 第十二街 210 号/'+letter+' 单元'+(' · 家' if letter=='A' else '')
  h=4.80 if letter in 'ABCF' else 5.96
  if letter=='F':g=g-P(53.72,25.7).buffer(1.33,quad_segs=1)
  if letter in 'CF':
   fill=(t.mid&t.passage)&(B(22,17,t.left,19.5)if letter=='C'else B(t.right,17,56,19.5))
   mass(n,bank(g,-.028),.16,1.52,'white','窗',1)
   g=sh.unary_union([g,fill]).buffer(.003).buffer(-.003)
   solid(n,fill,.174,.186,'court')
   z=1.52
  else:z=.16
  u=bank(g,-.028)
  building(n,u,h,z,glass=False)
  x,y=t.lobbies[letter]
  front(n,x,y,1.46,{'A':'N','B':'N','C':'E','D':'S','E':'S','F':'W'}[letter],.91)
  X,Y=sxy(g.centroid)
  a,b,j,l=u.bounds
  roofridge(n,u,h+.05,1.29,'ivory',letter in 'CF')
  if letter in 'ABDE':
   for xx in [a+1.92,a+4.75,a+7.58]:
    yy=l-.96 if letter in 'AB' else b+.96
    mass(n,Box(xx,yy,1.38,1.51),h+.18,h+.94,'white','带窗',1)
    pitched(n,xx,yy,1.57,1.5,h+.94,.48,pi/2)
   if letter=='A':
    solid(n,Box(X,b+1.36,2.3,1.25),h+.7,h+1.81)
    solid(n,Box(X,b+1.36,2.5,1.44),h+1.81,h+2.03,'glass2')
  else:
   for yy in [b+1.66,l-1.64]:
    solid(n,Box(X,yy,1.01,1.47),h+.94,h+1.56,'white')
  if letter in 'ABDE':
   a,b,j,l=g.bounds
   yy=l if letter in 'AB' else b
   for i in range(1,4 if letter in 'AB' else 5):
    for xx in [a+2.23,j-2.25]:
     solid(n,Box(xx,yy,2.25,.55),i*1.16,i*1.16+.11,'ivory')
     solid(n,Box(xx,yy+(.23 if letter in 'AB'else -.23),2.25,.09),i*1.16+.11,i*1.16+.335,'glass2')
 for x in (31.04,31.89,32.74,33.59):rect3('02 庭院/分类箱',x,19.54,x+.65,20.66,.17,.66,'glass2')
 for x in [35.43,43.97]:
  rect3('02 庭院/单元入口',x-.65,t.inner_top,x+.65,t.inner_bottom,.176,.036,'pave')
 for i in range(8):rect3('02 庭院/自行车架',45.82+i*.32,19.64,45.9+i*.32,20.60,.176,.38,'pave')
 for yy in [16.4,19.92]:
  rect3('02 庭院/花池',37.1,yy-.39,42.4,yy+.39,.17,.16,'grass')
  for x in [37.45,42.09]:tree(x,yy+.45 if yy<18 else yy-.25,.42,.26)
 for j in range(4):
  for i in range(1):
   g=B(-6.34+j*15,-13,-6.60+(j+1)*15,-5.0)&t.fringe[1]
   if i==0:building('05 街景/北侧街廓',g,[4.79,5.95,8.27,9.43][j],mat='mid',glass=False)

 # Small, legible waiting shelter and equipment screen facing the internal yards.
 for x0,y0 in [(11.3,6.6),(18.5,6.6)]:
  rect3('04 沿街与社区/社区活动中心',x0,y0,x0+2.1,y0+2.6,4.81,.24,'glass2')
 for x,y in [(30.62,17.43),(48.77,17.43)]:
  rect3('02 庭院/门廊铺装',x-.49,y,x+.49,y+1.64,.174,.03,'pave')
 # Full southern landing at Street XII and a low service frontage beyond the crossing.
 for j,(x0,x1) in enumerate([(57.2,65.4),(65.6,75.3),(78.5,89.9)]):
  g=(B(x0,63,x1,78.8)-bank(t.public,.55))
  if j==0:g=g-P(57.2,66).buffer(2.6,quad_segs=1)
  building('05 街景/街心路南侧 %d'%(j+1),g,[2.48,3.64,2.48][j],mat='ivory')
 # Three connecting crossings complete the existing northern crossing at Street XII.
 center=t.axes['第十二街'].intersection(t.axes['街心路'])
 x,y=sxy(center)
 for side in [-1,1]:
  for j in range(8):
   tile=Box(x+side*2.81,y+(j-3.5)*.416,1.45,.235)
   solid('01 街道/人行横道',rotate(tile,5.7,origin=(x,y))&asphalt,.023,.039,'paint')
 for j in range(8):
  tile=Box(x+(j-3.5)*.417,y+2.82,.235,1.45)
  solid('01 街道/人行横道',rotate(tile,4.18,origin=(x,y))&asphalt,.023,.039,'paint')
 # A rectangular plate supports the whole L-shaped park extension.
 clip=camera
 storefile()

def hall17():
 R='02 苏活市场/'
 tenants={}
 def register(name,i,g,x,y):
  tenants[name]=[i+1,list(g.bounds),[x,y]]
 def floor(i):return R+['一层','二层','三层'][i]+'/'
 hall=B(-29,3,-12,23.5);void=B(-26.5,5.9,-14.5,20.6)
 store=B(-38,3,-29,23.5)
 register('超市',0,store,-33.2,23.5)
 register('市场北门',0,Box(-20.5,3,2.8,.4),-20.5,3)
 register('市场南门',0,Box(-20.5,23.5,2.8,.4),-20.5,23.5)
 register('市场东门',0,Box(-12,13.25,.4,2.8),-12,13.25)
 gates=union([Box(-20.5,y,3.2,1) for y in [3,23.5]]+[Box(-12,13.25,1,3.1)])
 for i in range(3):
  z=.36+2*i;f=floor(i)
  n=R+'超市独立楼/'+['首层超市','中层超市','顶层超市'][i]
  solid(n,store-Box(-35.87,4.22,2.61,1.29) if i else store,z-.155,z,'ivory')
  wall=store-bank(store,-.165)
  if i==0:wall-=Box(-33.2,23.5,3,1)
  mass(n,wall,z,z+1.87,'white','带窗',1)
  for step in range(12):
   if i<2:solid(n,Box(-37.05+step*.215,4.22,.22,1.25),z,z+(step+1)/6,'white')
  for j in range(4):
   for l in range(3):
    solid(n,Box(-36.7+j*1.92,7.5+l*5.1,.84,3.1),z,z+.67,'shade')
  solid(n,B(-31.5,3.4,-29.4,5.5),z,z+1.9,'mid')
  solid(n,bank(store,.09)-bank(store,-.15),z+1.83,z+2,'ivory')
  n=f+'楼板'
  stairs=union([Box(x,y,1.25,2.64) for x,y in [(-28,6.4),(-13,20.1)]])
  solid(n,hall if not i else hall-void-stairs,z-.15,z,'walkway')
  if i:rim(f+'内侧栏杆',bank(void,.062),z,.43,.061,'ivory')
  n=f+'周边商铺'
  rim(f+'外墙',hall if i else hall-gates,z,1.86,.085,'ivory') if i else solid(f+'外墙',(hall-bank(hall,-.095))-gates,z,z+1.86,'ivory')
  for j in range(8):
   if j in [3,4] and not i:continue
   solid(f+'东廊立面',Box(-11.93,4.49+j*2.5,.067,1.98),z+.36,z+1.56,'glass2')
   solid(f+'东廊立面',Box(-11.91,4.49+j*2.5,.09,.08),z+.36,z+1.56)
  for j in range(6):
   for x in [-26.69,-14.31]:
    y=5.98+j*2.91
    disk(f+'桁架立柱',x,y,.105,z,2,'ivory',8)
    disk(f+'桁架立柱',x,y,.155,z+1.74,.26,'white',8)
  for x,y in [(-28,6.4),(-13,20.1)]:
   if i!=2:
    for j in range(14):
     solid(f+'楼梯',Box(x,y-1.22+j*.188,1.21,.192),z,z+(j+1)/7,'ivory')
  for u,v in [(-28.9,3.15),(-13.48,21.96)]:
   solid(f+'电梯',B(u,v,u+1.38,v+1.38),z,z+1.96,'glass2')
  for side,x in enumerate([-28.87,-13.43]):
   for j,(a,b) in enumerate(([(8,11.5),(11.55,14.95),(15,18.36),(18.41,21.66)] if not side else [(4.83,8.08),(8.13,11.5),(11.55,14.95),(15,18.57)])):
    if not i and side and j==2:continue
    g=B(x,a,x+1.3,b);mass(n,g,z,z+1.54,'mid','店',1)
  for j,(a,b) in enumerate([(-27.35,-23.2),(-23.15,-17.85),(-17.8,-13.65)]):
   for south,y in enumerate([3.14,21.86]):
    if not i and j==1:continue
    g=B(a,y,b,y+1.5)
    name={(1,0,0):'渔具店',(1,1,1):'千禧年唱片店',(2,1,0):'松树洞',(2,2,1):'星月夜'}.get((i,j,south))
    if name:register(name,i,g,(a+b)/2,y if south else y+1.5)
    mass(f+(name or '周边商铺'),g,z,z+1.56,'white' if name else 'ivory','店',1)
  if i:continue
  for j,(a,b) in enumerate([(6.1,8.5),(9.36,11.72),(14.78,17.55),(18.43,20.4)]):
   for k,(x,u) in enumerate([(-26.05,-22.03),(-18.94,-14.93)]):
    if j==0 and k:a+=.52;u-=.36
    if j==1 and not k:x+=.38;u-=.51;a-=.32
    if j==2 and k:x+=.24;u-=.56;b-=.42
    if j==3 and not k:u-=.81;a+=.13
    name={(0,0):'花店',(1,1):'水果店',(2,0):'蔬菜店',(3,1):'肉店'}.get((j,k))
    g=B(x,a,u,b);n=f+(name or '摊岛 %02d'%(j*2+k))
    if name:register(name,0,g,x if k else u,(a+b)/2)
    solid(n,g,z,z+.42,'ivory')
    rim(n,bank(g,-.05),z+.42,.08,.22,'white')
    for xx in (x+.22,u-.22):
     for yy in (a+.24,b-.24):disk(n,xx,yy,.052,z,1.17)
    for l in range(3):
     solid(n,Box(x+.79+l*1.2,(a+b)/2,.98,1.14),z+.42,z+.58,'tree' if (j+k+l)%2 else 'shade')
    if j==1+k:
     for xx in (x+.44,u-.44):
      solid(n,Box(xx,(a+b)/2,.47,b-a-.24),z+.48,z+.81,'ivory')
    if j!=1+k:
     rise=.33 if name else .19
     pitched(n,(x+u)/2,(a+b)/2,u-x+.12,b-a+.08,z+1.14,rise)
     if name=='花店':
      for l in range(5):pitched(n,x+.23+.88*l,(a+b)/2,.24,b-a+.1,z+1.165,rise)
     solid(n,bank(g,.06),z+1.06,z+1.15,'glass2')
 n=R+'超市独立楼/超市屋顶'
 solid(n,store,6.32,6.48,'roof');rim(n,store,6.48,.22,.15,'white')
 for x in (-36.4,-34.8,-33.2,-31.6):
  solid(n,Box(x,15.4,.78,11),6.48,6.64,'glass2')
 for x in [-36,-33.6]:
  solid(n,Box(x,5.7,1.94,2.54),6.48,6.94,'ivory')
  for y in [5.18,6.24]:disk(n,x,y,.44,6.94,.07,'smoke')
 front(R+'超市独立楼/首层超市',-33.2,23.51,3.4,'S',1.8)
 n=R+'超市独立楼/超市分隔墙'
 solid(n,B(-29.17,3,-28.98,23.5),.24,6.84,'ivory')
 solid(n,B(-29.25,2.97,-28.90,23.53),6.84,7.02,'white')
 for j in range(8):
  solid(n,Box(-28.91,3.38+j*2.80,.16,.29),.28,6.84,'white')
 solid(n,B(-29.23,23.47,-28.86,23.76),.2,7.01,'white')
 n=R+'屋盖/中央钢架天棚'
 # Extruded pentagonal gable profiles, ridge running north-south.
 def profile(pts,a,b,m):
  k=len(pts)
  mesh(n,m,[(x,y,z) for y in (a,b) for x,z in pts],[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)])
 def slope(x1,z1,x2,z2,a,b,t,m):
  profile([(x1,z1),(x2,z2),(x2,z2+t),(x1,z1+t)],a,b,m)
 for side in [-1,1]:
  def X(r):return -20.5+side*r
  for l,r,h,k,m in [(0,1.1,9.74,9.32,'glass2'),(1.1,3.15,9.32,8.54,'white'),(3.15,4.54,8.54,8.01,'glass2'),(4.54,5,8.01,7.84,'white'),(4.8,8.62,7.18,6.38,'roof')]:
   slope(X(l),h,X(r),k,2.84,23.66,.12,m)
  solid(n,Box(X(4.88),13.25,.12,20.6),6.2,7.89,'glass')
  for j in range(11):
   y=2.86+j*2.063
   slope(X(0),9.84,X(5),7.94,y,y+.14,.12,'ivory')
   slope(X(4.8),7.29,X(8.62),6.49,y,y+.14,.09,'white')
   solid(n,Box(X(4.88),y,.18,.17),6.31,7.95,'white')
 for y in (3,23.5):
  profile([(-25.38,6.21),(-15.62,6.21),(-15.62,7.84),(-20.5,9.74),(-25.38,7.84)],y-.048,y+.048,'glass')
  for j in range(-6,7):
   solid(n,Box(-20.5+j*.754,y,.09,.19),6.26,9.75-abs(j)*.285)
  for i in range(3):
   f=floor(i)+'入口中廊';z=.36+2*i
   for x in [-24.9,-16.1]:
    solid(f,Box(x,y,.86,.75),z,z+2.01)
   if i:solid(f,Box(-20.5,y,7.93,.22),z,z+1.84,'glass')
   for j in [-3,-2,2,3,0] if i else [-3,-2,2,3]:
    solid(f,Box(-20.5+j,y,.15,.41),z,z+2)
   solid(f,Box(-20.5,y,9.7,.62),z+1.83,z+2)
  for x in [-24.9,-16.1]:
   solid(n,Box(x,y,1.02,.93),6.34,8.34)
   pitched(n,x,y,1.19,1.21,8.34,.77,pi/2)
  front(R+'一层/主门',-20.5,y,3.7,'N' if y==3 else 'S',1.94)
 front(R+'一层/东门',-12,13.25,3.3,'E',1.97)
 for j,(a,b,d,e) in enumerate([(-9.7,3.1,-2.6,10.61),(-9.7,16.12,-2.6,23.36),(-38,26.5,-28,34.8),(-26.9,28,-22.9,34.8),(-18.1,28,-14.2,34.8)]):
  u=B(a,b,d,e);n='03 步行街/骑楼 '+str(j)
  mass(n,bank(u,-.68),.2,1.9,'ivory','店',1)
  solid(n,u,1.9,2.06)
  mass(n,bank(u,-.22),2.06,3.16,'white','带窗',1)
  for xx in (a+.25,d-.25):
   for l in range(4):disk(n,xx,b+.3+(e-b-.6)*l/3,.11,.2,1.7)
  rim(n,bank(u,-.22),3.16,.16,.14)
  solid(n,bank(u,-1.19),3.16,3.3,'glass2')
 for x in [-22.17,-18.83]:
  for y in [26.2,29.85,33.5]:tree(x,y,.8,.22)
 for x in [-9.27,-6.43,-3.6]:
  for y in [11.36,15.34]:tree(x,y,.68,.22)
 (HERE/'tenants.json').write_text(json.dumps(tenants,ensure_ascii=False),'utf8')

def shops():
 sync('shops',B(-47,-4.62,41.5,43.2))
 streetfloor(q.corridor(-.20),q.public,q.land)
 surface('01 街道/苏活步行街',q.axes['211'].buffer(2.22,cap_style='flat')&B(-3,2.18,3,35.02),.226,'walk')
 surface('02 苏活市场/地台',q.market,.207,'pave')
 for i,g in enumerate(q.grey):
  if not g.intersects(clip):continue
  x,y=sxy(g.centroid)
  if min((g&clip).bounds[2]-(g&clip).bounds[0],(g&clip).bounds[3]-(g&clip).bounds[1])<1.8:continue
  height=[4.76,5.94,2.44,2.44,3.57,3.57][i%6]
  if y>36 or y<0 or x<-42 or x>34:height=.15+1.16*([2,2,3,2,2,3] if y>36 else [4,5,5,6,5,4])[i%6]
  building('06 周边/街屋 %02d'%i,bank(g,-.065),height,mat='mid' if y>36 or y<0 else 'ivory',glass=i%2==0)
 for j in ['第十二街','苏河大道','街心路']:
  dotted('01 街道/车道线',q.axes[j],1.23,1.06,.102,.024,union([g.buffer(q.half[n]+1.56)for n,g in q.axes.items()if n!=j]))
 hall17()
 for name,(g,p,side,state,tx,sz) in q.facades.items():
  if name in q.suites or name=='新天地家具城':continue
  if q.sections[name]==q.hall:continue
  n='03 步行街/'+name
  h={'帽子披萨':3.64,'“猎人”麦芽酒馆':4.8,'熊猫大厨辣椒炒肉':3.65}.get(name,2.48)
  building(n,bank(g,-.047),h,step=True,glass=True)
  front(n,*p,2.25,side,1.06)
 for x in (-8.86,-6.59,-4.32):
  disk('03 步行街/外摆',x,29.01,.57,.16,.44,'white')
  for y in (28.12,29.9):solid('03 步行街/外摆',Box(x,y,.49,.48),.16,.32,'ivory')
 landscape('shops')
 n='04 新天地/西馆 · 新天地家具城'
 for name,g in [('西馆',q.furn),('北馆',q.northmall),('南馆',q.southmall)]:
  n='04 新天地/'+name+(' · 新天地家具城' if name=='西馆' else ' · 新天地购物中心')
  solid(n,g,.15,.46,'ivory')
  rim(n,g,.46,.21,.18,'white')
  solid(n,bank(g,-.19),.46,.498,'shade')
  if name=='西馆':
   building(n,bank(g,-.04),5.86,.45,'white',step=True,glass=False)
   for y in (8.48,18.44):
    b=q.soft(Box(12.64,y,4.4,1.58),.59)
    solid(n,b,5.89,6.2,'glass2');rim(n,b,6.2,.09,.115)
    for i in [-1,0,1]:solid(n,Box(12.64+i*1.1,y,.101,1.51),6.2,6.28)
   front(n,16.2,14.65,2.0,'E',1.53)
 h=2.46
 for i,(g,side) in enumerate(q.mall_grey):
  n='04 新天地/'+('北馆'if g.centroid.y<22 else '南馆')+'/铺面 %02d'%(i+1)
  building(n,bank(g,-.043),h,.49,mat='ivory',roof=False)
 for name,(g,side,_) in q.suites.items():
  n='04 新天地/'+('北馆'if g.centroid.y<22 else '南馆')+'/'+name
  building(n,bank(g,-.04),2.8,.49,'white',glass=False)
  x,y=q.doors[name];front(n,x,y,1.7,side,1.45)
 for g in [q.northmall,q.southmall]:
  n='04 新天地/外廊'
  gates=union([Box(x,y,w,h)for x,y,w,h in [(21.91,34.85,2.26,1.64),(18.2,14.65,1.65,1.99),(24.96,21.76,2.85,1.78),(17.64,25.42,2.82,1.82)]])
  wall=g-bank(g,-.31)
  mass(n,wall-gates,.49,2.56,'white','幕墙',1);solid(n,wall,2.54,2.79,'ivory')
  solid(n,bank(wall&gates,.41),2.56,2.79,'white')
  solid(n,(bank(g,-.04)-bank(g,-.32)),2.77,2.854,'white')
 n='04 新天地/北馆/中央采光庭'
 u=q.soft(Box(24.96,12.99,2.62,5.6),1.28)
 solid(n,u,.49,1.28,'glass2');rim(n,u,1.28,.105,.121)
 for y in (11.6,12.99,14.38):solid(n,Box(24.96,y,2.49,.09),1.28,1.37)
 n='04 新天地/三馆连廊'
 for y in [6.21,8.32,10.43,12.54,16.76,18.87]:solid(n,B(16.16,y,18.24,y+.103),2.25,2.43)
 for y in [7.3,11.2,18.36]:
  for x in [16.39,18.01]:disk(n,x,y,.10,.15,2.11)
 solid(n,B(16.16,6.2,18.24,18.97),2.19,2.25,'glass2')
 for x,y in [(17.64,25.42),(24.96,21.76),(21.91,34.85)]:
  for i in [1,2,3]:
   Y=y+(.24*i if y>30 or y<23 else -.24*i)
   solid(n,Box(x,Y,2.7+.12*i,.25),.13,.49-.08*i,'ivory')
 for j,(g,w0) in enumerate([(q.northmall,2.42),(q.southmall,1.53)]):
  n='04 新天地/'+('北馆'if j==0 else '南馆')+'/上层回廊'
  edge=bank(g,-.14)-bank(g,-w0)
  mass(n,edge,2.77,4.35 if j==0 else 3.79,'ivory','带窗',1)
  z=4.35 if j==0 else 3.79
  solid(n,edge,z,z+.13,'white')
  rim(n,bank(g,-.14),z+.13,.105,.12,'roof')
 storefile()
def campus():
 sync('campus',B(-30,-19.9,158.5,111.5))
 R=c.northside.R
 roads2=[(R('国会西街'),4.65),(R('学院南街')&B(60,20.5,110,112),4.65),(R('大学北街'),5.95),(R('图书馆路'),4.65),(R('市府路'),6.45)]
 roads2.extend([(R(n),2.96)for n in ['118','120','122','148','159']])
 curb=union([l.buffer(((w-1.0)*.80)/2,cap_style='flat')for l,w in roads2])
 edge=union([l.buffer(w/2,cap_style='flat')for l,w in roads2])
 streetfloor(curb,edge,clip-edge)
 for j,(x0,x1) in enumerate([(-30,-16),(-15,-5),(1.2,14.8),(15,25.8),(26,38),(42,55),(55.2,68),(68.2,81),(81.2,90)]):
  lot=B(x0,101.2,x1,111.45)-edge
  building('06 街景/图书馆路 %02d'%j,lot,[3.64,4.8,3.64,2.48,2.48,3.64,4.8,3.64,4.8][j],mat='mid')
 for l,w in roads2[:5]:dotted('01 街道/车道线',l,1.18,.93,.1,.022,union([u.buffer(v/2+1.68)for u,v in roads2 if not u.equals(l)]))
 solid('02 柏林大学/校园基座',c.campus_bounds,.149,.21,'grass')
 gaps=union([B(14,29.6,25,32),B(45,53,48,57),B(68.9,76.8,71,79.92),B(18,93,21,95)])
 stripe('02 柏林大学/边界',c.campus_bounds.exterior-gaps,.28,.20,'ivory',.59)
 solid('02 柏林大学/校门广场',sh.Polygon([(10,27.25),(29,25.9),(25.2,31.25),(13.8,31.25)]),.16,.235,'pave')
 for x in [12.53,23.36]:
  n='02 柏林大学/北门'
  rect3(n,x,30.35,x+3.11,31.61,.22,1.79)
  rect3(n,x-.10,30.17,x+3.21,31.72,2.01,.24)
  for a in [x+.2,x+2.9]:rect3(n,a,30.19,a+.16,31.62,2.22,.75)
 rect3(n,12.15,30.32,26.87,31.28,2.78,.42)
 rect3(n,12.0,30.19,27.02,31.41,3.17,.19)
 rect3('02 柏林大学/林荫路',18.79,31.25,20.21,94.30,.21,.032,'pave')
 rect3('02 柏林大学/开放广场',3.87,50.19,46.98,59.83,.214,.036,'slab')
 rect3('02 柏林大学/横轴',17.45,53.68,67.12,56.44,.24,.024,'pave')
 solid('02 柏林大学/学院门廊',B(24.5,37.36,30.86,44.50),.212,.07+.21,'pave')
 landscape('campus')
 n='02 柏林大学/学院广场'
 for x in [10.2,34.4]:
  disk(n,x,55,4.53,.25,.034,'walkway',40)
  for i in range(3):
   r=3.83-i*.52
   solid(n,(P(x,55).buffer(r)-P(x,55).buffer(r-.49))-(Box(x,55,10,2.92)|Box(x,55,1.08,10)),.284,.62-.108*i,'ivory')
  if x<20:
   disk(n,x,55,1.6,.28,.22,'grass');tree(x,55,1.94,.48)
  else:disk(n,x,55,1.94,.28,.06,'sport',32)
 for x in [16.52,22.45]:
  n='02 柏林大学/钟廊'
  solid(n,Box(x,32.32,1.33,2.85),.24,5.32)
  solid(n,Box(x,32.32,1.13,2.64),5.32,6.35,'glass')
  solid(n,Box(x,32.32,1.44,2.98),6.35,6.64)
  for y in [31.3,32.28,33.26]:solid(n,Box(x,y,1.32,.13),5.31,6.36)
  for y in [36,39.18,42.36,45.54,48.72]:disk(n,x,y,.17,.21,2.58)
  solid(n,Box(x,41.55,1.84,16.11),2.7,2.89)
  solid(n,Box(x,41.55,.74,15.34),2.89,2.96,'glass2')

 for n,g in c.geometry():
  if n in ['斯普利工业大学','哈特公学']:
   nn='05 友校/'+n
   height=5.95 if n=='斯普利工业大学'else 4.8
   if n=='哈特公学':
    g=g-B(101,69,117,76)-B(124,69,140,76)-B(102,98,139,104)
    for x1 in [101,124]:solid(nn,B(x1,69,x1+16,76),.15,.22,'park')
    solid(nn,B(102,98,139,104),.15,.22,'park')
   else:
    g=g-B(93.5,-.7,104,8.62)-B(65.8,-.7,74,8.62)
    solid(nn,B(93.5,-.7,104,8.62)|B(65.8,-.7,74,8.62),.15,.22,'park')
   building(nn,g,height,mat='ivory',glass=False)
   if n=='斯普利工业大学':
    mass(nn,B(60,-14.7,103,-2.7)-B(72,-11,91,-2.65),height,height+4.64,'white','带窗',4)
    solid(nn,B(64,-13.2,94,-10.6),height+4.64,height+5.21,'ivory')
    for x in [63.4,79.5,95.6]:
     solid(nn,Box(x,3.3,10.55,10.3)&g,height+.04,height+.16,'mid')
    rect3(nn,70,12.9,88,15.18,1.3,.35)
   else:
    mass(nn,B(101,80,140,94),height,height+2.32,'ivory','窗',2)
    pitched(nn,120.5,87,39,14,height+2.32,2.38)
    for y in [65,106]:
     solid(nn,B(105,y,141,y+1.4),height+.04,height+.21,'mid')
    rect3(nn,114.3,59.6,130.7,61.14,1.26,.30)
  elif n=='仓库':building('02 柏林大学/仓库',g,2.26)
  else:building('06 街景/住宅',g,rng.choice([4.8,5.96,7.12,8.28]),mat='mid',glass=False)
 for n,h in [('行政楼',5.18),('教学楼',7.18),('活动中心',3.68),('日巴克咖啡',1.97),('食堂',3.25)]:
  name='02 柏林大学/'+n;g=c.toplan(n)
  building(name,g,h,.21,glass=n not in ['食堂','教学楼'],step=True)
  x,y=entrances[n];front(name,x-1041,y-790,2.52,'E' if n in ['行政楼','教学楼','活动中心'] else 'N',1.43)
  if n=='教学楼':
   mass(name,B(24.5,32.82,30.73,48.55),h,h+2.32,'white','带窗',2)
   solid(name,B(24.1,32.46,31.1,48.85),h+2.32,h+2.64)
   for x in [25.3,27.16,29.02,30.88,32.74,34.6,36.46,38.32,40.18,42.04,43.48]:
    solid(name,Box(x,48.95,.22,1.13),.22,h)
   solid(name,B(24.32,48.45,44,49.73),h,h+.19)
   for b in [34.2,45.8]:rect3(name,31.6,b,42.52,b+1.03,h+.04,.21,'glass2')
  if n=='活动中心':
   solid(name,Box(9.2,70.25,7.31,9.6)-Box(9.2,70.25,5.63,7.52),h+.06,h+1.14,'ivory')
   solid(name,Box(9.2,70.25,5.63,7.52),h+.06,h+.45,'grass')
  if n=='食堂':
   for x in [27,31.72,36.44]:rect3(name,x,66.52,x+2.46,73.88,h+.04,.14,'glass2')
 for n,g,h in [('礼堂',B(24.5,81.12,41.1,90.92),6.12),('排练厅',B(43,79.66,54.7,83.96),3.85),('琴房',B(43,87.36,54.7,91.66),2.91)]:
  name='02 柏林大学/大学艺术中心/'+n
  if n=='礼堂':
   apron=B(23.85,79.55,41.6,91.74)
   solid(name,apron,.21,1.19,'mid')
   solid(name,bank(apron,.12),1.19,1.41)
   cut=P(34.67,85.76).buffer(5.34,quad_segs=20)
   solid(name,B(25.82,81.63,39.78,89.48)-cut,1.41,4.05,'glass')
   solid(name,B(26.4,81.19,39.11,89.8)-cut,2.26,4.09,'ivory')
   for j in range(12):
    x=24.73+1.446*j
    if x<31.5 or x>37.8:
     solid(name,Box(x,90.33,.23,1.86),1.41,4.09)
     if j not in [2,3,7,8]:solid(name,Box(x+.55,90.88,.78,.22),1.47,4.04,'ivory')
   for x in [24.66,40.64]:
    for y in [81.75,84.5,88.95]:solid(name,Box(x,y,.31,.38),1.41,4.09)
   for i in range(2):solid(name,Box(32.76,86.05,17.21-i*.54,10.38-i*.55)-cut,4.04+i*.166,4.206+i*.166)
   drum=name+' · 圆形观众厅'
   disk(drum,34.67,85.76,5.34,1.41,2.98,'ivory',80)
   disk(drum,34.67,85.76,5.35,4.39,.21,'glass',80)
   disk(drum,34.67,85.76,5.44,4.6,.25,'white',80)
   rim(drum,P(34.67,85.76).buffer(5.35,quad_segs=20),4.85,.085,.105,'white')
   disk(drum,34.67,85.76,5.12,4.85,.027,'roof',80)
   office='02 柏林大学/大学艺术中心/CAC 办公楼'
   solid(office,B(25.13,81.62,28.24,90.21),4.37,4.62,'glass')
   mass(office,B(24.91,81.39,28.57,90.44),4.62,5.88,'white','带窗',1)
   solid(office,B(24.76,81.24,28.72,90.59),5.88,6.05)
   rim(office,B(24.82,81.3,28.66,90.53),6.05,.08,.086,'ivory')
   for i in range(7):solid(name,Box(23.74-i*.34,87.86,.351,3.61),.21,1.41-(i+1)*.15,'ivory')
   # Sloped approach along the northern edge of the raised square
   ramp='02 柏林大学/大学艺术中心/坡道'
   mesh(ramp,'white',[(x,y,z)for x,z in [(24.06,.23),(37.46,.23),(37.46,1.41),(24.06,.32)] for y in [77.75,79.66]],[(0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,1,0),(0,2,4,6),(1,7,5,3)])
   solid(ramp,B(37.46,77.75,41.56,79.75),.21,1.41)
   for y in [81.6,89.6]:
    solid('02 柏林大学/大学艺术中心/连廊',Box(42.1,y,2.52,1.58),1.41,1.66,'ivory')
    solid('02 柏林大学/大学艺术中心/连廊',Box(42.1,y,2.52,1.58),2.97,3.19)
  else:
   building(name,g,h,.21,glass=False)
   for y in [g.bounds[1]+1.1,g.bounds[3]-1.23]:
    solid(name,Box(48.85,y,9.56,.62),h+.045,h+.16,'glass2')

 for n,g,h in [('市立图书馆 · 主馆',c.lib,7.69),('市立图书馆 · 南馆',c.south_lib,4.57)]:
  name='03 三校共享区/'+n
  if h>5:
   g=g.buffer(-.5).buffer(.5,quad_segs=2)
   eye=B(59.2,35.68,70.9,42.52)
   core=g-eye
   solid(name,g,.17,.77,'ivory')
   solid(name,bank(g,-1.21)-eye,.77,2.16,'glass')
   for j in range(3):
    v=2.16+j*2
    shape=bank(g,-.16*j)-eye
    solid(name,bank(shape,.13),v,v+.34)
    solid(name,bank(shape,-.52),v+.34,v+2,'glass2')
    for i in range(22):
     for y in [30.17+.16*j,48.03-.16*j]:
      solid(name,Box(54.8+i*.98,y,.155,.84)&shape,v+.34,v+2)
   solid(name,bank(g,.13)-eye,8.14,8.53)
   rim(name,eye,8.53,.38,.23)
   solid(name,bank(eye,-.28),.77,.9,'park')
   for x in (62.04,68.06):tree(x,39.1,2.54,.91)
   for j in [-1,1]:
    for i in range(4):
     solid(name,Box(65.05+9*j,33.4+i*3.86,3.54,1.35),8.53,8.7,'glass2')
   for j in range(5):rect3(name,60-j*.34,49.08+.39*j,70+j*.34,49.08+.39*(j+1),.155,.61-j*.12,'pave')
   rect3(name,59,47.9,71.1,51.58,2.24,.31)
  else:
   building(name,g,h,step=True)
   for y in (66.5,71.18,79.5,84.18):rect3(name,75.67,y,84.0,y+1.87,h+.32,.19,'glass2')
   front(name,73.25,78.13,3.05,'W',1.79)
 n='03 三校共享区/大学城体育馆'
 building(n,c.gym,5.16,step=True,glass=False)
 for x in [95.29,97.28,99.27,141.85,143.84,145.83]:
  rect3(n,x,44.83,x+.74,55.07,5.2,.23,'glass2')
 rect3(n,101.4,44.8,140.1,55.12,5.2,.81)
 for i in range(9):
  y=45.41+i*1.02;rect3(n,101.39,y,140.11,y+.095,6.01,.063,'ivory')
 front(n,120.7,55.68,9.4,'S',1.52)
 n='03 三校共享区/田径场'
 solid(n,c.track,.155,.28,'glass')
 for j in range(5):rim(n,bank(c.track,-.22-j*.324),.28,.02,.066,'paint')
 court(n,B(97.14,28.07,114.46,38.15),z=.3)
 for j in range(3):rect3(n,98,41.18+j*.43,113.6,41.59+j*.43,.17,.33+j*.25,'ivory')
 for g in c.courts:court('03 三校共享区/露天球场',g)
 for (i,row,col),(shop,cell)in c.bays.items():
  if shop:continue
  building('04 商业街/街铺',bank(c.frontage_geom(i,cell),-.045),1.62,roof=False,mat='mid')
 for n in ['822便利店','文印店','旧天堂书店','庭院餐厅']:
  name='04 商业街/'+n
  building(name,bank(c.toplan(n),-.04),2.91 if n=='庭院餐厅' else 1.98,glass=n=='庭院餐厅')
  x,y=entrances[n];front(name,x-1041,y-790,2.22,'S')
 for j,g in enumerate([c.west,c.east]):
  n='04 商业街/小吃街 '+str(j+1)
  building(n,g,2.54,step=False,glass=False)
  a,b,d,e=g.bounds
  for i in range(7):
   y=b+.1+i*(e-b)/7
   solid(n,Box((a if j else d),y+1.03,1.05,1.79),1.1,1.32,'ivory')
  for x in [a+1,d-2.34]:
   rect3(n,x,b+1,x+1.24,e-1,2.59,.22,'glass2')
 for x in [56.36,59.2]:
  for y in [66.48,69.97,73.46]:disk('02 柏林大学/外摆',x,y,.84,.21,.61)
 storefile()
def glazing(name,foot,base,top,kind='窗',rows=None):
 # Model-level elevation marks on the outside face. Tangent follows the building edge.
 city=key=='city'
 if top-base<(.35 if not city else 2.2):return
 for part in parts(foot):
  part=sh.orient_polygons(part,exterior_cw=False)
  for ring0 in [part.exterior,*part.interiors]:
   for (x,y),(x1,y1) in zip(ring0.coords,list(ring0.coords)[1:]):
    length=math.hypot(x1-x,y1-y)
    if length<(6 if city else 1.28):continue
    if not city and length<1.32:continue
    dx,dy=(x1-x)/length,(y1-y)/length
    line=kind in ('幕墙','带窗','厂','店','塔')
    margin=(.9 if city else .19) if line else (.95 if city else .28)
    cols=max(1,round((length-2*margin)/((44 if line else 7.2) if city else (3.5 if line else 1.55))))
    unit=(length-2*margin)/cols
    nr=rows or max(1,round((top-base)/(10 if city else 1.16)))
    pitch=(top-base)/nr
    for i in range(nr):
     for j in range(cols):
      width=unit*({'幕墙':.955,'带窗':.9,'厂':.87,'塔':.94,'店':.95,'窗':.57}.get(kind,.6))
      h=pitch*({'幕墙':.80,'带窗':.48,'店':.77,'塔':.24,'厂':.34}.get(kind,.46))
      if city:h=min(h,2.3)
      u=margin+unit*(j+.5)-width/2
      v=base+pitch*(i+(.64 if kind=='厂' else .52))-h/2
      st=.076 if city else .024
      a=x+dx*u+dy*st;b=y+dy*u-dx*st
      c=a+dx*width;d=b+dy*width
      mesh(name,('silk'if city else 'tint' if kind not in ('幕墙','店') else 'smoke'),[(a,b,v),(c,d,v),(c,d,v+h),(a,b,v+h)],[(3,2,1,0)])
def mass(n,g,z,h,mat='white',kind='窗',rows=None):
 solid(n,g,z,h,mat)
 glazing(n,g,z,h,kind,rows)
def pitched(n,x,y,w,d,z,h,ang=0):
 pts=[(-w/2,-d/2,0),(-w/2,d/2,0),(w/2,d/2,0),(w/2,-d/2,0),(-w/2,0,h),(w/2,0,h)]
 c,s=math.cos(ang),math.sin(ang)
 mesh(n,'roof',[(x+u*c-v*s,y+u*s+v*c,z+a)for u,v,a in pts],[(3,2,1,0),(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)])
def tower(n,g,floors):
 x,y=sxy(g.centroid)
 a,b,d,e=g.bounds
 h=4.9+min(12,floors)*3.55+min(18,max(0,floors-12))*2.75+max(0,floors-30)*1.94
 mass(n,g,4.8,14.6,'ivory','带窗',1)
 p=scale(g,.67,.68,origin=(x,y))&g
 mass(n,p,14.6,h*.80,'white','塔',max(1,round((h*.8-14.6)/10)))
 k=scale(p,.84,.81,origin=(x,y))&p
 mass(n,k,h*.80,h,'white','塔',max(1,round(h*.20/10)))
 solid(n,scale(k,.54,.67,origin=(x,y)),h,h+max(2,h*.047),'roof')
 if floors>=60:
  for sign in [-1,1]:solid(n,Box(x+sign*(d-a)*.215,y,1.6,(e-b)*.42)&p,14,h+4,'white')
  disk(n,x,y,1.02,h,20,'ivory',8)
def proto(n,cx,cy,w,d,angle,typ,floors,g):
 def cut(x,y,b,l):
  return rotate(Box(cx+x,cy+y,b,l),angle,origin=(cx,cy))
 def plan(x,y,b,l):return cut(x,y,b,l)&g
 n+=f'/{typ} · {floors:02d}F · {cx:.0f}-{cy:.0f}'
 h=4.9+3.48*floors

 if typ=='E 塔楼裙房':tower(n,g,floors)
 elif typ=='A 坡顶街屋':
  mass(n,g,4.82,h,'ivory','窗',1 if floors<=3 else 2)
  # Ridge follows the long axis. Both slopes clip at the actual parcel edge.
  a=math.radians(angle);sx,sy=-math.sin(a),math.cos(a)
  for sign in [1,-1]:
   face=plan(0,sign*d*.49,3*w,.98*d)
   for patch in parts(face):
    patch=sh.orient_polygons(patch,exterior_cw=True)
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(patch)):
     pts=list(tri.exterior.coords)[:-1]
     if tri.exterior.is_ccw:pts.reverse()
     mesh(n,'roof',[(x1,y1,h+max(.02,min(7,d*.28)-abs(sx*(x1-cx)+sy*(y1-cy))*.56))for x1,y1 in pts],[(0,1,2)])
    for (x1,y1),(x2,y2) in zip(patch.exterior.coords,list(patch.exterior.coords)[1:]):
     if abs((x1-cx)*sx+(y1-cy)*sy)<.01 and abs((x2-cx)*sx+(y2-cy)*sy)<.01:continue
     zz=lambda X,Y:h+max(.02,min(7,d*.28)-abs(sx*(X-cx)+sy*(Y-cy))*.56)
     mesh(n,'ivory',[(x1,y1,h),(x2,y2,h),(x2,y2,zz(x2,y2)),(x1,y1,zz(x1,y1))],[(0,1,2,3)])
 elif typ=='B 内院住宅':
  rim0=min(w,d)*.204
  patio=g-bank(g,-min(9,rim0))
  # One opening from a side street, plus a lower garden wing.
  gate=cut(.04*w,.38*d,4.2,.49*d)
  wing=cut(0,-.44*d,1.55*w,.45*d)
  mass(n,patio-gate,4.82,9.18,'ivory','带窗',1)
  mass(n,patio,9.18,h-3.48,'white','带窗',max(1,(floors-2)//3))
  mass(n,patio-wing,h-3.48,h,'white','带窗',1)
  solid(n,plan(-w*.16,d*.414,w*.43,d*.15)&patio,h,h+3.1,'roof')
 elif typ=='C 板式住宅':
  edge=cut(.04*w,-.48*d,.33*w,.56*d)
  if d<17 or g.area<420:edge=cut(.41*w,-.41*d,.34*w,.38*d)
  upper=g-edge
  mass(n,g,4.82,9.7,'ivory','窗',1)
  mass(n,upper,9.7,h-3.47,'ivory','窗',max(1,(floors-2)//3))
  crown=upper-cut(.5*w,0,.54*w,1.55*d)
  mass(n,crown,h-3.47,h,'ivory','窗',1)
  solid(n,plan(-w*.24,.03*d,w*.20,d*.32)&crown,h,h+2.65,'roof')
 elif typ=='D 退台商住':
  mass(n,g,4.82,11.65,'ivory','店',1)
  # Keep the street facade and take the courts out of the rear.
  up=bank(g,-1.16)-cut(w*.34,-d*.38,w*.62,d*.71)
  if up.area<g.area*.37:up=g-cut(.40*w,.40*d,.4*w,.40*d)
  if up.area<g.area*.42:up=g
  mass(n,up,11.65,h-3.48,'white','带窗',max(1,(floors-3)//3))
  top=up-cut(-w*.45,0,w*.41,1.5*d)
  mass(n,top,h-3.48,h,'white','带窗',1)
  solid(n,plan(-w*.08,.1*d,w*.27,d*.24)&top,h,h+2.2,'roof')
 elif typ=='F 厂房':
  h=5.1+5.3*floors
  mass(n,g,4.8,h,'ivory','厂',1)
  if g.area>900:
   annex=plan(-.37*w,-.24*d,.24*w,.5*d)
   mass(n,annex,h,h+5.2,'white','带窗',1)
  for j in [-1,0,1]:
   solid(n,plan(0,j*.266*d,w*.79,d*.083),h,h+2,'silk')
 return n

def beam(n,p,q,r,mat='white',sides=7):
 from math import dist
 d=dist(p,q)
 if d<.0001:return
 a,b,c=[(q[j]-p[j])/d for j in range(3)]
 t=math.hypot(a,b)
 u=(-b/t,a/t,0) if t>.00001 else (1,0,0)
 v=(-c*u[1],c*u[0],a*u[1]-b*u[0])
 pts=[tuple(o[k]+r*(u[k]*cos(i*2*pi/sides)+v[k]*sin(i*2*pi/sides))for k in range(3))for o in (p,q)for i in range(sides)]
 mesh(n,mat,pts,[(j,(j+1)%sides,(j+1)%sides+sides,j+sides)for j in range(sides)]+[tuple(range(sides)),tuple(reversed(range(sides,sides*2)))])
def amusement(ground):
 R='04 地标/白鸥湾游乐园/'
 avenue=L([(2174,933),(2200,934),(2227,942),(2247,962),(2280,977),(2295,989)])
 plot=sh.Polygon([(2228,1008),(2256,919),(2294,890),(2312,847),(2330,818),(2390,835),(2390,1096),(2340,1116),(2297,1112),(2255,1047)])
 print('fair parcel',plot.distance(ground.boundary))
 solid(R+'游园绿地',plot,-.1,2.9,'park')
 solid(R+'园内草地',plot.buffer(-4),2.9,3.0,'grass')
 rim(R+'临河步道',plot,2.9,.4,3.2,'pave')
 stripe(R+'入口林道',avenue,7.3,1.13,'path',1.97)
 walk=L([(2281,976),(2296,989),(2309,1012),(2292,1027),(2253,1040),(2292,1027),(2311,1056),(2343,1074)])
 stripe(R+'园内步道',walk,6.4,2.91,'walkway',.38)
 n=R+'摩天轮'
 x,y=2259,1034
 disk(n,x,y,17.45,.12,3.42,'walkway',40)
 def loc(dx,dy,z):return x+.7071*(dx-dy),y+.7071*(dx+dy),z
 for s in (-1,1):
  for j in (-1,1):beam(n,loc(j*12,7.5*s,3.48),loc(0,3*s,38),1.24)
  for r in (27.35,29.3):
   def arc(a):return loc(r*cos(a),s*1.63,38+r*sin(a))
   for i in range(72):beam(n,arc(i*pi/36),arc((i+1)*pi/36),.44 if r>28 else .31)
 for i in range(24):
  a=i*pi/12;u=cos(a);v=sin(a)
  beam(n,loc(0,0,38),loc(27.4*u,0,38+27.4*v),.255)
  beam(n,loc(28.5*u,-2,38+28.5*v),loc(28.5*u,2,38+28.5*v),.46)
  xx,yy,zz=loc(29.2*u,0,38+29.2*v)
  disk(n,xx,yy,1.87,zz-3.21,1.3,'white',12)
  disk(n,xx,yy,1.78,zz-1.91,1.63,'glass',12)
  disk(n,xx,yy,1.94,zz-.28,.53,'white',12)
 beam(n,loc(0,-4,38),loc(0,4,38),3.18,'ivory',20)
 n=R+'过山车'
 def track(a,w=0):
  return (2337+(31+w)*cos(a),1001+(30+w)*sin(a)+8*sin(2*a),18.7+8.9*sin(2*a+.1)+5.37*cos(3*a+.3))
 for j in range(144):
  a=2*pi*j/144;b=2*pi*(j+1)/144
  for w in [-1.72,1.72]:beam(n,track(a,w),track(b,w),.66,'white')
  if j%2==0:beam(n,track(a,-1.82),track(a,1.82),.34,'ivory')
  if j%6==0:
   xx,yy,zz=track(a)
   for w in [-1.65,1.65]:beam(n,(xx+w*1.3,yy,3.15),track(a,w),.54,'ivory')
   disk(n,xx,yy,3.2,2.95,.49,'pave')
 stripe(n,L([track(i*pi/72)[:2]for i in range(145)]),4.6,2.91,'grass',.17)
 for j in range(5):
  xx,yy,zz=track(3.85+j*.096)
  disk(n,xx,yy,1.8,zz+.52,1.9,'glass2',8)
 n=R+'海盗船'
 x,y=2330,1061
 solid(n,Box(x,y,47,22),2.88,3.45,'court')
 for s in (-1,1):
  for j in (-1,1):beam(n,(x+j*14,y+s*9,3.45),(x,y+s*6.6,29.6),.98)
  for j in (-1,1):beam(n,(x+j*12,y+s*4,10),(x,y+s*5,29.5),.47)
 beam(n,(x,y-7.3,29.5),(x,y+7.3,29.5),1.6,'mid')
 for i in range(-9,10):
  t=abs(i/9)
  solid(n,Box(x+i*2.14,y,2.21,10-5*t**4),6+6*t**3,10+5*t**4,'white')
  solid(n,Box(x+i*2.14,y,2.23,10.5-5*t**4),9.42+5*t**4,10.27+5*t**4,'glass')
 for j in [-1,1]:
  xx=2291+9*j
  mass(R+'入口',Box(xx,981,7,8),3,11,'white','带窗',1)
 solid(R+'入口',Box(2291,981,27,5),11,12.84)
 disk(R+'喷泉广场',2293,1028,9.6,3.31,.51,'ivory',28)
 disk(R+'喷泉广场',2293,1028,8.24,3.82,.28,'water',28)
 for xx,yy in [(2244,1007),(2253,1001),(2260,991),(2267,989),(2273,1007),(2281,1006),(2299,1058),(2304,1069),(2311,1081),(2355,1080),(2362,1040),(2373,1031),(2365,1035)]:
  tree(xx,yy,3.24,3.28,False,R+'园内绿化')
 for x1,y1 in [(2153,946),(2165,956),(2183,968),(2200,970),(2212,980)]:
  solid('04 地标/渡轮码头',Box(x1,y1,17,6),.28,3.6,'ivory')
 solid('04 地标/渡轮码头',Box(2173,954,51,15),1.4,4,'pave')
 mass('04 地标/渡轮码头',Box(2178,952,35,11),4,12,'white','幕墙',1)
 for j in range(3):pitched('04 地标/渡轮码头',2166+j*12,952,12,12,12,3,pi/2)
 for j in (-1,1):
  g=rotate(Box(2167+13*j,982+8.4*j,4.4,34),32,origin='center')
  solid('04 地标/渡轮码头',g,-4.3,2,'ivory')
 for i in range(4,110,9):
  at=avenue.interpolate(i)
  for s in [-1,1]:tree(at.x,at.y+s*8,3.61,1.1,False,R+'入口林道')
 # The north gardens and the waterfront share a continuous pedestrian loop.
 n=R+'园内步道'
 for pts,w in [([(2285,974),(2296,956),(2331,946),(2342,924),(2332,889),(2349,867),(2365,888),(2374,918),(2374,946),(2368,965),(2341,957),(2331,946)],6.1), ([(2304,951),(2315,946),(2315,926),(2293,925),(2309,902),(2332,889)],4.3), ([(2293,925),(2316,925),(2342,924)],4.5), ([(2331,946),(2341,957),(2368,965),(2376,991),(2372,1032),(2343,1074),(2306,1086),(2270,1052)],4.6), ([(2370,946),(2378,967),(2376,991)],4.2)]:
  stripe(n,L(pts),w,2.92,'walkway',.41)
 n=R+'旋转木马';x,y=2314,912
 disk(n,x,y,14.7,3.12,1.17,'ivory',32)
 disk(n,x,y,2.7,4.2,10.1,'glass2')
 for j in range(12):
  a=j*pi/6;xx,yy=x+10.8*cos(a),y+10.8*sin(a)
  disk(n,xx,yy,.37,4.23,9.01,'white',8)
  solid(n,rotate(Box(xx,yy,1.99,3.6),j*30,origin=(xx,yy)),6.36,7.81)
 disk(n,x,y,14.57,12.46,1.41,'glass2',24)
 cone(n,x,y,15.4,13.86,7.7,'white',24,.08)
 for i in range(12):
  a=i*pi/6;beam(n,(x,y,21.85),(x+15.55*cos(a),y+15.55*sin(a),13.91),.23,'ivory')
 disk(n,x,y,.67,21.36,3.16)
 n=R+'高空飞椅';x,y=2356,943
 disk(n,x,y,15.8,3.13,.58,'pave',32)
 disk(n,x,y,2.37,3.67,21.28,'white',12)
 for i in range(14):
  a=2*i*pi/14
  xx,yy=x+14.37*cos(a),y+14.37*sin(a)
  beam(n,(x+9*cos(a),y+9*sin(a),24.1),(xx,yy,13.59),.19)
  solid(n,rotate(Box(xx,yy,2.11,2.43),a*180/pi,origin=(xx,yy)),12.28,13.85,'ivory')
 disk(n,x,y,10.2,23.98,1.65,'white',28)
 cone(n,x,y,10.2,25.63,2.85,'glass2',28,.38)
 n=R+'观景塔';x,y=2368,869
 disk(n,x,y,10.83,2.97,1.24,'walkway',24)
 for j in range(4):
  a=j*pi/2
  beam(n,(x+6.2*cos(a),y+6.2*sin(a),4),(x+1.6*cos(a),y+1.6*sin(a),38),1.17)
 disk(n,x,y,2.16,3.99,48.42,'white')
 cone(n,x,y,4.23,37.12,4.13,'white',28,2.26)
 disk(n,x,y,9.62,41.25,3.81,'glass',28)
 disk(n,x,y,10.43,45.06,1.53,'white',32)
 disk(n,x,y,7.43,46.59,1.03,'white',32)
 n=R+'碰碰车';x,y=2298,940
 mass(n,Box(x,y,26,15),3.31,10.52,'ivory','幕墙',1)
 for i in range(3):pitched(n,x+8.8*(i-1),y,16,8.8,10.52,3,pi/2)
 n=R+'激流勇进'
 pts=[(2341,854),(2352,857),(2353,874),(2345,892),(2353,909),(2364,911),(2366,899),(2359,893),(2364,884),(2378,892),(2379,911),(2369,919),(2347,918),(2335,895),(2337,878),(2326,877),(2329,864),(2341,854)]
 path0=L(pts);bank0=path0.buffer(4.31,quad_segs=5)
 solid(n,bank0,3.2,4.74,'ivory');solid(n,path0.buffer(3.27),4.74,4.86,'water')
 def chute(i,u,h=0):
  t=i/28
  return (2341+6*sin(t*pi)+u,854+64*t,4.91+14.9*sin(t*pi)**2+h)
 for i in range(28):
  for lo,hi,d,mt in [(-3.75,-2.92,.57,'white'),(-2.92,2.92,0,'water'),(2.92,3.75,.57,'white')]:
   mesh(n,mt,[chute(j,u,t)for t in [-1.15,d]for j,u in [(i,lo),(i,hi),(i+1,hi),(i+1,lo)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
  if i%4==0:
   a,b,z=chute(i,0)
   disk(n,a,b,.92,3.01,z-3.95,'ivory',8)
 for j in [13,16]:
  a,b,z=chute(j,0)
  solid(n,Box(a,b,4.1,5.24),z+.05,z+1.43,'glass')
  for u in (-1,1):solid(n,Box(a,b+u,3.64,.56),z+1.43,z+1.93)
 n=R+'巡游剧场';x,y=2275,958
 disk(n,x,y,12.49,2.95,7.83,'ivory',16)
 disk(n,x,y,13.5,10.78,.87,'glass2',16)
 cone(n,x,y,13.86,11.65,9.35,'white',16,.08)
 for i in range(8):
  a=i*pi/4
  beam(n,(x,y,21),(x+13.84*cos(a),y+13.84*sin(a),11.93),.34,'ivory')
 for x,y in [(2331,840),(2340,840),(2349,840),(2357,840),(2374,842),(2381,856),(2383,867),(2385,921),(2323,942),(2331,937),(2317,952),(2271,915),(2269,927),(2276,934),(2295,897),(2312,884),(2321,887),(2320,890),(2291,908),(2257,972),(2246,996),(2302,1067),(2317,1082)]:
  if plot.buffer(-5).contains(P(x,y)):tree(x,y,3.6,3.26,False,R+'北园林荫')


 # The low street frontage frames the rides without closing off the river.
 def booth(name,x,y,w,d,floors=1,gable=False):
  n=R+name;g=Box(x,y,w,d)
  solid(n,g.buffer(1.22,join_style=2),2.99,3.47,'pave')
  mass(n,g,3.47,8.56,'ivory','幕墙',1)
  solid(n,Box(x,y+.57,w+1.42,d+2.48),8.49,8.99,'white')
  for j in [-1,1]:disk(n,x+j*(w/2-.6),y+d/2+1.36,.22,3.47,5.1,'white',8)
  if floors==2:
   mass(n,Box(x,y-.8,w-1,d-1.4),8.99,13.55,'white','带窗',1)
   solid(n,Box(x,y-.8,w+.1,d-.35),13.55,14.05,'white')
  if gable:pitched(n,x,y-.7*(floors-1),w+.4,d+.4,14.05 if floors==2 else 8.99,2.65)
  elif floors==2:solid(n,Box(x,y-1,w*.59,d*.48),14.05,14.36,'glass2')
 booth('园区餐厅',2319,962,24,11,2,True)
 booth('餐厅侧翼',2336,962,9,11)
 booth('游客服务中心',2260,979,16,10,2)
 booth('售票亭',2274,985,8,6,1,True)
 booth('纪念品店',2288,1003,11,8,1,True)
 booth('摄影屋',2259,1011,10,7)
 booth('船屋小吃',2360,1069,10,15,1,True)
 booth('滨河茶座',2343,1095,20,11,2)
 booth('洗手间',2367,1090,11,9)
 booth('北园饼屋',2282,924,13,8,1,True)
 booth('玩具店',2322,934,13,7)
 booth('寄存处',2317,872,8,10)
 booth('观景塔茶室',2368,849,15,9,1,True)
 booth('飞椅售票处',2380,944,8,9)
 booth('急救室',2380,1018,9,13)
 for pts in [[(2257,987),(2281,976)],[(2248,1017),(2275,1018),(2291,1024)],[(2295,1013),(2276,1018)],[(2296,994),(2288,1013)],[(2300,971),(2344,972),(2356,957)],[(2304,951),(2300,971),(2295,989)],[(2360,1082),(2346,1086),(2326,1082)],[(2280,930),(2293,925)],[(2320,880),(2328,890),(2331,909),(2332,924)],[(2350,861),(2368,859),(2381,873)],[(2311,1056),(2296,1046),(2292,1027)]]:
  stripe(R+'店前步道',L(pts),3.32,3.02,'walkway',.36)
 for i,(x,y) in enumerate([(2309,1041),(2318,948),(2330,1080),(2366,1033),(2289,913)]):
  n=R+('冰淇淋车'if i==0 else '流动餐车 %02d'%i)
  for j in [-1,1]:
   for h in [-1,1]:
    beam(n,(x+j*2.04,y+h*1.46,4.04),(x+j*2.04,y+h*1.86,4.04),.78,'court',12)
  solid(n,Box(x,y,6.7,3.32),4.25,5.86,'white')
  solid(n,Box(x,y,6.6,3.25),5.86,7.36,'glass')
  solid(n,Box(x-.9,y,5.09,3.5),7.36,7.87,'white')
  solid(n,Box(x+2.51,y,1.99,3.32),7.36,7.56,'ivory')
  for j in range(7):solid(n,Box(x-3+j*.7,y+2.33,.7,1.5),7.14,7.49,'white'if j%2 else 'glass2')
  solid(n,Box(x-1,y+1.94,4.91,.74),5.58,5.92,'white')
  for xx in [x-3.18,x+1.38,x+3.24]:solid(n,Box(xx,y,.21,3.4),5.86,7.36,'white')
  cone(n,x-1,y,.32,7.84,1.57,'ivory',10,2.77)
  disk(n,x-1,y,.92,9.32,.24,'white')
  cap(n,x-1,y,.92,9.49,1.17,'white')
  disk(n,x-1,y,.42,10.47,.29,'white')
 for x,y in [(2299,1038),(2302,1044),(2316,1043),(2323,1042),(2310,952),(2326,951),(2335,952),(2344,961),(2320,1092),(2327,1095),(2358,1085),(2275,995),(2251,997),(2269,1000),(2378,1062),(2375,1071)]:
  n=R+'露台伞座'
  disk(n,x,y,1.33,3.04,1.31,'ivory',10);disk(n,x,y,.16,4.35,3.52,'ivory',8)
  cone(n,x,y,2.86,7.39,1.32,'white',10,.14)
  for j in [-1,1]:disk(n,x+j*2,y,.61,3.1,.88,'glass2',8)
 solid(R+'喷泉广场',Box(2310,1041,34,12).buffer(1),3.02,3.33,'pave')
 for a,b in [(2290,1026),(2295,1028),(2291,1031)]:
  disk(R+'喷泉广场',a,b,.53,4.1,3.56,'foam',8)
 for x,y in [(2306,1092),(2315,1098),(2356,1102),(2364,1100),(2374,1096),(2379,1084),(2379,1040),(2378,1048),(2384,972),(2384,981),(2385,991),(2383,1002),(2248,1005),(2251,991),(2293,962),(2307,896),(2322,848),(2378,862),(2385,932),(2344,929),(2284,903),(2371,1056)]:
  if plot.buffer(-4).contains(P(x,y)):tree(x,y,3.37,3.21,False,R+'店街绿化')
 return plot.buffer(4)|avenue.buffer(12)|B(2145,927,2219,979)
def retreat(height,terrain):
 R='04 地标/芦苇湾疗养院/'
 reserved=[]
 for i,(x,y,w,d) in enumerate([(2216,332,38,17),(2201,306,17,13),(2218,282,17,13),(2255,245,18,14),(2276,262,18,13),(2279,290,18,13),(2295,318,18,14),(2313,286,17,13)]):
  n=R+('疗养主楼'if i==0 else '山居 %02d'%i)
  pad=Box(x,y,w+5,d+6)
  z=max([0]+[(j+1)*4.2 for j,g in enumerate(terrain) if g.intersects(pad)])+1
  reserved.append(pad.buffer(1.8))
  solid(n,pad,-1,z,'path')
  g=Box(x,y,w,d)
  mass(n,g,z,z+7.75,'ivory','窗',2)
  if not i:
   mass(n,Box(x+6,y-2,22,11),z+7.75,z+11,'white','带窗',1)
   solid(n,Box(x+6,y-2,23.4,12.5),z+11,z+11.76)
   solid(n,Box(x,y+8,40,5.2),z+4.2,z+4.8,'white')
   for j in range(7):disk(n,x-17+j*5.6,y+9,.52,z,4.2)
  else:
   pitched(n,x,y,w+1,d+1,z+7.75,5.18)
   solid(n,Box(x-4,y+2,2.35,1.93),z+8,z+13.62,'ivory')
   solid(n,Box(x-1.3,y+d/2,11,3.9),z+3.5,z+4.25)
   for dx in (-4,3):disk(n,x+dx,y+d/2+1,.34,z,3.8)
  for dx,dy in [(-w*.5,-d*.68),(w*.54,d*.5)]:tree(x+dx,y+dy,3.2,z,True,R+'松林')
  dest=2220+(y-228)*46/146
  xx=x+(w/2 if x<dest else -w/2)
  for j in range(max(1,round(abs(dest-xx)/2))):
   a=xx+(dest-xx)*j/max(1,round(abs(dest-xx)/2))
   b0=height(a,y)+.48
   solid(R+'山径',Box(a,y,2.32,3.25),-.1,b0,'pave')
   reserved.append(Box(a,y,2.32,3.25))
 rr=L([(2220,228),(2266,374),(2267.53,392.85)])
 stripe(R+'山径',rr,4.35,.01,'gravel',1.89)
 forest=random.Random(21)
 safe=union(reserved).buffer(3.2)
 for i in range(95):
  tx=forest.uniform(2172,2340);ty=forest.uniform(212,376)
  if height(tx,ty)>1 and not safe.contains(P(tx,ty)):
   tree(tx,ty,forest.uniform(2.1,4.1),height(tx,ty),True,R+'松林')
 return union(reserved)

def culture(urban,big,mid,stream):
 region=next(p for p in parts(clip-stream) if p.contains(P(1096,362)))
 available=region.buffer(-6)-(big|mid).buffer(1.9)
 R='04 地标/博物馆岛/'
 solid(R+'滨河园地',available,-.23,3.1,'grass')
 rim(R+'环岛步道',available,3.1,.35,2.3,'pave')
 # Each entry is an independent institution. Main museum and city gallery are counted separately.
 roster=[
 ('航海博物馆',950,392,33,21,15,1),('河港商贸馆',977,370,21,17,11,3),('船模馆',961,412,14,10,9,0),
 ('印刷博物馆',1026,371,21,25,14,0),('钟表馆',1018,402,29,21,18,4),('玩具馆',1000,430,23,17,10,2),('邮政博物馆',1026,450,22,22,12,3),
 ('古代文明馆',1082,300,38,22,16,0),('古典雕塑馆',1125,292,33,34,19,5),('考古博物馆',1165,292,32,33,14,2),('陶瓷馆',1205,301,29,22,11,4),('钱币馆',1237,312,19,20,10,3),
 ('摄影馆',1260,337,24,18,15,1),('设计博物馆',1268,377,38,37,19,2),
 ('自然史博物馆',1187,358,56,33,21,5),('矿物馆',1169,392,27,17,12,1),('昆虫馆',1208,392,31,17,11,3),
 ('工业博物馆',1081,442,35,28,15,1),('铁路博物馆',1121,442,27,26,12,0),
 ('现代艺术馆',1227,448,28,37,17,2),('电影博物馆',1269,443,38,25,16,3),('音乐盒馆',1263,469,23,15,10,4)]
 catalog=[['城市历史博物馆',1096,362,'博物馆岛'],['市美术馆',1180.9,463.95,'老港桥']]
 for t,x,y,w,d,h,style in roster:
  n=R+t
  g=B(x-w/2,y-d/2,x+w/2,y+d/2)
  if not available.covers(g):
   gs=max(parts(g&available),key=lambda o:o.area)
   print(t,'clipped',round(gs.area/g.area,2))
   g=gs
  solid(n,bank(g,1.61)&available,3.08,4.93,'ivory')
  if style==4:
   g=P(x,y).buffer(.48*min(w,d),quad_segs=6)
  if style==2:g=g-Box(x,y,w*.49,d*.44)
  mass(n,g,4.93,h+5,'ivory' if style in (1,3) else 'white','窗'if style in (0,2,5) else '带窗',2)
  if style==0:roofridge(n,g,h+5,5)
  if style==1:
   for j in range(3):pitched(n,x-w/3+w*j/3,y,d,w/3,h+5,4,pi/2)
  if style==2:
   rim(n,g,h+5,.92,1.15,'white')
  if style==3:
   solid(n,Box(x+1,y-1,.62*w,.69*d),h+5,h+7.9)
   solid(n,Box(x+1,y-1,.29*w,.47*d),h+7.9,h+8.57,'glass2')
  if style==4:
   r=.48*min(w,d)
   disk(n,x,y,r+1,h+5,1,'white',24);cap(n,x,y,r*.88,h+6,r*.48,'white',20)
  if style==5:
   pitched(n,x,y,w,d,h+5,5)
   for j in range(7):disk(n,x+(j-3)*w/7,y+d/2+1,.76,4.7,h)
   solid(n,Box(x,y+d/2,w,4),h+4.5,h+6)
  station=min([(1026,347,'博物馆岛'),(1257,351,'市美术馆'),(1128,477,'老港桥'),(1013,448,'岛心广场')],key=lambda r:math.hypot(x-r[0],y-r[1]))[2]
  catalog.append([t,x,y,station])
 for xx,yy in [(1070,338),(1070,392),(1099,395),(1129,392),(1171,491),(1144,285),(1289,469),(1288,395),(1069,465),(1212,479),(1229,479),(1010,461),(1035,420),(1081,329),(1120,332)]:
  if available.contains(P(xx,yy)):tree(xx,yy,3.54,3.3,False,R+'馆间绿荫')
 stripe(R+'迎宾广场',L([(1096,373),(1096,399)]),14,3.14,'pave',.43)
 (HERE/'museums.json').write_text(json.dumps(catalog,ensure_ascii=False),'utf8')
 return region


def city():
 sync('city',B(0,0,2400,1440))
 districts={n:sh.from_wkt(w)for n,_,_,w in read('districts')[1:]}
 sites={n:(float(x),float(y)) for n,x,y,*_ in read('places')[1:]}
 stream=water.simplify(.86)
 land=clip-stream
 solid('01 地貌/底座',clip,-28,-8,'base')
 solid('01 地貌/陆地',land,-8,0,'land')
 solid('01 地貌/斯普利河与两湖',stream,-8,-3.8,'water')
 stripe('01 地貌/滨水线',stream.boundary,1.68,-3.77,'foam',.62)
 bot=polystr(group(s,'botanic')[1].get('d'))
 classes=defaultdict(list)
 for el in list(group(s,'landforms'))[1:]:classes[el.get('fill')].append(polystr(el.get('d')))
 rails=[L(ring(x)).simplify(.55)for i in [2,6]for x in group(s,'rail')[i].get('d').split('M')[1:]]
 rail=union(rails)
 main={n:g.simplify(.38)for n,(kind,g)in roads.items()if kind=='一级'}
 minor={n:g.simplify(.35)for n,(kind,g)in roads.items()if kind=='二级'}
 big=union(main.values()).buffer(7.40,quad_segs=4)
 mid=union(minor.values()).buffer(4.25,quad_segs=3)
 thin=union(local.values()).buffer(2.18,quad_segs=3)
 carriage=union([big,mid,thin]).simplify(.37)
 terrain=[]
 for i,gs in enumerate(classes.values()):
  level=union(gs).simplify(.88).difference(stream.buffer(3)).difference(rail.buffer(11)).difference(carriage.buffer(2.7))&clip
  terrain.append(level)
  solid('01 地貌/山地 %02d'%(i+1),level,-1,4.2*(i+1),'hill')
  stripe('01 地貌/地形分层线',level.boundary,1.12,4.2*(i+1),'isoline',.22)
 for lake,j,w in read('contours')[1:]:
  n=int(j)
  if n%10==0:continue
  ln=sh.from_wkt(w).simplify(.94)
  for z,level in reversed(list(enumerate(terrain))):
   seg=ln&level
   if seg.length>3:stripe('01 地貌/'+lake+' 等高线',seg,.93,(z+1)*4.2+.015,'isoline',.22)
   ln=ln-level
   if ln.is_empty:break
  stripe('01 地貌/'+lake+' 等高线',ln-stream-carriage,1.18,.03,'isoline',.32)
 mountain=union(terrain)
 builtarea=union([g for n,g in districts.items()if '保护区' not in n])
 urban=builtarea-mountain-stream.buffer(5.8)
 solid('02 道路/市区路基',urban,-.15,1.11,'cityroad')
 solid('02 道路/主干路',big&land,0,1.5,'gravel')
 solid('02 道路/次干路',(mid-big)&land,0,1.27,'gravel')
 # Only the segments over water are decks. Rails and roads have independent elevations.
 decks=(big|mid)&stream.buffer(4.1)
 solid('02 道路/跨河桥',decks,1.16,4.4,'bridge')
 solid('02 道路/跨河桥',(bank(big|mid,-1.72)&stream.buffer(4.4)),4.4,4.71,'gravel')
 for i,ln in enumerate(rails):
  rn='03 铁路/'+('南货运线'if i<3 else '东西干线')
  stripe(rn,ln,16.9,5.3,'rail',3.1)
  stripe(rn,ln,13.7,8.4,'road',.55)
  for j in [-3.16,3.16]:stripe(rn,ln.offset_curve(j),1.36,8.94,'bridge',.8)
  for j in range(12,int(ln.length),39):
   x,y=sxy(ln.interpolate(j));disk(rn,x,y,2.6,-4,10.1,'rail',8)
 hubs=[]
 for label in ['东站','西站','中心站','南货站']:
  p=P(*sites[label]);ln=min(rails,key=lambda l:l.distance(p));o=ln.project(p);x,y=sxy(ln.interpolate(o))
  q1,q2=ln.interpolate(max(o-3,0)),ln.interpolate(o+3)
  ang=math.degrees(math.atan2(q2.y-q1.y,q2.x-q1.x))
  n='03 铁路/'+label
  a=1.24 if label=='中心站'else .92
  def trackbox(dx,dy,w,h):return translate(rotate(Box(dx,dy,w*a,h*a),ang,origin=(0,0)),x,y)
  site=trackbox(0,0,104,46)
  hubs.append(site.buffer(6))
  solid(n,site,1.45,8.15,'rail')
  for r0 in [-1,1]:
   solid(n,trackbox(0,r0*15*a,91,13),8.15,18,'white')
   for j in [-1,0,1]:
    solid(n,trackbox(j*27*a,r0*15*a,22,5),18,19,'glass2')
  solid(n,trackbox(0,0,32,49),17,27,'white')
  for i in [-1,0,1]:solid(n,trackbox(i*8*a,0,3.5,41),27,29,'ivory')
  if label=='东站':
   for dy in [-13,13]:
    solid(n,trackbox(12,dy,47,9),18,26,'white')
    solid(n,trackbox(11,dy,44,4),26,29,'glass2')
  if label=='西站':
   for dx in [-32,32]:
    solid(n,trackbox(dx,0,12,40),13,24,'ivory')
  if label=='中心站':
   for dx in [-43,43]:
    solid(n,trackbox(dx,0,9,44),17,24,'white')
    solid(n,trackbox(dx,0,4,41),24,26,'glass2')
   solid(n,trackbox(-10,10,17,15),27,78,'white')
   solid(n,trackbox(-10,10,12,9),78,88,'mid')
   disk(n,x-10,y+9,1.15,85,23)
 special=[]
 def height(x,y):return max([0]+[(i+1)*4.2 for i,g in enumerate(terrain)if g.intersects(P(x,y))])
 for label in ['白鹿堡','旧天文台','大学植物园']:
  x,y=sites[label];z=height(x,y);n='04 地标/'+label
  area=bot if label=='大学植物园'else P(x,y).buffer(32,quad_segs=6)
  z=max([0]+[(i+1)*4.2 for i,g in enumerate(terrain)if g.intersects(area)])
  special.append(area)
  solid(n,area,-.3,z+2,'grass');z+=2
  if label=='白鹿堡':
   rect3(n,x-21,y-14,x+21,y+14,z,17)
   rect3(n,x-8,y-10,x+8,y+10,z+17,20)
   for a in [-18,18]:
    for b in [-12,12]:
     disk(n,x+a,y+b,6.2,z,28);cone(n,x+a,y+b,6.6,z+28,12,'ivory',10,.07)
  if label=='旧天文台':
   disk(n,x,y,14,z,15);cap(n,x,y,14,z+15,13);rect3(n,x+7,y-4,x+26,y+5,z,8)
  if label=='大学植物园':
   rim(n,area,z,1.8,3,'pave')
   for off in [-42,0,42]:
    xx,yy=x+off,y+40-off*.26
    disk(n,xx,yy,18,z,5,'white');cap(n,xx,yy,17,z+5,12,'glass2')
   stripe(n,L([(537,1285),(712,1238)]),6,z,'ivory',.48)
 for label in ['北门口','南门口','东门口','西门口','钟楼','鼓楼']:
  x,y=sites[label];n='04 地标/'+label
  if '门口'in label:
   hor=label[0]in '北南'
   for sign in [-1,1]:
    xx=x+sign*16*hor;yy=y+sign*16*(not hor)
    solid(n,Box(xx,yy,10,10),1,18)
   solid(n,Box(x,y,46 if hor else 12,12 if hor else 46),16,23)
   solid(n,Box(x,y,39 if hor else 9,9 if hor else 39),23,27,'mid')
   special.append(Box(x,y,46,45))
  else:
   disk(n,x,y,13,1,9,'pave')
   solid(n,Box(x,y,16,16),10,44)
   solid(n,Box(x,y,20,20),43,48,'white')
   cone(n,x,y,12.8,48,26 if label=='钟楼'else 14,'ivory',8,.09)
   special.append(P(x,y).buffer(16))
 for label in ['国会大厦','大教堂','大剧院','市立第一医院','博物馆岛','市美术馆','旧电厂','新船坞','斯普利港','老码头','市民广场','苏活商店街','第十二街','大学城','苏活社区诊所','机械厂','老城市场']:
  x,y=sites[label];n='04 地标/'+label
  area=urban-(big|mid)-rail.buffer(14)-union(hubs+special)
  r=21 if label in ['苏活社区诊所','第十二街','老码头','新船坞','斯普利港']else 29
  opts=[]
  for factor in [1,.87,.76,.63,.54,.43,.35]:
   valid=(area & Box(x,y,266,266)).buffer(-r*factor*1.14,quad_segs=4)
   if valid.is_empty:continue
   p=nearest_points(P(x,y),valid)[1]
   opts.append((P(x,y).distance(p)+factor*(-78),factor,p))
  _,factor,p=min(opts)
  print(label,factor,round(P(x,y).distance(p),1))
  x,y=sxy(p)
  tile=Box(x,y,r*2,r*1.55)
  special.append(scale(tile,factor,factor,origin=(x,y)).buffer(4))
  solid(n,tile,1.1,5.3,'district')
  if label=='博物馆岛':
   for dx in [-20,20]:
    mass(n,Box(x+dx,y,13,36),5,23,'white','窗',2)
    pitched(n,x+dx,y,36,13,23,6,pi/2)
   mass(n,Box(x,y-10,35,14),5,24,'white','窗',1)
   disk(n,x,y-8,9.4,24,6);cap(n,x,y-8,9.4,30,9)
   for j in range(6):disk(n,x-10+4*j,y-.7,1.05,5,18)
   solid(n,Box(x,y,26,5),22,24)
   for i in range(5):solid(n,Box(x,y+3+i*1.7,23+i*1.6,1.81),5.28,8.8-i*.7,'ivory')
   for i in range(12):
    a=i*pi/6;disk(n,x+9.36*cos(a),y-8+9.36*sin(a),.53,24,6.2)
   disk(n,x,y-8,10.11,29.9,.84)
   disk(n,x,y-8,2.54,38.34,2.72)
  elif label=='市美术馆':
   solid(n,Box(x,y,54,39),5.3,9.2,'mid')
   mass(n,Box(x,y,46,26),9.2,21.5,'glass2','幕墙',1)
   for j in range(13):solid(n,Box(x-24+j*4,y+15.3,.92,4),9.2,23)
   for xx in [x-25,x+25]:
    for j in range(6):solid(n,Box(xx,y-14+5*j,1,1),9,23)
   solid(n,Box(x,y,56,36),21.6,23.4)
   solid(n,Box(x-5,y,39,26)-Box(x-6,y,21,9),23.4,28.4)
   for j in range(3):solid(n,Box(x+17+j*3.2,y,1.43,27),23.4,24.5,'glass2')
   for j in range(8):solid(n,Box(x+15,y+19.4+j*.52,15,.56),5.2,9.14-.47*j,'white')
  elif label=='国会大厦':
   mass(n,Box(x,y,53,23),5,24,'white','窗',2);mass(n,Box(x,y,24,35),5,31,'ivory','窗',2)
   for j in range(8):disk(n,x-22+j*6.3,y+12.6,1.42,5,18)
   solid(n,Box(x,y+13,52,4.5),23,26)
   disk(n,x,y,10,31,5);cap(n,x,y,10,36,12)
  elif label in ['斯普利港','新船坞']:
   for k0 in [-1,1]:
    xx=x+k0*9
    for yy in [y-6,y+6]:solid(n,Box(xx,yy,3,4),5,32)
    solid(n,Box(xx,y,5,24),31,35)
    solid(n,Box(xx,y-5,3,7),35,44 if label=='斯普利港' else 39)
    if label=='斯普利港':
     solid(n,Box(xx,y+2,2,26),41,44)
     disk(n,xx,y+13,.65,25,17,'silk',8)
    else:
     solid(n,Box(x,y,23,4),35,39,'ivory')
   solid(n,Box(x,y,8,27),5,9,'silk')
  elif label in ['旧电厂','机械厂']:
   solid(n,Box(x,y,r*1.72,18),5,20,'ivory')
   for off in [-9,6]:
    disk(n,x+off,y-3.2,3.1,19,34,'white',12)
    disk(n,x+off,y-3.2,3.45,52,2,'ivory',12)
  elif label in ('老码头','老城市场'):
   for dy in [-9,0,9]:
    mass(n,Box(x,y+dy,35,8.8),5,18,'ivory','厂',1)
    pitched(n,x,y+dy,35,8.8,18,4)
  elif label=='第十二街':
   mass(n,Box(x,y,38,28)-Box(x,y,26,14),5,24,'white','窗',2)
  elif label=='市立第一医院':
   mass(n,Box(x,y,50,32),5,16,'white','带窗',1)
   mass(n,Box(x,y-6,46,14),16,47,'white','带窗',4)
   solid(n,Box(x-10,y-6,14,9),47,52)
  elif label=='大教堂':
   solid(n,Box(x,y,47,16)|Box(x+5,y,15,34),5,31)
   for j in [-1,1]:
    solid(n,Box(x-18,y+j*7,10,10),5,47)
    cone(n,x-18,y+j*7,7.6,47,31,'white',8,.04)
  elif label=='大剧院':
   mass(n,Box(x-16,y-4,19,28),5.3,29,'ivory','带窗',2)
   solid(n,Box(x-14,y-5,13,21),29,38)
   disk(n,x+4,y,18.9,5.23,16.2,'glass2',40)
   for j in range(22):
    a=-1.85+j*.19
    disk(n,x+4+19*cos(a),y+19*sin(a),.74,5.29,16.4,'white',8)
   disk(n,x+4,y,20.4,21.4,1.55,'white',40)
   disk(n,x+4,y,17.8,22.95,4.45,'ivory',40)
   cap(n,x+4,y,17.87,27.38,9,'white',36)
   disk(n,x+4,y,4.7,35.94,1.32,'glass2',24)
   solid(n,Box(x+5,y+17,26,7),12.3,13.39,'white')
   for j in (-1,1):solid(n,Box(x+5+11*j,y+18,1.3,1.2),5,12.3)
  elif label=='市民广场':
   rim(n,tile,5.3,1.22,1.75);disk(n,x,y,10,5.3,.9,'water')
  elif label=='苏活商店街':
   mass(n,Box(x+12,y,22,37)-Box(x+12,y,10,26),5,24,'white','带窗',2)
   mass(n,Box(x-20,y,9,32),5,18,'ivory','带窗',3)
   mass(n,Box(x-8.5,y,14,32),5,18,'white','幕墙',2)
   pitched(n,x-8.5,y,32,14,18,7,pi/2)
  elif label=='大学城':
   solid(n,Box(x-11,y,27,34)-Box(x-11,y,11,15),5,26)
   solid(n,Box(x+13,y,17,33),5,33)
   disk(n,x+13,y,7,33,2,'glass2')
   disk(n,x-6,y+10,7,24,5,'white')
  else:
   solid(n,Box(x,y,r*1.68,r*1.16),5,17,'ivory')
   solid(n,Box(x,y-4,r*1.43,r*.63),17,25)
   if label in ['市立第一医院','第十二街']:solid(n,Box(x-5,y+1,12,16),25,44)
  if factor<1:
   for j in range(len(records)-1,-1,-1):
    a1,m1,z1,h1,w1=records[j]
    if a1!=n:break
    records[j]=(a1,m1,1+(z1-1)*(.68+.32*factor),1+(h1-1)*(.68+.32*factor),sh.to_wkt(scale(sh.from_wkt(w1),factor,factor,origin=(x,y)),rounding_precision=4))
   for (key1,mat),(vs,fs) in objects.items():
    if key1==n:
     for v in vs:
      v[0]=x+(v[0]-x)*factor
      v[1]=y+(v[1]-y)*factor
      v[2]=1+(v[2]-1)*(.68+.32*factor)
 for label,x0,y0,floors in [('东站金融中心',1655,291,88),('双湾中心',1796,320,62),('新城广场',1526,274,51),('商会大厦',1184,807,28),('市政中心办公楼',1270,859,23),('站前大楼',994,600,20)]:
  localarea=(urban-(carriage|rail.buffer(14)|union(special+hubs)))&Box(x0,y0,170,170)
  for size in [36,31,27,24,20,16]:
   vacant=localarea.buffer(-size*.68,quad_segs=4)
   if not vacant.is_empty:break
  x,y=sxy(nearest_points(P(x0,y0),vacant)[1])
  g=Box(x,y,size,size*.88)
  special.append(g.buffer(6))
  n='04 地标/'+label+f' · {floors}F'
  solid(n,g.buffer(2),.8,4.9,'district')
  tower(n,g,floors)
  print(label,floors,round(x),round(y),size)
 island=culture(urban,big,mid,stream)
 park18=amusement(land)
 rest=retreat(height,terrain)
 sites.update({'白鸥湾游乐园':(2314,972),'芦苇湾疗养院':(2216,332),'渡轮码头':(2174,953),'市美术馆':(1180.9,463.95)})
 theatre_square=B(823,926,891,944)&urban-carriage
 solid('04 地标/大剧院广场',theatre_square,1.17,3.6,'pave')
 protected=union(special+hubs+[island,park18,rest,theatre_square])
 full=urban-(carriage.buffer(1.05,quad_segs=3)|rail.buffer(12.8)|protected)
 blocks=[u for u in parts(full.simplify(.63)) if u.area>115]
 print('city blocks',len(blocks),flush=True)
 def cell(g,ang,origin,n):
  a,b,d,e=g.bounds
  if g.area<12:return
  x,y=sxy(g.centroid)
  width=2*min(x-a,d-x);depth=2*min(y-b,e-y)
  if width<depth:
   width,depth=depth,width;rot=90
  else:rot=0
  cx,cy=sxy(rotate(P(x,y),ang,origin=origin))
  if depth<1.5:return
  factory='工业'in n or '工坊'in n
  old=any(t0 in n for t0 in ['老城','旧港','西城','博物馆'])
  hot=math.hypot(cx-1660,cy-316)<173 or math.hypot(cx-1190,cy-800)<135 or math.hypot(cx-1010,cy-608)<115
  u=rng.random()
  if factory:
   typ='F 厂房';floors=rng.choice([1,2,2,3])
  elif hot and u<.40 and depth>=20:
   typ='E 塔楼裙房';floors=rng.choice([10,12,14,16,18,21,26,33] if cx>1450 else [9,10,12,14,16,18])
  elif old and (depth<19 or u<.41):
   typ='A 坡顶街屋';floors=rng.choice([2,3,3,4,5]);depth=min(depth,19)
  elif depth>23 and u<(.77 if old else .30):
   typ='B 内院住宅';floors=rng.choice([4,5,5,6] if old else [4,5,6,7,8])
  elif u>.66 or hot:
   typ='D 退台商住';floors=rng.choice([4,5,6,7,8,9] if not hot else [6,8,10,12,14])
  else:
   typ='C 板式住宅';floors=rng.choice([4,4,5,6,7,8]);depth=min(depth,19)
  # Keep the full clipped street frontage, including wedge plots against curves.
  real=rotate(g,ang,origin=origin).simplify(.28)
  if typ=='E 塔楼裙房' and g.area<425:typ='D 退台商住'
  if typ=='B 内院住宅' and bank(real,-7).area<47:typ='C 板式住宅'
  proto(n,cx,cy,max(d-a,e-b),min(d-a,e-b),ang+rot,typ,floors,real)
  return real
 boundary=builtarea.boundary
 outer=union([sh.Polygon(g.exterior)for g in parts(builtarea)]).boundary
 near=mountain.buffer(2)
 # Map frame, hills and the actual external edge of districts. Never use riverbanks.
 def density(x,y):
  p=P(x,y)
  d=min(outer.distance(p),near.distance(p),x,2400-x,y,1440-y)
  d+=13*sin(x*.041+y*.013)+9*cos(y*.067-x*.02)
  return min(1,max(0,(d+6)/174))
 rng_edge=random.Random(617)
 def fringe(u,n,t):
  forest=n+'/林缘'
  a,b,d,e=u.bounds
  pad=bank(u,-1.27)
  sites=[]
  nx=max(1,round((d-a)/35));ny=max(1,round((e-b)/33))
  for i in range(nx):
   for j in range(ny):
    x=a+(i+.5)*(d-a)/nx;y=b+(j+.5)*(e-b)/ny;p=P(x,y)
    t1=density(x,y)
    if rng_edge.random()>.04+.96*t1**1.38:continue
    h=pad & B(a+i*(d-a)/nx+1.4,b+j*(e-b)/ny+1.4,a+(i+1)*(d-a)/nx-1.4,b+(j+1)*(e-b)/ny-1.4)
    if h.is_empty:continue
    h=max(parts(h),key=lambda v:v.area,default=None)
    if h is None or h.area<155:continue
    x,y=sxy(h.representative_point())
    w=13+17*t1;dd=10+13*t1
    fp=h&Box(x,y,w,dd)
    if fp.area<108:continue
    sites.append(fp)
    proto(n,x,y,w,dd,0,'A 坡顶街屋' if t1<.61 or rng_edge.random()<.48 else 'C 板式住宅',rng_edge.choice([1,2,2])+round(t1*2.9),fp)
  solid(n+'/近郊地面',u,.88,4.9 if sites else 2.52,'grass' if t<.63 else 'district')
  if sites:
   rim(n+'/沿街步道',u,4.9,.13,1.17,'path')
  free=pad-union(sites).buffer(4.1) if sites else pad
  sh.prepare(free)
  planted=[]
  for _ in range(int((d-a)*(e-b)/109)):
   x=rng_edge.uniform(a,d);y=rng_edge.uniform(b,e);p=P(x,y)
   if not free.contains(p) or rng_edge.random()<.74*density(x,y):continue
   r=rng_edge.uniform(3.3,7.2)
   if any((x-x1)**2+(y-y1)**2<(.74*(r+r1))**2 for x1,y1,r1 in planted):continue
   planted.append((x,y,r))
   tree(x,y,r,4.91 if sites else 2.53,rng_edge.random()<.29,forest)
  return len(sites),len(planted)
 counts=[]


 report=[]
 for u in blocks:
  x,y=sxy(u.representative_point())
  dname=next((n for n,g in districts.items()if g.covers(P(x,y))),'近郊')
  n='05 街区/'+dname
  dt=density(x,y)
  if dt<1:
   houses,trees=fringe(u,n,dt)
   counts.append([dt,u.area,houses,trees])
   continue
  solid(n+'/地块',u,.89,4.9,'district')
  rim(n+'/沿街步道',u,4.9,.13,1.20,'path')
  if u.area<36:continue
  inner=bank(u,-1.15)
  zone='工业' in dname or '工坊' in dname
  if u.area>1500 and u.area<5600 and rng.random()<.024:
   solid(n+'/街心公园',inner,4.9,5.27,'park')
   tree_rng=random.Random(int(x+y))
   for _ in range(min(55,int(u.area/45))):
    x0,y0,x1,y1=inner.bounds;px=tree_rng.uniform(x0,x1);py=tree_rng.uniform(y0,y1)
    if inner.contains(P(px,py).buffer(3)):tree(px,py,tree_rng.uniform(2.4,4.6),5.22,True,n+'/行道树')
   continue
  a,b,d,e=u.bounds
  ang=0
  box=u.minimum_rotated_rectangle
  if not box.is_empty and box.geom_type=='Polygon':
   v,w=list(box.exterior.coords)[:2];ang=(math.degrees(math.atan2(w[1]-v[1],w[0]-v[0]))+45)%90-45
  if abs(ang)<4:ang=0
  rot=rotate(inner,-ang,origin=(x,y))
  if rot.is_empty:continue
  a,b,d,e=rot.bounds
  step=61 if zone else (35 if dname in ['老城区','旧港区'] else 43)
  nx,ny=max(1,round((d-a)/step)),max(1,round((e-b)/step))
  dx=(d-a)/nx;dy=(e-b)/ny
  covered=0
  for i in range(nx):
   for j in range(ny):
    ix=1.52 if zone else .65
    iy=1.68 if zone else .65
    g=rot&B(a+dx*i+ix,b+dy*j+iy,a+dx*(i+1)-ix,b+dy*(j+1)-iy)
    for part in parts(g):
     if part.area<12:continue
     placed=cell(part,ang,(x,y),n)
     if placed is not None:covered+=placed.area
  report.append((int(x),int(y),dname,round(u.area,1),round(covered/u.area,3)))
 (HERE/'parcels.json').write_text(json.dumps(report),'utf8')
 # The passenger bank belongs to East Lake. Keep urban density tied to the older built footprint.
 east_extra=sh.Polygon([(2178,944),(2320,944),(2395,860),(2395,1112),(2338,1127),(2285,1127),(2266,1108),(2232,1053),(2185,1001),(2151,969),(2142,908)]).buffer(0)
 districts['东湖片区']=districts['东湖片区']|east_extra
 districts['斯普利工业区']=districts['斯普利工业区']-east_extra
 with (HERE/'districts.csv').open('w',encoding='utf-8-sig',newline='')as h:
  import csv
  rows=read('districts')
  csv.writer(h).writerows([rows[0]]+[[n,q1,q2,sh.to_wkt(districts[n],rounding_precision=3)] for n,q1,q2,_ in rows[1:]])
 for n,g in districts.items():
  stripe('06 区界/'+n,g.boundary-stream-mountain-island-park18,1.98,5.01,'pave',.65)
 woods=land-(urban|protected.buffer(9)|carriage.buffer(4)|rail.buffer(13)|stream.buffer(6))
 sh.prepare(woods)
 for j in range(180):
  x0=rng_edge.uniform(0,2400);y0=rng_edge.uniform(0,1440)
  if not woods.contains(P(x0,y0)):continue
  for i in range(43):
   x=rng_edge.gauss(x0,39);y=rng_edge.gauss(y0,26)
   if woods.contains(P(x,y)):tree(x,y,rng_edge.uniform(4.2,8.6),height(x,y),rng_edge.random()<.52,'01 地貌/山林')
 grove_rng=random.Random(127)
 grove=(B(2197,905,2398,1160)&land)-protected.buffer(7)-stream.buffer(6)-rail.buffer(18)-urban
 for i in range(245):
  tx=grove_rng.uniform(2197,2398);ty=grove_rng.uniform(905,1160)
  if grove.contains(P(tx,ty)):tree(tx,ty,grove_rng.uniform(2.7,5.4),.07,i%2==0,'01 地貌/码头林地')
 (HERE/'fringe.json').write_text(json.dumps(counts),'utf8')
 (HERE/'places.json').write_text(json.dumps(sites,ensure_ascii=False),'utf8')

 storefile()

def kit():
 sync('city',B(-126,-102,126,102))
 for idx,(kind,floors) in enumerate(zip(['A 坡顶街屋','B 内院住宅','C 板式住宅','D 退台商住','E 塔楼裙房','F 厂房'],[3,6,5,7,13,2])):
  x=(idx%3-1)*77;y=39 if idx>=3 else -43
  g=Box(x,y,53,38)
  if idx in [0,1,3,4]:g=g-P(x+26.5,y+19).buffer(11,quad_segs=1)
  if idx==0:g=g-Box(x,y+17,62,19)
  g=rotate(g,-21,origin=(x,y))
  solid('00 展台/底座 '+kind,rotate(Box(x,y,62,47),-21,origin=(x,y)),1,4.9,'district')
  proto('建筑原型',x,y,53,38,-21,kind,floors,g)
 global key
 key='kit'
 storefile()

if __name__=='__main__':
 shops();campus();neighbourhood();city()
