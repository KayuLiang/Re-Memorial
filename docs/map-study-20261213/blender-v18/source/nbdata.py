import sys
sys.path.insert(0,'../deps')
from p15src import *
zones={'campus':(1012,782,186,104.625),'home':(1468,588.6,84,59.4),'shops':(1517.6,653,86.8,61.38)}
D=Path('export')
D.mkdir(exist_ok=True)
def save(n,txt):(D/n).write_text(txt,encoding='utf8')
def window(k):
 x,y,w,h=zones[k]
 return sh.box(x,y,x+w,y+h)
def raw(k):
 x,y,w,h=zones[k]
 layers=''.join(ET.tostring(group(s,id),encoding='unicode') for id in ['terrain','base','landforms','contours','botanic','water','secondary','arterial','rail'])
 if k in ('home','shops'):layers+=ET.tostring(group(xml('access'),'tertiary'),encoding='unicode')
 save(k+'-v15.svg',f'<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="{1500*h/w:.4f}" viewBox="{x} {y} {w} {h}" stroke-linejoin="round" stroke-linecap="round">'+layers+'</svg>')
railshape=sh.union_all([sh.LineString(ring(p)) for p in group(s,'rail')[6].get('d').split('M')[1:]])
local={t:sh.from_wkt(w)for t,_,w in read('local-roads')[1:]}
stations={r[0]:(float(r[6]),float(r[7]),' · '.join('、'.join(x for x in r[3:5]if x).split('、')))for r in read('stations')[1:]}
from shapely.affinity import rotate
def Box(x,y,w,h,turn=0):
 a=sh.box(x-w/2,y-h/2,x+w/2,y+h/2)
 return rotate(a,turn) if turn else a
def trace(g):
 if g.is_empty:return ''
 if g.geom_type=='Polygon':return trace(g.exterior)+''.join(trace(l)for l in g.interiors)
 if g.geom_type in ['LineString','LinearRing']:return 'M'+' '.join(f'{x:.3f},{y:.3f}' for x,y in g.coords)+('Z'if g.is_closed else '')
 return ''.join(trace(h)for h in g.geoms)
def path(g,col='none',w=0,stroke='none',more=''):
 t=g if isinstance(g,str)else trace(g)
 if not t:return ''
 return f'<path d="{t}" fill="{col}" stroke-width="{w}" stroke="{stroke}" fill-rule="evenodd" {more}/>'
def text(x,y,t,size=5,fill='#fff',weight=500,rot=0,anchor='middle',halo=0,hcol='#191f25',style=''):
 return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" transform="rotate({rot:.1f} {x} {y})" stroke="{hcol if halo else "none"}" stroke-width="{halo}" paint-order="stroke" {style}>{escape(t)}</text>'
def dot(x,y,r,c,edge='none',w=0):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{edge}" stroke-width="{w}"/>'
def buffer(g,w):return g.buffer(w,quad_segs=6)
def drawpoly(pts):return sh.Polygon(ring(pts))
def union(gs):return sh.union_all(list(gs))
