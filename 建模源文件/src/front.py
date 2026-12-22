from core import *
TILT=24
BEND=radians(TILT)
V=(-sin(BEND),cos(BEND),0)
U=(cos(BEND),sin(BEND),0)
Vbed=(90,TILT,0)
def f(s):
    return turn(s,TILT).translate((WB,FR,0))
def fpoint(x,y,z=0):
    return np.array((WB,FR,z))+x*np.array(U)+y*np.array(V)
GUARD=[(7.64,19.05),(10.46,32.19)]
def guard_border():
    return shape([(6.21,44.98),(16.82,43.63),(27.71,39.61),(28.64,34.68),(25.72,29.33),
        (16.24,15.17),(13.22,11.91),(6.7,9.72),(5.1,13.51),(3.44,26.51)],1.77)
def guard_height(u):return 28.52-.027*np.maximum(0,u-12.94)**2
def fork():
    z=21.75
    # Each leg slides sideways into the fender. The yokes then lower over the tubes.
    clamp=[(-11,3),(-9,14)]
    mounts=[(0,25),(0,35)]
    lug=join(disk(0,0,7.5,17,26.5),box(-4.25,-3,4.25,14,17,26.5),
             bar(0,5,-11,3,5,17,23,4.5),bar(-11,3,-9,14,4.5,17,23),
             bar(-9,14,0,11,4.5,17,23,4),
             vrod(0,z,3.55,8,125.4),box(-4,21,4,39,17,25.8),vrod(0,z,4.55,39,43))
    lug+=slab([(-1,13.32),(7.97,15.92),(14.47,34.42),(5.68,37.43),(-.84,32.61)],20.16,25.8,2.45)
    lug=sockets(lug,GUARD,19.7,27,1.84)
    lug-=disk(0,0,3.76,15,28)
    lug-=bar(-1.51,7.61,1.51,7.61,1.45,24,28)
    lug-=ring(0,0,5.57,6.41,25.84,28,48)
    lug+=vrod(0,z,4.73,11.38,15.73)
    lug+=vrod(0,z,4.11,16.23,18.32)
    lug=sockets(sockets(lug,clamp,16,24,2),mounts,14,26,2)
    lug-=box(-1.48,118.35,1.48,120.85,10,30)
    # Recess the fork adjuster and crown it with an integral hex boss.
    lug-=vrod(0,z,3.86,123.95,128)
    lug+=vrod(0,z,2.99,123.59,125.4,6)-vrod(0,z,1.31,124.23,126.7,6)
    pair('D01','前叉轴座及内管',f(lug),alloy,HOME,R,support=True)
    def sleeve(a,b):
        return join(vrod(0,z,5.08,a,b),vrod(0,z,5.69,a,a+2),vrod(0,z,5.55,b-3,b),
            vrod(0,z,5.44,a+2.96,a+4.04),vrod(0,z,5.42,b-13.49,b-12.07))-vrod(0,z,3.79,a-1,b+1)
    pair('D02','下金色外管',f(sleeve(43.1,73.85)),gold,Vbed,V)
    pair('D03','上金色外管',f(sleeve(82.15,109.85)),gold,Vbed,V)
    # Two piston housings, radial mounting bolts, bridge window and formed brake line.
    pad=join(bar(-24.1,2.57,-19.22,17.64,3.76,14.41,25.23,4.53),
             bar(-23.61,3.51,-11,3,3.18,23.26,27.4,3.39),
             bar(-19.22,17.5,-9,14,3.66,23.26,27.4,3.27),
             bar(-23.41,3.23,-19.1,17.49,3.48,22.33,27.85),
             *(disk(x,y,2.84,26.86,29.43,32) for x,y in [(-23.65,3.14),(-19.23,17.2)]),
             bar(-23.22,5.36,-19.84,15.13,2.23,26.79,29.10),pins(clamp,23.26,-5.7,2))
    pad+=bar(-18.73,15.4,-10.9,3.1,1.45,23.42,26.12)
    pad+=join(*(disk(x,y,2.72,27.12,28.33,12) for x,y in clamp))
    pad=drill(pad,[(-23.65,3.14),(-19.23,17.2)],1.22,28.24,31,6)
    pad=drill(pad,clamp,1.34,25.66,31,6)
    wire=[(-21.36,17.57,20.3),(-20.51,23,20.3),(-18.95,28.34,20.45),
          (-15.19,34.53,21.65),(-11.73,39.28,22.82),(-8.42,47.25,22.68),
          (-7.09,55.1,21.82),(-6.97,66.04,21.78),(-7.71,71.31,22.04)]
    from scipy.interpolate import CubicSpline
    path=CubicSpline(np.arange(len(wire)),wire)
    sections=[]
    for t in np.linspace(.05,7.63,91):
        p=path(t)
        u=path(t,1)
        u/=np.linalg.norm(u)
        v=np.cross(u,[0,0,1])
        v/=np.linalg.norm(v)
        w=np.cross(u,v)
        sections.append([p+1.047*(v*cos(a)+w*sin(a)) for a in np.arange(22)*pi/11])
    pad+=rings_solid(sections)
    pad+=tube(wire[0],wire[1],1.84,n=8)
    pad+=tube(wire[-2],wire[-1],1.43,n=12)
    pair('D04','前制动卡钳与油管',f(pad),grey,FLIP,R,support=True)
    # A separate, rolled fork shroud at each side. The printable part contains both bolt seats.
    outline=guard_border()
    guard=outline.extrude(2.51).translate((0,0,26.01)).refine_to_length(1.73)
    def curl(p):
        x,y,z=p.T
        return np.stack([x,y,z+guard_height(x)-28.52],axis=1)
    guard=guard.warp_batch(curl).simplify(.006)
    guard-=box(17,24,45,43,0,19.68)
    guard+=pins(GUARD,26.04,-5.57,1.84)
    guard=drill(guard,GUARD,1.29,27.56,30,8)
    pair('D11','前叉导流护片',f(guard),blue,FLIP,R,support=True)
    # A peaked crown, oblique cut ends and deep skirts, all wrapped around the wheel.
    t,u=np.meshgrid(np.linspace(0,1,87),np.linspace(-1,1,43))
    a=np.deg2rad((31.58+13.5*u*u)*(1-t)+(153.2-12.44*u*u)*t)
    w=15.28-3.52*(1-t)**5-3.24*t**4
    def crown(r):
        k=r+.56*np.exp(-7*u*u)-4.39*u*u
        return np.stack([k*np.cos(a),k*np.sin(a),u*w],-1)
    arch=panel(crown(54.46),crown(56.99))
    cheek=slab([(-19,52),(-7,40),(-4.3,22),(3.6,20.5),(10.4,36.39),(24.36,43.41),
                (31.23,42.1),(27,47.46),(18,51),(0,53.95),(-12,52.5)],13.45,16.72,1.59)
    cheek-=box(-32,40,32,60,15.7,18)
    cheek+=slab([(6.41,46.01),(17.54,44.14),(27.99,40.21),(34.34,38.03),(28.12,44.71),
                 (21.48,48.92),(13.05,51.05),(7.57,51.6)],14.51,20.07,1.27)
    cheek+=pins(mounts,16.72,6.25,2)
    put('D05','前挡泥板',f(join(arch,cheek,mir(cheek))),red,HOME,U,support=True)
    def bridge(a,b):
        r=bar(0,z,-14,0,7.35,a,b,9.1)
        r+=r.mirror((0,1,0))
        r=drill(r,[(0,z),(0,-z)],3.8,a-1,b+1)
        r-=disk(-14,0,3.77,a-1,b+1)
        return r.rotate((-90,0,0))
    low=bridge(74,82)
    high=bridge(110,118)
    # Widen the machined pockets near the centre, leave a web below.
    pocket=bar(-9.36,-7.28,-4.25,-14.04,3.48,114.5,120,2.4).rotate((-90,0,0))
    pocket+=vrod(5.56,z,.77,116.6,120,6)
    high-=pocket+mir(pocket)
    # Stem head lies above the top clamp, with a front-removable key under the bottom clamp.
    put('D06','下联板',f(low),grey,Vbed,V)
    put('D07','上联板',f(high),grey,Vbed,V)
    shaft,key=lock(44)
    def stem(g):
        return f(g.rotate((90,0,0)).rotate((0,90,0)).translate((-14,118,0)))
    # rotate the key opening so its handle points toward +U
    put('D08','转向轴',stem(shaft),alloy,(-90,-TILT,0),V)
    put('D09','转向轴锁片',stem(key),grey,(-90,-TILT,0),U)
    # Top handles lock the two legs into the yokes with a flat tongue through each tube.
    base=box(-1.25,118.56,1.25,120.63,16.7,29.2)
    perch=bar(0,120,-3,121,3.8,29.55,33.5)+box(-2,118.5,2,121.5,28,30)
    lever=[(-1,121,34),(6.5,121,37),(5,121,45),(.5,121,58)]
    knobs=[M.sphere(1.42,quality=24).translate(pt) for pt in lever]
    grip=join(base,perch,tube((-2,121,31),(-9,121.8,60.5),3.45),
             tube((-2,121,31),(-4.2,121.25,39.5),5.2,n=32),
             tube((-8.6,121.75,59),(-9.45,121.88,62.2),4.05,n=12),
             *((a+b).hull() for a,b in zip(knobs,knobs[1:])),
             M.sphere(2.1,quality=20).translate((.5,121,58)))
    def shaft(z):
        return (-2-7*(z-31)/29.5,121+.8*(z-31)/29.5,z)
    # The bars, rings and collars are printed together. The broad ribs survive a 0.4 nozzle.
    grip+=join(*(tube(shaft(t),shaft(t+1.16),3.91,n=36) for t in np.arange(41.3,58.3,2.16)))
    grip+=tube(shaft(37.56),shaft(40.10),5.32,n=48)
    grip-=tube(shaft(60.59),shaft(64),2.31,n=6)
    grip+=vrod(3.76,36.16,2.55,119.56,124.36,16)
    grip+=bar(.43,-33.29,3.69,-36.17,2.55,119.09,123.28,2.28).rotate((-90,0,0))
    grip-=vrod(3.76,36.16,1.02,123,125,6)
    grip+=box(-8.06,121.07,-3.64,127.87,32.76,38.21)
    grip-=box(-9,126.4,-4.74,129,34.55,35.65)
    grip-=box(-20,104,15,116.8,12,70)
    # Flexible leads are represented by continuous solids with a ferrule at each end.
    from scipy.interpolate import CubicSpline
    spline=CubicSpline(np.arange(7),[(-5.6,122.32,34.6),(-8.45,124.55,31.7),(-9.99,125.18,26.32),
       (-10.2,125.5,20.37),(-9.45,124.84,14.89),(-7.84,122.44,9.67),(-6.19,119.93,7.82)])
    loop=[]
    for t in np.linspace(0,6,62):
        q=spline(t)
        u=spline(t,1);u/=np.linalg.norm(u)
        v=np.cross(u,[0,1,0]);v/=np.linalg.norm(v)
        w=np.cross(u,v)
        loop.append([q+1.02*(v*cos(a)+w*sin(a)) for a in np.arange(20)*pi/10])
    grip+=rings_solid(loop)
    grip+=tube(spline(5.53),spline(6),1.43,n=8)
    grip+=disk(-5.86,124.19,1.41,37.52,39.58,20)
    grip-=disk(-5.86,124.19,.54,38.96,40,12)
    # Only the throttle side has the brake fluid reservoir.
    cup=join(vrod(-.14,38.67,2.57,120.72,128.2),
        vrod(-.14,38.67,4.23,127.4,132.64),
        vrod(-.14,38.67,4.74,132.31,134.15,24))
    cup-=vrod(-.14,38.67,3.42,133.46,135)
    # Reservoir level markings and a toothed cap. The coloured label still fits inside the band.
    cup-=join(*(bar(-.14,-42.77,-.14+(1.67 if i in (0,2) else .81),-42.66,.355,
                 128.22+i*1.43,128.73+i*1.43).rotate((-90,0,0)) for i in range(3)))
    cup-=array(disk(4.76,0,.364,132.6,134.47,18),18).rotate((-90,0,0)).translate((-.14,0,38.67))
    put('D10R','右夹把与制动液壶',f(grip+cup),black,Vbed,R,support=True)
    put('D10L','左夹把与手柄',f(mir(grip)),black,Vbed,L,support=True)
def bearing():
    return f(vrod(-14,0,9.65,82.23,109.77)-vrod(-14,0,3.76,80,112))
