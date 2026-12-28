from blocks import *
def R(n):
 g=local[n] if n in local else roads[n][1]
 return translate(g,-1041,-790).intersection(rect(-61,-26,168,108))
def campus_y(x):
 g=R('大学北街')
 return g.interpolate(g.project(sh.Point(x,24))).y
# At district scale the two neighbouring campuses are single massing studies.
schools=[('斯普利工业大学',poly((39.7,-19),(109.55,-19),(109.55,12.45),(58.25,13.89),(58.25,-10.4),(40.29,-10.4))),
         ('哈特公学',poly((92.78,61),(148.95,61),(148.95,111),(98.2,111)))]
def cluster():
 return schools+[('',g)for g in [
 rect(-32,-10,-21.4,8.12),rect(-17.2,-10,-7.1,2.42),
 rect(-32,14.4,-22.65,24.2),strip(-13.21,19.13,13.85,6.66,-9),
 rect(-32,36.1,-7.25,42.3),rect(-32,46,-23,58),rect(-15.35,46,-7.25,58),
 rect(-32,66.1,-21.4,88.45),rect(-17.2,66.1,-7.1,73.3),rect(-17.2,81.1,-7.1,88.45),
 rect(114.8,-11,124.1,13.9),rect(127.38,-11,147.1,-.65)]]
def district(shape,stroke,walk,mark,row,neutral,surface,stairs,patch):
 shape(rect(-60,-26,170,111),'#343d45')
 shape(poly((0,-15),(37.99,-15),(38.66,-9.8),(57.55,-9.8),(57.55,15.1),(37.92,18.6),(.34,21.25)),'#464440')
 for g in [rect(-21.1,45.75,-17.2,58.1),rect(-16.9,75.25,-7.1,79.15)]:
  patch(g,'#40564f')
 # Continuous public esplanade from the east exit to the track. The street lies above it.
 shape(poly((46.95,22.7),(153,20),(153,59),(90,59),(94,95.5),(69.95,95.5),(69.95,60.6),(46.95,60.6)),'#404f58')
 # In the close-up, the through streets stop at the two unexpanded school plots.
 streets=[(R('国会西街'),4.65),(R('学院南街').intersection(rect(60,20.5,110,110)),4.65),(R('大学北街'),5.95),(R('图书馆路'),4.65),(R('市府路'),6.45)]
 for off,c in [(0,'#68727b'),(1.07,'#202830')]:
  for g,w in streets:stroke(g,c,w-off,'stroke-linecap="butt"')
 for g,w in streets:stroke(g,'#767f87',.105,'stroke-dasharray="1.25 .91"')
 for n in ['118','120','122','148','159']:
  g=R(n)
  stroke(g,'#232b31',2.14 if n in ('148','159','120') else 1.78,'stroke-linecap="butt"')
 for p in [[(-32,44),(-2.2,44)], [(-19.25,44),(-19.25,61.9)], [(-19.25,61.9),(-19.25,91.1),(-2.2,91.1)], [(-19.25,77.25),(-2,77.25)],[(-2,13.33),(39.68,11.99),(49,11.69)]]:
  walk(p,1.02,'#242f36')
 # The west block now reads as a continuation of the residential street.
 walk([(-19.25,-12),(-19.25,11.27)],1.02,'#242f36')
 patch(rect(-17.2,4.05,-7.1,8.12),'#40564f')
 row((-15.78,6.08),(-8.53,6.08),4,.74)
 # A forecourt shares the east end of the bookshop lane with the street-side approach.
 shape(rect(41.95,2.62,56.05,13.84),'#6d7472')
 shape(rect(47.93,2.63,50.07,16.2),'#8b918a')
 shape(poly((40.4,11.44),(47.95,11.19),(47.95,12.22),(40.4,12.47)),'#8b918a')
 for x1,x2 in [(41.95,44.38),(53.62,56.05)]:
  patch(rect(x1,3.36,x2,10.68),'#455f54')
  row(((x1+x2)/2,4.55),((x1+x2)/2,9.51),3,.86)
 for x in (46.15,51.85):
  for y in (5.04,8.45):
   neutral(rect(x-.63,y-.41,x+.63,y+.41),'#c5bca8','#535954',.13)
   for dy in (-.83,.83):shape(rect(x-.42,y+dy-.115,x+.42,y+dy+.115),'#a79e8a')
 patch(rect(50.99,11.53,56.05,13.84),'#455f54')
 row((52.24,12.66),(54.77,12.66),2,.74)
 # The commercial street is clear from the shop fronts to the north pavement.
 # The entrance to the university faces a continuous public pavement.
 shape(poly((.33,22.41),(2,22.20),(14.23,20.82),(26.4,19.87),(40.61,19.16),(75,17.78),(110,17.14),(110,14.09),(51,15.87),(39.08,16.24),(39.17,17.66),(22,18.58),(17.2,18.96),(.33,20.44)),'#747f80')
 for i,(_,_,w,h,_) in enumerate(frontages):
  body=frontage_geom(i,rect(0,-h,w,0))
  shape(translate(body,.14,.32),'#253038')
  shape(body,'#555f69','#222c33',.18)
  for (block,r,col),(tenant,cell) in bays.items():
   if block!=i:continue
   a,b,c,d=cell.bounds
   shape(frontage_geom(i,cell),'#57636e' if r==0 else '#606e79','#2c3740',.17)
   # A short threshold faces the public side of each still available shop.
   xmid=(a+c)*.5
   yedge=b+.27 if r==0 else d-.27
   shape(frontage_geom(i,rect(xmid-.61,yedge-.11,xmid+.61,yedge+.11)),'#a1acb2')
 for xx in [61.55,76.1,90.65]:
  yy=15.15-(xx-54)*.03
  gg=strip(xx+3.8,yy,10.42,1.42,-1.7)
  patch(gg,'#344940')
  row((xx,yy+.11),(xx+7.6,yy-.11),4,.63)
 stroke(sh.LineString([(19.5,-13),(19.5,19.9)]),'#716f62',3.65,'stroke-linecap="butt"')
 stroke(sh.LineString([(19.5,-13),(19.5,19.9)]),'#252d31',2.92,'stroke-linecap="butt"')
 for a,b in [(4.6,12.6),(26.3,32.6)]:
  patch(rect(a+.23,-2,b-.25,7.16),'#40574e')
  for y in (-.55,5.81):row((a+1.46,y),(b-1.55,y),2,.72)
 for a,b,i in [((-26.8,33.34),(-7.3,33.34),10),((-26,59.92),(-7,59.92),10),((-16.55,64.55),(-7.55,64.55),5),((-28,92.7),(-7,92.7),11),]:
  row(a,b,i,.6)
 patch(rect(127.38,2.72,147.10,13.9),'#47665b')
 for yy in [4.34,12.28]: row((129.03,yy),(145.46,yy),6,.88)
 for n,g in cluster()[2:]:surface(g,'#515d67','#202a32')
 mark(-2,48.9,'国会西街',2.05,'#d3d8df',600,.48,90)
 mark(85.85,35.58,'学院南街',2.05,'#dce3e7',600,.49,82)
 mark(153,39.1,'市府路',2.16,'#dce3e7',600,.49,90)
 mark(48.78,15.73,'大学城商业区',1.94,'#f5f0df',600,.46,-2.3)
 for name,g in schools:
  north=name=='斯普利工业大学'
  roof=translate(g,-.84,-1.94).intersection(g)
  shape(translate(g,.41,.54),'#232a30')
  shape(g,'#849099')
  shape(g.difference(roof).intersection(translate(g,0,-1.94)),'#a0abb0')
  shape(roof,'#c7ced1','#e3e8e9',.13)
  mark(83.9 if north else 120.8,1.75 if north else 78.8,name,3.03,'#2d3841',600,0)

