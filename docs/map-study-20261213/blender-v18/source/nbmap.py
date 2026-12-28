from blocks import *
import campusplan
import twelveart
import random
ink='#191e25';pale='#dce2e8'
styles={'正文':('#ffdb69','#51452b'),'计划':('#ffdb69','#51452b'),'原型':('#8fe5db','#264949'),'建议':('#cfb3f6','#42384f'),'底图':('#d5dfeb','#344452')}
def plate(ns,fn):return f'<g data-layer="{ns}">'+fn+'</g>'
def coord(x,y):return sh.Point(x,y)
def road(n):return roads[n][1] if n in roads else local[n]
def meet(a,b):
 p=road(a).intersection(road(b))
 if p.is_empty:p=nearest_points(road(a),road(b))[0]
 return sxy(p)
def at(n,x,y):return sxy(road(n).interpolate(road(n).project(coord(x,y))))
def along(n,x,y,t='',size=4.25,rotation=None):
 g=road(n);d=g.project(coord(x,y));a,b=g.interpolate(max(0,d-3)),g.interpolate(min(g.length,d+3))
 theta=(math.degrees(math.atan2(b.y-a.y,b.x-a.x))+90)%180-90
 if abs(theta)>80:theta=theta if theta>=0 else theta+180
 z=g.interpolate(d)
 return f'<g transform="translate({z.x:.2f} {z.y:.2f}) rotate({theta if rotation==None else rotation:.2f})">'+text(0,size*.35,t or n,size,'#f3f6f7',600,halo=.48,hcol='#414e5b',style='letter-spacing=".26"')+'</g>'
def centerline(n,a,b):
 l=road(n)
 return list(substring(l,l.project(sh.Point(a)),l.project(sh.Point(b))).coords)
def walk(seq):
 pts=[]
 for n,a,b in seq:
  p=centerline(n,a,b)
  if pts and math.dist(pts[-1],p[0])>.09:print('gap',n,pts[-1],p[0])
  pts+=p
 return sh.LineString(pts)
def canvas(w,h,content):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" stroke-linejoin="round" stroke-linecap="round" font-family="Microsoft YaHei, Noto Sans CJK SC,sans-serif">'+content+'</svg>'

styles.update({'规划':('#abcde4','#354c60'),'计划':('#ffda73','#5c4c31'),'正文':('#ffda73','#5c4c31'),'建议':('#d6bcfa','#4d3f60')})
wids={'一级':5.9,'二级':3.22,'三级':1.32}
def streets(k):
 g=window(k).buffer(12)
 return [(n,c,r.intersection(g)) for n,(c,r) in roads.items()if r.intersects(g)]+[(n,'三级',r.intersection(g))for n,r in local.items()if r.intersects(g)]
def ground(k):
 reg=window(k).buffer(4,join_style='mitre')
 base=path(reg,'#2c353e')
 layers=streets(k)
 for level,c in [('三级','#576774'),('二级','#8b9aa8'),('一级','#b8c4d1')]:
  g=union(a for _,t,a in layers if t==level)
  if g.is_empty:continue
  w=wids[level]
  base+=path(g,'none',w+.65,'#202731')+path(g,'none',w,c)
  if level=='二级':
   base+=path(sh.offset_curve(g,w/2-.16),'none',.085,'#c8d1d8')+path(sh.offset_curve(g,-w/2+.16),'none',.085,'#c8d1d8')
 if k=='shops':
  g=local['211']
  base+=path(g,'none',3.8,'#443e33')+path(g,'none',3.1,'#b89e69')+path(g,'none',2.8,'#8a744f')+path(g,'none',.11,'#d0b988','stroke-dasharray=".55 .28"')
 return base
neutral={}
def backdrop(k):
 if k=='campus':
  neutral[k]=[absolute(k,v)for n,v in campusplan.geometry()]
  return campusplan.plan(wids['三级'])
 elif k=='home':
  neutral[k]=[twelve.world(g) for g in twelve.lots if g not in twelve.places.values()]
  return twelveart.draw()
 else:
  neutral[k]=[absolute(k,g)for g in shopplan.grey]
  return shopplan.draw()
# Local routes from actual doors. Long return route is shown on the overview only.
def routes():
 out={}
 out['campus']=absolute('campus',sh.LineString([(19.5,31),(19.5,54.97),(47,54.97),(65.05,54.97),(65.05,49.08)]))
 out['home']=twelve.world(twelve.quick_route())
 out['shops']=absolute('shops',shopplan.walk)
 return out
def walkstyle(g,w=.44):
 return path(g,'none',w*1.69,'#1e2a32')+path(g,'none',w,'#ffdf7a','stroke-dasharray="'+str(w*2.25)+' '+str(w*1.83)+'"')
def local_example(k):
 # The optional in-block walk is separate from the links to other areas.
 g=routes()[k]
 if k=='home':g=g.difference(twelve.world(twelve.carriage))
 line=path(g,'none',.49,'#233744')+path(g,'none',.28,'#a4e5e5')
 return '<g pointer-events="none">'+plate('route',line)+'</g>'
def background(k):
 if k=='home':
  return twelveart.draw(True)+local_example(k)
 if k=='campus':
  return backdrop(k)+'<g style="pointer-events:none">'+plate('route',walkstyle(routes()[k],.33)+dot(*entrances['市立图书馆'],.5,'#8be2d1','#1c272c',.16))+'</g>'
 if k=='shops':
  return shopplan.draw(True)+local_example(k)
def doc(k,z):
 x,y,w,h=zones[k]
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="{1500*h/w:.4f}" viewBox="{x} {y} {w} {h}" stroke-linecap="round" stroke-linejoin="round" font-family="Microsoft YaHei,Noto Sans CJK SC,sans-serif">'+z+'</svg>'
def framed(k,z):
 num,t,sub,c=INFO[k];h=1500*zones[k][3]/zones[k][2];height=round(h+245)
 a=path(sh.box(0,0,1500,height),'#151a20')+text(36,64,sub if k=='campus'else t,46,'#f4f7fa',600,anchor='start',style='font-family="Source Han Serif SC,SimSun,serif"')+text(1464,61,('大学城   /   校园详图' if k=='campus'else sub)+'     ·     北向上',25,'#bfcbd3',400,anchor='end')
 a+=z.replace('<svg ','<svg x="0" y="97" overflow="hidden" ',1)
 a+=text(36,h+155,c,25,'#dce6ec',500,anchor='start')
 for x,col,tt in [(36,'#ffda73','正文或计划'),(265,'#8fe5db','外出原型'),(466,'#d6bcfa','增设建议'),(665,'#abcde4','规划地点')]:
  if k=='campus' or (k=='shops'and tt=='外出原型')or tt in ['正文或计划','增设建议']:
   if tt=='增设建议' and k=='home':x=265
   a+=(dot(x+12,h+203,7,col) if k=='campus'else path(sh.box(x,h+195,x+23,h+211),col))+text(x+37,h+212,tt,22,pale,400,anchor='start')
 a+=path(sh.box(874,h+193,897,h+211),'none',1.7,'#a5b7c4','stroke-dasharray="4 3"')+text(913,h+212,'预留位置',22,pale,400,anchor='start')
 a+=(text(1095,h+212,'圆点为入口',22,pale,400,anchor='start') if k=='campus' else dot(1090,h+203,5.5,'#ffdf7a')+text(1110,h+212,'入口',22,pale,400,anchor='start'))
 a+=path('M1245 '+str(h+204)+'h53','none',3,'#ffdf7a','stroke-dasharray="7 6"')+text(1312,h+212,'步行示例',22,pale,400,anchor='start')
 return canvas(1500,height,a)
def charts():
 for k in zones:
  raw(k);z=doc(k,background(k));save(k+'-map.svg',z)
  if k=='campus':
   save('campus-walk.svg',z)
   z=doc(k,backdrop(k)).replace('<g data-layer="empty">','<g data-layer="empty" display="none">')
  if k=='home':z=doc(k,backdrop(k))
  save(k+'.svg',z)
if __name__=='__main__':charts()


