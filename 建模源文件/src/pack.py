"""Create geometry-only, single-material 3MF plates. Keep reprint STLs oriented as packed."""
from core import *
from wheels import coupons,pilot_test
import io, zipfile, collections, re, uuid
COLS={rubber:'Tires',black:'Black',grey:'Graphite',alloy:'Silver',red:'Red',blue:'Blue',white:'White',navy:'Navy',gold:'Gold',glass:'Screen'}
def save(path,data):
    if not path.exists() or path.read_bytes()!=data:path.write_bytes(data)
def pack(mm,names,gap):
    # Maximal empty rectangles. Offset by half the object spacing, then center the plate.
    todo=sorted(names,key=lambda n: -np.prod(mm[n].extents[:2]))
    # Keep all solids within the overlap of both X2D nozzles (20.5 to 256 in X).
    free=[(0,0,220+gap,234+gap)]
    done={}
    for n in todo:
        u,v=mm[n].extents[:2]
        fit=[]
        for x,y,w,h in free:
            for a,b,t in [(u+gap,v+gap,0),(v+gap,u+gap,1)]:
                if a<=w and b<=h:fit.append((min(w-a,h-b),max(w-a,h-b),y,x,a,b,t))
        if not fit:continue
        _,_,y,x,a,b,t=min(fit)
        done[n]=[x,y,a-gap,b-gap,t]
        new=[]
        for X0,Y0,W,H in free:
            if X0>=x+a or Y0>=y+b or X0+W<=x or Y0+H<=y:
                new.append((X0,Y0,W,H));continue
            if X0<x:new.append((X0,Y0,x-X0,H))
            if X0+W>x+a:new.append((x+a,Y0,X0+W-x-a,H))
            if Y0<y:new.append((X0,Y0,W,y-Y0))
            if Y0+H>y+b:new.append((X0,y+b,W,Y0+H-y-b))
        free=sorted(p for p in set(new) if not any(p!=q and p[0]>=q[0] and p[1]>=q[1] and p[0]+p[2]<=q[0]+q[2]+1e-7 and p[1]+p[3]<=q[1]+q[3]+1e-7 for q in new))
    assert done,[(k,mm[k].extents) for k in names]
    for i in (0,1):
        delta=((276.5 if i==0 else 256)-max(p[i]+p[i+2] for p in done.values()))/2
        for p in done.values():p[i]+=delta
    return done
def build(name='all'):
    mm={};info={};sets=collections.defaultdict(list)
    for n,p in parts.items():
        s=onbed(p)
        assert len(s.decompose())==1,(n,'solids',len(s.decompose()))
        m=mesh(s)
        file=KIT/'parts'/(n+'.stl')
        save(file,m.export(file_type='stl'))
        m=tr.load_mesh(str(file))
        assert m.is_volume and m.body_count==1 and abs(m.volume-s.volume())<.05,(n,m.is_volume,m.body_count,m.volume-s.volume())
        mm[n]=m
        key='Test' if n[0]=='T' else COLS[p.colour]+('_Tree' if p.support or n=='J06' else '')
        sets[key].append(n)
        info[n]=dict(label=p.title,color=p.colour,bed=p.bed,remove=p.remove,group=p.group,support=p.support,size=m.extents.tolist(),volume=m.volume)
    layout={}
    for key in ['Test']+[a+b for a in COLS.values() for b in ('','_Tree')]:
        names=sets[key]
        gap=15 if key.endswith('_Tree') and key!='Silver_Tree' else (10 if key=='Black' else 12)
        while names:
            slots=pack(mm,names,gap)
            k=f'{len(layout):02d}_{key}'.replace('Red_Tree','Red_Normal').replace('Black_Tree','Black_Normal')
            if 'V01' not in slots:k=k.replace('Graphite_Tree','Graphite_Normal')
            layout[k]=slots
            print(k,len(slots),flush=True)
            scene=tr.Scene()
            for n,(x,y,w,h,r) in slots.items():
                m=mm[n].copy()
                if r:m.apply_transform(tr.transformations.rotation_matrix(pi/2,[0,0,1]))
                m.apply_translation(np.array([x,y,0])-m.bounds[0])
                m.units='mm'
                scene.add_geometry(m,geom_name=n,node_name=n)
                info[n]['plate']=k
            dest=KIT/'plates'/(k+'.3mf')
            raw=io.BytesIO(scene.export(file_type='3mf'))
            zipdata=io.BytesIO()
            with zipfile.ZipFile(raw) as zi,zipfile.ZipFile(zipdata,'w') as zo:
                for entry in sorted(zi.namelist()):
                    data=zi.read(entry)
                    if entry=='3D/3dmodel.model':
                        u=iter(range(1000))
                        def uid(m):
                            code=uuid.uuid5(uuid.NAMESPACE_URL,f'urn:zx53x2d:{k}:{next(u)}')
                            return b'p:UUID="'+str(code).encode()+b'"'
                        data=re.sub(rb'p:UUID="[a-fA-F0-9-]{36}"',uid,data)
                    zo.writestr(zipfile.ZipInfo(entry),data,compress_type=zipfile.ZIP_DEFLATED)
            save(dest,zipdata.getvalue())
            check=tr.load_scene(dest)
            assert set(check.geometry)==set(slots)
            for n,m in check.geometry.items():
                assert m.is_volume and abs(m.volume-mm[n].volume)<.04,(k,n,m.volume-mm[n].volume)
                assert np.allclose(m.bounds,scene.geometry[n].bounds,atol=.001)
                assert m.bounds[0,0]>=28.2 and m.bounds[0,1]>=10.98 and m.bounds[1,0]<=248.32 and m.bounds[1,1]<=245.02 and abs(m.bounds[0,2])<1e-4
            for (x,y,w,h,_),(u,v,a,b,_) in itertools.combinations(slots.values(),2):
                assert max(x-u-a,u-x-w,y-v-b,v-y-h)>=gap-.001
            names=[n for n in names if n not in slots]
    assert sorted(n for l in layout.values() for n in l)==sorted(parts)
    for path in (KIT/'plates').glob('*.3mf'):
        if path.stem not in layout:
            (WORK/'previous').mkdir(exist_ok=True)
            path.replace(WORK/'previous'/path.name)
    (WORK/(name+'.json')).write_text(json.dumps(dict(parts=info,plates=layout),ensure_ascii=False,indent=1))
if __name__=='__main__':
    coupons()
    pilot_test()
    from allparts import complete
    complete()
    build()
