from nbdata import *
import twelve
from shapely.affinity import translate
INFO={
 'campus':('01','大学城','柏林大学','柏林大学东门外是市立图书馆，过学院南街可到大学城体育馆。'),
 'home':('02','第十二街','210 号公寓','210 号楼北面是共用庭院。走出单元门，向东过第十二街就是便利店。'),
 'shops':('03','苏活商店街','苏活商店街','从街心路进苏活市场，出东门就是步行街。')}
# Coordinates are relative to the cropped extent, except for the pedestrian street, which uses its own rotated grid.
deg=math.degrees(math.atan2(10.9176,108.4436))
def absolute(k,g):
 if k=='shops':return translate(rotate(g,deg,origin=(0,0)),1566.7946,661.5564)
 x,y=(1041,790) if k=='campus' else (1471,594)
 return translate(g,x,y)
def pt(k,x,y):return sxy(absolute(k,sh.Point(x,y)))
def geom(k,p):
 if hasattr(p,'geom_type'):return absolute(k,p)
 return absolute(k,sh.box(*p) if isinstance(p[0],(int,float)) else sh.Polygon(p))
items=[];faces={};coords={};positions={};entrances={};extras={};origins={}
def add(k,n,p,door,side,source,desc,tag=None):
 face=geom(k,p);faces[n]=face
 x,y=pt(k,*door);entrances[n]=x,y
 origins[n]=p
 positions[n]=tag
 a,b=sxy(face.centroid)
 items.append((k,n,round(a,3),round(b,3),side,source,desc))
def C(*a):add('campus',*a)
def H(*a):add('home',*a)
def S(*a):add('shops',*a)
def rect(a,b,c,d):
 return sh.box(a,b,c,d)
def merge(*p):
 return sh.union_all([x if hasattr(x,'geom_type') else sh.box(*x) for x in p])
def poly(*pts):return sh.Polygon(pts)
def strip(x,y,w,h,angle=-4):
 return rotate(Box(x,y,w,h),angle,origin=(x,y))
# Each floor plate is split into two complete rows. North doors serve the back lane,
# south doors face University North Street. Columns are ordered west to east.
frontages=[(1.48,20.86,15.64,5.72,-5.2),(22.32,19.12,14.25,5.15,-3.4)]
def frontage_geom(i,g):
 x,y,_,_,angle=frontages[i]
 return translate(rotate(g,angle,origin=(0,0)),x,y)
shop_grid=[
 (['822便利店','822便利店',None,None,None],
  ['822便利店','822便利店',None,None,'文印店']),
 ([None,None,None,None],
  ['旧天堂书店','旧天堂书店','旧天堂书店',None])]
bays={}
for i,rows in enumerate(shop_grid):
 _,_,width,depth,_=frontages[i]
 for row,tenants in enumerate(rows):
  for col,tenant in enumerate(tenants):
   u=width/len(tenants)
   bays[i,row,col]=(tenant,rect(col*u,(row-2)*depth/2,(col+1)*u,(row-1)*depth/2))
shop_angles={}
def storefront(n,desc,status='建议'):
 cells=[(i,cell) for (i,r,c),(tenant,cell) in bays.items() if tenant==n]
 i=cells[0][0]
 shop_angles[n]=frontages[i][4]
 local_shop=merge(*(cell for _,cell in cells)).simplify(.001)
 g=frontage_geom(i,local_shop)
 face=merge(*(cell for (block,row,col),(tenant,cell) in bays.items() if row==1 and tenant==n))
 point=frontage_geom(i,sh.Point(face.centroid.x,0))
 C(n,g,sxy(point),'S',status,desc,(*sxy(g.centroid),1.62))
# Measured from the same north-up V15 block as the previous plan.
warehouse=rect(3.87,80.75,14.48,90.58)
campus_bounds=poly((.95,29.64),(11.8,28.28),(14.1,31),(24.9,31),(27.2,26.58),(46.95,25.7),(46.95,60.6),(69.95,60.6),(69.95,94.16),(1.98,94.16),(.95,93.13))
# The east wing closes the teaching courtyard. Rooms inside share a west entrance.
teaching=rect(24.5,32.82,43.85,48.55).difference(rect(32.32,37.26,37.93,44.11))
C('教学楼',teaching,(24.5,40.68),'W','计划','从正门沿林荫道向南，教学楼和行政楼隔路相望。教学楼围绕采光庭院布置，东翼设实验室。',(28.41,40.68,2.08))
C('行政楼',rect(3.87,33.27,14.48,43.51),(14.48,40.25),'E','计划','正门进来后在林荫道西侧。教务处设在楼内，D4 弗洛来这里办复学手续并遇见帕尔。',(9.17,38.39,1.97))
# Same three wings and courtyard, translated as one complex with the west door on the central avenue.
hall=rect(24.5,64.25,37.4,76.25)
office=rect(40.35,64.25,51.1,68.55)
music=rect(40.35,71.95,51.1,76.25)
gallery=merge((37.3,65.15,40.45,66.6),(37.3,73.9,40.45,75.35),(49.55,68.45,51.1,72.05))
art_shift=15.41
hall,office,music,gallery=[translate(g,0,art_shift) for g in (hall,office,music,gallery)]
art=merge(hall,office,music,gallery).simplify(.01)
C('大学艺术中心',art,(24.5,87.86),'W','规划','College Art Center（CAC）。从林荫道进入礼堂前厅，北廊通往 CAC 办公室，南廊通往琴房和排练室。三处共用一个地图地点。',(30.95,85.69,1.85))
C('活动中心',rect(3.87,64.25,14.48,76.25),(14.48,72.45),'E','计划','与食堂隔着林荫道，南侧是仓库。园艺社团和其他社团共用这里的活动室。进楼后再选社团活动。',(9.175,70.25,2.01))
dining=rect(24.5,65.34,41.7,75.17)
coffee=rect(45.15,70.255,53.75,75.17)
C('日巴克咖啡',coffee,(49.45,70.255),'N','计划','食堂东侧的小咖啡店。北门朝向树院，门外有几张桌子。可以在这里兼职。',(49.45,72.7125,1.89))
C('食堂',dining,(33.1,65.34),'N','建议','校园广场以南、大学艺术中心以北，与日巴克咖啡共用一处用餐庭院。',(33.1,70.25,2))
lib=rect(51.35,29.12,78.75,49.08)
south_lib=rect(73.25,63.15,86.42,91.43)
south_door=(73.25,78.44)
C('市立图书馆',lib,(65.05,49.08),'S','原型','从柏林大学东门出校就是主馆。南馆正对食堂和艺术中心之间的侧门。两馆共用一张地点卡，选择阅读后可搭配书籍。',(65.05,39.10,2.58))
gym=rect(94.1,44.25,147.32,55.68)
track=rect(91.75,25.27,119.85,40.95).buffer(-7.82).buffer(7.82,quad_segs=32)
courts=[rect(x,26.98,x+5.98,39.24) for x in (122.3,129.24,136.18,143.12)]
track_door=(105.8,40.95)
court_door=(125.29,39.24)
C('大学城体育馆',gym,(120.71,55.68),'S','规划','学院南街东侧的三校共用场馆。室内馆面向哈特公学，北面并排布置田径场和四片露天球场。各场地共用一张地点卡。',(120.71,49.965,2.12))
shared_sites=('市立图书馆','大学城体育馆')
def area_name(k,n):
 if k=='shops':return '苏活商店街 · '+shopplan.sections[n]
 if k!='campus':return INFO[k][1]
 if n in shared_sites:return '大学城 · 三校共享区'
 return '大学城 · 校外商业区' if entrances[n][1]<813 else '柏林大学 · 校内'
storefront('822便利店','在国会西街与大学北街的转角，前后两排各占两间。入口朝大学北街，可在这里购物或兼职。','计划')
storefront('文印店','在小吃街西侧的巷口，占大学北街一侧的一间铺面。可以复印讲义、打印材料。')
storefront('旧天堂书店','从柏林大学正门过街，右边连着的三间铺面就是书店。入口朝大学北街。','计划')
# Each side of the lane shares a shallow shop arcade, a courtyard and rear rooms.
west=rect(1.1,-5.92,17.45,11.35).difference(rect(4.6,-2.32,12.6,7.7))
east=rect(21.55,-5.92,36.1,11.35).difference(rect(26.3,-2.32,32.6,7.7))
lane=merge(west,east)
C('大学城小吃街',lane,(21.55,9.57),'W','规划','从文印店和旧天堂书店之间转进小吃街。三级路两边各有半个街坊的餐饮铺面，穿过店廊可以进内院。整条街共用一个地点。',(19.5,2.75,2.18))
# The restaurant occupies the new parcel on the west side of the technical university.
restaurant=rect(41.95,-5.92,56.05,2.87)
dining_gate=(49,2.87)
C('庭院餐厅',restaurant,dining_gate,'S','规划','斯普利工业大学西侧的高档餐厅。从旧天堂书店绕到后巷，向东穿过小街，沿树院走到正门。适合约会或聚餐，店名暂定。',(49,-1.55,2.08))
twelve.attach(H)
import shopplan
shopplan.attach(S)
north=pt('shops',*shopplan.gate)
reserve={
'campus':[frontage_geom(i,cell) for (i,r,c),(tenant,cell) in bays.items() if tenant is None],
'home':twelve.unused,
'shops':shopplan.spares}
for k in reserve:reserve[k]=[geom(k,q)for q in reserve[k]]
