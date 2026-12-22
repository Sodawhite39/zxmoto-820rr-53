"""Create a reversible glTF assembly from the same part meshes and checked translation order."""
import csv,struct,hashlib
from allparts import *
from steps import steps
from motion import order
def group(items):
    return {k for n in items for k in ([n] if isinstance(n,str) else group(n[1]))}

def emit(seq,scope):
    for unit in reversed(seq):
        if isinstance(unit,str):
            out.append((unit,scope))
        else:
            _,sub=unit
            emit(sub,group(sub))
            out.append((None,scope))

def ctr(ns):
    bounds=np.array([parts[n].geo.bounding_box()for n in ns])
    return (bounds[:,:3].min(axis=0)+bounds[:,3:].max(axis=0))*.5

def separation(take,fixed,d,origin):
    if not fixed:return 0.
    # Locate a detached starting position with clear air around each moving piece.
    for depth in (18,24,32,42,55,69,85,105,130,165):
        moving=[parts[n].geo.translate(tuple(origin+d*depth)) for n in take]
        if all(g.min_gap(parts[n].geo,3.)>2.95 for g in moving for n in fixed):break
    else:raise RuntimeError(take)
    for u in (1.,.75,.50,.25):
        for n in take:
            part=parts[n].geo.translate(tuple(origin+d*depth*u))
            for p in fixed:assert hit(part,parts[p].geo)<.0001,(n,p,u)
    return depth

def schedule():
    complete()
    book=json.loads((WORK/'views.json').read_text())
    lookup={n:i for i,k in enumerate(steps,1) for n in book[k]['focal']}
    rec=list(reversed(json.loads((WORK/'order.json').read_text())))
    emit(order(),set(parts))
    assert len(out)==len(rec)==130
    assign={19:4,30:6,58:9,65:10,75:11,101:14,103:15}
    center=ctr(set(parts))
    home=np.zeros((len(keys),3))
    all_on=np.ones(len(keys),bool)
    poses=[(0,home,all_on),(47,home,all_on)]
    t=48; log=[]
    for i,(row,(obj,scope)) in enumerate(zip(rec,out)):
        take=row['take'];fixed=row['fixed']
        assert set(take+fixed)<=scope and (not obj or take==[obj])
        stepid=lookup[obj] if obj else assign[i]
        d=np.array(row['direction'],float)
        assert abs(np.linalg.norm(d)-1)<1e-6
        bend='turn_mm' in row
        start=np.array(row.get('turn_mm',[0.,0.,0.]))
        leg=np.array(row.get('second_direction',d),float)
        depth=separation(take,fixed,leg,start)
        path=[(start+depth*leg).tolist()]+([start.tolist()] if bend else [])+[[0.,0.,0.]]
        moving=np.array([k in take for k in keys])
        visible=np.array([k in take or k in fixed for k in keys])
        shift=(center-ctr(scope))*visible[:,None]
        duration=72 if bend else 24 if not fixed else 36 if obj else 54
        log.append(dict(start=t,end=t+duration-1,step=stepid,move=take,shift_mm=shift[visible][0].round(7).tolist(),distance_mm=depth+row.get('first_distance_mm',0),direction=d.tolist(),path_mm=path))
        def put(frame,offset):
            delta=shift+moving[:,None]*offset
            poses.append((t+frame,delta,visible))
        put(0,np.array(path[0]))
        ranges=[(5,31),(40,63)] if bend else [(5,duration-9)]
        for (low,high),a,b in zip(ranges,path,path[1:]):
            for j in range(10):
                u=j/9.
                s=u*u*(3-2*u)
                put(low+round((high-low)*u),np.array(a)*(1-s)+np.array(b)*s)
        put(duration-1,0)
        t+=duration
    assert np.all(poses[-1][2]) and np.allclose(poses[-1][1],0)
    assert np.all(np.diff([x[0]for x in poses])>0)
    assert list(dict.fromkeys(r['step']for r in log))==list(range(1,19))
    poses.append((t+47,home,all_on))
    return poses,log

raw=(KIT/'ZXMOTO-53.glb').read_bytes()
size=struct.unpack_from('<I',raw,12)[0]
doc=json.loads(raw[20:20+size])
buf=bytearray(raw[size+28:])
assert len(buf)==doc['buffers'][0]['byteLength']
roots={doc['nodes'][i]['name']:i for i in doc['scenes'][0]['nodes']}
keys=sorted(roots)
out=[]
poses,log=schedule()
fps=24
duration=poses[-1][0]
scene_base=np.array([doc['nodes'][roots[n]]['translation'] for n in keys])
def accessor(values,kind):
    values=np.asarray(values,dtype='<f4')
    assert np.isfinite(values).all()
    i=len(doc['bufferViews'])
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=values.nbytes))
    buf.extend(values.tobytes())
    data=dict(bufferView=i,componentType=5126,count=len(values),type=kind)
    if kind=='SCALAR':data.update(min=[float(values[0])],max=[float(values[-1])])
    doc['accessors'].append(data)
    return len(doc['accessors'])-1
def animate(name,timeline):
    times=np.array([p[0]for p in timeline])/fps
    pos=scene_base+np.stack([p[1] for p in timeline])*.001
    visible=np.stack([p[2] for p in timeline])
    animations=dict(name=name,samplers=[],channels=[])
    for j,k in enumerate(keys):
        for field,values,method in [('translation',pos[:,j],'LINEAR'),('scale',np.repeat(visible[:,j,None],3,axis=1),'STEP')]:
            moves=np.any(values[1:]!=values[:-1],axis=1)
            if not moves.any():continue
            use=np.r_[True,moves]
            if field=='translation':use|=np.r_[moves,True]
            use[-1]=True
            track=animations['samplers']
            animations['channels'].append(dict(sampler=len(track),target=dict(node=roots[k],path=field)))
            track.append(dict(input=accessor(times[use],'SCALAR'),output=accessor(values[use],'VEC3'),interpolation=method))
    return animations
doc['animations']=[animate('01 组装',poses),animate('02 拆解',[(duration-t,p,v)for t,p,v in reversed(poses)])]
doc['buffers'][0]['byteLength']=len(buf)
meta=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
meta+=b' '*((-len(meta))%4)
file=struct.pack('<4s4I',b'glTF',2,28+len(meta)+len(buf),len(meta),0x4E4F534A)+meta+struct.pack('<II',len(buf),0x004E4942)+buf
(KIT/'预览').mkdir(exist_ok=True)
dest=KIT/'预览/53号-逐件拆装.glb'
dest.write_bytes(file)
(WORK/'timeline.json').write_text(json.dumps(dict(fps=fps,last=duration,steps=log,sha256=hashlib.sha256(file).hexdigest()),ensure_ascii=False))
def fmt(t):
    m,s=divmod(int(t/fps),60)
    return f'{m:02d}:{s:02d}'
with (KIT/'预览/逐件拆装时间表.csv').open('w',encoding='utf-8-sig',newline='') as f:
    tab=csv.writer(f);tab.writerow(['手册步骤','手册页','手册标题','组装起点','拆解起点','活动件','末段装入方向 X','末段装入方向 Y','末段装入方向 Z','演示总行程 mm','动作说明'])
    for a in log:
        i=a['step']
        tab.writerow([i,i+5,list(steps.values())[i-1][0],fmt(a['start']),fmt(duration-a['end']),' '.join(a['move']),*[round(-v,4)for v in a['direction']],a['distance_mm'],'先从骑手右侧移到轴线上，再沿斜轴向前下方推入约 10 mm' if len(a['path_mm'])>2 else '桌面起始件' if a['distance_mm']==0 else '直线合拢'])
print('motions',len(log),'seconds',duration/fps,'largest',max(q['distance_mm'] for q in log),'file bytes',len(file))
