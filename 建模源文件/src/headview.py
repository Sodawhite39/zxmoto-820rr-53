"""Export the two head-only inspection GLBs. Do not save the in-memory export scene."""
from pathlib import Path
import bpy as b,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finishes import simplify_for_gltf
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
k=root/'kit'
folder=k/'预览'
folder.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(k/'ZXMOTO-53.blend'),load_ui=False,use_scripts=False)
scene=b.context.scene
simplify_for_gltf()
offsets=json.loads((root/'work'/'views.json').read_text())['nose']['offsets']
head={o['part_id']:o for o in scene.objects if o.get('part_id','') in offsets}
assert len(head)==15
b.ops.object.select_all(action='DESELECT')
home={}
for n,o in head.items():
    o.animation_data_clear()
    o.name=n
    o.select_set(True)
    home[n]=o.location.copy()
    for child in o.children:
        assert child.name.startswith('decal_')
        child.select_set(True)
m=head['H06'].data.materials[0]
p=m.node_tree.nodes['Principled BSDF']
p.inputs['Base Color'].default_value=(.53,.69,.79,1)
p.inputs['Alpha'].default_value=.24
p.inputs['Transmission Weight'].default_value=0
m.surface_render_method='BLENDED'
for num,name in enumerate(['车头总成','车头拆解']):
    for n,o in head.items():
        x,y,z=offsets[n]
        o.location=home[n]+num*.001*Vector((x,-z,y))
    b.context.view_layer.update()
    b.ops.export_scene.gltf(filepath=str(folder/(name+'.glb')),export_format='GLB',use_selection=True,
        export_yup=True,export_animations=False,export_apply=False,export_cameras=False,
        export_lights=False,export_extras=True,export_normals=True)
    print('HEAD VIEW',name,len(b.context.selected_objects))
