from pathlib import Path
import sys,math,json,csv,re
from html import escape
here=Path(__file__).resolve().parent

import shapely as sh
from shapely.affinity import translate,rotate
from collections import defaultdict
from math import sin,cos,radians
D=Path('E:/RenpyProject/ReMemorial/docs/map-study-20261213')
O=D/'blender-v18';N=D/'neighborhoods-v18';C=D/'spreli-v18';V=D/'neighborhoods-v15'
def data(n):return json.loads((here/(n+'.json')).read_text('utf8'))
def read(n):return list(csv.reader((V/(n+'.csv')).open(encoding='utf-8-sig')))
def export(n,rows):
 with (N/(n+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(rows)
loc=read('locations')
ten=data('tenants')
deg=5.748903526639436
def world(k,p):
 x,y={'shops':(1566.7946,661.5564),'campus':(1041,790),'home':(1471,594)}[k]
 return translate(rotate(p,deg,origin=(0,0)) if k=='shops' else p,x,y)
def pos(k,p):return [round(z,4) for z in world(k,sh.Point(p)).coords[0]]
def back(k,x,y):
 ox,oy=world(k,sh.Point(0,0)).coords[0]
 return rotate(sh.Point(float(x)-ox,float(y)-oy),-deg if k=='shops' else 0,origin=(0,0)).coords[0]
info={'超市':'西翼为独立的三层卖场，南侧进店，楼内换层。','花店':'从北门进来，右手第一座条纹篷摊岛，卖花束、种子和花苗。','蔬菜店':'北门向南，过中厅十字通道后靠右。','水果店':'从东门进来右转，靠近十字通道。','肉店':'南门进去靠右，供应肉、蛋和乳制品。','松树洞':'三层北廊正中，经营典当和旧首饰。','星月夜':'三层南廊东端，靠近电梯。','渔具店':'二层北廊西端，靠近西北楼梯。','千禧年唱片店':'二层南廊中段，面朝中庭。'}
for n in ['市场南门','市场东门']:loc.append(['苏活商店街',n,'规划','','','','','集市首层入口。'])
loc[0].append('楼层')
markers={};spots=read('sites')
for r in loc[1:]:
 n=r[1];f=''
 if n in ten:
  i,b,p=ten[n];f='1–3' if n=='超市' else str(i)
  r[5:7]=pos('shops',p)
  if n in info:r[3:5]=pos('shops',sh.box(*b).centroid.coords[0]);r[7]=info[n]
  if n in ['市场南门','市场东门']:spots.append([r[0],'建议入口',n,*r[5:7]])
 if n=='大学艺术中心':
  r[3:5]=pos('campus',(32.76,86.06));r[7]='从林荫道上西侧台阶进入礼堂，也可沿北侧缓坡上平台。前厅上方设 CAC 办公楼，东侧分设排练厅、琴房，四处共用艺术中心地点卡。'
 if n=='家':f='3'
 r.append(f);markers[n]=r
for r in spots[1:]:
 if r[2] in ten:r[3:5]=markers[r[2]][5:7]
export('locations',loc);export('sites',[r for r in spots if not(r[0]=='苏活商店街' and '预留' in r[1])])
B=sh.box
def parts(g):
 if g.is_empty:return
 if g.geom_type=='Polygon':yield g
 elif hasattr(g,'geoms'):
  for i in g.geoms:yield from parts(i)
def path(g):
 return ''.join('M'+' '.join(f'{x:.3f},{y:.3f}'for x,y in list(r.coords)[:-1])+'Z'for p in parts(g)for r in [p.exterior,*p.interiors])
def load(k):
 return [(n,m,z,h,sh.from_wkt(g))for n,m,z,h,g in data(k+'-geo')]
pal=dict(base='191f26',land='252c32',road='1c252f',cityroad='202730',gravel='313a46',pave='566370',walkway='586676',kerb='8a989e',slab='37434d',park='36554c',grass='405d53',sport='446a62',tree='537669',paint='bcc7ca',glass2='627889',glass='405967',shade='465663',hill='30373b',isoline='525f63',district='3a434c',water='36566e',foam='577588',bridge='798b9d',white='8c9ba7',roof='748594',ivory='788997',mid='53626e',path='5b6772',walk='46525a',smoke='485d6b',tint='7c8e9c',rail='8695a4')
def identify(k,n):
 if k=='campus':
  for i in ['教学楼','行政楼','活动中心','食堂','日巴克咖啡','大学艺术中心','仓库','斯普利工业大学','哈特公学','大学城体育馆','田径场','露天球场','文印店','822便利店','旧天堂书店','庭院餐厅']:
   if i in n:return i
  if '市立图书馆' in n:return '市立图书馆南馆' if '南馆'in n else '市立图书馆'
  if '小吃街' in n:return '大学城小吃街'
 if k=='home':
  if '/A 单元' in n:return '家'
  if n.startswith('04 沿街'):return n.split('/')[-1]
  if '十二号公园' in n:return '十二号公园'
 if k=='shops':
  for i in list(ten)+['新天地家具城','帽子披萨','“猎人”麦芽酒馆','熊猫大厨辣椒炒肉','日巴克咖啡·苏活店','服装店','运动器材店','伊卡洛斯书店']:
   if i in n:return i
 return ''
def area(k,records):
 tmp=defaultdict(list)
 for n,m,z,h,g in records:
  t=identify(k,n)
  if not t or m=='tree':continue
  if k=='shops' and t in ten:continue
  if t=='十二号公园' and not ('园地' in n or '人工湖'in n):continue
  if t in ['田径场','露天球场'] and g.area<14:continue
  if g.area>2 and h-z>.36 or t in ['田径场','露天球场','十二号公园']:tmp[t].append(g)
 ret={n:sh.union_all(v).simplify(.018)for n,v in tmp.items()}
 if k=='shops':
  for n,(i,b,p)in ten.items():
   if n in info:ret[n]=B(*b)
 return ret
def layer(n):return next((i for i,j in enumerate(('一层','二层','三层'),1)if '/'+j+'/' in n),0)
frames={'home':(41,51.5,240),'campus':(64.25,45.8,131.4*1.83),'shops':(-2.75,19.29,88.5*1.06),'city':(1200,720,1440*1.83)}
def svg(k,rec,places,level=0):
 x,y,w=frames[k] if not level else (-25,13.25,40.3)
 h=w*.5625;x-=w/2;y-=h/2;u=w/1920
 out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1440" viewBox="{x} {y} {w} {h}" stroke-linejoin="round" fill-rule="evenodd">',f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#151b22"/>']
 def draw(g,col,stroke='',width=1,extras=''):
  line=f' stroke="#{stroke}" stroke-width="{u*width:.4f}"' if stroke else ''
  out.append(f'<path d="{path(g)}" fill="#{col}"{line} {extras}/>')
 def text(a,b,s,size=19,color='f1f4f5',ang=0):
  out.append(f'<text transform="translate({a} {b}) rotate({ang})" y="{size*u*.34}" font-family="Microsoft YaHei,Microsoft YaHei UI,sans-serif" font-size="{size*u}" font-weight="bold" text-anchor="middle" paint-order="stroke" stroke="#19232c" stroke-width="{size*u*.18}" fill="#{color}">{escape(s)}</text>')
 out.append('<g id="geometry">')
 for n,m,z,v,g in sorted(rec,key=lambda e:e[3]):
  if k=='shops' and n.startswith('02 '):
   if '超市独立楼' in n or '屋盖' in n or layer(n)>1 and not level:continue
   if level and layer(n) and layer(n)!=level:continue
   if level>1 and '地台'in n:continue
  col=pal.get(m,'71818a')
  if m=='tree':draw(g,col,'2b423e',.72);continue
  if k=='city' and '近郊地面'in n:col='3c4947'
  if k=='city' and n.startswith('05 ') and v>6:col='5f6c78' if v<24 else '778896'
  if m=='roof' and k!='city':col='657585'
  line='253039' if (v-z>.32 and m not in ['base','land','water','hill','grass','shade','paint','slab','gravel']) else ''
  draw(g,col,line,.86 if k=='city' else 1.45)
 if k=='shops':draw(B(-38,3,-29,23.5),'617482','d7e3e8',2)
 if level>1:draw(B(-26.5,5.9,-14.5,20.6),'202b36','9eaeb9',2)
 out.append('</g><g id="destinations">')
 labels=[]
 for t,g in places.items():
  if k=='shops':
   if level and (t not in ten or (ten[t][0]!=level and t!='超市')):continue
   if not level and t in ten and t!='超市':continue
  r=markers[t];a,b=g.centroid.coords[0]
  if t=='十二号公园':a,b=7.8,41.8
  if t=='大学艺术中心':a,b=34.7,85.8
  if t=='市立图书馆':a,b=65,39.2
  if t=='家':a,b=44.6,23.3
  if t=='新天地家具城':a,b=12.89,13.25
  if t=='哈特公学':a,b=121,86
  if t=='大学城小吃街':a,b=19.6,4.7
  if t=='斯普利工业大学':a,b=81,2
  if t not in ('斯普利工业大学','哈特公学','仓库','十二号公园'):
   draw(g,'e2ba65','ffd888',1.8,'fill-opacity=".17" data-site="'+t+'"')
  if r[5]!='':
   xx,yy=back(k,*r[5:7])
   out.append(f'<circle cx="{xx}" cy="{yy}" r="{4.34*u}" stroke="#1c2830" stroke-width="{1.8*u}" fill="#ffe28a"/>')
  name='礼堂' if t=='大学艺术中心' else t.split('·')[0].replace('市立图书馆南馆','图书馆南馆')
  size={'家':26,'日巴克咖啡':15,'822便利店':14,'社区活动中心':14,'圣唐纳德面包房':12,'泡泡自助洗衣房':12,'熊猫大厨辣椒炒肉':15,'“猎人”麦芽酒馆':16,'文印店':15,'旧天堂书店':14,'地下铁餐吧':14,'四郎河粉':15,'运动器材店':17,'大学艺术中心':17,'老橡树餐厅':13,'帽子披萨':17,'铁熊健身房':15}.get(name,20)
  labels.append((a,b,name,27 if level else size,'ffdb7e' if t in ('家','教学楼','市立图书馆','超市') else 'f3f5f6'))
 out.append('</g><g id="labels">')
 for item in labels:text(*item)
 if k=='shops' and not level:
  text(-20.5,13.25,'苏活室内集市',25,'ffdd86')
  text(22.83,22.93,'新天地购物中心',21,'ffdd86')
  text(0,18.4,'苏活步行街',16,'c1d0d9',90)
 if k=='home':
  text(56.25,44.2,'第十二街',16,'d6e2eb',92)
  text(7,85,'南园',16)
 if k=='campus':
  text(19.5,28,'柏林大学 · 正门',20,'ffdb7e')
  text(26.7,85.9,'CAC',14);text(48.9,81.48,'排练厅',15);text(48.9,89.6,'琴房',15)
  text(34,23.6,'大学北街',16,'c1d0d9',-3)
 if level:
  if level>1:text(-20.5,13.25,'中庭挑空',24,'acbace')
  else:
   for t in ['市场北门','市场南门','市场东门']:
    a,b=ten[t][2];text(a+(.98 if t=='市场东门' else 0),b,t[2:],20)
  for a,b in [(-28,6.45),(-13,20.06)]:text(a,b,'楼梯',17)
  for a,b in [(-28.22,3.83),(-12.8,22.66)]:text(a,b,'电梯',17)
  text(-33.6,13.98,'独立卖场  1–3F',18,'dce2e8')
 if k=='city':
  for n,(a,b) in data('places').items():
   if n in ('苏河区','苏河','白鹿河','旧港区','苏活片区','东湖片区','老城区','西城片区','船闸','机械厂','旧电厂','贝尔巷','沃尔夫巷','旧染坊','市民广场'):continue
   hot=n in ['大学城','第十二街','苏活商店街']
   text(a,b,n,21 if hot else 16,'ffda6e' if hot else 'e3eaf1')
 out.append('</g></svg>')
 name='market-'+str(level)+'f' if level else k
 ((C if k=='city' else N)/(name+'.svg')).write_text(''.join(out),'utf8')
if __name__=='__main__':
 features=[]
 for k in ['campus','home','shops','city']:
  records=load(k);places=area(k,records) if k!='city' else {}
  svg(k,records,places)
  if k=='shops':
   for i in [1,2,3]:svg(k,records,places,i)
  for t,g in places.items():
   r=markers[t]
   features.append(dict(map=k,name=t,level=r[8],door=r[5:7],local=sh.to_wkt(g,rounding_precision=4),world=sh.to_wkt(world(k,g),rounding_precision=4)))
  print(k,len(places))
 (N/'footprints.json').write_text(json.dumps(features,ensure_ascii=False,indent=2),'utf8')

