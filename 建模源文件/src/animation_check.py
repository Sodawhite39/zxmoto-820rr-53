from pathlib import Path
import bpy as b,json,struct,hashlib
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
k=root/'kit'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.fps=24
source=k/'预览/53号-逐件拆装.glb'
assert 'FINISHED' in b.ops.import_scene.gltf(filepath=str(source))
info=json.loads((root/'work/timeline.json').read_text())
rec=json.loads((root/'work/order.json').read_text())[::-1]
def readglb(p):
    data=p.read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    assert struct.unpack_from('<I',data,8)[0]==len(data)
    return json.loads(data[20:20+size]),data[28+size:]
doc,buf=readglb(source)
base,original=readglb(k/'ZXMOTO-53.glb')
assert doc['meshes']==base['meshes'] and doc['nodes']==base['nodes'] and buf.startswith(original)
loc={doc['nodes'][i]['name']:Vector(doc['nodes'][i]['translation']) for i in doc['scenes'][0]['nodes']}
assert len(loc)==123 and len(s.objects)==433
parts={n:s.objects[n] for n in loc}
assert all(o.parent in parts.values() for o in s.objects if o.name not in loc)
def delta(v):
    x,y,z=v
    return Vector((x,-z,y))*.001
def basepos(n):
    x,y,z=loc[n];return Vector((x,-z,y))
stat={'part_roots':len(parts),'markings':len(s.objects)-len(loc),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'same_mesh_data':True}
assert stat['sha256']==info['sha256']
for name in ('01 组装','02 拆解'):
    clip=b.data.actions[name]
    assert len(clip.slots)==123 and int(clip.frame_range[1])==info['last']
    for obj in parts.values():
        ad=obj.animation_data
        slot=ad.nla_tracks[name].strips[0].action_slot
        ad.action=clip
        ad.action_slot=slot
    error=0
    frames=0
    for step,raw in zip(info['steps'],rec,strict=True):
        assert step['move']==raw['take']
        path=step['path_mm']
        if 'turn_mm' in raw:
            assert path[1]==raw['turn_mm'] and len(path)==3
        else:assert len(path)==2
        checks=[(step['start']+2,path[0]),(step['end']-2,path[-1])]
        if len(path)==3:checks.append((step['start']+35,path[1]))
        visible=set(raw['take']+raw['fixed'])
        for index,off in checks:
            f=index if name.startswith('01')else info['last']-index
            s.frame_set(f)
            frames+=1
            assert {n for n,o in parts.items() if o.scale.x>.5}==visible,(name,f,visible^{n for n,o in parts.items() if o.scale.x>.5})
            for n in visible:
                expected=basepos(n)+delta(step['shift_mm'])
                if n in raw['take']:expected+=delta(off)
                err=(parts[n].matrix_world.translation-expected).length*1000
                assert err<.001,(name,f,n,err)
                error=max(error,err)
    stat[name]=dict(frames_checked=frames,steps=130,max_position_error_mm=error,seconds=info['last']/24)
    print(name,stat[name],flush=True)
(root/'work/animation-ok.json').write_text(json.dumps(stat,indent=1,ensure_ascii=False))
