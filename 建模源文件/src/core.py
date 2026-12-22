"""ZXMOTO 53, model millimetres. X forward, Y up, Z to the rider's right."""
import math, json, itertools
from math import sin,cos,pi,radians
from pathlib import Path
from dataclasses import dataclass
import numpy as np
import manifold3d as md
import trimesh as tr
M=md.Manifold
ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'
KIT=ROOT/'kit'
WB=1420/6
FR=50
RR=54
# Actual colours are suggestions for individual spools. Use a lighter silver for the rotors.
rubber='#222427'; black='#1c222a'; alloy='#aeb6c0'; grey='#505664'
red='#dd1725'; blue='#0095df'; white='#f3f6f7'; navy='#102864'; gold='#cf973c'; glass='#759db6'
HOME=(0,0,0)
FLIP=(180,0,0)
R=(0,0,1); L=(0,0,-1); UP=(0,1,0); DOWN=(0,-1,0)
X=(1,0,0)
def join(*a):
    return M.batch_boolean(a,md.OpType.Add)
def sec(p):
    v=np.asarray(p,dtype=float)
    if np.sum(v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1))<0:
        v=v[::-1]
    return md.CrossSection([v])
def shape(p,r=0):
    s=sec(p)
    return s.offset(-r,quality=28).offset(r,quality=28) if r else s
def slab(p,a,b,r=0):
    return shape(p,r).extrude(b-a).translate((0,0,a))
def box(x,y,X,Y,a,b):
    return M.cube((X-x,Y-y,b-a)).translate((x,y,a))
def disk(x,y,r,a,b,n=64):
    return M.cylinder(b-a,r,quality=n).translate((x,y,a))
def ring(x,y,r,R,a,b,n=80):
    return disk(x,y,R,a,b,n)-disk(x,y,r,a-1,b+1,n)
def bar(x,y,X,Y,r,a,b,r2=None):
    return (disk(x,y,r,a,b,36)+disk(X,Y,r2 or r,a,b,36)).hull()
def arc(r,R,i,j,n=50):
    return [(d*cos(t),d*sin(t)) for d,lo,hi in [(R,i,j),(r,j,i)] for t in np.linspace(radians(lo),radians(hi),n)]
def revolve(p,n=144):
    return sec(p).revolve(n)
def mir(m):
    return m.mirror(R)
def turn(m,i):
    return m.rotate((0,0,i))
def array(m,n,angle=0):
    return join(*(turn(m,i*360/n+angle) for i in range(n)))
def vrod(x,z,r,a,b,n=48):
    return disk(x,-z,r,a,b,n).rotate((-90,0,0))
def drill(m,points,r,a=-100,b=100,n=48):
    return m-join(*(disk(x,y,r,a,b,n) for x,y in points))
def tube(a,b,r,r2=None,n=48):
    ax=np.subtract(b,a).astype(float)
    h=np.linalg.norm(ax)
    ax/=h
    e=np.cross([0,0,1] if abs(ax[2])<.97 else [1,0,0],ax)
    e/=np.linalg.norm(e)
    return M.cylinder(h,r,r2 or r,quality=n).transform(np.column_stack([e,np.cross(ax,e),ax,a]))
def pipe(p,r,n=32):
    return join(*(tube(a,b,r,n=n) for a,b in zip(p,p[1:])),*(M.sphere(r,quality=n).translate(a) for a in p[1:-1]))
def skew(m,kx,ky,z):
    return m.transform([[1,0,kx,-kx*z],[0,1,ky,-ky*z],[0,0,1,0]])
def taper(p,a,b,s=.94,dx=0,dy=0,r=.7):
    c=np.mean(p,axis=0)
    o=shape(p,r).translate(-c).extrude(b-a,scale_top=(s,s)).translate((*c,a))
    return skew(o,dx/(b-a),dy/(b-a),a)
def mesh(s):
    t=s.to_mesh()
    m=tr.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=False)
    m.merge_vertices(digits_vertex=6)
    m.update_faces(m.nondegenerate_faces(height=1e-7))
    m.remove_unreferenced_vertices()
    return m
@dataclass
class Piece:
    geo:M
    title:str
    colour:str
    bed:tuple
    remove:tuple
    group:str
    support:bool
parts={}
def put(id,title,geo,col=black,bed=HOME,remove=R,group='',support=False):
    assert id not in parts,id
    parts[id]=Piece(geo,title,col,bed,remove,group or id[0],support)
def pair(id,title,geo,col=black,bed=HOME,remove=R,group='',support=False):
    put(id+'R','右'+title,geo,col,bed,remove,group,support)
    put(id+'L','左'+title,mir(geo),col,(180-bed[0],bed[1],bed[2]),(*remove[:2],-remove[2]),group,support)
def onbed(p):
    s=p.geo.rotate(p.bed)
    return s.translate(-np.array(s.bounding_box()[:3]))
def hit(a,b):
    A=np.array(a.bounding_box());B=np.array(b.bounding_box())
    if np.min(np.minimum(A[3:],B[3:])-np.maximum(A[:3],B[:3]))<1e-6:return 0
    return max(0,(a^b).volume())
def inspect():
    print(len(parts),'parts')
    for name,p in parts.items():
        g=p.geo
        n=len(g.decompose())
        if g.status()!=md.Error.NoError or n!=1 or g.volume()<1:
            print('ERROR',name,g.status(),n,g.volume(),[round(o.volume(),3) for o in g.decompose()][:10])
    for (i,a),(j,b) in itertools.combinations(parts.items(),2):
        v=hit(a.geo,b.geo)
        if v>.0001: print('COLLISION',i,j,round(v,3))
def export_scene(target,selection=None,offsets=None):
    scene=tr.Scene()
    for k,p in (selection or parts).items():
        m=mesh(p.geo)
        if offsets: m.apply_translation(offsets.get(k,HOME))
        m.apply_scale(.001)
        m.visual=tr.visual.TextureVisuals(material=tr.visual.material.PBRMaterial(
            name=p.colour,baseColorFactor=tr.visual.color.hex_to_rgba(p.colour),
            metallicFactor=.62 if p.colour in [alloy,gold,grey] else .08,
            roughnessFactor=.65 if p.colour==rubber else .32))
        scene.add_geometry(m,node_name=k,geom_name=k)
    scene.export(str(target))
# Captive pins. 7 mm shaft through 7.5 mm bearings, flat cross-key in an open through slot.
def lock(length,flanged=False):
    if flanged:
        # Narrow hex and a turned thrust washer at the visible wheel ends.
        head=join(disk(0,0,4.51,-3,-1.24,6),M.cylinder(1.13,3.86,5.42,quality=72).translate((0,0,-1.93)),
                  disk(0,0,5.42,-.81,0,72))
        head-=M.cylinder(.6,3.01,2.23,quality=48).translate((0,0,-3.06))
    else:head=disk(0,0,5.5,-3,0,6)
    s=join(head,disk(0,0,3.5,-.2,length+4.35),
           M.cylinder(.6,3.5,2.9,quality=64).translate((0,0,length+4.35)))
    s-=slab([(-4,-5),(4,-5),(1.45,-2.4),(1.45,2.4),(4,5),(-4,5),(-1.45,2.4),(-1.45,-2.4)],length+.24,length+2.74)
    s-=disk(0,0,2.26 if flanged else 2.5,-3.5,-1.46 if flanged else -1.65,6)
    k=slab([(-.8,-5.5),(.8,-5.5),(1.23,-4.5),(1.23,3.9),(3.25,3.9),
        (3.25,7.3),(-3.25,7.3),(-3.25,3.9),(-1.23,3.9),(-1.23,-4.5)],length+.44,length+2.54,.3)
    return s,k
def axle(id,title,x,y,zmin,zmax,reverse=True,group=''):
    shaft,key=lock(zmax-zmin,id in ['A1','B1','C1','S1'])
    for i,g in enumerate([shaft,key]):
        g=g.translate((x,y,zmin))
        if reverse:g=mir(g)
        put(id+str(i+1),title+['通轴','锁片'][i],g,alloy if not i else grey,FLIP if reverse else HOME,
            UP if i else (R if reverse else L),group)

# Close-fitting pilots for removable covers. Three raised lands reduce contact area.
def peg(x,y,z,d,rad=2.5):
    h=abs(d)
    s=disk(0,0,rad-.21,-.5,h-.7,48)+M.cylinder(.7,rad-.21,rad-.68,quality=48).translate((0,0,h-.7))
    s+=array(bar(rad-.74,0,rad-.55,0,.55,-.5,h-1.1),3)
    return (mir(s) if d<0 else s).translate((x,y,z))
def pins(points,z,d,rad=2.5):
    return join(*(peg(x,y,z,d,rad) for x,y in points))
def sockets(m,points,a=-100,b=100,rad=2.5):
    return drill(m,points,rad+.055,a,b,60)

# Fairings and saddle are lofted from cross sections in side-elevation coordinates.
# Geometry of two corresponding surfaces stitched along their sides.
def panel(front,back):
    h,w,_=front.shape
    pts=np.concatenate((front,back)).reshape(-1,3)
    i=np.arange(h*w).reshape(h,w)
    n=h*w
    quad=np.array([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]]).reshape(4,-1).T
    f=quad[:,[0,1,2,0,2,3]].reshape(-1,3)
    e=np.r_[i[0,:-1],i[:-1,-1],i[-1,:0:-1],i[:0:-1,0]]
    g=np.roll(e,-1)
    ends=np.stack([g,e,e+n,g,e+n,g+n],axis=1).reshape(-1,3)
    ff=np.vstack([f,n+f[:,::-1],ends]).astype('uint64')
    m=M(md.Mesh64(np.ascontiguousarray(pts),ff))
    if m.volume()<0:m=M(md.Mesh64(pts,ff[:,::-1].copy()))
    assert m.status()==md.Error.NoError and m.volume()>0,m.status()
    return m

def rings_solid(rings):
    rings=np.asarray(rings)
    l,n,_=rings.shape
    faces=[]
    for i in range(l-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n
            faces.extend([(a,b,b+n),(a,b+n,a+n)])
    for j in range(1,n-1):
        faces.append((0,j+1,j))
        faces.append(((l-1)*n,(l-1)*n+j,(l-1)*n+j+1))
    vertices=rings.reshape(-1,3)
    faces=np.array(faces,dtype=np.uint64)
    g=M(md.Mesh64(np.ascontiguousarray(vertices),faces))
    if g.volume()<0:g=M(md.Mesh64(vertices,faces[:,::-1].copy()))
    assert g.status()==md.Error.NoError and g.volume()>0,g.status()
    return g
def coach(stations,power=.75,top=1,steps=5,n=56):
    from scipy.interpolate import PchipInterpolator
    x,lo,hi,w=np.array(stations,float).T
    u=np.unique(np.concatenate([np.linspace(a,b,steps+1) for a,b in zip(x,x[1:])]))
    b,h,r=PchipInterpolator(x,np.array([lo,hi,w]),axis=1)(u)
    t=np.arange(n)*2*pi/n
    c=np.cos(t);s=np.sin(t)
    cy=np.sign(c)*abs(c)**np.where(c>0,power*top,power)
    cz=np.sign(s)*abs(s)**power
    return rings_solid([[(X,(H+B)/2+y*(H-B)/2,z*R0) for y,z in zip(cy,cz)] for X,B,H,R0 in zip(u,b,h,r)])
