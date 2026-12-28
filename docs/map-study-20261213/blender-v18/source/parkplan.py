from plan import *
from collections import defaultdict
items=defaultdict(list)
for n,m,z,h,g in load('city'):
 if n.startswith('04 地标/白鸥湾游乐园/'):items[n.split('/')[-1]].append(g)
pts={'激流勇进':(2345,889),'摩天轮':(2259,1034),'过山车':(2337,1001),'海盗船':(2330,1061),'观景塔':(2368,869),'旋转木马':(2314,912),'碰碰车':(2298,940),'巡游剧场':(2275,958),'高空飞椅':(2356,943)}
extra='园区餐厅 游客服务中心 滨河茶座 冰淇淋车 船屋小吃 纪念品店 摄影屋 入口 喷泉广场 售票亭 北园饼屋 玩具店 观景塔茶室 寄存处 急救室 洗手间 飞椅售票处'.split()
svg=(C/'city.svg').read_text('utf8').split('<g id="labels">')[0]
svg=re.sub('width="2560" height="1440" viewBox="[^"]+"','width="1760" height="2400" viewBox="2168 807 242 330"',svg)
svg+='<polyline points="'+' '.join(f'{2337+31*cos(i*math.pi/72)},{1001+30*sin(i*math.pi/72)+8*sin(i*math.pi/36)}'for i in range(145))+'" fill="none" stroke="#bccad5" stroke-width="1.15"/>'
svg+='<g font-family="Microsoft YaHei,sans-serif" font-weight="bold" text-anchor="middle" stroke="#161d23" stroke-width="1.4" paint-order="stroke">'
with (C/'fair.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow(['白鸥湾游乐园','类别','X','Y'])
 for n in list(pts)+extra:
  g=sh.union_all(items[n]);x,y=pts[n]if n in pts else g.centroid.coords[0]
  if n=='喷泉广场':x,y=2293,1028
  w.writerow([n,'游乐项目'if n in pts else'园区服务',round(x,2),round(y,2)])
  if n=='喷泉广场':x,y=2293,1028
  if n=='冰淇淋车':y-=4
  if n=='滨河茶座':x-=3
  if n=='观景塔茶室':y-=2
  fs=4.65 if n in pts else 3.3
  col='#ffda75'if n in pts else'#fff'
  svg+=f'<text x="{x}" y="{y+1.23}" font-size="{fs}" fill="{col}">{n}</text>'
svg+='<text x="2194" y="955" font-size="5" fill="white">渡轮码头</text></g></svg>'
(C/'fair.svg').write_text(svg,'utf8')


