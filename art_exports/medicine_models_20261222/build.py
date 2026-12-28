"""Blender 5.2, run with --background --factory-startup --python build.py.
Renders are transparent stills. The .blend keeps meshes, cameras and packed prints.
Pass -- draft after the script for a smaller study of all six props.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Vector

OUT = Path(__file__).resolve().parent
DRAFT = "draft" in sys.argv
DEST = Path("E:/ChatGPT/Temp/rememorial-medicine-models") if DRAFT else OUT
DEST.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 5 if DRAFT else 14
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_percentage = 100
scene.render.use_freestyle = True
lines = bpy.context.view_layer.freestyle_settings.linesets[0]
lines.select_crease = False
lines.select_border = False
lines.select_silhouette = True
lines.select_material_boundary = False
lines.linestyle=bpy.data.linestyles.new("Contour")
lines.linestyle.color = (.006,.007,.013)
lines.linestyle.caps = 'ROUND'
scene.world = bpy.data.worlds.new('Ambient')
scene.world.color = (.323,.363,.43)
bpy.context.preferences.filepaths.save_version = 0

# Width, depth, height, yaw, colours of stock and printing, tablet, silhouette.
drugs = [
    ('venlafaxine',3.62,1.08,2.14,-22, 'fffbee','047cea','52dfe6','fffdf4','round'),
    ('trazodone',3.36,1.36,2.32, 18, 'ffce13','6437bc','f25832','fff7e6','long'),
    ('alprazolam',3.85,1.14,1.79,-24, '0b52ce','28c9ef','ff485f','87cfff','oval'),
    ('lithium',2.12,2.12,3.48,-12, 'fffeea','009f79','9fd73e','fffcef','dome'),
    ('aripiprazole',3.95,1.05,1.88, 21, 'ff916e','139edb','ffba22','ff99ab','bar'),
    ('lamotrigine',3.18,1.22,2.43,-18, '302c91','087bde','99e445','ffd584','facet')
]
rad = math.radians
ink = '141827'
paper = 'fff9dd'


def rgb(code):
    c = np.array(list(bytes.fromhex(code)), dtype=np.float32)/255.
    return np.where(c < .04045,c/12.92,((c+.055)/1.055)**2.4)


def print_art(i, base, stripe, flash):
    """Paint a fictional print directly in UV space. No source lettering or logos."""
    rng = np.random.default_rng(223+i)
    w,h = 1200,720
    y,x = np.mgrid[0:h,0:w].astype('f')
    x /= w
    y /= h
    image = np.empty((h,w,4),dtype='f')
    image[:,:,3] = 1
    pigment = image[:,:,:3]
    pigment[:] = rgb(base)
    tooth = rng.random((h,w),dtype='f')
    def paint(mask, colour, alpha=1.0):
        if alpha==1:
            pigment[mask]=rgb(colour)
        else:
            pigment[mask] += (rgb(colour)-pigment[mask])*alpha
    def field(x1,y1,x2,y2,col):
        paint((x>=x1)&(x<x2)&(y>y1)&(y<y2), col)
    def type_line(left,right,baseline,height,col,opacity=.86):
        # Defocused typesetting. Short stems and counters only; no actual brands or codes.
        px=int(height*h)
        line=np.zeros((px*2,round((right-left)*w)),dtype='f')
        j=0
        while j<line.shape[1]:
            wide=int(px*rng.uniform(.35,.79))+1
            cap=int(px*rng.choice([.67,.72,1.]))
            row=px+cap//2
            line[row-cap:row,j:j+wide]=1
            begin=j+int(wide*.32)
            line[row-int(.73*cap):row-int(.37*cap),begin:j+int(wide*.83)]=0
            if rng.random()<.6:
                line[row-cap:row-int(cap*.66),begin:j+int(.68*wide)]=0
            j+=wide+int(px*rng.choice([.15,.21,.24,.45]))
        reach=max(3,int(px*.36))
        weights=np.exp(-np.linspace(-2.3,2.3,reach*2+1)**2/2)
        weights/=weights.sum()
        for axis in (0,1):
            line=np.apply_along_axis(lambda v:np.convolve(v,weights,'same'),axis,line)
        area=pigment[round(h*baseline)-px:round(h*baseline)+px,round(left*w):round(left*w)+line.shape[1]]
        area += (rgb(col)-area)*(line[...,None]*opacity)
    def fine(left,right,y1,col,n=3):
        for k in range(n):
            type_line(left,right-rng.uniform(.008,.052),y1-.041*k,.027,col,.72)
    if i==0:
        v=x+.38*y
        paint(v<.43,stripe)
        paint((v>.435)&(v<.502),flash)
        paint((v>.516)&(v<.536),stripe)
        field(.36,0,1,.062,stripe)
        type_line(.30,.93,.728,.135,ink)
        fine(.44,.91,.54,ink)
        field(.68,.2,.92,.275,stripe)
    elif i==1:
        wave=.28+.13*np.cos(5*x-.18)
        paint(y<wave,stripe)
        paint((y>wave+.032)&(y<wave+.09),flash)
        paint((y>wave+.121)&(y<wave+.133),ink)
        field(.07,.855,.33,1,flash)
        type_line(.095,.85,.688,.15,ink)
        fine(.54,.94,.478,ink)
        type_line(.08,.34,.157,.06,paper)
    elif i==2:
        field(0,.784,1,.86,stripe)
        field(0,.265,1,.32,stripe)
        field(0,.06,1,.238,'fff7d8')
        field(.052,.34,.286,.50,flash)
        type_line(.069,.86,.63,.145,paper)
        fine(.36,.84,.464,paper)
        fine(.064,.405,.18,ink)
    elif i==3:
        paint(y<.96,'fffdea')
        step=np.clip((x-.31)*3,0,.21)
        paint((y>.045+step)&(y<.375+step),stripe)
        paint((y>.36+step)&(y<.445+step),flash)
        type_line(.24,.784,.753,.136,ink)
        fine(.35,.75,.47,paper,4)
        fine(.05,.18,.84,ink,7)
        fine(.83,.95,.67,ink,5)
    elif i==4:
        v=x-.59*y
        paint(v<-.09,stripe)
        paint(v>.676,flash)
        paint((v>-.07)&(v<.595),paper)
        field(.01,.815,.314,.995,'fa5062')
        field(0,.28,1,.3,ink)
        field(.77,.014,1,.26,stripe)
        type_line(.18,.764,.636,.141,ink)
        fine(.19,.713,.459,ink)
        fine(.07,.36,.164,ink,2)
    else:
        paint(y>.59,stripe)
        wave=.24+.16*np.sin(x*4-1)
        paint((y>wave-.018)&(y<wave+.022),flash)
        paint((y>wave+.036)&(y<wave+.044),flash)
        field(.08,.799,.36,.86,flash)
        type_line(.071,.87,.579,.155,paper)
        fine(.12,.55,.24,paper)
    # Screen-print rosette in one corner and a little chipped ink along the fold.
    dots=np.cos((x*.9+y*.39)*163)+np.cos((x*.9-y*.39)*163)
    paint((dots>.84)&(x-y*.3>.768)&(y<.48), paper,.46)
    wear=np.minimum.reduce([x,1-x,y,1-y])
    paint((tooth>.996)|(wear<.004*(tooth**6)),paper,.66)
    pigment *= (1+(tooth[...,None]-.5)*.12)
    tex=bpy.data.images.new(drugs[i][0]+' | offset print',w,h,alpha=True)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set(image.ravel())
    tex.pack()
    return tex

def material(name,colour,rough=.52,metallic=0,texture=None):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*rgb(colour),1)
    nodes=mat.node_tree.nodes
    bsdf=nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=(*rgb(colour),1)
    bsdf.inputs['Roughness'].default_value=rough
    bsdf.inputs['Metallic'].default_value=metallic
    if texture:
        node=nodes.new('ShaderNodeTexImage')
        node.image=texture
        node.location=(-410,280)
        mat.node_tree.links.new(node.outputs['Color'],bsdf.inputs['Base Color'])
    return mat


def put(name,data,parent,loc=(0,0,0),angles=(0,0,0)):
    obj=bpy.data.objects.new(name,data)
    collection.objects.link(obj)
    obj.parent=parent
    obj.location=loc
    obj.rotation_euler=tuple(map(rad,angles))
    if data is None:
        obj.empty_display_type='PLAIN_AXES'
        obj.empty_display_size=.3
    return obj


def geometry(name,parent,verts,faces,materials,loc=(0,0,0),angles=(0,0,0)):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    for mat in materials:
        mesh.materials.append(mat)
    return put(name,mesh,parent,loc,angles)


def bevel(obj,width,steps=3):
    mod=obj.modifiers.new('Rounded edge','BEVEL')
    mod.width=width
    mod.segments=steps
    mod.harden_normals=True
    mod.limit_method='ANGLE'
    mod.angle_limit=rad(23)
    return obj


def block(parent,name,loc,dimensions,mat,r=0,label=None):
    a,b,c=[d/2 for d in dimensions]
    verts=[(-a,-b,-c),(a,-b,-c),(a,-b,c),(-a,-b,c),
           (-a,b,-c),(a,b,-c),(a,b,c),(-a,b,c)]
    faces=[(0,1,2,3),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,5,1,0),(4,7,6,5)]
    ob=geometry(name,parent,verts,faces,[mat,label] if label else [mat],loc)
    if label:
        face=ob.data.polygons[0]
        face.material_index=1
        uv=ob.data.uv_layers.new()
        for k,pt in zip(face.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):
            uv.data[k].uv=pt
    if r:
        bevel(ob,r)
    return ob


def turned(parent,name,loc,rings,mat,n=64,wrap=False,flutes=False):
    verts=[]
    faces=[]
    for radius,z in rings:
        for j in range(n):
            a=math.tau*j/n
            R=radius*(.98 if flutes and j%2 else 1)
            verts.append((R*math.sin(a),-R*math.cos(a),z))
    for k in range(len(rings)-1):
        for j in range(n):
            a=k*n+j
            b=k*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    if not wrap:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    ob=geometry(name,parent,verts,faces,[mat],loc)
    if wrap:
        uv=ob.data.uv_layers.new()
        for j,poly in enumerate(ob.data.polygons):
            a=(j/n+.25)%1
            for k,pt in zip(poly.loop_indices,[(a,0),(a+1/n,0),(a+1/n,1),(a,1)]):
                uv.data[k].uv=pt
    if not flutes:
        for poly in ob.data.polygons:
            poly.use_smooth=len(poly.vertices)==4
    return ob


def package(root,i,spec):
    name,w,d,h,yaw,base,stripe,flash,_,_=spec
    front=material('Printed board',base,texture=print_art(i,base,stripe,flash))
    stock=material('Carton',base,.69)
    band=material('Wrap colour',stripe,.56)
    accent=material('Second ink',flash,.6)
    parent=put('01 | Packaging',None,root,(-.16,.92,0),(0,0,yaw))
    if name=='lithium':
        parent.location=(-.60,.69,0)
        parent.rotation_euler.z=rad(-7)
        turned(parent,'Moulded PE bottle',(0,0,0),[(.86,.02),(.97,.035),(1.05,.12),(1.06,.23),
            (1.06,2.22),(1.03,2.36),(.96,2.44),(.82,2.52),(.8,2.66)],stock)
        turned(parent,'Paper label',(0,0,0),[(1.066,.39),(1.066,2.24)],front,wrap=True)
        turned(parent,'Safety band',(0,0,0),[(.86,2.53),(.93,2.59),(.93,2.70)],stock)
        turned(parent,'Grip ridges',(0,0,0),[(.94,2.72),(.97,2.75),(.97,3.24),(.93,3.28)],stock,n=144,flutes=True)
        turned(parent,'Cap',(0,0,0),[(.93,3.24),(.93,3.28),(.88,3.31)],stock)
        return
    block(parent,'Folded carton',(0,0,h/2),(w,d,h),stock,.032,front)
    side=1 if yaw<0 else -1
    block(parent,'End flap',(side*(w/2+.009),0,h*.49),(.019,d-.07,h*.954),stock,.008)
    block(parent,'Tuck seam',(side*(w/2+.021),0,h*.923),(.008,d-.07,.013),shadow)
    block(parent,'End stripe',(side*(w/2+.023),0,h*.21),(.011,d-.08,h*.19),band)
    block(parent,'End stripe edge',(side*(w/2+.024),0,h*.346),(.013,d-.08,.044),accent)
    for k in range(4):
        block(parent,'Obscured side ink',(side*(w/2+.023),.035*k,h*(.57+.047*k)),(.01,d*(.64-.07*k),.025),shadow)
    block(parent,'Lid colour',(side*w*.344,0,h+.005),(w*.286,d-.04,.011),band)
    block(parent,'Lid trim',(side*w*.177,0,h+.005),(.069,d-.04,.011),accent)
    block(parent,'Fold',(0,d/2-.08,h+.006),(w-.05,.017,.012),shadow)


# Dimensions measured in the same space as each carton. A plate must slide
# through its end flap. Only the loose tablets use the enlarged display scale.
# columns, rows, span, centre in view space, tilt, regular or reverse side
trays={
    'venlafaxine': (5,2,(3.23,1.52),(-.82, .21,1.57),(-24,  6, 12), False),
    'trazodone':   (5,2,(2.91,1.86),(-1.04,.24,1.93),(  1,-11, 62), True),
    'alprazolam':  (7,2,(3.43,1.54),(-.79, .08,1.63),(-31,  3,-12), False),
    'aripiprazole':(4,2,(3.36,1.36),(-.79, .18,1.62),(-33,  7, 14), False),
    'lamotrigine': (4,3,(2.77,2.01),(-.91, .01,1.65),(-22, -5,-16), True),
}
view_rotation=Vector((0,-1,.70)).normalized().to_track_quat('Z','Y')


def foil_sheet(tray,w,h):
    # Die-cut corners on a thin sheet. Bevel only the rolled edge.
    rim=[]
    r=.102
    for corner,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(6):
            a=rad(90*corner+18*j)
            rim.append((sx*(w/2-r)+r*math.cos(a),sy*(h/2-r)+r*math.sin(a)))
    n=len(rim)
    vertices=[(x,y,z) for z in (-.024,0) for x,y in rim]
    faces=[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
    sheet=geometry('Rolled foil',tray,vertices,faces,[foil,shine])
    for face in sheet.data.polygons[:n]:
        face.material_index=1
    bevel(sheet,.008,2)


def blister(root,spec,pill):
    name,_,_,_,_,_,stripe,_,_,kind=spec
    nx,ny,(w,h),centre,angles,reverse=trays[name]
    tray=put('02 | '+name+' blister',None,root,view_rotation @ Vector(centre))
    tray.rotation_euler=(view_rotation @ Euler(tuple(map(rad,angles))).to_quaternion()).to_euler()
    foil_sheet(tray,w,h)
    dx,dy=(w-.19)/nx,(h-.17)/ny
    a,b,t,p=profiles[kind]
    turn=90 if kind in ('long','oval') else 0
    sx,sy=(b,a) if turn else (a,b)
    scale=min((dx-.148)/(2*sx),(dy-.148)/(2*sy))
    xrad,yrad=sx*scale+.035,sy*scale+.035
    # The foil side shows a shallow press mark and anonymous lines of printing.
    # The other side has a small tablet under transparent formed plastic.
    if reverse:
        dye=material('Foil ink',stripe,.57)
    for j in range(nx):
        for k in range(ny):
            x,y=(j-(nx-1)/2)*dx,(k-(ny-1)/2)*dy
            if reverse:
                profile=[(1.05,.001),(1,.013),(.94,.017),(.88,.008),(.72,.01)]
                loft(tray,'Foil impression',(x,y,0),xrad,yrad,p,profile,shine)
                for line,(length,width) in enumerate(((.62,.030),(.45,.016),(.55,.010))):
                    cx=x-.5*(.62-length)*dx
                    cy=y+.05-line*.054
                    a1,b1=.5*length*dx,width/2
                    geometry('Foil print',tray,[(-a1,-b1,0),(a1,-b1,0),(a1,b1,0),(-a1,b1,0)],
                             [(0,1,2,3)],[dye],(cx,cy,.018))
            else:
                height=t*2*scale+.04
                profile=[(1.075,.002),(1.025,.011),(.99,.025),(.955,height*.66),
                         (.89,height*.87),(.72,height*.97),(.42,height)]
                loft(tray,'Clear pocket',(x,y,0),xrad,yrad,p,profile,clear)
                tablet(tray,kind,pill,(x,y,t*scale+.005),(0,0,turn),scale,closeup=False)


def aluminium():
    # The rolled metal reflects long, soft bands of light. A fine diamond
    # pattern in the normal catches the light around the heat-sealed pockets.
    mat=material('Sealed aluminium','c0c7d5',.44,.52)
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    p=nodes['Principled BSDF']
    uv=nodes.new('ShaderNodeTexCoord')
    uv.location=(-970,300)
    def diagonal(direction,y):
        node=nodes.new('ShaderNodeVectorMath')
        node.operation='DOT_PRODUCT'
        node.location=(-720,y)
        node.inputs[1].default_value=direction
        links.new(uv.outputs['Generated'],node.inputs[0])
        return node.outputs['Value']
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.location=(-450,430)
    links.new(diagonal((.81,.19,0),460),ramp.inputs['Fac'])
    band=ramp.color_ramp
    band.elements[0].color=(*rgb('a5afc2'),1.)
    band.elements[1].color=(*rgb('9aa6bf'),1.)
    for pos,code in ((.13,'bec9d7'),(.29,'f3f5f7'),(.49,'96a3bb'),(.73,'eff6ff')):
        band.elements.new(pos).color=(*rgb(code),1.)
    links.new(ramp.outputs['Color'],p.inputs['Base Color'])
    ribs=nodes.new('ShaderNodeMath')
    ribs.operation='MULTIPLY'
    ribs.location=(-310,-25)
    for i in range(2):
        wave=nodes.new('ShaderNodeMath')
        wave.operation='SINE'
        wave.location=(-510,-i*185)
        links.new(diagonal((380,190*(-1)**i,0),-i*185),wave.inputs[0])
        links.new(wave.outputs[0],ribs.inputs[i])
    bump=nodes.new('ShaderNodeBump')
    bump.location=(-120,-70)
    bump.inputs['Distance'].default_value=.006
    bump.inputs['Strength'].default_value=.29
    links.new(ribs.outputs[0],bump.inputs['Height'])
    links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return mat


def plastic():
    mat=material('Formed plastic','b3cbe7',.18)
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    p=nodes['Principled BSDF']
    p.inputs['Alpha'].default_value=.105
    gloss=nodes.new('ShaderNodeBsdfAnisotropic')
    gloss.location=(0,270)
    gloss.inputs['Roughness'].default_value=.21
    gloss.inputs['Color'].default_value=(.13,.15,.18,1)
    plus=nodes.new('ShaderNodeAddShader')
    plus.location=(325,240)
    links.new(p.outputs[0],plus.inputs[0])
    links.new(gloss.outputs[0],plus.inputs[1])
    links.new(plus.outputs[0],nodes['Material Output'].inputs[0])
    return mat


def powder(mat):
    # A porous surface catches the studio light, without an embossed identifier.
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    p=nodes['Principled BSDF']
    noise=nodes.new('ShaderNodeTexNoise')
    noise.location=(-660,-60)
    noise.inputs['Scale'].default_value=135
    noise.inputs['Detail'].default_value=2
    bump=nodes.new('ShaderNodeBump')
    bump.location=(-292,-120)
    bump.inputs['Strength'].default_value=.085
    bump.inputs['Distance'].default_value=.014
    links.new(noise.outputs['Fac'],bump.inputs['Height'])
    links.new(bump.outputs['Normal'],p.inputs['Normal'])
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.location=(-360,300)
    links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
    c=np.array(p.inputs['Base Color'].default_value)
    for k,level,amount in [(0,.26,.83),(1,.52,1.0)]:
        stop=ramp.color_ramp.elements[k]
        stop.position=level
        stop.color=(*(c[:3]*amount),1.)
    links.new(ramp.outputs['Color'],p.inputs['Base Color'])


profiles={'round':(.86,.86,.28,1),'long':(1.30,.59,.25,.85),
        'oval':(1.16,.66,.30,1),'dome':(.88,.88,.34,1),
        'bar':(1.22,.56,.265,.39),'facet':(.82,.80,.28,.66)}

def loft(parent,name,loc,a,b,exponent,rings,mat,n=32,angles=(0,0,0)):
    verts=[]
    faces=[]
    def curve(v):
        return math.copysign(abs(v)**exponent,v)
    for r,z in rings:
        for j in range(n):
            u=(j+.5)*math.tau/n
            verts.append((r*a*curve(math.cos(u)),r*b*curve(math.sin(u)),z))
    for k in range(len(rings)-1):
        for j in range(n):
            v=k*n+j
            q=k*n+(j+1)%n
            faces.append((v,q,q+n,v+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    ob=geometry(name,parent,verts,faces,[mat],loc,angles)
    for poly in ob.data.polygons:
        poly.use_smooth=(n>12 and len(poly.vertices)==4)
    return ob


def tablet(parent,kind,mat,loc,angles,scale,closeup=True):
    a,b,t,exponent=profiles[kind]
    if kind in ('dome','oval'):
        rings=[(.30,-1),(.69,-.90),(.90,-.75),(.99,-.56),(1,-.35),
               (1,.35),(.99,.56),(.90,.75),(.69,.90),(.3,1)]
    else:
        rings=[(.87,-1),(.98,-.78),(1,-.62),(1,.62),(.98,.78),(.87,1)]
    n=12 if kind=='facet' else 64
    x,y,z=loc
    if closeup:
        loc=(x,y-.40,z+1.05)
        scale*=1.19
    name=('03 | ' if closeup else 'Packed | ')+kind
    ob=loft(parent,name,loc,a,b,exponent,[(r,z*t) for r,z in rings],mat,n,angles)
    ob.scale=(scale,)*3
    if not closeup:
        return ob
    if kind in ('long','oval','dome'):
        tool=block(ob,'Scoring die',(0,0,t+.064),(.234,2.4,.234),mat)
        tool.rotation_euler.y=rad(45)
        tool.hide_render=True
        tool.display_type='WIRE'
        tool.hide_set(True)
        cut=ob.modifiers.new('Stamped score','BOOLEAN')
        cut.object=tool
        cut.operation='DIFFERENCE'
        cut.solver='EXACT'
    foreground.objects.link(ob)
    return ob


# Individual compositions are illustrations, not a display of dosages.
# One physical scale per drug, independent of position or orientation.
layout=[
    (1.09,[((1.42,-1.77,.67),(28,-18,14)), ((.036,-3.42,.56),(24,19,-13))]),
    (1.13,[((.79,-2.53,.43),(27,-18,18))]),
    (.95,[((1.32,-1.55,.68),(27,-18,12)), ((.38,-3.57,.53),(22,11,-13))]),
    (1.05,[((1.07,-1.77,.78),(25,-16,14)), ((-.71,-3.10,.535),(15,13,28))]),
    (1.14,[((.77,-2.42,.52),(28,-8,18))]),
    (.86,[((1.50,-1.33,.84),(32,8,21)), ((1.02,-3.89,.722),(29,12,-13)), ((-.42,-2.98,.54),(26,-4,-17))])
]

collection=scene.collection
shadow=material('Graphite','292640')
foil=aluminium()
shine=material('Pressed foil','bec6d4',.54,.55)
clear=plastic()
foreground=bpy.data.collections.new('Tablets | bold contours')
scene.collection.children.link(foreground)
edge=bpy.context.view_layer.freestyle_settings.linesets.new('Foreground')
edge.linestyle=bpy.data.linestyles.new('Heavy ink')
edge.linestyle.color=(.005,.006,.013)
edge.select_crease=False
edge.select_silhouette=True
edge.select_by_collection=True
edge.collection=foreground
edge.linestyle.caps='ROUND'
roots=[]
for i,spec in enumerate(drugs):
    name=spec[0]
    collection=bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    root=put(name,None,None,(((i%3)-1)*7.10,(-1 if i>=3 else 1)*5.6,0))
    roots.append(root)
    package(root,i,spec)
    pill=material(name+' | tablet',spec[-2],.64)
    powder(pill)
    if name in trays:
        blister(root,spec,pill)
    scale,poses=layout[i]
    for loc,angles in poses:
        tablet(root,spec[-1],pill,loc,angles,scale)

collection=scene.collection
def light(name,pos,power,size,col):
    sun=bpy.data.lights.new(name,'SUN')
    sun.energy=power
    sun.color=col
    sun.angle=rad(size)
    ob=put(name,sun,None,pos)
    ob.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
light('Upper left softbox',(-5.8,-6.4,8.2),2.62,33,(1,.975,.95))
light('Skylight',(3,4,6),.68,45,(.68,.81,1))
bpy.context.view_layer.update()

def camera(name,models,margin):
    cam=bpy.data.cameras.new(name)
    cam.type='ORTHO'
    node=put(name,cam,None)
    orient=view_rotation
    node.rotation_euler=orient.to_euler()
    points=[orient.inverted() @ (o.matrix_world @ v.co)
            for r in models for o in r.children_recursive
            if o.type=='MESH' and not o.hide_render for v in o.data.vertices]
    x,y,z=zip(*points)
    node.location=orient @ Vector(((min(x)+max(x))*.5,(min(y)+max(y))*.5,26))
    cam.ortho_scale=max(max(x)-min(x),(max(y)-min(y))*scene.render.resolution_x/scene.render.resolution_y)*margin
    scene.camera=node
    return node


def render(name,width,height,models,margin,stroke):
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    lines.linestyle.thickness=stroke*.78
    edge.linestyle.thickness=stroke*1.84
    camera('View | '+name,models,margin)
    scene.render.filepath=str(DEST/(name+'.png'))
    bpy.ops.render.render(write_still=True)


if DRAFT:
    render('study',1500,900,roots,1.065,1.55)
else:
    for model in roots:
        render(model.name,960,960,[model],1.063,3.65)
    render('collection',2160,1296,roots,1.065,2.2)
    scene.render.filepath='//collection.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'medicine.blend'),compress=True)

