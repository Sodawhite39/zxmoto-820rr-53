"""Standalone preview exports from Blender. The production meshes stay in parts and plates."""
from pathlib import Path
import bpy as b,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finishes import simplify_for_gltf
r=Path(__file__).resolve().parent.parent
k=r/'kit'
b.ops.wm.open_mainfile(filepath=str(k/'ZXMOTO-53.blend'),load_ui=False,use_scripts=False)
s=b.context.scene
simplify_for_gltf()
b.ops.object.select_all(action='DESELECT')
for o in s.objects:
    if 'part_id' in o or o.name.startswith('decal_'):
        o.select_set(True)
        if 'part_id' in o:o.name=o['part_id']
assert len(b.context.selected_objects)==123+sum(o.name.startswith('decal_') for o in s.objects)
m=next(o for o in s.objects if o.get('part_id')=='H06').data.materials[0]
assert m is not None and m.name.startswith('#759db6')
if m:
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(.53,.69,.79,1)
    p.inputs['Alpha'].default_value=.24
    p.inputs['Transmission Weight'].default_value=0
    m.surface_render_method='BLENDED'
for amount,name in [(0.,'ZXMOTO-53'),(1.,'ZXMOTO-53-Exploded')]:
    s['拆解']=amount;s.update_tag();b.context.view_layer.update()
    s.frame_set(s.frame_current)
    b.ops.export_scene.gltf(filepath=str(k/(name+'.glb')),export_format='GLB',use_selection=True,
        export_yup=True,export_animations=False,export_apply=False,export_cameras=False,
        export_lights=False,export_extras=True,export_normals=True)
