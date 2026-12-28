import bpy,sys,math,json,os,time
from pathlib import Path
from mathutils import Vector
root=Path(__file__).parent
out=Path('E:/RenpyProject/ReMemorial/docs/map-study-20261213/blender-v18')
args=sys.argv[sys.argv.index('--')+1:]
names={'kit':'05_Typologies','city':'01_Berlin','campus':'02_University','home':'03_Twelfth','shops':'04_Soho'}
zh={'kit':'通用房型 · 六种','city':'柏林市 · 斯普利河谷','campus':'大学城 · 柏林大学','home':'第十二街 · 210 号院','shops':'苏活商店街 · 新天地'}
palette={'walkway':'b3b3b5','kerb':'ebebe9','path':'a7a8ae','park':'62746c','walk':'616169','silk':'b0b0b7','smoke':'9999a1','tint':'bbbcc2',
'base':'27282c','land':'414147','road':'232327','slab':'848489','pave':'96969b','paint':'f3f3ef','white':'fbfaf9','roof':'efefef','ivory':'e2e6e8','shade':'c3c2c5','glass':'71818e','glass2':'98a9b4','grass':'797f7e','tree':'b6c6bf','leaf':'c8d2c6','sport':'778e93','water':'4b6278','foam':'88a6b8','bridge':'c9d2d9','district':'707076','cityroad':'303036','gravel':'3b3c40','rail':'b7c4cd','hill':'55565b','isoline':'819097','accent':'f6d478','mid':'dedee1','low':'aebac3','court':'556671','top':'6a787e'}
def rgb(s):
 return tuple(((int(s[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
def render(k):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.name=zh[k];sc.unit_settings.system='NONE'
 sc.render.engine='CYCLES';sc.cycles.samples=7 if k!='city' else 9;sc.cycles.use_denoising=True
 sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=1
 sc.cycles.use_adaptive_sampling=True
 sc.view_settings.view_transform='AgX'
 sc.view_settings.look='AgX - Medium High Contrast'
 sc.view_settings.exposure=.32
 sc.world=bpy.data.worlds.new('北窗漫射');sc.world.use_nodes=True
 bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.90,.91,1,1);bg.inputs[1].default_value=.48
 mats={}
 for key,col in palette.items():
  mat=bpy.data.materials.new(key+' · '+col)
  mat.diffuse_color=rgb(col);mat.use_nodes=True
  shader=mat.node_tree.nodes.get('Principled BSDF')
  shader.inputs['Base Color'].default_value=mat.diffuse_color
  shader.inputs['Roughness'].default_value=.83
  if key=='water':
   shader.inputs['Roughness'].default_value=.36
  mats[key]=mat
 (a,b,d,e),data=json.loads((root/(k+'.json')).read_text('utf8'))
 W,H=(d-a),(e-b);X,Y=(a+d)/2,(b+e)/2
 sc['图幅原点']=[X,Y];sc['地图说明']='北向 +Y ｜ V18 同源分层图，白模高度为设计推定 ｜ F12 渲染'
 groups={}
 def coll(n):
  if n not in groups:
   parent=coll(n.rsplit('/',1)[0]) if '/' in n else sc.collection
   child=bpy.data.collections.new(n.split('/')[-1]);parent.children.link(child);groups[n]=child
  return groups[n]
 merged={}
 for (name,mt),vs,fs in data:
  v,f,slots,indices=merged.setdefault(name,([],[],[],[]))
  start=len(v)
  f.extend([[i+start for i in poly] for poly in fs])
  v.extend(vs)
  indices.extend([len(slots)]*len(fs));slots.append(mt)
 for name,(v,f,slots,indices) in merged.items():
  cn,sep,obj=name.rpartition('/')
  if not sep:cn='模型';obj=name
  m=bpy.data.meshes.new(obj)
  ox=sum(x for x,y,z in v)/len(v);oy=sum(y for x,y,z in v)/len(v);oz=min(z for x,y,z in v)
  m.from_pydata([(x-ox,oy-y,z-oz) for x,y,z in v],[],f);m.update()
  for mt in slots:m.materials.append(mats[mt])
  m.polygons.foreach_set("material_index",indices)
  m.validate();m.update()
  o=bpy.data.objects.new(obj,m);o.location=(ox-X,Y-oy,oz);coll(cn).objects.link(o)
  if 'F · ' in obj or obj.endswith('F'):
   o['层数']=int(obj.split('F · ')[0].removesuffix('F').split(' · ')[-1])
   o['建筑类型']=obj.split(' · ')[0] if cn.startswith('05') or k=='kit' else '地标'
  if k not in ['city','kit'] and any(mt in ['white','ivory','roof','glass2'] for mt in slots) and len(f)<2500:
   bev=o.modifiers.new('微倒角','BEVEL');bev.width=.022;bev.segments=2;bev.harden_normals=True;bev.limit_method='ANGLE'
 print('GEOMETRY',k,len(data),sum(len(i[-1])for i in data),flush=True)
 def aim(o,origin):o.rotation_euler=(Vector(origin)-o.location).to_track_quat('-Z','Y').to_euler()
 def lamp(nt,n,pos,power,c,size):
  l=bpy.data.lights.new(n,nt);l.energy=power;l.color=c
  o=bpy.data.objects.new(n,l);coll('00 镜头与光线').objects.link(o)
  o.location=Vector(pos)*W;aim(o,(0,0,0))
  if nt=='SUN':l.angle=math.radians(size)
  else:l.shape='DISK';l.size=size*W
 lamp('SUN','午后 · 主光',(-.86,.67,1.46),3.85,(1,.965,.94),4.4)
 lamp('AREA','柔光箱',(.42,-.54,1.22),W*W*.75,(.86,.93,1),1.42)
 ground=bpy.data.meshes.new('背景');R=W*5
 ground.from_pydata([(-R,-R,0),(R,-R,0),(R,R,0),(-R,R,0)],[],[(0,1,2,3)])
 o=bpy.data.objects.new('背景 · 渲染用',ground);o.location.z=-W*.019-(22 if k=='city'else .85);ground.materials.append(mats['base']);coll('00 镜头与光线').objects.link(o);o.hide_select=True;o.hide_set(True)
 def cam(n,az,el,span,center=(0,0,0)):
  lens=bpy.data.cameras.new(n);lens.type='ORTHO';lens.ortho_scale=span;lens.clip_end=10*W;lens.clip_start=.05
  o=bpy.data.objects.new(n,lens);coll('00 镜头与光线').objects.link(o)
  p=math.radians(az);t=math.radians(el)
  o.location=Vector(center)+Vector((math.sin(p)*math.cos(t),-math.cos(p)*math.cos(t),math.sin(t)))*2*W
  aim(o,center);o.hide_set(True)
  return o
 az,el,scale={'kit':(0,46,1.165),'campus':(-5,51,1.235),'home':(19,44,1.89),'shops':(-5,53,1.14),'city':(-5,53,1.105)}[k]
 main=cam('01 斜俯视 · 全景',az,el,W*scale,(0,-17 if k=="home" else 0, 12 if k=='kit' else .021*W))
 top=cam('02 正射 · 北向上',0,90,max(W*1.06,H*1.83) if k!="home" else 240,(0,-24 if k=="home" else 0,0))
 if k=='home':
  detail=cam('03 近景 · 210 号院',18,58,58,(39.5-X,Y-18.7,1.8))
  extra=cam('04 近景 · 十二号公园',-60,48,113,(8-X,Y-70,1.2))
  street=cam('05 街心路口',14,68,49,(54-X,Y-59,1.25))
 if k=='shops':
  detail=cam('03 近景 · 商业三馆',-13,47,59,(18-X,Y-19,1.6))
  extra=cam('04 近景 · 苏活市场',-12,58,49,(-24.5-X,Y-13.6,2.8))
 if k=='campus':
  detail=cam('03 近景 · 广场与图书馆',-14,44,118,(42-X,Y-55,2))
  extra=cam('04 近景 · 体育中心',-15,50,78,(120-X,Y-40,1))
 if k=='city':
  detail=cam('03 近景 · 博物馆岛与中心站',-11,42,1180,(-123,92,32))
  extra=cam('04 近景 · 东站与东北新城',-18,31,730,(467,385,69))
 if k=='shops':
  interior=cam('05 选铺 · 中庭',-4,74,42,(-24.83-X,Y-13.2,2.4))
  # The roof remains in the same scene. A single custom property drives every roof material.
  sc["选铺屋盖不透明度"]=1.0
  sc.id_properties_ui("选铺屋盖不透明度").update(min=0.,max=1.)
  cache={}
  for ob in groups['02 苏活市场/屋盖'].all_objects:
   for slot in ob.material_slots:
    old=slot.material
    if old.name not in cache:
     mat=old.copy();cache[old.name]=mat;mat.name='屋盖 '+old.name
     nt=mat.node_tree;mix=nt.nodes.new('ShaderNodeMixShader');trans=nt.nodes.new('ShaderNodeBsdfTransparent')
     nt.links.new(trans.outputs[0],mix.inputs[1]);nt.links.new(nt.nodes.get("Principled BSDF").outputs[0],mix.inputs[2])
     nt.links.new(mix.outputs[0],nt.nodes.get("Material Output").inputs['Surface'])
     dr=mix.inputs[0].driver_add('default_value').driver
     v=dr.variables.new();v.name='opacity';v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=sc;v.targets[0].data_path='["选铺屋盖不透明度"]';dr.expression='opacity'
    slot.material=cache[old.name]
 iso_angle=math.degrees(math.asin(1/math.sqrt(3)))
 def iso(label,turn,span,x,y,z):
  return cam(label,turn,iso_angle,span,(x-X,Y-y,z))
 if k!='kit':
  north=main
  main=iso('06 等轴测 · 东南',45,{'shops':116,'city':3110,'campus':265,'home':194}[k],X,Y+21 if k=='home' else Y,2.85 if k!='city' else 32)
  alt=iso('07 等轴测 · 西南',-45,main.data.ortho_scale,X,Y+21 if k=='home' else Y,2.85 if k!='city' else 32)
  if k=='shops':
   extra=iso('04 集市剖视',-45,48,-24.9,13.3,3.3)
   interior=iso('05 选铺等轴测',45,47,-24.9,13.3,2.5)
  if k=='city':
   fringe=iso('08 林缘',-45,864,589,1012,18)
   city_cams={}
   for j,(tag,title,az,el,span,x,y,z) in enumerate([
    ('island','博物馆岛',-12,54,505,1116,386,12),('museum','博物馆主馆',-28,31,115,1096,363,17),('gallery','市美术馆',-28,32,120,1181,464,16),('theatre','大剧院',-20,42,107,859,912.8,16),('fair','白鸥湾游乐园',-53,39,375,2314,974,13),('waterfront','滨河乐园',-36,34,245,2307,1032,15),('northpark','北园',-45,39,252,2330,902,17),('rest','芦苇湾疗养院',-34,37,257,2243,293,15),('kiosk','喷泉旁的冰淇淋车',-46,36,54,2306,1037,6),('dining','园区餐厅',-58,49,81,2319,958,8),('bay','渡轮码头与远郊',-32,46,515,2255,981,12)]):
    city_cams['_'+tag]=cam(str(9+j)+' '+title,az,el,span,(x-X,Y-y,z))
  if k=='campus':
   detail=iso('03 柏林大学',-45,114,37,62,3)
   artcam=iso('08 艺术中心',-45,51,37,83.88,2.42)
   main,alt=alt,main
  if k=='home':main,alt=alt,main
  if k=='home':detail=iso('03 住宅街口',45,53,42.5,21,3)
 if k=='shops':
  for i,f in enumerate(['一层','二层','三层']):
   for o in groups['02 苏活市场/'+f].all_objects:o['楼层']=i+1
  for ob in groups['02 苏活市场/屋盖'].all_objects:ob['选铺淡化']=True
  for ob in groups['02 苏活市场/超市独立楼'].all_objects:ob['选铺淡化']=False
 if k=='campus':
  for group in ('02 柏林大学','03 三校共享区','04 商业街','05 友校'):
   for o in groups[group].all_objects:
    o['功能区']='大学艺术中心' if '大学艺术中心' in o.users_collection[0].name else o.name
 sc.camera=main
 sc.render.resolution_x=2560;sc.render.resolution_y=1440;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.filepath='//'+names[k]+'.png'
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active;v=sp.region_3d;v.view_distance=W*(1.05 if k=="home" else .75);v.view_location=(0,-17 if k=="home" else 0,0);v.view_rotation=main.rotation_euler.to_quaternion();v.view_perspective='ORTHO'
    sp.clip_end=W*20;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True
    sp.shading.background_type='VIEWPORT';sp.shading.background_color=(.022,.029,.038)
 if 'final' in args:
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(out/(names[k]+'.blend')),compress=True)
 c=bpy.context.preferences.addons['cycles'].preferences;c.compute_device_type='OPTIX';c.refresh_devices()
 for dev in c.devices:dev.use=dev.type=='OPTIX'
 sc.cycles.device='GPU'
 views=[('',main)] if k=='kit' else [('',main),('_detail',detail),('_focus',extra)]
 if k=='home':views.append(('_street',street))
 if k!='kit':views.extend([('_top',top),('_wide',north),('_alt',alt)])
 if k=='campus':views.append(('_art',artcam))
 if k=='city':views.append(('_fringe',fringe))
 if k=='shops':views.extend([('_floor'+str(i),interior) for i in (1,2,3)])
 if k=='city':views.extend(list(city_cams.items()))
 if 'corner' in args:views=[views[0],views[-1]]
 if 'final' not in args and 'all' not in args:views=([('_street',street),('',main)] if k=='home' else [('',main)])
 if 'revision' in args and k=='campus':views=[v for v in views if v[0]!='_focus']
 if 'localviews' in args:views=list(city_cams.items())
 if 'new' in args and k=='shops':views=[v for v in views if v[0] not in ('_detail',)]
 if 'trial' in args:views=[v for v in views if v[0] in ('','_detail','_focus','_floor1','_alt')]
 if 'service' in args:views=[v for v in views if v[0] in ('_kiosk','_dining')]
 for tag,cam_ob in views:
  sc.camera=cam_ob
  if k=='shops':
   level=int(tag[-1]) if tag.startswith('_floor') else 3
   sc["选铺屋盖不透明度"]=.085 if tag.startswith('_floor') else 1.
   groups['02 苏活市场/屋盖'].hide_render=tag=='_focus'
   for i,j in enumerate(['一层','二层','三层']):
    groups['02 苏活市场/'+j].hide_render=i>=level
   sc.frame_set(1)

  if 'final' in args:
   sc.render.filepath=str(out/(names[k]+tag+'.png'))
   if tag:sc.render.resolution_percentage=75 if tag not in ('_top','_detail','_island') else 100;sc.cycles.samples=6
  else:
   sc.render.resolution_percentage=50;sc.cycles.samples=4;sc.render.filepath=str(root/(k+tag+'-test.png'))
  bpy.ops.render.render(write_still=True)
for k in args:
 if k in names:render(k)

