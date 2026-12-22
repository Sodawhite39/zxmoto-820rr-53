from core import *
from chassis import SIDE,BELLY
from functools import lru_cache
NOSE=[(217,125),(217,117)]
PAN=[(80,30),(167,30)]
LINE=[(57.5,24.6),(69,36.8),(94,51),(100,55.4),(110,83),(115,94.3),(92.4,101.8),
    (144,122.6),(178,138.67),(185,138.84),(225,125.18),(225,113.9),(210,105.5),
    (197,94),(188,82),(183.8,70.8),(182.3,60),(182.9,50),(186.6,24)]
SLOPE=.245
ANGLE=math.degrees(math.atan(SLOPE))
def ease(t):
    a=np.clip(t,0,1)
    return a*a*(3-2*a)
def camber(x,y):
    # Inward roll into the belly, convex shoulder, scallop under the air exit.
    lower=SLOPE*(np.minimum(y,54)-51)
    d=y-.365*x
    forward=ease((x-107)/34)*(1-ease((x-189)/19))
    upper=(2.88*np.exp(-((y-84)/26)**2)-2.68*ease((y-93)/16)
           +3.24*ease((d-39)/16)-3.55*ease((d-59)/14)
           -2.46*ease((x-180)/20)+1.35*ease((x-202)/11))
    # The hard points on the nose sit on a common land.
    return lower*(1-ease((y-54)/13))+ease((y-53)/19)*(
        forward*upper+1.98*ease((x-103)/19)*(1-ease((x-194)/14))*np.exp(-((d-66)/7.4)**2)
        -2.73*ease((x-157)/20)*(1-ease((x-188)/16))*np.exp(-((y-65)/19)**2))
def skin_z(name,y):
    return {'J02':41.85,'J03':41.85,'J04':41.85,'J05':40.87,'J07':44.21}.get(name,38.45)
@lru_cache(None)
def skin(inner,outer):
    # Shared triangulation for adjacent shells. Thickness is measured parallel to the pins.
    u=np.arange(54,240.01,1.5)
    v=np.arange(21,145.51,1.5)
    x,y=np.meshgrid(u,v)
    dz=camber(x,y)
    def grid(h):return np.stack([x,y,dz+h],-1)
    return panel(grid(outer),grid(inner))
def zone(h0,k0,h1,k1):
    return sec([(50,h0+50*k0),(250,h0+250*k0),(250,h1+250*k1),(50,h1+50*k1)])
def wall(g,a,b):
    return (g.extrude(40).translate((0,0,17))^skin(a,b)).simplify(.002)
def fairing():
    face=shape(LINE,2.4)
    vents=[shape([(133.4,88.35),(137,86.94),(154.46,101.63),(146.37,103.46),(149.74,101.26)],.79),
           shape([(148.1,82.99),(152.55,81.75),(171.66,98.76),(163.13,100.94),(166.33,98.92)],.91)]
    # Windows line up through the painted skin and its backing.
    aperture=shape([(114.2,70.5),(122,69.2),(139,61.9),(134.6,55.84),(128,54.58),(115.9,57.6)],2.42)
    exit=shape([(146.4,60.1),(155.2,56.4),(165.3,42.2),(158,43.1)],1.74)
    carrier=wall(face-aperture-exit,35.05,38.45)
    # Return flanges curl around the radiator and under the frame without bridging the
    # separable coloured panels. The lip of the upper channel also masks the side pins.
    leading=shape([(176.74,29),(184.88,26.47),(181.41,52.89),(182.51,70.26),
           (187.42,83.95),(195.04,91.71),(200.97,99.9),(196,98.43),(186,89.11),
           (178.24,70),(175.86,48.76)],1.74)
    lip=wall(leading^face,26.03,37.16)
    lip-=box(159,35,178,91,19,24.37)
    carrier+=lip
    brow=shape([(102.58,104.6),(153.9,126.2),(168.3,132.04),(176.91,136.53),
       (177.8,131.82),(156,122.73),(140.3,115.29),(115.04,106.73)],.98)
    carrier+=wall(brow^face,33.12,36.79)
    # Dark tapered recesses behind the two red-panel slots.
    for slot in vents:
        carrier-=wall(slot.offset(-.35),36.73,41.4)
    for pts,base,diam,depth in [(SIDE,26.5,2.5,5.95),(BELLY,20.32,2.5,7.2),
                                (PAN,27.3,2.1,6.1),(NOSE,31.55,2,5)]:
        for x,y in pts:
            dz=float(camber(x,y))
            carrier+=disk(x,y,diam+(.59 if x==105 else 1.37),base,36.24+dz)
            carrier+=peg(x,y,base,-depth,diam)
    redzone=zone(136.26,-.35,177,0)+zone(96.1,0,177,0)
    bluezone=zone(124.87,-.409,135.84,-.35)^zone(0,0,95.68,0)
    panels=[
        ('J02','红色侧罩',red,face^redzone,[(111,104),(169,107),(203,117)]),
        ('J03','蓝色主标带',blue,face^bluezone,[(121,83),(152,74),(176,63)]),
        ('J04','白色导流罩',white,face^zone(63.84,-.105,124.45,-.409),[(103,59),(144,54),(173,48.9)]),
        ('J05','侧号码座',white,shape([(62.5,26.6),(71.2,35.94),(86.1,44.84),(103,42.98),(100.8,26.42)],1.54),[(74,31.4),(86.6,34.56)])]
    for id,title,col,s,pts in panels:
        if id=='J02':
            for hole in vents:s-=hole
            # A row of tapered gills, cut through to the dark substrate.
            for a,b,w in [(121.6,98.9,13.8),(141,105.88,11.8),(156.7,111.6,9.25),(171.7,117,6.45)]:
                s-=shape([(a,b),(a+w,b+.362*w),(a+w-2.01,b+.37*w+1.64),(a+.7,b+2.17)],.68)
        if id=='J04':s=s-aperture-exit
        panel=wall(s.offset(-.65).offset(.65),38.73,skin_z(id,0))
        if id=='J02':
            anchors=[(125.42,111.48),(178.6,133.24),(194,132.85)]
            rim=shape([(96.03,102.88),(147.54,123.19),(179,138.36),(185,138.37),(224.3,124.63),(236,116.02),
                (224,117.32),(210,122.26),(189.7,126.16),(180,126.57),(140.36,113.36),(103.44,100.79)],1.14)
            for x,y,t in [(149.84,118,1.05),(158.94,121.24,2.37),(167.4,124.13,3.38)]:
                port=shape([(x,y),(x+6.89,y+2.31),(x+3.51,y+2.54+t),(x-.91,y+t+.4)],.75)
                rim-=port
                panel-=port.offset(.28).extrude(25).translate((0,0,26))
            spear=wall(rim,42.05,44.21)
            for x,y in anchors:spear+=peg(x,y,42.56+float(camber(x,y)),-3.39,1.6)
            panel=sockets(panel,anchors,rad=1.6)
            # Three mould fasteners above the logos and a vertical split near the wing.
            for x,y in [(109.55,103.5),(185.1,119.71),(202.63,111.21)]:
                z=41.85+float(camber(x,y))
                panel-=disk(x,y,1.03,z-.84,z+2,8)
            cut=bar(183.6,104.55,179.82,127.4,.55,18,58)
            panel-=cut^skin(41.02,44.)
            pair('J07','肩线导流饰条',spear.simplify(.003),blue,HOME,R,support=True)
        for x,y in pts:
            dz=float(camber(x,y))
            carrier=sockets(carrier,[(x,y)],23,49,1.84)
            panel+=peg(x,y,39.37+dz,-4.01,1.84)
        if id=='J04':panel-=box(95,31,190,93,43.555,47)
        if id=='J05':
            # Trim only the very end of the oblique pilot, parallel to its final print layer.
            panel-=box(52,14,125,80,-6,22.04).rotate((ANGLE,0,0))
        pair(id,title,panel,col,(180-ANGLE,0,0) if id=='J05' else HOME,R,support=id!='J05')
    pair('J01','整流罩骨架与底裙',carrier.simplify(.001),black,HOME,R,support=True)
    pan=slab([(64.4,24.4),(183.2,24.4),(179.55,26.76),(68,26.76)],-27.05,27.05,.79)
    for x,y in PAN:
        post=slab([(x-5,25),(x-4,34.1),(x+4,34.1),(x+5,25)],19,27.05,1.1)
        post=sockets(post,[(x,y)],rad=2.1)
        pan=join(pan,post,mir(post))
    put('J06','下整流罩底板',pan,black,(90,0,0),DOWN)
