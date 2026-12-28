from plan import *
notes={t:r[7] for t,r in markers.items()}
notes.update(info)
notes.update({'苏活室内集市':'点击进入集市。北门右侧是花店，东门通往苏活步行街。','礼堂':'大学艺术中心，柱廊后方为圆形观众厅。','CAC 办公楼':'前厅上方的一层办公区，避开圆形观众厅。','排练厅':'大学艺术中心东侧北栋，连廊通往后台。','琴房':'大学艺术中心东侧南栋。','大剧院':'U6 大剧院站。剧院与柏林大学的礼堂是两处独立场馆。','博物馆岛':'24 座展馆，点击展开。岛上有博物馆岛、岛心广场、老港桥和市美术馆四站。','白鸥湾游乐园':'东湖片区东南河湾。渡轮码头站下车，沿林道步行前往。','冰淇淋车':'位于喷泉与海盗船之间的休息区，旁边设有露天伞座。','游客服务中心':'入口西侧的两层小楼，旁边为售票亭。','园区餐厅':'北园与滨河区之间的两层餐厅，临步道设外摆座。','山居别墅':'七栋分散在芦苇湾山坡上的小别墅。','芦苇湾疗养院':'主楼与七座山居别墅由山径连接。','摩天轮':'临河广场，背靠园区入口，面向斯普利河。','滨河茶座':'海盗船南侧的两层茶座，临河一侧留出步道。'})
stations={a[0]:a for a in csv.reader((D/'spreli-v15/stations.csv').open(encoding='utf-8-sig'))}
with (C/'museums.csv').open('w',encoding='utf-8-sig',newline='')as fp:
 w=csv.writer(fp);w.writerow(['展馆（暂名）','横坐标','纵坐标','附近车站','线路','车站横坐标','车站纵坐标'])
 for name,x,y,station in data('museums'):
  a=stations[station];routes='、'.join(filter(None,a[3:6]))
  w.writerow([name,x,y,station,routes,a[6],a[7]])
  notes[name]=f'博物馆岛 · 临近{station}站（{routes}）。'
(O/'index.html').write_text((here/'index.src').read_text('utf-8-sig').replace('LABELDATA',json.dumps(data('labels'),ensure_ascii=False)).replace('MASKDATA',json.dumps(data('visible'),ensure_ascii=False)).replace('NOTEDATA',json.dumps(notes,ensure_ascii=False)),'utf8')
for k in ['campus','home','shops']:
 geo=area(k,load(k))
 for n,g in geo.items():
  r=markers[n]
  if r[5]!='':
   p=sh.Point(back(k,*r[5:7]))
   if g.distance(p)>.24:print('distance',n,g.distance(p))
for a in (0,.33,.67):
 fr=[(s,f,t)for d,s,f,t in data('fringe')if d>=a and d<a+.34]
 print(a,len(fr),sum(i[1]for i in fr)/sum(i[0]for i in fr)*10000,sum(i[2]for i in fr)/sum(i[0]for i in fr)*10000)

