from plan import *
import numpy as np,contourpy,subprocess
specs={'campus':['campus',-45,265,64.25,45.8,2.85,0],'detail':['campus',-45,114,37,62,3,0],'art':['campus',-45,51,37,83.88,2.42,0],'home':['home',-45,194,41,48.5,2.85,0],'court':['home',45,53,42.5,21,3,0],'shops':['shops',45,116,-2.75,19.29,2.85,0]}
for i in (1,2,3):specs['floor'+str(i)]=['shops',45,47,-24.9,13.3,2.5,i]
specs.update(sports=['campus',-15,78,120,40,1,0,50],mall=['shops',-13,59,18,19,1.6,0,47],park=['home',-60,113,8,70,1.2,0,48],street=['home',14,49,54,59,1.25,0,68],city=['city',45,3110,1200,720,32,0])
import ast
cams=(here/'build.py').read_text('utf-8-sig').split("('island','博物馆岛'",1)[1].split(']):',1)[0]
for vid,title,az,el,w,x,y,z in ast.literal_eval("[('island','博物馆岛'"+cams+']'):
 specs[vid]=['city',az,w,x,y,z,0,el]
museums=[a[0] for a in data('museums')]
river=['摩天轮','过山车','海盗船','滨河茶座','船屋小吃','冰淇淋车','纪念品店','摄影屋']
north=['激流勇进','碰碰车','高空飞椅','观景塔','旋转木马','巡游剧场','园区餐厅','北园饼屋','玩具店','观景塔茶室']
centre=['园区餐厅','游客服务中心','冰淇淋车','滨河茶座','售票亭','纪念品店','入口','喷泉广场']
poi=['白鸥湾游乐园','渡轮码头','苏活商店街','第十二街','大学城','大剧院','市立第一医院','苏活社区诊所','芦苇湾疗养院','西站','中心站','东站','国会大厦','白鹿堡','旧天文台','大学植物园','钟楼','博物馆岛']
allow={'kiosk':['冰淇淋车','喷泉广场'],'dining':['园区餐厅','玩具店','碰碰车'],'city':poi,'fair':river[:3]+north[:6]+centre[:4]+['游客服务中心'],'island':museums,'museum':museums[:1],'gallery':museums[1:2],'theatre':['大剧院'],'rest':['芦苇湾疗养院','山居别墅'],'bay':['渡轮码头','白鸥湾游乐园'],'northpark':north,'waterfront':river+centre,'art':['礼堂','CAC 办公楼','排练厅','琴房'],'sports':['田径场','大学城体育馆','露天球场'],'park':['十二号公园'],'court':['家']}
def write(n,data):(here/(n+'.json')).write_text(json.dumps(data,ensure_ascii=False),'utf8')
write('specs',specs)
names=['','苏活室内集市','超市']
for k in ['campus','home','shops','city']:
 d={}
 for (n,m),_,_ in data(k)[1]:
  t=identify(k,n)
  if '大学艺术中心/' in n:
   t=n.split('/')[-1].split(' · ')[0]
   if t not in allow['art']:t=''
  if t in ['仓库','哈特公学','斯普利工业大学']:t=''
  if k=='city' and n.startswith(('04 地标/','03 铁路/')):
   t=n.split('/')[-1]
   if n=='04 地标/博物馆岛':t=museums[0]
   if t.startswith('山居 '):t='山居别墅'
   if t=='疗养主楼':t='芦苇湾疗养院'
   if t=='餐厅侧翼':t='园区餐厅'
   if t not in poi+museums+river+north+centre+['山居别墅']:t=''
  if t not in names:names.append(t)
  d[n]=[names.index(t),layer(n)]
 write(k+'-names',d)
write('cityids',{t:names.index(t)if t in names else len(names)+i for i,t in enumerate(['白鸥湾游乐园','博物馆岛'])})
names+=['白鸥湾游乐园','博物馆岛']
print(len(names))
subprocess.run(['node','mask.cjs'],check=True)
views={}
for view,(k,*_)in specs.items():
 ids=np.fromfile(view+'.bin',dtype='uint8').reshape(1080,1920)
 dest={}
 for i in np.unique(ids):
  if not i:continue
  t=names[i]
  if view.startswith('floor') and t not in ten:continue
  if view in allow and t not in allow[view]:continue
  yy,xx=np.where(ids==i)
  if len(xx)<(10 if k=='city' else 160):continue
  a,b=xx.min(),yy.min()
  crop=ids[b:yy.max()+1,a:xx.max()+1]==i
  cs=contourpy.contour_generator(z=np.pad(crop,1)).lines(.5)
  seg=[]
  for line in cs:
   g=sh.Polygon(line+[int(a)-1,int(b)-1])
   if g.area<(3 if k=='city' else 30):continue
   seg.append(g.simplify(.74))
  if not seg:continue
  dest[t]=''.join('M'+' '.join(f'{int(round(x))},{int(round(y))}' for x,y in list(g.exterior.coords)[:-1])+'Z'for g in seg)
 print(view,','.join(dest))
 views[view]=dest
write('visible',views)

