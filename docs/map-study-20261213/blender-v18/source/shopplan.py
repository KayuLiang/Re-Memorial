from nbdata import *
import twelveart as art
from shapely.affinity import translate
B,L,P=sh.box,sh.LineString,sh.Point
deg=math.degrees(math.atan2(10.9176,108.4436))
def here(g):return rotate(translate(g,-1566.7946,-661.5564),-deg,origin=(0,0))
def wrap(z):return f'<g transform="translate(1566.7946 661.5564) rotate({deg})">'+z+'</g>'
frame=B(-70,-25,69,71)
axes={n:here(local[n] if n in local else roads[n][1]).intersection(frame) for n in ['第十二街','苏河大道','苏活大道','街心路','206','207','209','211','283']}
half={n:1.2 if n in local else 2.7 if roads[n][0]=='一级' else 1.8 for n in axes}
def corridor(s):
 return union(g.buffer(half[n]+(s if n not in local else s*.8875),join_style='mitre')for n,g in axes.items()if n!='211')
roadway=corridor(0)
public=corridor(.8).union(axes['211'].buffer(2.55))
land=frame-public
# Market coordinates start at the west pavement. All arcades share the same
# outside edges as the shop rows. Only the central cross street cuts diagonally.
left=-38.4
def court(g):return translate(g,left,0)
def parcel(x,y,u,v):return court(B(x,y,u,v))
market=court(sh.Polygon([(0,3.4),(.8,2.62),(35.85,2.62),(35.85,23.75),(25.06,23.75),(25.06,34.85),(.85,34.85),(0,34.0)]))
gate=(-11.1,5.2)
coffee='日巴克咖啡·苏活店'
facades={};spares=[];grey=[];evidence={};sections={};doors={}
turns={}
def tenant(group,n,bounds,side,door,status,txt,why,src='',size=1.77):
 g=bounds if isinstance(bounds,sh.Polygon) else B(*bounds)
 a,b,c,d=g.bounds
 p={'W':(a,door),'E':(c,door),'N':(door,b),'S':(door,d)}[side] if isinstance(door,(float,int)) else door
 sections[n]=group
 facades[n]=(g,p,side,status,txt,size)
 doors[n]=p
 evidence[n]=(src,why)
hall='苏活市场'
# Shop walls use the building grid, including both sides of the diagonal.
tenant(hall,'花店',parcel(22.42,8.72,26.02,10.72),'E',9.86,'计划',
 '从市场北门进来，右手边挂着条纹篷的就是花店。临过道摆花束，里面卖种子、花苗和盆栽。','第二天上午，种子和花苗可以在同一家买齐。市场北门只作出入口。','14 15 world outline',1.32)
tenant(hall,'超市',parcel(.32,3.18,12.58,11.31),'S',left+6.45,'规划',
 '沿街心路走到市场西北角，最大的那间铺子就是超市。里面卖米面、罐头、冷冻食品和大包装日用品。','出门穿过小巷就是肉店。',size=1.92)
tenant(hall,'水果店',parcel(11.36,19.36,15.86,21.76),'N',left+13.61,'规划',
 '水果店在斜街南侧，门前支着遮阳篷。苹果可以散买，靠墙摆着一篮篮当季水果。','沿斜街往西走到第十二街，右手边是肉店。',size=1.28)
tenant(hall,'蔬菜店',parcel(19.35,15.95,23.85,18.35),'N',left+21.60,'规划',
 '从北门直走过十字口，右手边的绿棚下摆着叶菜和番茄。土豆、洋葱和蘑菇在里排。','从这里沿斜街走可以看到水果店。',size=1.28)
tenant(hall,'肉店',parcel(3.38,16.08,6.58,18.33),'S',left+5.07,'规划',
 '从第十二街的西口进来，左手边的红棚就是肉店。柜台供应猪肉、牛肉和鸡肉，旁边的冷柜卖鸡蛋、牛奶和奶酪。','肉、蛋、奶都在这一家买。',size=1.31)
tenant(hall,'松树洞',parcel(16.40,27.20,22.16,29.70),'N',left+19.38,'规划',
 '沿日巴克北侧的小巷向西走进市场，左手边的当铺就是松树洞。临巷的玻璃柜里摆着旧表和小件首饰。','沿南巷往西走，过了千禧年唱片店就是星月夜。',size=1.42)
tenant(hall,'星月夜',parcel(2.72,26.16,8.12,26.16+8/3),'E',26.16+4/3,'规划',
 '从水果店往西南走，门口挂着深色帘子的那家就是星月夜。屋里只摆了一张铺着绒布的小圆桌。','店主在这里为客人占卜。沿南巷往东走，能找到千禧年唱片店和松树洞。',size=1.35)

tenant(hall,'渔具店',parcel(28.58,15.95,33.38,18.95),'N',left+30.98,'建议',
 '从市场东门进来，左手第一家。门边立着鱼竿，柜台里分格放着鱼线、浮漂和鱼饵。','从这里出东门，沿步行街往南可到河岸。钓点和租竿服务待定。',size=1.32)

tenant(hall,'千禧年唱片店',parcel(9.56,27.20,13.88,27.20+10/3),'N',left+11.72,'规划',
 '在苏活市场南巷，星月夜和松树洞之间。橱窗里是本周新到的唱片，二手黑胶和 CD 放在靠墙的矮柜里。','门口朝北，店内有两个试听位。出门往右走就是松树洞。',size=1.20)

food='步行街餐饮'
tenant(food,'帽子披萨',(2.55,2.60,9.11,7.00),'W',4.80,'规划',
 '街心路口的转角披萨店。中午可以在窗口买一片带走，晚上可以和朋友合点一张大披萨。','西式简餐，单片外带和整张分享都方便。',size=1.36)
tenant(food,'“猎人”麦芽酒馆',(2.55,17.10,9.11,22.82),'W',19.96,'规划',
 '从市场东门出来，沿步行街往南走几步，左手边就是酒馆。晚餐供应烤肉配土豆、炖菜和麦芽啤酒，也有无酒精饮品。','建议做成可以吃正餐的酒馆，方便朋友晚上碰头。',size=1.36)
tenant(food,'熊猫大厨辣椒炒肉',(2.55,28.61,9.11,34.85),'W',31.73,'规划',
 '在日巴克咖啡正对面。一个人来可以点辣椒炒肉配米饭，两三个人可以再点几道家常菜一起吃。','中式正餐，兼顾工作日午餐和小桌聚餐。',size=1.40)
tenant(food,coffee,(-10.04,30.81,-2.55,34.85),'E',32.83,'原型',
 '市场出来沿步行街向南，街角就是日巴克。外摆在北窗下，正好能看见来往的行人。','苏活分店和柏林大学校内店分开记录。校内的兼职安排只在校内店显示。','ui',1.28)
special='新天地西馆'
mall='新天地购物中心'
# One datum for the three street walls. The open piazza is the T junction
# of the north walk and the main public passage from the market.
west,east=9.11,31.36
top,n_base,s_top,bottom=5.22,21.76,25.42,34.85
mall_door=(west,23.59)
mall_east=(east,23.59)
mall_south=(21.91,bottom)
mall_north=(17.20,top)
def soft(box,r):
 return box.buffer(-r,join_style='mitre').buffer(r,quad_segs=10)
def wing(rect,corner,radius):
 # A single radiused corner on each building frames the common plaza.
 g=B(*rect)
 x,y=corner
 zone=Box(x,y,2*radius,2*radius)
 return (g-zone).union(soft(g,radius).intersection(zone)).simplify(.001)
furn=wing((west,top,16.20,n_base),(16.2,n_base),2.04)
northmall=wing((18.20,top,east,n_base),(18.20,n_base),2.04)
southmall=soft(B(west,s_top,east,bottom),.44)
mall_box=union([northmall,southmall,B(west,n_base,east,s_top),B(16.2,top,18.20,n_base)])-furn
tenant(special,'新天地家具城',furn,'E',14.65,'建议',
 '从苏活步行街穿过酒馆旁的通道，广场左侧就是家具城。东门和购物中心北馆隔着一条玻璃廊，提货区在街心路一侧。','可以挑书架、书桌和花架。家具配送与摆放方式待定。','outline',1.60)
mall_grey=[]
suites={}
def bay(rect,front,name='',at=None):
 g=B(*rect) if isinstance(rect,tuple) else rect
 if not name:
  mall_grey.append((g,front))
  return
 a,b,c,d=g.bounds
 suites[name]=(g,front,at if at is not None else ((a+c)/2 if front in 'NS' else (b+d)/2))
def band(edges,lo,hi,side):
 for a,b in zip(edges,edges[1:]):
  bay((lo,a,hi,b) if side in 'EW' else (a,lo,b,hi),side)
# North gallery: a loop about a long rooflight, with end anchors,
# shorter frontages on the sides and one through passage to the west hall.
bay((18.60,5.62,21.72,10.03),'E')
bay((21.72,5.62,28.20,8.16),'S','运动器材店')
bay((28.20,5.62,30.96,10.63),'W')
band([10.03,11.96,13.62],18.60,21.72,'E')
band([10.63,12.21,14.08,16.08,17.67],28.20,30.96,'W')
band([15.70,17.67],18.60,21.72,'E')
bay(B(18.60,17.67,21.72,21.36)&northmall.buffer(-.40,join_style='mitre'),'S')
bay((21.72,17.67,23.53,21.36),'E')
bay((26.39,17.67,28.20,21.36),'W')
bay((28.20,17.67,30.96,21.36),'S')
# South gallery: a wider crossing opposite the piazza and deeper anchor
# units at both ends. The bookstore occupies the southeast window bays.
bay((9.51,25.82,11.91,28.29),'N')
bay((9.51,28.29,11.91,29.85),'E')
bay((9.51,29.85,11.91,31.64),'E')
bay((11.91,25.82,16.21,28.62),'S','服装店')
band([19.06,21.11,23.06],25.82,28.26,'S')
band([23.06,24.62,26.76,28.32],25.82,28.70,'S')
bay((28.32,25.82,30.96,28.12),'N')
bay((28.32,28.12,30.96,30.14),'W')
bay((28.32,30.14,30.96,31.68),'W')
band([9.51,13.66,15.40],31.64,34.45,'N')
band([15.40,17.14,19.02,20.78],31.14,34.45,'N')
bay((23.04,31.68,30.96,34.45),'N','伊卡洛斯书店',25.07)
tenant(mall,'服装店',*suites['服装店'],'规划',
 '从新天地广场进南馆，右手第一家是服装店。入口两侧挂着当季新款，试衣间在店铺尽头。','穿过广场进北馆，可以去运动器材店挑跑鞋。',size=1.12)
tenant(mall,'运动器材店',*suites['运动器材店'],'建议',
 '在北馆采光中庭的尽头，正对着广场入口。靠走廊陈列跑鞋和瑜伽垫，里面摆着家用训练器材。','大纲提到在家训练需要器材。这里是候选购买点，开放时间待定。','outline',1.12)
tenant(mall,'伊卡洛斯书店',*suites['伊卡洛斯书店'],'规划',
 '从广场进南馆，左转走到南门，门旁就是伊卡洛斯书店。靠南的临街长窗下有一排阅读座，窗边摆着文学和艺术书。','店名取自希腊神话中的伊卡洛斯。想淘二手书，可以去大学北街的旧天堂书店。',size=1.07)
def attach(S):
 for n,(g,p,side,status,txt,sz) in facades.items():S(n,g,p,side,status,txt)
walk=L([doors['花店'],(-11.1,9.86),(-11.1,14.78),(0,14.78),(0,doors[coffee][1]),doors[coffee]])
to_gate=L([doors['花店'],(-11.1,9.86),gate])
def block(x,y,u,v,res=False):
 g=B(x,y,u,v).intersection(land)
 if g.geom_type=='MultiPolygon':g=max(g.geoms,key=lambda a:a.area)
 if g.area<.5:return
 grey.append(g)
 if res:spares.append(g)
def row(x,y,u,v,m,res=()):
 for j in range(m):
  block(x+(u-x)*j/m,y,x+(u-x)*(j+1)/m,v,j in res)
def col(x,y,u,v,m,res=()):
 for j in range(m):
  block(x,y+(v-y)*j/m,u,y+(v-y)*(j+1)/m,j in res)
# Each row fills a whole frontage. The shared walls, rather than independent
# setbacks on individual stalls, define the seams in the roof.
stalls=[]
def stall(g,style='cloth',spare=False):
 stalls.append((g,style,0))
 if spare:spares.append(g)
def row_bays(a,b,c,d,counts,style='gable',vertical=False,spare=()):
 edge=b if vertical else a
 span=((d-b) if vertical else (c-a))/sum(counts)
 for i,count in enumerate(counts):
  end=edge+span*count
  g=parcel(a,edge,c,end) if vertical else parcel(edge,b,end,d)
  stall(g,style,i in spare)
  edge=end

# Street-side market halls, aligned on a shared north cornice.
row_bays(12.58,5.66,17.75,9.29,[3,3],'slab',spare=(0,))
row_bays(12.58,9.29,17.75,11.31,[1,1,1],'gable')
row_bays(19.35,5.66,26.02,8.72,[2,1,3])
row_bays(19.35,8.72,22.42,10.72,[2],'slab')
row_bays(19.35,10.72,26.02,13.61,[2,2,1],'cloth')
# A setback on alternating halves creates a short dogleg to the shops outside.
row_bays(28.58,5.66,32.96,8.42,[2,1],'slab')
row_bays(32.96,5.66,35.53,9.74,[3],'slab',spare=(0,))
row_bays(28.58,9.86,31.52,13.61,[3])
row_bays(31.52,11.18,35.53,13.61,[1,2])

# Stepped ends leave the diagonal street clear without skewing any shop.
row_bays(.32,12.91,8.12,16.08,[2,2,3])
row_bays(.32,16.08,3.38,18.33,[2],'cloth')
row_bays(6.58,16.08,8.12,18.33,[1],'cloth')
row_bays(9.56,12.91,11.68,16.70,[2],'slab')
row_bays(11.68,12.91,14.64,15.48,[1,1],'cloth')
row_bays(14.64,12.91,17.75,14.18,[1],'cloth')
row_bays(9.56,20.14,11.36,25.60,[1,2],'cloth',True)
row_bays(11.36,21.76,15.86,25.60,[3,2],'slab')
row_bays(15.86,17.48,17.75,25.60,[1,1,2],'gable',True)
row_bays(23.85,15.95,26.02,18.35,[1],'cloth')
row_bays(19.35,18.35,26.02,22.23,[3,1,3])
row_bays(19.35,23.61,24.77,25.60,[1,2],'cloth')
row_bays(33.38,15.95,35.53,18.95,[2],'cloth')
row_bays(28.58,18.95,35.53,23.47,[3,2,4],'slab')

# South arcade. Two narrow passages open onto the pedestrian street and cafe.
row_bays(.32,20.67,8.12,23.41,[3,1,2],'cloth')
row_bays(.58,24.81,2.72,34.56,[2,1,1,2],'slab',True)
row_bays(2.72,24.81,8.12,26.16,[2])
row_bays(2.72,26.16+8/3,5.18,34.56,[4],'slab')
row_bays(5.18,26.16+8/3,8.12,34.56,[2,3],'gable',True)
row_bays(13.88,27.20,14.96,27.20+10/3,[1],'cloth')
row_bays(9.56,27.20+10/3,14.96,34.56,[2,1,3],'slab')
row_bays(22.16,27.20,24.77,29.70,[2],'slab')
row_bays(16.40,29.70,19.34,34.56,[2,2],'gable',True)
row_bays(19.34,29.70,24.77,34.56,[3,1,3],'slab')
# All plaza space between the attached blocks is walkable.
lots=union([g for g,k,a in stalls]+[v[0] for n,v in facades.items() if sections[n]==hall])
outlines=sh.MultiPolygon([sh.Polygon(h.exterior).simplify(.001) for h in sh.get_parts(lots)])
forecourt=parcel(.32,2.62,26.02,5.66).union(parcel(28.58,2.62,35.53,5.66)).intersection(market)-outlines
pavement=market-outlines-forecourt

# Compact street restaurants share their building shells with plain frontages.
block(2.55,7.00,9.11,12.12,True)
block(2.55,12.12,9.11,17.10)
col(-13.34,27.20,-10.04,34.85,2)
row(2.55,26.06,9.11,28.61,2,[0])

# South of the crossing.
row(-41,38.56,-16.12,45.68,3,[1,2])
col(-41,45.68,-33.32,70,3)
col(-23.62,45.68,-16.12,70,3)
row(-16.12,49.14,-2.55,56.94,2)
row(-16.12,56.94,-2.55,68.9,2)
block(2.55,47.68,11.42,52.39)
col(2.55,52.39,11.42,70,3)
row(11.42,38.57,37,45.83,3,[0])
col(27.76,45.83,38,70,3)
row(11.42,52.95,27.76,61.55,2)
# Beyond the two main roads.
for y in [-24,-13]:
 for x,u,m in [(-41,-4,4),(-4,33,4),(33,64,3)]:row(x,y,u,y+11, m)
col(-58,-24,-42,-.1,3)
col(-55,0,-41.94,53.79,7)
col(-55,53.79,-42,71,2)
col(36.5,-.1,50,52.25,6)
col(40,52.25,54,71,2)
# Both former corner shops are now ordinary street frontages.
row(-16.12,38.68,-2.55,44.20,3)
block(-16.12,44.20,-11.25,49.14)
row(-11.25,44.20,-2.55,49.14,2)
block(2.55,38.68,8.35,43.18,True)
block(2.55,43.18,8.35,47.68)
col(8.35,38.68,11.42,47.68,2)
def zebra(n,point,width=1.47):
 g=axes[n]
 d=g.project(P(point));x,y=sxy(g.interpolate(d))
 a,b=sxy(g.interpolate(d-.05));u,v=sxy(g.interpolate(d+.05))
 angle=math.degrees(math.atan2(v-b,u-a))
 pieces={'第十二街':8,'街心路':8,'苏河大道':12}.get(n,6)
 pitch=(half[n]*2-.24)/pieces
 return ''.join(art.shape(rotate(Box(x,y+pitch*(i-(pieces-1)*.5),width,pitch*.53),angle,origin=(x,y)),'#dfe5e3')for i in range(pieces))
def roadsheet():
 z=art.shape(frame,'#333d44')+art.shape(public.buffer(.49).buffer(-.49),'#798388')
 z+=art.shape(roadway.buffer(.48).buffer(-.48),'#29333e','#a5afae',.102)
 z+=art.shape(union(g.buffer(half[n])for n,g in axes.items() if n not in local),'#202b37')
 # Name and zebra clearances are cut out of the centre markings.
 marks=[('街心路',(-11.1,0)),('街心路',(-38.17,0)),('第十二街',(-41.4,3.11)),('第十二街',(-41.1,33.68)),('第十二街',(-41.6,39.98)),('209',(-38.05,36.77)),('209',(0,36.77)),('209',(34.1,36.77)),('苏河大道',(37.8,33.72)),('苏河大道',(35,3.3)),('街心路',(30.44,0))]
 labels=[('街心路',(-22.94,0),0),('第十二街',(-41.1,25.02),90),('苏河大道',(36.95,25.30),90-deg)]
 cuts=union([P(p).buffer(1.1) for n,p in marks]+[P(p).buffer(len(n)*1.04+.83) for n,p,a in labels])
 for n in ['街心路','第十二街','苏河大道','苏活大道']:
  z+=art.shape(axes[n]-cuts,'none','#87919a',.105,'stroke-dasharray="1.18 1.03" stroke-linecap="butt"')
 for n,p,a in labels:
  x,y=sxy(axes[n].interpolate(axes[n].project(P(p))))
  z+=f'<g transform="translate({x} {y}) rotate({a})">'+art.note(0,0,n,1.96,'#d6e1e7')+'</g>'
 # Level pedestrian paving instead of an extra vehicle lane.
 for y,v in [(1.82,35.49),(38.06,68.5)]:
  z+=art.shape(B(-2.51,y,2.51,v),'#737f80')+art.shape(B(-1.49,y,1.49,v),'#647071')
  for dx in (-1.53,1.53):z+=art.ln([(dx,y),(dx,v)],'#9eaaa8',.086)
 z+='<g transform="translate(0 9.59) rotate(90)">'+art.note(0,0,'苏活步行街',1.66,'#f1f4f0',halo=.36)+'</g>'
 for n,p in marks:z+=zebra(n,p,2.24 if n=='209' and p[0]==0 else 1.39)
 return z
def stall_art(g,kind,angle,i):
 # Roof planes are local to the actual footprint. A narrow fascia at the front
 # and paired slopes give the unlabelled market roofs a lighter value range.
 x,y=sxy(g.centroid)
 roof=rotate(g,-angle,origin=(x,y))
 a,b,c,d=roof.bounds
 shade=(i*17+i//3)%7
 roofcolors={'slab':['#91a0a5','#a9b1b2','#959fa5','#8f9da4','#a2a9a7','#b7bbba','#98a5a9'],
             'gable':['#b5bcba','#c9ccc8','#b9c2c3','#afb9bd','#ced0c6','#bbc2c1','#a4b0b5'],
             'cloth':['#d4d6cf','#c5c8c3','#a9b5b8','#d3d3c6','#b9c0be','#c3c9c8','#d6d8d0']}
 col=roofcolors[kind][shade]
 def patch(g,color,alpha=1):return art.shape(g,color,more=f'opacity="{alpha}"')
 z=f'<g transform="rotate({angle} {x:.4f} {y:.4f})">'
 z+=art.shape(roof,col,'#3c484f',.088)
 if kind=='slab':
  z+=art.shape(roof.buffer(-.165,join_style='mitre'),'none','#626f75',.064)
  z+=patch(B(a+.055,b+.037,c-.055,b+.13),'#d8dbd6')
  z+=patch(B(a+.04,d-.19,c-.04,d-.04),'#66777d',.86)
  if c-a>2.12 and d-b>1.98:z+=art.shape(B(a+.35,b+.4,a+.94,b+.98),'#bdc5c3','#6b777b',.082)
 elif kind=='gable':
  if c-a>d-b:
   z+=patch(B(a+.05,y,c-.05,d-.05),'#52646e',.35)
   z+=art.ln([(a+.07,y),(c-.07,y)],'#eef0ec',.075)
  else:
   z+=patch(B(x,b+.05,c-.05,d-.05),'#52646e',.36)
   z+=art.ln([(x,b+.07),(x,d-.07)],'#eef0ec',.078)
 else:
  z+=patch(sh.Polygon([(a+.045,b+.045),(c-.045,b+.045),(x,y)]),'#fffef3',.36)
  z+=patch(sh.Polygon([(c-.04,d-.04),(a+.04,d-.04),(x,y)]),'#52626c',.24)
  z+=patch(sh.Polygon([(c-.04,b+.04),(c-.04,d-.04),(x,y)]),'#53616a',.13)
 return z+'</g>'
def market_art():
 # All unbuilt space is either a planted threshold or a continuous public lane.
 z='<g data-market="苏活市场">'+art.shape(market,'#657376','#adb5b4',.112)
 # Extend the paving all the way into the stepped shop thresholds.
 spine=court(sh.Polygon([(0,18.33),(8.12,18.33),(9.56,16.70),(9.56,14.18),
                         (17.75,14.18),(19.35,13.61),(35.85,13.61),(35.85,15.95),
                         (19.35,15.95),(17.75,17.48),(17.75,20.14),(9.56,20.14),
                         (8.12,20.67),(0,20.67)]))
 paving=spine.union(parcel(26.02,2.62,28.58,23.75)).intersection(pavement)
 z+=art.shape(paving,'#889291')
 z+=art.shape(forecourt,'#3d4b50')
 z+=art.note(left+17.99,4.07,'苏活市场',2.02,'#f7ebcf',halo=.39)
 z+=art.grass(left+23.23,3.03,left+25.85,5.24)+art.canopy(left+24.53,4.08,.69)
 z+=art.grass(left+28.78,3.03,left+35.28,5.24)+art.trees(left+29.72,4.08,left+34.32,4.08,4,.63)
 z+='<g data-market-stalls="true" pointer-events="none">'
 z+=art.shape(translate(outlines,.09,.14),'#354045',more='opacity=".7"')
 for i,(g,k,a) in enumerate(stalls):z+=stall_art(g,k,a,i)
 z+=art.shape(outlines,'none','#2a3942',.173)
 z+=art.shape(outlines.buffer(-.158,join_style='mitre'),'none','#e3e8df',.08,'opacity=".83"')
 return z+'</g></g>'
def furniture_roof(g):
 # Two long clerestories repeat the glazing of the north atrium.
 z=art.shape(g.buffer(-.17,join_style='mitre'),'none','#e1cfad',.12)
 for y in [8.48,18.44]:
  z+=lightwell(12.64,y,4.43,1.56,4)
 return z
def lightwell(x,y,w,h,panes):
 horiz=w>h
 roof=soft(Box(x,y,w,h),min(w,h)*.39)
 z=art.shape(roof,'#557079','#465762',.18)
 z+=art.shape(roof.buffer(-.14),'none','#b7caca',.095)
 for k in range(1,panes):
  delta=k/panes-.5
  bar=Box(x+w*delta,y,.083,h) if horiz else Box(x,y+h*delta,w,.083)
  z+=art.shape(roof.intersection(bar),'#9fb3b9')
 z+=art.shape(roof.intersection(Box(x,y,w,.10) if horiz else Box(x,y,.10,h)),'#b7caca')
 return z
def mall_art():
 z='<g data-building="'+mall+'">'
 # The pedestrian street and boulevard open onto the same stone forecourt.
 z+=art.shape(B(west,2.6,36.2,bottom).intersection(land),'#788485')
 for x,u in [(9.48,16.10),(18.29,24.38),(25.50,31.02)]:
  z+=art.grass(x,3.15,u,4.73,r=.5)
  z+=art.trees(x+.85,3.88,u-.85,3.88,3,.54)
 for y,v in [(16,21),(26.12,29.62),(31.52,34.14)]:
  z+=art.grass(31.67,y,31.67+(y*.085-.37),v,r=.37)
  z+=art.trees(31.46+y*.046,y+.81,31.46+y*.046,v-.81,3 if y==16 else 2,.52)
 # Pale coping and shared floor connect the three volumes.
 z+=art.shape(soft(B(west,top,east,bottom),.44),'#455660','#263641',.20)
 z+=art.shape(soft(B(west+.16,top+.16,east-.16,bottom-.16),.32),'none','#d7c8aa',.12)
 z+=art.shape(B(west,22.04,east,25.14),'#5d6e72')
 z+=art.shape(B(16.20,top,18.20,22.04),'#62777e')
 for y in [5.88,7.96,10.04,12.12,17.22,19.30]:
  z+=art.ln([(16.2,y),(18.20,y)],'#9eb0b0',.08)
 # Splayed access from the west and north buildings onto the public square.
 for outline in [northmall,southmall,furn]:
  z+=art.shape(translate(outline,.09,.14),'#29383f')
  z+=art.shape(outline,'#485962','#283942',.12)
  z+=art.shape(outline.buffer(-.16,join_style='mitre'),'none','#e4cdaa',.125)
 walls=union([g for g,side in mall_grey]+[v[0] for v in suites.values()])
 for i,(g,side) in enumerate(mall_grey):
  a,b,c,d=g.bounds
  z+=art.shape(g,('#85949c','#93a0a5','#87959d','#9ba7a9','#80929d')[i%5],'#36454f',.12)
  # Trim the glass to the actual open frontage of the two deep end units.
  movement={'N':(0,-.45),'S':(0,.45),'E':(.45,0),'W':(-.45,0)}
  dx,dy=movement[side]
  front=(translate(g,dx,dy)-walls).intersection(mall_box)
  face=max(sh.get_parts(front),key=lambda v:v.area)
  x,y=sxy(face.centroid)
  line=face.intersection(Box(x,y,100 if not dx else .02,100 if dx else .02))
  l,t,r,bottom_edge=line.bounds
  if dx:
   x=a if dx<0 else c
   pane=B(x-.18,t+.07,x+.18,bottom_edge-.07)
  else:
   y=b if dy<0 else d
   pane=B(l+.07,y-.18,r-.07,y+.18)
  glass=(pane & g)-Box(x,y,.53,.53)
  z+=art.shape(glass,'#c1cdd0')
  z+=art.shape(g.difference(translate(g,0,-.16)),'#293940',more='opacity=".48"')
  if g.area>9.6:
   z+=art.shape(g.buffer(-.26,join_style='mitre'),'none','#cbd1d1',.065,'opacity=".65"')
  if (side=='S' and abs(d-21.36)<.01) or (side=='N' and abs(b-25.82)<.01):
   z+=art.shape(Box(x,n_base if side=='S' else s_top,1.03,.48),'#88908f')
 # A single inner balustrade and two seats frame the atrium.
 atrium=soft(Box(24.96,12.99,2.56,5.36),1.0)
 z+=art.shape(atrium.buffer(.24),'#374a54','#99a9aa',.08)
 z+=lightwell(24.96,12.99,2.56,5.36,5)
 # Short rest islands mark the two wider bays in the south gallery.
 for x,y in [(14.23,30.12),(25.84,30.20)]:
  z+=art.shape(soft(Box(x,y,2.09,.74),.35),'#354954')
  z+=art.shape(soft(Box(x,y-.05,1.94,.54),.23),'#718585')
  z+=art.shape(Box(x-.27,y-.065,1.21,.32),'#b9ab91')
  z+=art.canopy(x+.63,y-.09,.27,1)
 for x,y,w,h in [(21.91,bottom,2.26,.48),(west,23.59,.52,2.13),(east,23.59,.52,2.13),(17.2,top,1.66,.48),(18.20,14.65,.40,1.96),(24.96,n_base,2.84,.41),(17.64,s_top,2.82,.41)]:
  z+=art.shape(Box(x,y,w,h),'#788789')
  if w>h:
   for i in [-1,1]:z+=art.shape(Box(x+i*w/2,y,.32,.5),'#e5d3af')
  else:
   for i in [-1,1]:z+=art.shape(Box(x,y+i*h/2,.5,.32),'#e5d3af')
 # The word mark lies in the clear span of the passage, away from shop names.
 for x in [12.27,28.18]:
  z+=art.grass(x-1.01,22.19,x+1.01,23.04,r=.48)
  z+=art.trees(x-.55,22.59,x+.55,22.59,2,.41)
  z+=art.bench(x,24.69)
 z+='<g class="plaza-title">'+art.note(20.22,23.54,mall,1.73,'#ffedc8',halo=.35)+'</g>'
 return z+'</g>'
def details():
 z=market_art()
 # The south entrance continues out onto the café terrace.
 z+=art.shape(B(-13.34,23.75,-2.55,27.20),'#657376')
 z+=art.shape(B(-12.38,23.52,-9.82,25.6),'#889291')
 z+=art.shape(B(-10.04,27.20,-2.55,30.81),'#657171')
 for x in (-8.86,-6.59,-4.32):
  z+=art.shape(Box(x,29.01,.96,.96),'#c2ac8b','#514f4e',.078)
  for dy in [-.88,.88]:z+=art.shape(Box(x,29.01+dy,.68,.41),'#ad9478')
 z+=art.grass(-9.55,23.97,-2.91,25.84)+art.trees(-8.58,24.89,-3.85,24.89,4,.59)
 # Direct access from the pedestrian street.
 z+=art.shape(B(2.55,22.82,west,26.06),'#818987')
 for x in [4.14,7.49]:z+=art.bench(x,25.36)
 z+=mall_art()
 z+=art.grass(-33.21,45.87,-23.73,65.74)+art.trees(-31.8,47.35,-25.12,47.35,4,.81)+art.trees(-31.8,49.57,-25.12,49.57,4,.75)
 z+=art.grass(11.62,46.03,27.55,52.8)+art.trees(13.06,47.44,26.18,47.44,7,.79)+art.trees(13.06,51.3,26.18,51.3,7,.77)
 for x in (-1.94,1.94):
  for i,y in enumerate([3.57,11.52,17.64,23.7,27.49,33.78,39.46,45.15,51.78]):z+=art.canopy(x,y,.49,i)
 for i,g in enumerate(grey):
  z+=art.roof(g,i+15)
 return z
def site(n):
 g,p,side,state,txt,sz=facades[n]
 angle=turns.get(n,0)
 center=sxy(g.centroid)
 if angle:
  g=rotate(g,-angle,origin=center)
  p=sxy(rotate(P(p),-angle,origin=center))
 x,y=p
 tone={'建议':'#d6bcfa','规划':'#abcde4','计划':'#ffda73','原型':'#8fe5db'}[state]
 fill={'花店':'#8d805c','超市':'#9b896b','水果店':'#a38b65','蔬菜店':'#7c8e6c','肉店':'#a3776d',
       '帽子披萨':'#a17e6a','“猎人”麦芽酒馆':'#a48766','熊猫大厨辣椒炒肉':'#9d806b',coffee:'#97866e',
       '松树洞':'#91836b','星月夜':'#847b94','新天地家具城':'#998c79','渔具店':'#789295','运动器材店':'#798e9d',
       '千禧年唱片店':'#877987','服装店':'#9b8179','伊卡洛斯书店':'#818d81'}[n]
 dx,dy={'W':(.46,0),'E':(-.46,0),'S':(0,-.46),'N':(0,.46)}[side]
 small=sections[n] in (hall,mall) and n!='超市'
 if small:dx,dy=dx*.65,dy*.65
 z=f'<g data-place="{n}" data-kind="{state}" transform="rotate({angle} {center[0]} {center[1]})">'+art.shape(g,fill,'#28343e',.17,'class="site"')
 z+=art.shape(g.difference(translate(g,0,-.38)),'#35434b',more='opacity=".52"')
 z+=art.shape(g.difference(translate(g,.18,.21)),'#d0d5d1',more='opacity=".6"')
 z+=art.shape(g.buffer(-.32,join_style='mitre'),'none','#cdd3cf',.069,'opacity=".72"')
 trim='#d3c7df' if n in ('星月夜','千禧年唱片店') else '#c3d6da' if n in ('运动器材店','渔具店') else '#e0caa2'
 z+=art.shape(g.difference(translate(g,dx,dy)),trim)
 if n in ('花店','水果店','蔬菜店','肉店'):
  alt={'水果店':'#b18357','蔬菜店':'#758b64','肉店':'#a9685f'}.get(n,'#a69373')
  a,b,c,d=g.bounds
  for i in range(7):
   if dx:
    stripe=B(c-.33,b+i*(d-b)/7,c,b+(i+1)*(d-b)/7)
   else:
    start=d-.33 if side=='S' else b
    stripe=B(a+i*(c-a)/7,start,a+(i+1)*(c-a)/7,start+.33)
   z+=art.shape(stripe,trim if i%2 else alt)
 depth,width=(.76,1.02) if small else (1.13,1.64)
 z+=art.shape(g.intersection(Box(x,y,depth if dx else width,width if dx else depth)),'#474846')
 if n=='超市':
  for i in range(6):
   z+=art.shape(Box(g.bounds[0]+1.48+i*1.86,4.39,1.33,.61),'#796d5c')
  z+=art.shape(Box(g.centroid.x,9.81,9.46,.33),'#796d5c',more='opacity=".62"')
 if n=='新天地家具城':
  z+=furniture_roof(g)
 cx,cy=sxy(g.centroid)
 label=n.split('·')[0]
 cx+=dx*.45
 cy+=dy*.4-.06
 halo=.29 if small else .42
 if n=='新天地家具城':cx=12.64;cy=13.50
 if n=='花店':cx-=.16
 if sections[n]==food or n=='渔具店':halo=.34
 if n=='星月夜':cx-=.13;cy+=.04
 if n=='水果店':cy+=.04
 split={'“猎人”麦芽酒馆':4,'熊猫大厨辣椒炒肉':4,'千禧年唱片店':3,'新天地家具城':3}.get(n)
 if split:
  z+=f'<g transform="translate({cx:.3f} {cy:.3f}) rotate({-deg:.3f})">'
  off=sz*(.6 if small else .66)
  z+=art.note(0,-off,label[:split],sz,'#fffaf2',halo=halo)
  z+=art.note(0,off,label[split:],sz,'#fffaf2',halo=halo)+'</g>'
 else:
  z+=art.note(cx,cy,label,sz,'#fffaf2',rot=-deg-angle,halo=halo)
 return z+dot(x,y,.295 if small else .346,tone,'#202831',.115 if small else .126)+'</g>'
def draw(interactive=False):
 z=roadsheet()+details()
 if interactive:
  for i,(n,(g,p,s,t,txt,sz)) in enumerate(facades.items()):
   if t=='建议':z+=art.roof(g,i)
  z+='<g data-layer="empty" pointer-events="none">'+''.join(art.shape(g.buffer(-.56,join_style='mitre'),'none','#d3dedf',.131,'stroke-dasharray=".55 .35"')for g in spares)+'</g>'
 z+=''.join(site(n) for n in facades)
 return wrap(z)
