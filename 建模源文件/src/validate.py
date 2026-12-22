"""Design-space checks. No physical fit is implied."""
from motion import *
from collections import defaultdict

def bounds(names):
    bb=np.array([parts[n].geo.bounding_box() for n in names])
    return (bb[:,3:].max(axis=0)-bb[:,:3].min(axis=0))[[0,2,1]].round(3).tolist()

def rot(k):
    # Conservative rotational envelopes about each wheel axis, also at nominal axial play.
    # Polygonal radii expand at least .05 mm, inward bore allowance to 3.68.
    if k=='A':
        x,y=WB,FR
        bands=[(0,10.01,50.08),(10,12.2,27.58),(12.2,16.7,7.25)]
    else:
        x,y=0,RR
        bands=[(0,16.51,54.08),(16.5,18.55,18.85),(18.55,21.7,7.25)]
    area=join(*(ring(x,y,3.68,r,a,b,192) for a,b,r in bands))
    area=area+mir(area)
    moving=set(wheel(k))
    result={}
    for n in moving:
        v=(parts[n].geo-area).volume()
        if v>.0001: print(k,n,'outside sweep',v)
        assert v<.0001
    for offset in [-.29,0,.29]:
        g=area.translate((0,0,offset))
        for n,p in parts.items():
            if n in moving:continue
            v=hit(g,p.geo)
            if v>.0001:print(k,n,'hits',offset,v)
            assert v<.0001
            dist=g.min_gap(p.geo,3)
            if dist<2.99:result.setdefault(n,[]).append(round(dist,4))
    return result

def validate():
    complete()
    summary={'model_mm':bounds(k for k in parts if not k.startswith('S')),'with_stand_mm':bounds(parts),'count':len(parts)}
    graph=defaultdict(set)
    gaps={}
    count=0
    for (i,p),(j,q) in itertools.combinations(parts.items(),2):
        count+=1
        v=hit(p.geo,q.geo)
        assert v<.0001,(i,j,'intersection',v)
        d=p.geo.min_gap(q.geo,1.)
        if d<.65:
            graph[i].add(j);graph[j].add(i)
            gaps[i+'_'+j]=round(d,4)
    reached={'E01'}
    for _ in range(len(parts)):
        reached.update(set.union(*(graph[n] for n in reached)))
    assert reached==set(parts),set(parts)-reached
    summary['pairs']=count
    summary['connected']=len(reached)
    summary['sweep_mm']={k:rot(k) for k in 'AB'}
    summary['gaps_mm']=gaps
    print('Gaps under 0.05',[(k,d) for k,d in gaps.items() if d<.05],flush=True)
    failures,records=test_path(order())
    assert not failures,failures
    summary['withdrawals']=len(records)
    summary['exit_depth_tolerance_mm']=tolerance
    summary['exit_method']='projected triangle overlap with bounded first stroke for L03'
    summary['exit_legs']=len(records)+sum('turn_mm' in q for q in records)
    summary['angles']=[i/2 for i in range(-30,31)]
    for a in summary['angles']:assert not steering(a)
    print({k:v for k,v in summary.items() if k!='gaps_mm'})
    (WORK/'validation.json').write_text(json.dumps(summary,indent=1))
    (WORK/'order.json').write_text(json.dumps(records,indent=1))

if __name__=='__main__':validate()
