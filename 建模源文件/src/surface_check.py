"""Independent face-pair test on the delivered binary STLs, run with Blender's mathutils."""
import struct, json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from itertools import chain
root=Path(__file__).resolve().parent.parent
def inspect(path):
    raw=path.read_bytes()
    count=struct.unpack_from('<I',raw,80)[0]
    assert len(raw)==84+50*count
    indices={}
    faces=[]
    for vals in struct.iter_unpack('<12x9f2x',raw[84:]):
        tri=tuple(indices.setdefault(p,len(indices)) for p in (vals[0:3],vals[3:6],vals[6:]))
        assert len(set(tri))==3,(path,tri)
        faces.append(tri)
    xyz=list(indices)
    t=BVHTree.FromPolygons(xyz,faces,all_triangles=True,epsilon=0)
    dubious=[]
    for i,j in t.overlap(t):
        if i<j and not set(faces[i]).intersection(faces[j]):
            dubious.append((i,j))
    if dubious:
        i,j=dubious[0]
        print('PAIR',path.stem,len(dubious),[tuple(round(x,5) for x in xyz[k]) for k in faces[i]+faces[j]],flush=True)
    return {'faces':count,'vertices':len(xyz),'non_adjacent_hits':len(dubious)}
paths=[root/'kit'/'parts',root/'work'/'low'/'kit'/'parts',root/'work'/'gauge'/'parts']
log={p.stem:inspect(p) for path in paths for p in sorted(path.glob('*.stl'))}
(root/'work'/'self-test.json').write_text(json.dumps(log,indent=1))
print('Checked',len(log),'parts',sum(s['non_adjacent_hits'] for s in log.values()),'potentially intersecting pairs')
