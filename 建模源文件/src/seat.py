from core import *
from chassis import PADS,TANK,bores,vertical_pins
CROSS=[(21,137),(53,124.6)]
TAIL=[(2,0),(18,0)]
SEAT=[(38,0),(66,0)]
TRIM=[(14,142.48),(34,133.17)]
HANGER=[(45.01,119.86),(56.82,120.54)]
def tail():
    # The rear subframe wraps over the original beam. Rails fit from outside.
    brace=slab([(-3,150.8),(12,147.46),(29,137.58),(55,129.4),(75,127.7),(80,126.68),(80,94),
        (68,94),(54,111),(19,128),(4,137)],26.6,30.5,2)
    brace-=slab([(28,129.1),(53,124.45),(74,124.21),(74,117.97),(57,118.87)],28.49,33,1.49)
    brace+=pins(PADS,26.6,-5.85)
    brace+=pins(CROSS,26.6,-7.2)
    brace=sockets(brace,TRIM,rad=1.8)
    brace-=slab([(40,120.14),(64,108.6),(61.4,113.5)],28.32,34,.95)
    put('K01R','右后副车架',sockets(brace,HANGER,rad=1.82),black,HOME,R,support=True)
    put('K01L','左后副车架',mir(brace),black,FLIP,L,support=True)
    tray=slab([(-6,148),(21,148),(28,135),(57,130),(76,128.22),(83.33,128.24),(83.33,124.12),(79.5,124.12),(79.5,122.1),(64,122.1),
               (53,119),(19,132),(2,140)],-26.34,26.34,1.4)
    tray-=box(79.9,119,84,127,-29,-19.9)+box(79.9,119,84,127,19.9,29)
    tray=sockets(tray,CROSS)
    tray-=bores(TAIL,136,150)+bores(SEAT,121,141)
    # Lighten the underside at the cantilever, preserving side bearing walls.
    tray-=box(27,110,57,126,-18,18)
    put('K02','座垫承托架',tray,black,HOME,UP,support=True)
    cover=coach([(-21.2,166.38,168.45,6.35),(-17.82,163.66,168.69,11.36),(-16,161.9,168.7,13.92),
       (-8,155,168.4,24.12),(-2,149.62,168.18,29.4),(1,145.5,167.91,30.25),
       (15,145.1,166.7,30.33),(20,145,165.53,30.07),(24,145,159.33,28.97),
       (26.01,145.82,151.3,26.91)],.54)
    cover-=box(-36,134,31,148.22,-38,38)
    clearance=slab([(-10,145),(-10,152.81),(13,147.69),(16,143)],26.22,34)
    cover-=clearance+mir(clearance)
    cover+=vertical_pins(TAIL,148.29,-8.6)
    # Peg bases reach the arched skin even near its rounded bottom.
    cover+=vrod(18,0,2.5,148.3,151)
    put('K03','红色单座尾罩',cover,red,(90,0,0),UP,support=True)
    accent=slab([(-22.11,168.19),(-9,165.96),(17.81,160.81),(24.59,146.32),(32.54,140.28),(46,136.5),
        (58,133.5),(57.29,130.42),(34.71,131.08),(14.53,137.48),(-2.66,151.5)],3,37,1.08)
    xx=np.linspace(-23,62,111)
    xz=[(x,h-tail_taper(x)) for h,stations in [(30.7,xx),(33.04,xx[::-1])] for x in stations]
    accent=accent^slab(xz,-180,-100).rotate((90,0,0))
    accent-=box(-30,120,-17.82,180,-1,43)
    accent+=pins(TRIM,30.7,-4,1.8)
    pair('K04','天蓝尾翼侧片',accent,blue,FLIP,R,support=True)
def tail_taper(x):
    return min(17.54,18.8*(max(0,-1.86-x)/16)**1.22)
def tank_blank():
    from scipy.interpolate import PchipInterpolator,CubicSpline
    # The shallow flats on top and on the flanks meet at a small shoulder radius.
    stations=[(83.72,124.1,135.54,16.1),(87.75,122,141.7,23.5),(95,119.45,151.5,29.73),
     (106,118.4,158,34.5),(116,117.55,162.4,35.95),(124,117.44,164.42,36.32),
     (136,120.17,162.68,35),(147,124.7,159.55,31.78),(158,130.8,155.71,27.6),
     (166.2,137.4,152.69,20.9),(166.72,141.6,150.12,16.7)]
    x,B,T,W=np.asarray(stations).T
    q=np.linspace(x[0],x[-1],93)
    B,T,W=PchipInterpolator(x,[B,T,W],axis=1)(q)
    # Normalized height, half-width of the tank at the chosen station.
    side=np.array([(1,0),(.994,.25),(.95,.54),(.878,.764),(.755,.938),(.694,.98),
        (.615,1),(.36,.961),(.187,.905),(.051,.80),(0,.56),(0,0)])
    profile=np.vstack([side,side[-2::-1]*[1,-1]])
    profile[-1]=profile[0]
    curve=CubicSpline(np.arange(len(profile)),profile,bc_type='periodic')
    v,u=curve(np.arange(0,len(profile)-1,.25)).T
    return rings_solid([[(X,b+(h-b)*a,r*e*(1-.085*max(0,1-(X-84)/31)*max(0,1-a)))
                for a,e in zip(v,u)] for X,b,h,r in zip(q,B,T,W)])
def saddle():
    pad=coach([(26.42,133.44,151.18,22),(30.4,131.2,146.35,24.16),(39,129,142.82,25.7),
               (54,127,139.48,26.13),(69,126.9,137.26,24.66),(79,127,136.39,20.28),(83.39,128.8,135.6,17.14)],.52)
    pad-=slab([(20,119),(85,119),(85,128.55),(57,130.41),(28,135.49),(20,151)],-40,40)
    pad-=box(19,147.04,90,155,-40,40)
    pad+=vertical_pins(SEAT,134.5,-11.5)
    put('G01','赛车坐垫',pad,black,(90,0,0),UP,support=True)
    tank=tank_blank()
    tank-=slab([(69,123.8),(112,123.81),(121.5,124.94),(171,141.79),(177,110),(69,110)],-45,45)
    tank+=vertical_pins([(111,0)],124.45,-10)
    tank+=vertical_pins([(146,0)],135,-20)
    tank-=vrod(123,0,9.35,161.55,172)
    tank-=vrod(123,0,2.56,151,170)
    # A narrow joint separates the tank and the airbox trim. It follows the outer skin.
    seam=bar(130,125,148,155,.562,5,41)+bar(148,155,134,165,.562,5,41)
    tank-=(seam-tank.translate((0,-.68,-1.04)))+mir(seam-tank.translate((0,-.68,-1.04)))
    pad=shape([(91.6,139.56),(98.55,148.44),(115.62,149.62),(129.78,148.42),
        (121.81,126.42),(116.64,128.54),(95.16,128.82),(95.92,134.79)],2.62)
    pts=[(102,138),(118,139)]
    grip=(tank^pad.offset(-.33).extrude(30).translate((0,0,16.3)))+pins(pts,16.3,-5)
    # Moulded grip pads follow the curved pocket, with staggered raised ribs.
    ribs=join(*(bar(i,130.91,i+5.83,146.86,.71,18,43) for i in np.arange(98,122,3.17)))
    relief=pad.offset(-1.55).extrude(26).translate((0,0,20))
    grip+=ribs^relief^tank.translate((0,0,.61))
    pocket=pad.extrude(30).translate((0,0,16))
    tank-=pocket+mir(pocket)
    tank=sockets(tank,pts)
    pair('G04','油箱防滑护垫',grip.simplify(.001),black,HOME,R,support=True)
    put('G02','红色油箱',tank,red,(90,0,0),UP,support=True)
    cap=join(vrod(123,0,9.03,161.78,164.48),vrod(123,0,5.16,164.3,165.27,48),
             vertical_pins([(123,0)],161.86,-6.6))
    cap-=box(120,164.05,126,167,-.82,.82)
    cap-=ring(123,0,5.04,5.95,163.66,166).rotate((-90,0,0))
    for t in np.arange(0,360,60):
        x,z=123+7.49*cos(radians(t)),7.49*sin(radians(t))
        cap+=vrod(x,z,1.32,164.21,164.84,24)
        cap-=vrod(x,z,.455,164.22,165.43,6)
    cap+=bar(120.51,-2.19,125.49,-2.19,.56,165.05,165.62).rotate((-90,0,0))
    put('G03','油箱加注盖',cap,alloy,(90,0,0),UP,support=True)
