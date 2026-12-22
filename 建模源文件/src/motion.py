from allparts import *
from nose import normal
from front import fpoint,V,U
import ctypes as ct, functools,sys
lib=ct.CDLL(str(WORK/'depth.dylib'))
lib.sweep.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int]
lib.sweep.restype=ct.c_double
tolerance=1.e-5
@functools.lru_cache(maxsize=50)
def frame(d):
    a=np.array(d)/np.linalg.norm(d)
    x=np.cross([0,0,1] if abs(a[2])<.9 else [0,1,0],a)
    x/=np.linalg.norm(x)
    return np.array([x,np.cross(a,x),a]).T
@functools.lru_cache(maxsize=192)
def projection(n,d,back,offset):
    mesh=parts[n].geo.to_mesh64()
    v=(mesh.vert_properties[:,:3]+offset)@frame(d)
    p=v[mesh.tri_verts]
    u=p[:,1,:2]-p[:,0,:2]; w=p[:,2,:2]-p[:,0,:2]
    area=u[:,0]*w[:,1]-u[:,1]*w[:,0]
    f=np.ascontiguousarray(p[area < -1e-12 if back else area > 1e-12],dtype='d')
    return v.min(axis=0),v.max(axis=0),f
def obstruction(i,j,d,offset=(0,0,0)):
    a,b,m=projection(i,d,True,offset)
    c,e,s=projection(j,d,False,(0,0,0))
    if b[0]<=c[0] or b[1]<=c[1] or e[0]<=a[0] or e[1]<=a[1] or e[2]<=a[2]:return 0.
    return lib.sweep(m.ctypes.data,len(m),s.ctypes.data,len(s))
def silencer(d,fixed):
    # The front collar cannot travel past the bracket along the diagonal.
    # Check the short stroke including both ends. Between samples, separation
    # decreases by at most the distance travelled from the nearer sample.
    length,pitch=10.,.05
    shift=np.array(d)*length
    gap=1.
    for t in np.linspace(0,length,round(length/pitch)+1):
        moved=parts['L03'].geo.translate(tuple(t*np.array(d)))
        gap=min(gap,min(moved.min_gap(parts[j].geo,1.) for j in fixed))
    assert gap>pitch/2+tolerance,gap
    return dict(first_distance_mm=length,turn_mm=shift.tolist(),second_direction=R,
        sample_pitch_mm=pitch,min_sample_gap_mm=round(gap,6),gap_lower_bound_mm=round(gap-pitch/2,6))
def test_path(seq,detail=True):
    failures=[]
    projection.cache_clear()
    def group(items):
        ids=set(k for n in items for k in ([n] if isinstance(n,str) else group(n[1])))
        return ids
    record=[]
    def validate(seq):
        fixed=group(seq)
        for item in seq:
            if isinstance(item,str):
                d=parts[item].remove
                take={item}
            else:
                d,sub=item
                take=group(sub)
            assert take<=fixed,take-fixed
            fixed-=take
            record.append(dict(take=sorted(take),fixed=sorted(fixed),direction=d))
            offset=(0,0,0)
            if take=={'L03'}:
                route=silencer(d,sorted(fixed))
                record[-1].update(route)
                d,offset=R,tuple(route['turn_mm'])
            for i,j in itertools.product(sorted(take),sorted(fixed)):
                q=obstruction(i,j,d,offset)
                if q>tolerance:
                    failures.append((i,j,d,round(q,3)))
                    if detail:print('BLOCKED',i,'by',j,d,round(q,3))
            if not isinstance(item,str):validate(sub)
    assert group(seq)==set(parts),set(parts)^group(seq)
    validate(seq)
    return failures,record
def wheel(k):
    return [k+'04R',k+'04L',k+'03R',k+'03L',k+'02L',k+'02R',k+'01L',k+'01R']
def order():
    stand_group=['S03R','S03L','S12','S11','S01R','S01L','S02']
    front=['D11L','D11R','D04L','D04R','A12','A11',(DOWN,wheel('A')),'D10L','D10R','D07','D03L','D03R','D06','D02L','D02R','D01L','D01R','D05']
    tail=['C07','C05','B12','B11','C12','C11','C01L','C06',((-1,0,0),wheel('B')),'C01R','C02',(DOWN,['C04','C03'])]
    skins=[k+i for i in "RL" for k in ["J11","J12","J05","J04","J03","J07","J02"]]+["J01R","J01L","J06"]
    seat=["G03","G04R","G04L","G02","G01","K03","K04R","K04L","K01R","K01L","K02"]
    head=["H06",(normal,["H21","H22","H02"]),"H08L","H08R","H09L","H09R","H04R","H04L","H03","H05L","H05R","H07","H01"]
    trim=["L06R","L06L","L05R","L05L","L04","L03","L02","L07"]
    return [*trim,*skins,"L01",(X,head),*seat,(DOWN,stand_group),'D09','D08',(U,front),*tail,'F04','F05','F02','F03L','F03R',
        'E12','E11','E22','E21','E32','E42','E31','E41','E02L','E02R','F01','E01']
def steering(deg):
    origin=fpoint(-14,95)
    a=np.array(V)
    c=cos(radians(deg));h=sin(radians(deg))
    mat=np.eye(3)*c+np.outer(a,a)*(1-c)+np.array([[0,0,a[1]],[0,0,-a[0]],[-a[1],a[0],0]])*h
    T=np.column_stack((mat,origin-mat@origin))
    hits=[]
    for n,p in parts.items():
        if n[0] not in 'AD':continue
        obj=p.geo.transform(T)
        for j,q in parts.items():
            if j[0] in 'AD':continue
            v=hit(obj,q.geo)
            if v>1e-4:hits.append((n,j,round(v,3)))
    if hits:print('TURN',deg,hits)
    return hits
if __name__=='__main__':
    complete()
    failures,record=test_path(order())
    print('assembly',len(record),'moves,',len(failures),'obstructions')
    for deg in [-15,-10,-5,5,10,15]:steering(deg)
