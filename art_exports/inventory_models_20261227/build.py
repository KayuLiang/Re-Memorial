"""Seven inventory props. Blender 5.2, Cycles + Freestyle.
blender -b --factory-startup --python build.py
Append -- study for draft renders, optionally followed by individual prop names.
Append -- map to update the map, contact sheet and scene only.
"""
import math
import random
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Euler

out = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
study = 'study' in args
dest = Path('E:/ChatGPT/Temp/rememorial-inventory-models') if study else out
dest.mkdir(exist_ok=True, parents=True)
gui = out.parents[1]/'game'/'gui'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples = 5 if study else 18
scene.cycles.max_bounces=4
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
scene.world=bpy.data.worlds.new('North light')
scene.world.color=(.315,.354,.415)
scene.render.use_freestyle=True
style=bpy.context.view_layer.freestyle_settings
ink_group=bpy.data.collections.new('Outline details')
scene.collection.children.link(ink_group)
outline=style.linesets[0]
outline.linestyle=bpy.data.linestyles.new('Outer contour')
inner=style.linesets.new('Inner seam')
inner.linestyle=bpy.data.linestyles.new('Seam ink')
for line in (outline,inner):
    line.select_crease=False
    line.select_border=False
    line.select_silhouette=line==inner
    line.select_external_contour=line==outline
    line.select_material_boundary=False
    line.linestyle.color=(.008,.009,.016)
    line.linestyle.caps='ROUND'
inner.select_by_collection=True
inner.collection=ink_group
sin,cos,tau,rad=math.sin,math.cos,math.tau,math.radians
font=bpy.data.fonts.load(str(gui/'hud_sticker/fonts/NotoSansSC-Black.ttf'))
number=bpy.data.fonts.load(str(gui/'hud_sticker/fonts/BarlowCondensed-BlackItalic.ttf'))
serif=bpy.data.fonts.load(str(gui.parent/'fonts/source-han-serif/SourceHanSerifSC-SemiBold.otf'))

def rgb(code):
    c=np.array(list(bytes.fromhex(code)),dtype='f')/255
    return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)

def material(name,code,rough=.52,metal=0,grain=None,tex=None):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb(code),1)
    nodes,links=m.node_tree.nodes,m.node_tree.links
    shader=nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb(code),1)
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metal
    if grain:
        frequency,strength,distance=grain
        noise=nodes.new('ShaderNodeTexNoise')
        noise.location=(-650,-80)
        noise.inputs['Scale'].default_value=frequency
        noise.inputs['Detail'].default_value=3
        bump=nodes.new('ShaderNodeBump')
        bump.location=(-240,-120)
        bump.inputs['Strength'].default_value=strength
        bump.inputs['Distance'].default_value=distance
        links.new(noise.outputs['Fac'],bump.inputs['Height'])
        links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    if tex:
        t=nodes.new('ShaderNodeTexImage')
        t.location=(-420,270)
        t.image=tex
        links.new(t.outputs['Color'],shader.inputs['Base Color'])
    return m

def put(name,data,parent,loc=(0,0,0),ang=(0,0,0),line=False):
    ob=bpy.data.objects.new(name,data)
    group.objects.link(ob)
    if line:
        ink_group.objects.link(ob)
    ob.parent=parent
    ob.location=loc
    ob.rotation_euler=tuple(map(rad,ang))
    if not data:
        ob.empty_display_size=.25
    return ob

def mesh(name,parent,verts,faces,mat,loc=(0,0,0),ang=(0,0,0),line=False,uv=None):
    geo=bpy.data.meshes.new(name)
    geo.from_pydata(verts,[],faces)
    geo.materials.append(mat)
    geo.update()
    if uv:
        layer=geo.uv_layers.new()
        for lp in geo.loops:
            layer.data[lp.index].uv=uv[lp.vertex_index]
    return put(name,geo,parent,loc,ang,line)

def bevel(ob,width,n=3):
    if width:
        b=ob.modifiers.new('Edge roll','BEVEL')
        b.limit_method='ANGLE'
        b.angle_limit=rad(26)
        b.segments=n
        b.width=width
        b.harden_normals=True
    return ob

def rounded(w,h,r,n=8):
    path=[]
    for q,(i,j) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for k in range(n+1):
            a=tau*(q+k/n)/4
            path.append((i*(w/2-r)+r*cos(a),j*(h/2-r)+r*sin(a)))
    return path

def sides(n,m):
    return [(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k)
            for j in range(m-1) for k in range(n)]

def closed(n,m):
    return sides(n,m)+[tuple(reversed(range(n))),tuple(range((m-1)*n,m*n))]

def plate(parent,name,loc,w,h,d,r,mat,lip=0,ang=(0,0,0),line=False):
    pts=rounded(w,h,r) if r else [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    v=[(x,y,z) for z in (-d/2,d/2) for x,y in pts]
    uv=[(x/w+.5,y/h+.5) for x,y,_ in v]
    o=mesh(name,parent,v,closed(len(pts),2),mat,loc,ang,line,uv)
    return bevel(o,lip)

def tube(parent,name,points,r,mat,loop=False,line=False,steps=2):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=steps
    c.use_fill_caps=True
    c.materials.append(mat)
    for path in points if isinstance(points[0][0],(tuple,Vector,list)) else [points]:
        s=c.splines.new('POLY')
        s.points.add(len(path)-1)
        for p,co in zip(s.points,path):
            p.co=(*co,1)
        s.use_cyclic_u=loop
    return put(name,c,parent,line=line)

def spin(parent,name,loc,rings,mat,n=64,line=False,flute=0,ang=(0,0,0),wrap=False):
    v,coords=[],[]
    for r,z in rings:
        for j in range(n):
            a=tau*j/n
            rr=r*(1-flute if j%2 else 1)
            v.append((rr*sin(a),-rr*cos(a),z))
    o=mesh(name,parent,v,sides(n,len(rings)) if wrap else closed(n,len(rings)),mat,loc,ang,line)
    for p in o.data.polygons:
        p.use_smooth=not flute and len(p.vertices)==4
    if wrap:
        layer=o.data.uv_layers.new()
        for j,p in enumerate(o.data.polygons):
            a=(j/n+.5)%1
            for k,co in zip(p.loop_indices,[(a,0),(a+1/n,0),(a+1/n,1),(a,1)]):
                layer.data[k].uv=co
    return o

def label(parent,name,loc,word,size,mat,face=font,slant=0,angle=0):
    # Convert type to outlines so the scene opens without any fonts installed.
    txt=bpy.data.curves.new(name,'FONT')
    txt.font=face
    txt.body=word
    txt.align_x='CENTER'
    txt.align_y='CENTER'
    txt.size=size
    txt.shear=slant
    txt.resolution_u=5
    txt.extrude=0
    txt.materials.append(mat)
    ob=put(name,txt,parent,loc,(0,0,angle))
    bpy.context.view_layer.update()
    geo=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    new=put(name+' | print',geo,parent,loc,(0,0,angle))
    bpy.data.objects.remove(ob,do_unlink=True)
    return new

def print_width(parent,loc,word,w,mat,face=font,slant=0):
    ob=label(parent,'Type',loc,word,1.0,mat,face,slant)
    x,y,_=zip(*(v.co for v in ob.data.vertices))
    ob.scale=(w/(max(x)-min(x)),)*3
    offset=Vector(((min(x)+max(x))*.5,(min(y)+max(y))*.5,0))
    for v in ob.data.vertices:
        v.co-=offset
    return ob

# UV artwork for the physical prints, in linear colour space.
def stock(w,h,colour):
    y,x=np.mgrid[0:h,0:w].astype('f')
    panel=np.ones((h,w,4),dtype='f')
    panel[:,:,:3]=rgb(colour)
    return panel,x/w,y/h

def paint(panel,where,code):
    panel[:,:,:3][where]=rgb(code)

def pack(name,panel,tooth=.027):
    h,w=panel.shape[:2]
    if tooth:
        panel[:,:,:3]*=np.random.default_rng(54).uniform(1-tooth,1+tooth,(h,w,1))
    im=bpy.data.images.new(name,w,h,alpha=True)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(panel.ravel())
    im.pack()
    return im

white=material('Bone white','fff9e6')
silver=material('Nickel','b7c4cf',.24,.84)
gold=material('Brass','e3a24e',.32,.68)
charcoal=material('Charcoal','171927',.55)
graphite=material('Gunmetal','343945',.32,.69)


def chocolate(root):
    # A fully closed pillow wrapper. The two ends are flattened into pressed seals.
    p,x,y=stock(840,1520,'c92331')
    light=np.clip(.69+.32*y+.085*np.sin(3*x),0,1.2)
    p[:,:,:3]*=light[:,:,None]
    curve=.26+.086*x+.037*np.sin(5.2*x)
    paint(p,y<curve,'fff1cd')
    paint(p,y<curve-.042,'68231e')
    paint(p,y<curve-.12,'481c19')
    paint(p,(y>curve+.01)&(y<curve+.021),'f6bb69')
    paint(p,(y>.773+.049*x)&(y<.786+.049*x),'ffd275')
    paint(p,y>.83+.052*x,'a2112a')
    red=material('Cherry wrapping paper','cc2330',.45,.02,(105,.055,.006),pack('Schokolade | sleeve',p))
    seam=material('Pressed edges','9a1924',.4,.14,(19,.12,.02))
    gilt=material('Gold blocking','ffd894',.37,.29)
    shade=material('Oxide shadow','691221')
    # Quad mesh running from one sealed short edge to the other.
    n=80
    cross=[]
    for i in range(n+1):
        v=-1+2*i/n
        cross.append(v)
    rows=[(-1.0,.047),(-.944,.047),(-.934,.07),(-.911,.079),(-.855,.258),
          (-.808,.316),(-.684,.325),(-.45,.325),(0,.325),(.43,.325),(.684,.325),
          (.808,.316),(.855,.258),(.911,.079),(.934,.07),(.944,.047),(1,.047)]
    verts,uvs=[],[]
    for v,thickness in rows:
        y=3.024*v
        end=max(0,(abs(v)-.79)/.21)
        width=1.621+.12*end
        for s in (1,-1):
            for i,f in enumerate(cross if s>0 else reversed(cross)):
                serration=(.022 if i%2 else -.023)*v if abs(v)==1 else 0
                lip=.012*cos(i*math.pi)*end**2
                tuck=abs(f)**12
                ripple=sin(f*23+v*46)*.042+sin(f*40+v*17)*.019
                fold=ripple*(end*(1-end)*4+.1*tuck)
                z=s*thickness*(1-(.56 if abs(v)<.93 else .13)*tuck)+fold+lip
                verts.append((f*width,y+serration,z))
                uvs.append((f*.5+.5,v*.5+.5))
    stride=2*(n+1)
    faces=[tuple(reversed(f)) for f in closed(stride,len(rows))]
    ob=mesh('Factory sealed bar',root,verts,faces,red,line=True,uv=uvs)
    ob.data.materials.append(seam)
    for poly in ob.data.polygons:
        if abs(poly.center.y)>2.81:poly.material_index=1
        poly.use_smooth=abs(poly.center.y)<2.74
    # Narrow ridge along the glued joint on the back.
    plate(root,'Back seam',(.3,0,-.329),.332,4.726,.027,.023,seam,.011)
    print_width(root,(0,.436,.335),'Schokolade',2.711,shade,serif,.19)
    print_width(root,(-.021,.485,.34),'Schokolade',2.711,white,serif,.19)
    print_width(root,(0,-.188,.34),'V O L L M I L C H',1.98,gilt,font)
    print_width(root,(0,-2.02,.34),'K A K A O',.94,white,font)


def medicine(root):
    blue=material('Cobalt HDPE','166cc6',.28,.055)
    darkblue=material('Seal ring','0b4084',.37,.18)
    cap=material('Ivory PP','fff8df',.45)
    spin(root,'Bottle',(0,0,0),[(1.08,-2.19),(1.23,-2.186),(1.31,-2.143),(1.37,-2.03),
        (1.388,-1.87),(1.388,.81),(1.37,1.00),(1.29,1.117),(1.1,1.218),
        (.991,1.284),(.976,1.56)],blue,112,True)
    spin(root,'Cap seal',(0,0,0),[(1.087,1.287),(1.191,1.344),(1.19,1.49)],darkblue,96,True)
    spin(root,'Break-away collar',(0,0,0),[(1.158,1.42),(1.226,1.456),(1.226,1.568)],cap,96,True)
    spin(root,'Grip flutes',(0,0,0),[(1.186,1.59),(1.252,1.63),(1.252,2.224),(1.192,2.273)],cap,144,True,.027)
    spin(root,'Cap lid',(0,0,0),[(1.19,2.229),(1.19,2.27),(1.155,2.294),(1.055,2.294),(.99,2.268)],cap,96)
    panel,x,y=stock(2000,590,'fffbed')
    paint(panel,y<.073,'3da7d4')
    paint(panel,(y>.775)&(x<.493),'0067b8')
    paint(panel,(y>.775)&(x>.493)&(x<.516),'ff964b')
    paint(panel,(x>.562)&(x-.092*y>.54),'009acc')
    paint(panel,(x-.092*y>.565),'1952a6')
    # Defocused typesetting, only tonal masses, no medicine name or dosage.
    rng=np.random.default_rng(12)
    for j,(level,height,left,right,opacity) in enumerate([
          (.62,.095,.349,.556,.64),(.485,.024,.35,.529,.52),(.422,.024,.35,.512,.52),
          (.354,.024,.35,.54,.52),(.20,.049,.35,.432,.34)]):
        waves=np.clip((x-left)*90,0,1)*np.clip((right-x)*90,0,1)
        waves*=np.exp(-((y-level)/height*1.45)**2)*opacity
        waves*=np.interp(x,np.linspace(0,1,111),rng.uniform(.38,1,111))
        panel[:,:,:3]*=(1-waves[:,:,None])
    sticker=material('Blue label','fbf8ea',.62,tex=pack('Medicine | label',panel))
    spin(root,'Paper wrap',(0,0,0),[(1.396,-1.744),(1.396,.775)],sticker,128,True,wrap=True)


def phone(root):
    # Glass, gasket, steel rim and side buttons are physically separate.
    shell=material('Storm grey aluminium','366276',.29,.78)
    gasket=material('Glass surround','10141c',.38,.25)
    blue=material('Camera coating','166e9e',.18,.45)
    # The phone's own rendered home screen, sampled only inside its glass.
    image=bpy.data.images.load(str(out.parent/'phone_modes_20260922'/'home.png'))
    pixels=np.empty(image.size[0]*image.size[1]*4,dtype='f')
    image.pixels.foreach_get(pixels)
    face=pixels.reshape((image.size[1],image.size[0],4))[60:1022,729:1191].copy()
    bpy.data.images.remove(image)
    y,x=np.mgrid[0:962,0:462].astype('f')
    u=y/962-x/1100
    reflection=.07*np.exp(-((u-.46)/.089)**2)+.044*((u>.31)&(u<.349))
    c=face[:,:,:3]
    linear=np.where(c < .04045,c/12.92,((c+.055)/1.055)**2.4)
    face[:,:,:3]=linear*np.array([.72,.82,.93])+reflection[:,:,None]
    glass=material('Home screen','eaeff8',.25,0,tex=pack('ReMemorial | home screen',face,0))
    shader=glass.node_tree.nodes['Principled BSDF']
    shader.inputs['Specular IOR Level'].default_value=.12
    shader.inputs['Emission Strength'].default_value=.235
    glass.node_tree.links.new(shader.inputs['Base Color'].links[0].from_socket,shader.inputs['Emission Color'])
    plate(root,'Metal chassis',(0,0,0),2.91,5.87,.356,.434,shell,.087,line=True)
    plate(root,'Back glass',(0,0,-.159),2.76,5.73,.096,.364,gasket,.04)
    plate(root,'Polished chamfer',(0,0,.142),2.88,5.832,.127,.421,silver,.04)
    plate(root,'Screen bezel',(0,0,.184),2.831,5.786,.102,.392,gasket,.044,line=True)
    plate(root,'Lit display',(0,-.025,.226),2.662,5.54,.046,.328,glass,.019)
    plate(root,'Receiver cutout',(0,2.634,.252),.746,.183,.023,.083,gasket,.009)
    plate(root,'Earpiece mesh',(-.077,2.636,.265),.36,.042,.007,.02,graphite)
    spin(root,'Camera rim',(.229,2.633,.265),[(.061,0),(.055,.006),(.041,.008)],shell,36)
    spin(root,'Lens',(.229,2.633,.273),[(.04,0),(.029,.013),(.012,.016)],blue,32)
    spin(root,'Glint',(.22,2.64,.289),[(.012,0),(.008,.002)],silver,18)
    for x,y,length in [(-1.463,1.371,.435),(-1.463,.781,.435),(1.46,.568,.776)]:
        plate(root,'Key',(x,y,.015),.068,length,.126,.032,graphite,.013,line=True)
    for x in (-1,1):
        for y in (-2.21,2.21):
            plate(root,'Antenna insert',(x*1.451,y,0),.012,.06,.197,0,gasket,.003)
    # A cutout for charging and two short speaker slots on the bottom edge.
    for x in (-.798,0,.798):
        plate(root,'Port',(x,-2.938,0),.56 if x else .427,.092 if x else .131,.016,
              .04,gasket,.006,ang=(90,0,0))

def wallet(root):
    p,x,y=stock(980,784,'74351f')
    # Handling wears and polishes the leather along the fold and exposed rim.
    dist=np.minimum.reduce([x,1-x,y,1-y])
    wear=np.exp(-((dist-.044)/.031)**2)*.38+.12*np.exp(-((x-.117)/.18)**2)
    wear+=.055*(1+np.cos(18*x+np.sin(y*5))*np.sin(19*y+4*x))
    p[:,:,:3]+=wear[:,:,None]*(rgb('c67639')-p[:,:,:3])
    hide=material('Oiled chestnut','804021',.48,0,(133,.265,.014),pack('Burnished leather',p,.07))
    innerhide=material('Leather inside','542716',.67,0,(93,.24,.011))
    edge=material('Edge dye','452116',.48,0,(91,.18,.01))
    copper=material('Saddle trim','c76d36',.51,0,(75,.16,.01))
    thread=material('Waxed linen','efbe77',.72)
    tan=material('Tobacco','7d391f',.49,0,(133,.27,.017))
    sea=material('Sea glass','358e96',.38)
    # Covers, three lining sections and cards sitting a little proud of them.
    plate(root,'Back cover',(0,.012,-.49),4.91,3.67,.22,.308,hide,.085,line=True)
    plate(root,'Suede interior',(.025,.014,-.292),4.78,3.56,.19,.254,innerhide,.055,line=True)
    plate(root,'Papers',(.24,.986,-.151),3.854,3.035,.098,.104,white,.026,ang=(0,0,-3.8))
    plate(root,'Transit card',(-.145,.89,-.079),3.774,2.99,.074,.128,sea,.026,ang=(0,0,2.7))
    plate(root,'Card pocket',(.08,-.029,.045),4.66,3.42,.179,.25,edge,.065,line=True)
    plate(root,'Leather lining',(.06,-.015,.192),4.75,3.57,.156,.245,tan,.044,line=True)
    plate(root,'Front cover',(0,0,.36),4.91,3.68,.31,.307,hide,.119,line=True)
    # One continuous rolled spine.
    cross=[(-2.025-.548*sin(math.pi*j/18),-.027-.542*cos(math.pi*j/18)) for j in range(19)]
    v=[(x,y,z) for y in (-1.715,1.715) for x,z in cross]
    spine=mesh('Rolled leather',root,v,[(j,19+j,20+j,j+1) for j in range(18)],hide)
    for f in spine.data.polygons:f.use_smooth=True
    thick=spine.modifiers.new('Leather thickness','SOLIDIFY')
    thick.thickness=.069
    bevel(spine,.035)
    # Stitching follows the leather rather than screen coordinates.
    def seam(parent,w,h,rad,z,offset=0):
        outline=rounded(w,h,rad)
        full=[(x+offset,y,z) for x,y in outline]
        tube(parent,'Stitch channel',full,.022,innerhide,True)
        stitches=[]
        for i in range(len(full)):
            a,b=Vector(full[i]),Vector(full[(i+1)%len(full)])
            n=max(1,round((b-a).length/.174))
            if (b-a).length<.095 and i%2:
                continue
            if (b-a).length<.095:
                b=Vector(full[(i+2)%len(full)])
            for k in range(n):
                stitches.append([tuple(a+(b-a)*(k+t)/n+Vector((0,0,.017+.007*sin(t*math.pi)))) for t in (.12,.5,.84)])
        tube(parent,'Hand seam',stitches,.015,thread)
    seam(root,4.227,3.267,.19,.515,.117)
    tube(root,'Piping',[(x+.1,y,.493) for x,y in rounded(4.474,3.484,.219)],.031,tan,True)
    plate(root,'Keeper tongue',(1.785,-.012,.643),1.648,1.29,.241,.298,tan,.068,line=True)
    plate(root,'Strap return',(2.483,-.012,.016),.248,1.29,1.35,.105,tan,.096,line=True)
    seam(root,1.369,1.011,.16,.764,1.785)
    spin(root,'Antique brass snap',(1.591,0,.765),[(.342,0),(.342,.028),(.308,.081),(.273,.093),(.249,.071),(.16,.093)],gold,64,True)
    spin(root,'Boss',(1.591,0,.823),[(.233,0),(.23,.049),(.184,.093),(.087,.113)],gold,64)


def necklace(root):
    import bmesh
    rng=random.Random(35)
    cords=[material('Twisted flax',c,.78,0,(91,.18,.014)) for c in ('492819','704326','513021')]
    rock=[material('Rough stone',c,.52,.12,(65,.18,.015))
          for c in ('181b22','242630','151823','282937','10131d')]
    pyrite=material('Silver inclusion','92a1ae',.34,.68,(35,.23,.011))
    # Small silver-flecked patches catch the light between the dark planes.
    for m in rock:
        nodes=m.node_tree.nodes
        links=m.node_tree.links
        shader=nodes['Principled BSDF']
        noise=nodes['Noise Texture']
        ramp=nodes.new('ShaderNodeValToRGB')
        ramp.location=(-360,330)
        ramp.color_ramp.elements[0].position=.644
        ramp.color_ramp.elements[0].color=m.diffuse_color
        ramp.color_ramp.elements[1].position=.697
        ramp.color_ramp.elements[1].color=(*rgb('bbd4e4'),1)
        links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        links.new(ramp.outputs['Color'],shader.inputs['Base Color'])
        shader.inputs['Specular IOR Level'].default_value=.28
    def point(t):
        return Vector((2.175*sin(t)*(1-.33*cos(t))+.19*cos(2*t),-2.49*cos(t)+.11*sin(2*t),.08*sin(4*t)))
    def tangent(t):
        return (point(t+.002)-point(t-.002)).normalized()
    for strand,shade in enumerate(cords):
        pts=[]
        for i in range(1024):
            t=tau*i/1024
            turn=84*t+strand*tau/3
            n=tangent(t).cross(Vector((0,0,1))).normalized()
            pts.append(tuple(point(t)+.039*cos(turn)*n+Vector((0,0,.039*sin(turn)))))
        tube(root,'Hemp strand',pts,.037,shade,True,steps=1)
    def knot(t,turns):
        center=point(t)
        u=tangent(t)
        v=Vector((0,0,1))
        n=u.cross(v).normalized()
        path=[]
        for k in range(turns*16+1):
            a=tau*k/16
            path.append(tuple(center+u*((k/16-turns/2)*.043)+.088*(n*cos(a)+v*sin(a))))
        tube(root,'Binding',path,.029,cords[1])
    knot(math.pi-.13,7)
    knot(math.pi+.078,5)
    knot(math.pi+.18,4)
    # Arc-length spacing along the curved cord.
    for j,(distance,width,height,depth) in enumerate([(0,.965,1.196,.70),(.985,.796,.889,.622),
                                  (1.81,.629,.718,.595),(2.486,.479,.519,.463)]):
        for sign in ([1] if not j else [-1,1]):
            t=0.0
            arc=0
            while arc<distance:
                arc+=(point(t+.001*sign)-point(t)).length
                t+=.001*sign
            center=point(t)
            if not j:
                center.y-=.175
            bm=bmesh.new()
            bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.5)
            bm.verts.ensure_lookup_table()
            for v in bm.verts:
                x,y,z=v.co
                n=rng.uniform(.905,1.10)
                v.co=(width*x*n,height*y*n,depth*z*n)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            geo=bpy.data.meshes.new('Hand-cut black mineral')
            bm.to_mesh(geo)
            bm.free()
            for m in rock+[pyrite]:
                geo.materials.append(m)
            for f in geo.polygons:
                idx=rng.randrange(len(rock))
                if f.normal.z>.1 and f.normal.x<-.2 and rng.random()<.085:
                    idx=len(rock)
                f.material_index=idx
            a=tangent(t)
            ob=put('Stone',geo,root,center,(rng.uniform(-14,14),rng.uniform(-13,13),math.degrees(math.atan2(a.y,a.x))),True)
            bevel(ob,.018,2)
            if j==3:
                knot(t+.153*sign,5)
    for sign in (-1,1):
        for t in (.335,.753,.993):
            knot(t*sign,3)


def railpass(root):
    # A laminated green transit pass with a milled-in contact plate.
    pine=material('Rail green','084935')
    pale=material('Mint substrate','a4f7a7',.47)
    chip=material('Brushed contact metal','dba859',.57,.40)
    p,x,y=stock(1500,930,'18ad6a')
    along=.13+.22*x+.06*np.sin(5*x-.6)
    paint(p,y<along+.105,'c0ef77')
    paint(p,y<along+.063,'098558')
    paint(p,y<along,'014636')
    paint(p,(x>.53)&(x+.42*y>1.155)&(y>along+.105),'119564')
    face=material('Travel pass laminate','2aba79',.6,.035,tex=pack('Green rail pass | laminate',p))
    face.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.21
    plate(root,'PVC core',(0,0,-.007),5.51,3.47,.105,.218,pine,.036,line=True)
    plate(root,'Ivory edge',(0,0,.042),5.508,3.466,.026,.218,white,.01)
    plate(root,'Printed pass',(0,0,.059),5.50,3.455,.023,.216,face,.009)
    print_width(root,(-1.34,1.046,.073),'西铁月票',2.08,white,font,.03)
    print_width(root,(-1.421,.514,.073),'MONATSKARTE',1.91,pine)
    print_width(root,(1.63,-1.175,.073),'BERLIN',1.569,white,number)
    print_width(root,(-1.643,-1.368,.073),'R   S   U   T',1.425,pale)
    plate(root,'Inset bed',(1.753,.673,.077),1.119,.92,.021,.148,pine,.007)
    plate(root,'Contact face',(1.753,.673,.089),1.067,.881,.018,.134,chip,.007)
    frame=put('Contact grooves',None,root,(1.753,.673,.1))
    tube(frame,'Chip centre',[(u,v,0) for u,v in rounded(.39,.476,.076)],.011,pine,True)
    for sign in (-1,1):
        for flip in (-1,1):
            tube(frame,'Contact path',[(sign*.197,flip*.124,0),(sign*.525,flip*.124,0)],.011,pine)
            tube(frame,'Contact path',[(sign*.145,flip*.235,0),(sign*.224,flip*.301,0),(sign*.224,flip*.439,0)],.011,pine)


def map_sheet(root):
    # Four 90 x 210 mm panels. Both inks are sampled from the same press PDF.
    def ink(filename,label):
        img=bpy.data.images.load(str(out/filename))
        img.name=label
        img.pack()
        return material(label,'faf7ef',.69,0,(185,.07,.005),img)
    outer=ink('transit-cover.png','Berlin | cover, centre and index')
    inner=ink('transit-paper.png','Berlin | complete network')
    edge=material('Paper stock','f6f2e9',.82)
    # Arc length along the stock controls UVs. The bends have finite radius
    # and the two printed faces have opposite reading directions.
    panel=2.16
    height=panel*210/90
    bend=.009
    samples=[0.]
    for i in range(4):
        start=i+(bend if i else 0)
        end=i+1-(bend if i<3 else 0)
        samples.extend(start+(end-start)*j/12 for j in range(1,13))
        if i<3:
            samples.extend(end+2*bend*j/12 for j in range(1,13))

    def paper(angles,bow):
        def tangent(t):
            for j in range(1,4):
                if abs(t-j)<=bend:
                    f=(t-j+bend)/(2*bend)
                    return rad(angles[j-1]*(1-f)+angles[j]*f)
            return rad(angles[min(3,int(t))]+bow*sin(t*tau))
        xpos=zpos=0
        points=[]
        prev=0
        for t in samples:
            a=tangent((prev+t)*.5)
            xpos+=panel*(t-prev)*cos(a)
            zpos+=panel*(t-prev)*sin(a)
            prev=t
            a=tangent(t)
            for depth in (.004,-.004):
                for y in (-height*.5,height*.5):
                    points.append((xpos-depth*sin(a),y,zpos+depth*cos(a)))
        return points

    faces=[]
    mats=[]
    uv=[]
    for i,t in enumerate(samples):
        for u in (t/4,1-t/4):
            uv.extend(((u,0),(u,1)))
        if i:
            a=(i-1)*4
            for face in [(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
                faces.append(tuple(a+k for k in face))
            mats.extend([0,1,2,2])
    end=4*(len(samples)-1)
    faces.extend([(0,1,3,2),(end,end+2,end+3,end+1)])
    mats.extend([2,2])
    ob=mesh('Faltplan',root,paper((126,-39,43,-14),2.7),faces,outer,uv=uv)
    ob.data.materials.append(inner)
    ob.data.materials.append(edge)
    for f,m in zip(ob.data.polygons,mats):
        f.material_index=m
        f.use_smooth=m!=2
    ob.shape_key_add(name='Pocket map')
    for name,angles,bow in [('Folded',(178,0,178,0),.22),('Spread',(6,-6,6,-6),.65)]:
        key=ob.shape_key_add(name=name,from_mix=False)
        key.value=0
        for p,v in zip(key.data,paper(angles,bow)):
            p.co=v


# Root transforms are independent of the seven studio views.
specs=[
 ('chocolate',chocolate,(-20,17,-30)),
 ('medicine',medicine,(-68,-7,-9)),
 ('phone',phone,(-25,22,-19)),
 ('wallet',wallet,(-25,-15,-12)),
 ('necklace',necklace,(-16,13,12)),
 ('pass',railpass,(-26,11,16)),
 ('map',map_sheet,(-19,-5,-11))
]
roots=[]
for index,(name,builder,angles) in enumerate(specs):
    if study and 'board' not in args and len(args)>1 and name not in args:
        continue
    group=bpy.data.collections.new(name)
    scene.collection.children.link(group)
    pos=(((index%4)-(1.5 if index<4 else 1))*10,5 if index<4 else -5,0)
    root=put(name,None,None,pos,angles)
    builder(root)
    roots.append(root)

group=scene.collection
def sun(name,pos,power,size,col):
    l=bpy.data.lights.new(name,'SUN')
    l.energy=power
    l.color=col
    l.angle=rad(size)
    o=put(name,l,None,pos)
    o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
sun('Warm softbox',(-5,6,9),2.65,30,(1,.965,.925))
sun('Window edge',(6,4,1.8),1.46,24,(.68,.81,1))
sun('Low bounce',(-2,-5,-1),.37,38,(1,.83,.69))
bpy.context.view_layer.update()

def bounds(root):
    graph=bpy.context.evaluated_depsgraph_get()
    pts=[]
    for ob in root.children_recursive:
        if ob.type in ('MESH','CURVE') and not ob.hide_render:
            o=ob.evaluated_get(graph)
            if ob.type=='MESH':
                pts.extend(o.matrix_world@v.co for v in o.data.vertices)
            else:
                for s in o.data.splines:
                    pts.extend(o.matrix_world@p.co.to_3d() for p in s.points)
    return pts

def frame(root,pose,margin):
    cam=bpy.data.cameras.new('View '+root.name)
    cam.type='ORTHO'
    node=put('View '+root.name,cam,None)
    orient=Euler(tuple(map(rad,pose))).to_quaternion()
    node.rotation_euler=orient.to_euler()
    x,y,z=zip(*(orient.inverted()@p for p in bounds(root)))
    node.location=orient@Vector(((min(x)+max(x))*.5,(min(y)+max(y))*.5,24))
    cam.ortho_scale=max(max(x)-min(x),max(y)-min(y))*margin
    return node

def render(name,w,h,cam,weight):
    scene.camera=cam
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    outline.linestyle.thickness=weight
    inner.linestyle.thickness=weight*.47
    scene.render.filepath=str(dest/(name+'.png'))
    bpy.ops.render.render(write_still=True)

# Arrange a four-plus-three studio contact sheet. The cameras and models share
# a coordinate system, so the master file also works as a physical lineup.
for root in roots:
    pts=bounds(root)
    x,y,z=zip(*pts)
    ix=next(i for i,v in enumerate(specs) if v[0]==root.name)
    center=Vector(((max(x)+min(x))*.5,(max(y)+min(y))*.5,min(z)))
    k=5.78/max(max(x)-min(x),max(y)-min(y))
    target=Vector((((ix%4)-(1.5 if ix<4 else 1))*7.52,3.73 if ix<4 else -3.73,.07))
    root.location=target-(center-root.location)*k
    root.scale=(k,k,k)
bpy.context.view_layer.update()

size=640 if study else 1440
for root in roots:
    if 'board' in args:
        break
    for other in roots:
        # Some meshes are also linked into the shared Freestyle collection.
        for part in other.children_recursive:
            part.hide_render=other != root
    cam=frame(root,(0,0,0),1.09)
    if not args or study or root.name in args:
        inner.show_render=root.name!='map'
        render(root.name,size,size,cam,size*.0048)
        if root.name=='map':
            keys=bpy.data.objects['Faltplan'].data.shape_keys.key_blocks
            initial=root.rotation_euler.copy()
            for state,filename,pose in [('Folded','map-folded',(-17,19,-12)),('Spread','map-open',(-3,0,0))]:
                keys[state].value=1
                root.rotation_euler=tuple(map(rad,pose))
                if state=='Spread':
                    root.rotation_euler.rotate_axis('Y',math.pi)
                bpy.context.view_layer.update()
                if state=='Spread':
                    w,h=(1020,600) if study else (3400,2000)
                    render(filename,w,h,frame(root,(0,0,0),1.035),w*.0018)
                else:
                    render(filename,size,size,frame(root,(0,0,0),1.09),size*.0042)
                keys[state].value=0
            root.rotation_euler=initial
            bpy.context.view_layer.update()
for other in roots:
    for part in other.children_recursive:
        part.hide_render=False

if 'board' in args or not study:
    studio=bpy.data.collections.new('Studio | hide for transparent views')
    scene.collection.children.link(studio)
    group=studio
    inner.show_render=True
    # For the shared tabletop view, replace the low side key with a high softbox.
    outline.show_render=False
    bpy.data.lights['Warm softbox'].energy=1.25
    bpy.data.lights['Window edge'].energy=.86
    bpy.data.objects['Warm softbox'].rotation_euler=Vector((2.5,-3,-20)).to_track_quat('-Z','Y').to_euler()
    bpy.data.lights['Warm softbox'].angle=rad(22)
    scene.world.color=(.38,.427,.47)
    sun('Tabletop fill',(-1,1,7),.80,57,(1,.98,.956))
    ground=material('Mint studio card','edfff4',.9)
    bsdf=ground.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Emission Color'].default_value=(*rgb('e5f6ed'),1)
    bsdf.inputs['Emission Strength'].default_value=.22
    board=plate(None,'Backdrop',(0,0,-.16),55,28,.25,0,ground)
    group=scene.collection
    lens=bpy.data.cameras.new('Contact sheet')
    lens.type='ORTHO'
    lens.ortho_scale=30.4
    cam=put('Contact sheet',lens,None,(0,0,32))
    render('collection',1600 if study else 2880,810 if study else 1458,cam,1.58 if study else 2.82)

if not study:
    scene.render.filepath='//collection.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'inventory.blend'),compress=True)
