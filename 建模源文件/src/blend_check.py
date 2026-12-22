"""Reopen the self-contained file with auto-execution disabled and verify the exploded view."""
from pathlib import Path
import json, bpy as b
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
b.ops.wm.open_mainfile(filepath=str(root/'kit'/'ZXMOTO-53.blend'),load_ui=False,use_scripts=False)
s=b.context.scene
parts={o['part_id']:o for o in s.objects if 'part_id' in o}
geom=json.loads((root/'work'/'views.json').read_text())['exploded']['offsets']
assert set(parts)==set(geom) and len(parts)==123
assert s['拆解']==0 and s.camera.name=='hero'
assert not b.data.texts and not b.data.libraries
marks=[o for o in s.objects if o.name.startswith('decal_')]
assert len(marks)==len(json.loads((root/'work'/'paint.json').read_text()))
assert all(o.parent and 'part_id' in o.parent for o in marks)
assert all((root/'kit'/o['print_file']).is_file() and (root/'kit'/'Bambu_X2D'/(o['打印盘']+'.3mf')).is_file() for o in parts.values())
assert not b.data.filepath.endswith('.blend1')
start={k:o.matrix_world.translation.copy() for k,o in parts.items()}
home={o.name:o.matrix_world.translation.copy() for o in marks}
def movement(n,v):
    x,y,z=geom[n]
    return Vector((x,-z,y))*(v*.001)
log=[]
for amt in (.5,1.,0.):
    s['拆解']=amt
    s.update_tag()
    b.context.view_layer.update()
    s.frame_set(s.frame_current)
    dg=b.context.evaluated_depsgraph_get()
    def loc(o):return o.evaluated_get(dg).matrix_world.translation
    err=1000*max((loc(o)-start[n]-movement(n,amt)).length for n,o in parts.items())
    errmark=1000*max((loc(o)-home[o.name]-movement(o.parent['part_id'],amt)).length for o in marks)
    print('Setting',amt,'placement errors mm',err,errmark,flush=True)
    assert max(err,errmark)<.001,(err,errmark)
    log.append([amt,err,errmark])
print('BLEND OK',len(parts),len(marks))
(root/'work'/'blender-ok.json').write_text(json.dumps(dict(parts=len(parts),graphics=len(marks),cameras=len([o for o in s.objects if o.type=='CAMERA']),checks=log)))
