from core import *
from front import f,bearing

PIVOT=(84,71)
AXES=[(88,109),(148,111),(104,85),(143,86)]
PADS=[(76,97),(75,112)]
SIDE=[(115,106.35),(137,100),(156,107)]
COVERS=[(110,61),(123,61)]
FEET=[(84,94),(94,89)]
BELLY=[(105,45.35),(139,48)]
def vertical_pins(pts,y,h,r=2.5):
    return pins([(x,-z) for x,z in pts],y,h,r).rotate((-90,0,0))
def bores(pts,lo,hi,r=2.5):
    return join(*(vrod(x,z,r+.055,lo,hi,60) for x,z in pts))
TANK=[(111,0),(146,0)]
def chassis():
    outline=[(72,69),(80,61),(92.9,61),(92.9,96),(150,96),(164,101),
             (164,121.7),(69,121.7),(67,106),(68,89)]
    backbone=slab(outline,-20,20,1.9)
    # Neck, webs and shock upper bracket are one structural part.
    neck=join(bearing(),f(box(-41,87,-20,104,-6,6)),
        slab([(137,117),(156,103),(176,123),(167,134),(144,121.7)],-9,9,2.2))
    backbone=join(backbone,neck,disk(84,71,10.6,-21.78,21.78),
         box(56,108,74,116,-9,9))
    backbone-=box(65,71,69.7,107,-8,8)
    backbone-=bores([(62,0)],107,117,2.65)
    backbone-=bores(TANK,108,127)
    backbone=drill(backbone,[PIVOT]+AXES[:2],3.76)
    backbone=sockets(backbone,[(75,76)],rad=2.45)
    backbone-=slab([(71,88),(78,97),(89,96),(89,80),(84,84)],-25,25,1.8)
    put('E01','主梁与转向套筒',backbone,black,HOME,R,support=True)
    plate=slab([(68,94),(78,91),(98,79),(105,77),(146,79),(161,98),(164,109),
                (154,117),(146,119),(110,113),(87,119),(67,118)],20.25,26.25,2)
    plate-=slab([(94,98),(108,90),(131,90),(121,98),(102,106),(92,104)],16,30,2)
    # The cast spars climb from the pivot to the head stock under the tank.
    rail=slab([(80.36,116.09),(85,116.72),(117,123.3),(165.8,139.5),(171.55,138.4),
        (177,132.24),(153,117.8),(98,96.3),(85,99.84),(80.36,100.67)],20.25,30.72,1.92)
    rail+=slab([(81,116),(83,123.2),(116,123.3),(129,123.8),(160,134),(153,110),(95,104)],20.25,26.95,1.46)
    rail-=slab([(83,119),(101,126),(115.4,125),(85.5,113)],27.45,32,1.02)
    rail-=slab([(123,107.5),(158,124.7),(165,125.88),(143,114.7),(123,105.61)],27.3,33,1.29)
    plate+=rail
    plate-=bar(88,109,88,120,6.54,26.21,33,3.91)
    plate-=disk(148,111,9.27,26.18,33)
    plate-=slab([(80,94),(82,94.7),(96,99.6),(105,84),(82,84)],26.16,34,1.46)
    plate=drill(plate,SIDE,4.24,26.24,34)
    plate=drill(plate,AXES,3.75)
    plate=sockets(plate,PADS+SIDE)
    plate=sockets(plate,FEET,rad=2.05)
    put('E02R','右车架侧梁',plate-box(84.38,109,91.62,140,26.19,34),black,support=True)
    for x,y in AXES[1:]:plate-=box(x-3.66,y,x+3.66,146,26.15,34)
    put('E02L','左车架侧梁',mir(plate),black,FLIP,L,support=True)
    for i,(x,y) in enumerate(AXES):axle('E'+str(i+1),['主梁后','主梁前','曲轴箱','缸体'][i],x,y,-26.4,26.4,reverse=i!=0)
def engine():
    case=slab([(93.4,81),(93.4,61),(102,43),(110,39),(132,39),(150,46),(152,61),
              (156,76),(149,95.65),(93.4,95.65)],-20,20,2.5)
    case-=disk(84,71,11,-24,24)
    case=drill(case,AXES[2:],3.76)
    case=sockets(case,BELLY+COVERS)
    # Receiving holes for the forward pipes, cooler and sump, all on exposed faces.
    case-=bores([(112,0),(130,0)],36,48)
    case-=join(*(tube((134,52,z),(158,52,z),2.53) for z in [-12,0,12]))
    case-=join(*(tube((143,78,z),(165,78,z),2.57) for z in [-10,10]))
    case-=join(*(box(92,68+i*3.5,158,69.35+i*3.5,17.8,23) for i in range(3)))
    case-=join(*(box(92,68+i*3.5,158,69.35+i*3.5,-23,-17.8) for i in range(3)))
    put('F01','三缸动力总成壳体',case,grey,HOME,R,support=True)
    sump=slab([(105,38.77),(110,29),(135,29),(136,38.77)],-15,15,1)
    sump+=vertical_pins([(112,0),(130,0)],38.77,6)
    put('F02','油底壳',sump,black,(90,0,0),DOWN)
    for sign in [1,-1]:
        x=116 if sign==1 else 118
        cover=join(disk(x,61,14.45,20.23,24),disk(x,61,12.6,23.8,27),
                 disk(x,61,8,26.9,28.8,10),ring(x,61,10.1,11.7,26,27.8),
                 pins(COVERS,20.23,-6))
        for t in np.arange(0,360,45):
            a=x+13.65*cos(radians(t));b=61+13.65*sin(radians(t))
            cover=join(cover,disk(a,b,1.9,20.23,24.75),disk(a,b,1.68,24.5,25.9,6))
        cover-=ring(x,61,5.32,6.49,27.59,30)
        cover+=disk(x,61,4.37,28.54,29.88,12)-disk(x,61,2.35,28.92,30,6)
        for a in range(0,360,45):
            u,v=x+13.65*cos(radians(a)),61+13.65*sin(radians(a))
            cover-=disk(u,v,.54,25.14,27,6)
        put('F03'+('R' if sign==1 else 'L'),'右离合器盖' if sign==1 else '左发电机盖',
            cover if sign==1 else mir(cover),alloy,HOME if sign==1 else FLIP,R if sign==1 else L,support=True)
    rad=slab([(156,59),(164,59),(178,103),(170,103)],-22,22,1.4)
    # Air gaps between the cooling fins.
    for y in np.arange(63,101,3.2):
        x=156+(y-59)*14/44
        rad-=box(x-3,y,x+12,y+1.35,-18,18)
    rad=join(rad,*(tube((148,78,z),(163.8,78,z),2.49) for z in [-10,10]))
    # Thin vertical stays separate the cooling fins, behind a rolled outer rail.
    for z in np.arange(-14,17,4):
        rad+=tube((159.84,60,z),(173.27,102,z),.94,n=12)
    for z in [-20.14,20.14]:
        rad+=tube((162.34,59.8,z),(175.73,101.96,z),2.17,n=20)
    rad=rad^box(131,54,187,110,-22,22)
    put('F04','散热器',rad,grey,HOME,X,support=True)
    manifold=join(*(pipe([(146,52,z),(158,52,z),(163,46,z),(163,36,z),
        (156,31,z*.68),(145,31,z*.5)],2.47) for z in [-12,0,12]),box(137,27,146,35,-10,10))
    manifold-=disk(141.5,31,2.55,-1,12)
    put('F05','三合一排气头段',manifold,alloy,(90,0,0),X,support=True)
