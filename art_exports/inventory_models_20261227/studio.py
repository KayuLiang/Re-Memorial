"""Studio photograph of the closed and partly open catalogue views."""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector

folder=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(folder/'inventory.blend'))
scene=bpy.context.scene
proof='study' in sys.argv
for o in scene.objects:
    if o.type in ('MESH','CURVE') and o.name not in ('Faltplan','Backdrop'):
        o.hide_render=True
sheet=bpy.data.objects['Faltplan']
cover=sheet.copy()
cover.data=sheet.data.copy()
scene.collection.objects.link(cover)
cover.data.shape_keys.key_blocks['Folded'].value=1

def stand(ob,rotation,midpoint):
    ob.parent=None
    ob.location=(0,0,0)
    ob.rotation_euler=tuple(map(math.radians,rotation))
    bpy.context.view_layer.update()
    model=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    p=[ob.matrix_world @ v.co for v in model.data.vertices]
    x,y,z=zip(*p)
    ob.location=(midpoint-(max(x)+min(x))/2,-(max(y)+min(y))/2,-.032-min(z))

stand(sheet,(-4,-5,-7),1.66)
stand(cover,(-2,4,6),-3.09)
scene.camera.location=(0,0,23)
scene.camera.rotation_euler=(0,0,0)
scene.camera.data.ortho_scale=10.42
scene.render.resolution_x=960 if proof else 2160
scene.render.resolution_y=616 if proof else 1386
scene.cycles.samples=4 if proof else 20
bpy.data.lights['Warm softbox'].angle=math.radians(31)
bpy.data.objects['Warm softbox'].rotation_euler=Vector((3.5,-4.4,-18)).to_track_quat('-Z','Y').to_euler()
# A soft side light distinguishes the two inclined printed panels.
bpy.data.objects['Window edge'].rotation_euler=Vector((8,-1,-3)).to_track_quat('-Z','Y').to_euler()
bpy.data.lights['Window edge'].energy=.76
scene.render.use_freestyle=False
target=Path('E:/ChatGPT/Temp/rememorial-map-print') if proof else folder
scene.render.filepath=str(target/'map-studio.png')
bpy.ops.render.render(write_still=True)
