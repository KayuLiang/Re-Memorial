# Layout is in the same V15 map coordinates as the street data, relative to (1471,594).
from nbdata import *
from shapely.affinity import translate
def world(g):return translate(g,1471,594)
def here(g):return translate(g,-1471,-594)
B=sh.box
L=sh.LineString
P=sh.Point
frame=B(-34,-29,127,122)
street_ids=['苏活街','社区街','第十二街','街心路','205','206','281','282','283','284']
axes={n:here(local[n] if n in local else roads[n][1]).intersection(frame)for n in street_ids}
# The street width ratio remains 12:8. At district zoom the same centrelines are drawn narrower.
half={n:(1.2 if n in local else 1.8) for n in axes}
edge={n:half[n]+(.71 if n in local else .8) for n in axes}
def ribbons(width):return sh.union_all([g.buffer(width[n],join_style='mitre') for n,g in axes.items()])
carriage=ribbons(half)
public=ribbons(edge)
land=frame-public
def block(x,y):return next(g for g in land.geoms if g.contains(P(x,y)))
nw,mid,ne,sw,south,se=[block(x,y)for y in [15,40]for x in [10,40,72]]
# Carve full-depth lots between a continuous street wall and the interior gardens.
lots=[]
places={}
unused=[]

def lot(site,x1,y1,x2,y2,n='',spare=False):
 g=site.intersection(B(x1,y1,x2,y2))
 lots.append(g)
 if n:places[n]=g
 if spare:unused.append(g)
 return g
def row(site,y1,y2,xs,names={},spares=(),gaps=()):
 for i,(a,b) in enumerate(zip(xs,xs[1:])):
  if i not in gaps:lot(site,a,y1,b,y2,names.get(i,''),i in spares)
def wing(site,x1,x2,ys,names={},spares=(),gaps=()):
 for i,(a,b) in enumerate(zip(ys,ys[1:])):
  if i not in gaps:lot(site,x1,a,x2,b,names.get(i,''),i in spares)
# West block: a community hall and gym share the same street facing the apartment.
# A single civic corner follows the oblique line of Community Street.
row(nw,-6,9.16,[-10,1.54,9.15],{1:'老橡树餐厅'})
lot(nw,9.15,-6,24,11.08,'社区活动中心')
lot(nw,-10,9.16,1.54,17.22)
row(nw,17.22,28,[-10,2.84,10.6,24],{2:'铁熊健身房'})

# North-facing terraces on the far side of the garden, then the six stair cores of No. 210.
row(mid,-9,3.82,[22,32.62,39.89,47.05,56],spares=(3,))
lot(mid,22,3.82,30.12,9.87)
lot(mid,49.94,3.82,56,9.87,spare=True)
# Ground-floor passages are open under both end wings. All six stairs face the common yard.
unit={}
left,centre,right=30.07,39.74,49.41
top,inner_top,inner_bottom=11.0,15.59,20.98
gate_y=18.25
passage=B(22,gate_y-.82,56,gate_y+.82)
unit['A']=lot(mid,centre,inner_bottom,right,28,'家')
unit['B']=lot(mid,left,inner_bottom,centre,28)
unit['C']=lot(mid-passage,22,top,left,28)
unit['D']=lot(mid,left,top,centre,inner_top)
unit['E']=lot(mid,centre,top,right,inner_top)
unit['F']=lot(mid-passage,right,top,56,28)
lobbies={'A':(44.575,inner_bottom),'B':(34.905,inner_bottom),'C':(left,16.42),
         'D':(34.905,inner_top),'E':(44.575,inner_top),'F':(right,16.42)}
rooms={letter:(301+2*i,302+2*i) for i,letter in enumerate(unit)}

# Shops face the street. All other units occupy whole bays in the blocks.
# North/south parcels behind the shops. Two narrow service passages run through to the back.
wing(ne,56,66.85,[-12,1.19,7.3,13.78,19.72,29],{2:'泡泡自助洗衣房',4:'822便利店·第十二街店'},(1,3))
wing(ne,69.11,77.14,[-12,2.38,10.14,17.92,29])
wing(ne,81.12,93,[-12,4.4,15.86,29])
# The two halves of the park meet across Streetheart Road, not across the lane to the east.
grove=block(2,72)
park=sh.union_all([sw,grove])
places['十二号公园']=park
# Park-facing parallel east-west walk-ups. The shops have their own street edge.
row(south,27,35.76,[23,32.57,42.74,55],{2:'圣唐纳德面包房'})
row(south,39.25,46.14,[23,34.57,42.44])
row(south,50.72,64,[23,34.57,44.11,55],spares=(2,))
lot(south,44.11,35.76,55,42.87,spare=True)
lot(south,44.11,42.87,55,50.72,'地下铁餐吧')
# Opposite the park: two deep back-to-back rows and a separate commercial frontage.
row(se,28,36.23,[55,67.54,75.49,83.16,94],{0:'四郎河粉'})
wing(se,55,64.35,[36.23,42.61,48.24,54.94],spares=(0,2))
row(se,36.23,43.19,[67.54,75.49,83.16,94])
row(se,46.02,54.94,[68.1,81.63,94])
row(se,54.94,67,[55,64.35,72.54,81.63,94])
# Return map and perimeter view show the far side of the streets, too.
fringe=[]
for b in [block(-16,19),block(36,-15),block(75,-15)]:
 for piece in sh.get_parts(b.difference(b.buffer(-6.2,join_style='mitre'))):
  fringe.append(piece)
for x,y,ys in [(108,12,[-18,-.06,10.11,19.4,29]),(108,43,[27,40.74,51.53,59,74])]:
 edge_land=block(x,y)
 for a,b in zip(ys,ys[1:]):
  fringe.append(edge_land.intersection(B(92,a,102 if y==12 else 109,b)))
  fringe.append(edge_land.intersection(B(105.8 if y==12 else 112,a,135,b)))
for a,b in [(58,73),(76.8,87),(90.5,100),(103,117)]:
 for x,u in [(12,35.79),(35.79,56)]:fringe.append(block(40,66).intersection(B(x,a,u,b)))
def door(n,side,at):
 g=places[n]
 s=L([(-20,at),(110,at)]) if side in 'WE' else L([(at,-20),(at,80)])
 a,b,c,d=s.intersection(g).bounds
 return {'W':(a,at),'E':(c,at),'N':(at,b),'S':(at,d)}[side]
branch='822便利店·第十二街店'
details=[
 ('家','N',44.575,'正文','第十二街 210 号 301 室。沿第十二街从东侧门洞进院，左手第一处楼梯上三楼，和 302 室共用楼梯间。'),
 (branch,'W',23.45,'计划','第十二街东侧的街角分店。出门向右走就到洗衣房。可以买日常用品，也可以来问兼职。'),
 ('四郎河粉','W',33.43,'计划','第十二街东侧的街角小馆。招牌是大碗河粉，配料和辣度可以自己选。'),
 ('圣唐纳德面包房','E',32.66,'计划','第十二街西侧，隔街正对四郎河粉。清晨供应现烤面包和早餐卷。'),
 ('地下铁餐吧','E',46.71,'计划','从面包房沿第十二街往南走，隔一个铺面就是餐吧。可以自选面包、夹馅和酱料，现场制作长卷三明治。'),
 ('老橡树餐厅','N',5.345,'规划','社区活动中心西边的家庭餐厅，正门朝社区街。两三个人可以点一份炖牛肉、半只烤鸡，再配土豆泥和浓汤。'),
 ('十二号公园','E',39.42,'计划','the Park XII。北园有大草坪、慢跑道和儿童活动区。向南过街心路，沿湖边步道可到木平台和露天球场。'),
 ('铁熊健身房','E',22.06,'计划','在十二号公园北面，沿街入口朝东。可以在这里使用健身卡和训练器材。'),
 ('泡泡自助洗衣房','W',10.55,'建议','沿 822 便利店门前的人行道往北走。店里有自助洗衣机、烘干机和等候长椅。'),
 ('社区活动中心','E',4.91,'建议','和健身房在同一侧，入口面向公寓。可安排邻里活动和志愿服务。')]
doors={n:door(n,side,at)for n,side,at,*_ in details}
def attach(H):
 for n,side,at,status,note in details:
  H(n,places[n],doors[n],side,status,note)
def projected(n,xy,offset=0):
 g=axes[n]
 return sxy(g.interpolate(g.project(P(*xy))+offset))
def vx(n,y):
 return axes[n].intersection(L([(-30,y),(124,y)])).x
def hy(n,x):
 return axes[n].intersection(L([(x,-22),(x,80)])).y
def point_along(n,xy):
 g=axes[n]; d=g.project(P(*xy));a=g.interpolate(d-.3);b=g.interpolate(d+.3)
 angle=math.degrees(math.atan2(b.y-a.y,b.x-a.x))
 return (*sxy(g.interpolate(d)),(angle+90)%180-90)
def centre_y(x):return axes['281'].intersection(L([(x,-22),(x,80)])).y-1.555
cross_y=axes['281'].intersection(axes['第十二街']).y-2.16
def quick_route():
 x0,y0=doors['家'];x1,y1=doors[branch]
 return L([(x0,y0),(x0,gate_y),(vx('第十二街',gate_y)-2.2,gate_y),
           (vx('第十二街',cross_y)+.001-2.2,cross_y-.053),
           (vx('第十二街',cross_y)+2.2,cross_y+.053),(vx('第十二街',y1)+2.2,y1),(x1,y1)])
def return_line(market):
 p=here(P(*market))
 def northwalk(x):return x,hy('街心路',x)-2.2
 def eastwalk(y):return vx('282',y)+1.555,y
 x,y=doors['家']
 q=[sxy(p),(84.51,hy('街心路',84.51)+2.2),northwalk(84.95),
    northwalk(56.8),northwalk(52.35),northwalk(24.72),eastwalk(29.05),
    (25.04,28.92),(25.47,28.92),(25.50,25.77),eastwalk(25.77),eastwalk(gate_y),(x,gate_y),(x,y)]
 return world(L(q))
