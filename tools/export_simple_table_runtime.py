"""Export the approved Blender tray, with applied geometry and Z-up coordinates.

Run with Blender --background --python tools/export_simple_table_runtime.py.
The source model stays editable; runtime batches only group its four materials.
"""
import json
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
source = root/'art_exports/check_table/simple_v3/check_table_simple.blend'
out = root/'game/gui/dice_obsidian/simple_table'
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
asset = bpy.data.collections['ASSET | plain rectangular tray']
depsgraph = bpy.context.evaluated_depsgraph_get()
parts = {}
for key, prefix in [('deck','Deck |'),('shell','Body |'),('cap','Cap |'),('gold','Corners |')]:
    objects = []
    for original in list(asset.objects):
        if not original.data.materials[0].name.startswith(prefix):
            continue
        mesh = bpy.data.meshes.new_from_object(original.evaluated_get(depsgraph),depsgraph=depsgraph)
        mesh.transform(original.matrix_world)
        obj = bpy.data.objects.new('Runtime '+original.name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        objects.append(obj)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath=str(out/(key+'.glb')),export_format='GLB',
                             use_selection=True,export_yup=False,export_apply=False)
    node = objects[0].data.materials[0].node_tree.nodes.get('Principled BSDF')
    points = [v.co for obj in objects for v in obj.data.vertices]
    parts[key] = dict(file='simple_table/'+key+'.glb',
        color=list(node.inputs['Base Color'].default_value)[:3],
        roughness=node.inputs['Roughness'].default_value,
        metallic=node.inputs['Metallic'].default_value,
        minimum=[min(p[i] for p in points) for i in range(3)],
        maximum=[max(p[i] for p in points) for i in range(3)])

# The authoring deck overlaps the inner wall by 0.012 to hide a seam.
deck = bpy.data.objects['Inset playing slab']
inner = [round(max(v.co[i] for v in deck.data.vertices)-.012,5) for i in (0,1)]
radius = .82
metadata = dict(parts=parts,wall_inner_planes=inner,die_radius=radius,
                # Retain the existing short-axis play span inside the new rail.
                play_limits=[round(inner[0]-radius,5),1.5],
                rail_height=round(parts['cap']['maximum'][2],5),
                source='art_exports/check_table/simple_v3/check_table_simple.blend')
(out/'table.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
print('EXPORTED',json.dumps(metadata))
