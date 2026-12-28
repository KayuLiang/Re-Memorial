"""Rebuild the lit and unlit terminal bezel and its screen-space surface map.
blender -b -t 6 -P build_opening_monitor.py -- <output.png> [scale percentage] [samples]
"""
import bpy
import math
import sys
from mathutils import Vector
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.resolution_x, scene.render.resolution_y = 2560, 1440
scene.render.resolution_percentage = int(args[1]) if len(args)>1 else 100
scene.cycles.samples = int(args[2]) if len(args)>2 else 24
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.filepath = str(Path(args[0]).resolve())
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new("Night")
scene.world.color = (0.027, 0.030, 0.032)
prefs = bpy.context.preferences.addons['cycles'].preferences
if 'OPTIX' in [d[0] for d in prefs.get_device_types(bpy.context)]:
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == 'OPTIX'
    if any(d.use for d in prefs.devices):
        scene.cycles.device = 'GPU'

def mat(name, rgb, rough=.45, metal=0, grain=0, light=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    bs = nodes.get("Principled BSDF")
    bs.inputs['Base Color'].default_value = (*rgb,1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if light:
        bs.inputs['Emission Color'].default_value = (*rgb,1)
        bs.inputs['Emission Strength'].default_value = light
    if grain:
        tc = nodes.new('ShaderNodeTexCoord')
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 44
        noise.inputs['Detail'].default_value = 3
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = grain
        bump.inputs['Distance'].default_value = .006
        link = m.node_tree.links.new
        link(tc.outputs['Object'],noise.inputs['Vector'])
        link(noise.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs['Normal'],bs.inputs['Normal'])
    return m

shell = mat('Bone ABS',(.54,.505,.396),.49,grain=.31)
cream = mat('Warm keycaps',(.68,.65,.54),.43,grain=.18)
edge = mat('Yellowed edge',(.28,.27,.216),.54,grain=.32)
dark = mat('Recess',(.025,.031,.033),.55,grain=.24)
ink = mat('Screen print',(.034,.044,.042),.61)
rubber = mat('Graphite',(.055,.068,.07),.58,grain=.23)
black = mat('Inside shadow',(.003,.004,.005),.75)
steel = mat('Nickel',(.35,.375,.38),.32,.88)
teal = mat('Enamel',(.026,.17,.17),.34,grain=.15)
panel = mat('Panel',(.178,.217,.202),.58,grain=.24)
amber = mat('Signal',(.98,.27,.027),.2,light=2)
green = mat('Standby',(.17,1,.40),.21,light=2.6)
cutout = bpy.data.materials.new('Screen aperture')
cutout.use_nodes = True
cutout.node_tree.links.new(cutout.node_tree.nodes.new('ShaderNodeHoldout').outputs[0],cutout.node_tree.nodes['Material Output'].inputs[0])

def loc(x,y,z):
    return ((x-1280)/100,(720-y)/100,z/100)

def finish(obj,m,bev=0):
    obj.data.materials.append(m)
    if bev:
        b = obj.modifiers.new('Mould radius','BEVEL')
        b.width = bev/100
        b.segments = 5
        b.harden_normals = True
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj

def box(name,x,y,z,w,h,d,m,b=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc(x,y,z))
    o=bpy.context.object
    o.name=name
    for v in o.data.vertices:
        v.co.x*=w/100
        v.co.y*=h/100
        v.co.z*=d/100
    return finish(o,m,b)

def disk(x,y,z,r,h,m,b=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r/100,depth=h/100,location=loc(x,y,z))
    return finish(bpy.context.object,m,b)

def mesh(name,points,faces,m):
    data=bpy.data.meshes.new(name)
    data.from_pydata(points,[],faces)
    data.update()
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o)
    return finish(o,m)

def rect(x,y,w,h,r,z):
    pts=[]
    for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(17):
            a=math.pi/2*(k+i/16)
            pts.append(loc(x+sx*(w/2-r)+r*math.cos(a),y-sy*(h/2-r)-r*math.sin(a),z))
    return pts

def rim(name,a,b,m):
    n=len(a)
    return mesh(name,a+b,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)

def glass_rect(w,h,r,z):
    return rect(1178,694,w,h,r,z)

# The virtual 2560 x 1440 CRT maps to (167,125) at 79% in the game.
box('Surround',1280,720,-420,3700,2550,52,black)
box('Chassis',1280,720,-225,2470,1390,290,dark,46)
box('Cabinet',1280,709,-134,2448,1358,165,edge,39)
prev=rect(1280,707,2450,1360,55,-82)
for w,h,r,z in ((2450,1360,55,1),(2446,1356,52,12),(2436,1346,47,22),(2420,1330,39,28),(2400,1310,31,30)):
    nxt=rect(1280,707,w,h,r,z)
    rim('Housing',prev,nxt,shell)
    prev=nxt
box('Case joint',1280,1335,-95,2418,116,92,edge,28)
# Separate the case face and tapered well from the black glass.
rim('Front',rect(1280,707,2400,1310,31,30),glass_rect(2144,1252,93,30),shell)
last=glass_rect(2144,1252,93,30)
for w,h,r,z,m in ((2132,1240,87,35,cream),(2124,1232,83,35,shell),(2116,1224,79,32,shell),
        (2062,1170,57,-25,edge),(2054,1162,53,-28,edge),(2046,1154,49,-28,black),
        (2040,1148,46,-24,rubber),(2032,1140,42,-25,dark),(2014,1130,38,-40,black)):
    nxt=glass_rect(w,h,r,z)
    rim('Bezel',last,nxt,m)
    last=nxt
# The display hole sits behind the stepped lip.
points=glass_rect(2020,1136,40,-41)
mesh('Live CRT',points,[tuple(range(len(points)))],cutout)

font=bpy.data.fonts.load(str(Path(__file__).resolve().parents[1]/'game/fonts/ibm-plex-mono/IBMPlexMono-Regular.ttf')) if (Path(__file__).resolve().parents[1]/'game/fonts/ibm-plex-mono/IBMPlexMono-Regular.ttf').is_file() else bpy.data.fonts.get('Bfont Regular')
def text(s,x,y,z,size,m=ink,align='CENTER'):
    bpy.ops.object.text_add(location=loc(x,y,z))
    o=bpy.context.object
    if font:o.data.font=font
    o.data.body=s
    o.data.align_x=align
    o.data.align_y='CENTER'
    o.data.size=size/100
    o.data.space_character=1.05
    finish(o,m)

def screw(x,y,z):
    disk(x,y,z,11,3,dark,1)
    disk(x,y,z+2,8,5,steel,1.6)
    box('Slot',x,y,z+4.55,12,2.3,.3,black).rotation_euler.z=(x*y%19)*.16

def lamp(x,y,z,m):
    disk(x,y,z,14,5,black,1)
    disk(x,y,z+3,11,5,steel,1)
    disk(x,y,z+7,8.5,7,m,3)

def knob(x,y,z,r,angle):
    disk(x,y,z,r+6,8,black,2)
    disk(x,y,z+3,r+3,8,steel,2)
    disk(x,y,z+14,r,27,dark,4)
    for i in range(44):
        a=math.tau*i/44
        box('Grip',x+(r-1)*math.sin(a),y-(r-1)*math.cos(a),z+20,4,6,29,rubber,1.4).rotation_euler.z=-a
    disk(x,y,z+28,r-3,16,rubber,3)
    disk(x,y,z+36,r-9,4,dark,1)
    disk(x,y,z+38,r-11,4,panel,1)
    box('Index',x+(r-15)*math.sin(angle),y-(r-15)*math.cos(angle),z+40.5,4,21,1.8,cream,.6).rotation_euler.z=-angle
    for i in range(21):
        a=(i-10)*.223
        box('Scale',x+(r+17)*math.sin(a),y-(r+17)*math.cos(a),z,2,14 if i%5==0 else 7,1.3,cream).rotation_euler.z=-a

# Right side, removable instrument panel.
box('Trim',2364,691,30,216,1245,12,edge,6)
box('Joint',2364,691,36,207,1234,9,ink,4)
box('Instrument panel',2364,691,39,202,1229,11,panel,4)
for x in (2286,2442):
    for y in (100,1282): screw(x,y,46)
text('MONITOR',2364,146,45,29,cream)
text('VIDEO  /  CRT',2364,174,45,15,cream)
# A service lamp behind a wire guard, with a tarnished brass socket.
brass = mat('Aged brass', (.38,.21,.055), .34, .76)
bulb = mat('Amber glass', (.85,.38,.064), .25, light=3.5)
disk(2364,249,46,60,7,black,2)
disk(2364,249,52,56,10,brass,4)
disk(2364,249,57,50,10,steel,2)
disk(2364,249,62,46,8,dark,2)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.40,location=loc(2364,249,64))
finish(bpy.context.object,bulb)
bpy.ops.object.shade_smooth()
for delta in (-26, 0, 26):
    rail=2*math.sqrt(51**2-delta**2)
    box('Lamp guard',2364+delta,249,108,4,rail,5,brass,1.8)
    for side in (-1,1):
        disk(2364+delta,249+side*rail/2,83,3,52,brass,1)
for i in range(3):
    y=327+i*13
    box('Grille',2364,y,45,142,9,2,edge,1)
    box('Vent',2364,y-1,46,136,6,2,black,1)
for y,title,a in ((481,'BRIGHT',.73),(704,'CONTRAST',-.54)):
    knob(2364,y,45,53,a)
    text(title,2364,y+90,46,18,cream)
for i,caption in enumerate(('AUTO','HOLD','RESET')):
    y=880+i*70
    box('Socket',2364,y,45,140,54,9,black,4)
    box('Button',2364,y,53,128,46,18,(teal,cream,cream)[i],7)
    text(caption,2364,y,63,19,cream if not i else ink)
lamp(2325,1100,46,green)
lamp(2403,1100,46,amber)
text('PWR',2325,1131,46,15,cream)
text('SIG',2403,1131,46,15,cream)
box('Switch collar',2364,1203,46,126,74,11,black,5)
box('Rocker',2364,1203,58,111,60,28,dark,7).rotation_euler.x=.13
text('POWER',2364,1203,74,18,cream)
for x in (88,):
    for y in (72,1349): screw(x,y,31)
screw(2472,1349,31)
for i in range(34):
    x=1670+i*15
    box('Speaker',x,1348,31,8,41,2,edge,1)
    box('Speaker interior',x,1347,32,5,38,2,ink,.9)
box('Nameplate',331,1346,32,390,41,5,teal,2)
text('CLINICAL  DISPLAY',331,1346,35,26,cream)
text('SIGNAL INPUT     A / B',710,1346,32,19)
for i in range(2): lamp(904+44*i,1345,33,green if not i else dark)
for x in (180,2360):
    box('Foot',x,1406,-130,173,50,155,rubber,10)

def light(name,x,y,z,power,w,h,color,aim):
    bpy.ops.object.light_add(type='AREA',location=loc(x,y,z))
    o=bpy.context.object
    o.name=name
    o.data.energy=power
    o.data.shape='RECTANGLE'
    o.data.size=w/100
    o.data.size_y=h/100
    o.data.color=color
    o.rotation_euler=(Vector(loc(*aim))-o.location).to_track_quat('-Z','Y').to_euler()
light('Overhead',675,-510,890,690,1450,360,(1,.76,.40),(1160,610,0))
light('Display spill',1120,693,145,116,1640,760,(.43,.74,1),(1180,720,0))
light('Panel softbox',2570,645,620,115,470,760,(.75,.86,1),(2320,695,0))
light('Fill',300,1250,900,160,1200,800,(.63,.75,.82),(1200,700,0))
light('Lamp bounce',2580,180,440,325,320,540,(1,.52,.115),(2130,630,0))
bounce = bpy.context.object.data
bpy.ops.object.light_add(type='POINT',location=loc(2364,249,122))
glow=bpy.context.object.data
glow.energy=31
glow.color=(1,.48,.07)
glow.shadow_soft_size=.46
bpy.ops.object.camera_add(location=(0,0,46))
scene.camera=bpy.context.object
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=25.6
bpy.ops.render.render(write_still=True)

# Same camera and aperture; only light from the bulb goes out.
glow.energy = bounce.energy = 0
bs=bulb.node_tree.nodes.get("Principled BSDF")
bs.inputs['Emission Strength'].default_value=0
bs.inputs['Base Color'].default_value=(.21,.092,.023,1)
path=Path(scene.render.filepath)
scene.render.filepath=str(path.with_name(path.stem+'-off.png'))
bpy.ops.render.render(write_still=True)

# Orthographic surface pass. RG are the view-facing normal's XY components,
# B is world Z. The display plane is at -0.41 and the surround is below -1.
scene.view_settings.view_transform = 'Raw'
scene.view_settings.look = 'None'
scene.render.dither_intensity = 0
scene.cycles.samples = 4
scene.cycles.use_denoising = False
surface = bpy.data.materials.new("CRT surface coordinates")
surface.use_nodes = True
scene.view_layers[0].material_override = surface
nodes = surface.node_tree.nodes
link = surface.node_tree.links.new
geo = nodes.new('ShaderNodeNewGeometry')
def vector_op(op, source, scale):
    node = nodes.new('ShaderNodeVectorMath')
    node.operation = op
    link(source, node.inputs[0])
    node.inputs[1].default_value = scale
    return node.outputs[0]

xy = vector_op('MULTIPLY', geo.outputs['Normal'], (.5, .5, 0))
z = vector_op('MULTIPLY', geo.outputs['Position'], (0, 0, .5))
data = nodes.new('ShaderNodeVectorMath')
data.operation = 'ADD'
link(xy, data.inputs[0])
link(z, data.inputs[1])
packed = vector_op('ADD', data.outputs[0], (.5, .5, .32))
emission = nodes.new('ShaderNodeEmission')
link(packed, emission.inputs[0])
link(emission.outputs[0], nodes['Material Output'].inputs[0])
scene.render.filepath = str(path.with_name(path.stem+'-surface.png'))
bpy.ops.render.render(write_still=True)
