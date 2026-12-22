from core import *
from chassis import PIVOT
LINK=[(59,60.5),(66,60.5)]
EXHAUST=[(33,66.5),(45,64.42)]
PAD=[(12,57.15),(19,56.7)]
MOUNT=[(42.8,26.28),(49.6,26.28)]
def hugger():
    from chassis import vertical_pins
    t,u=np.meshgrid(np.linspace(0,1,61),np.linspace(-1,1,47))
    a=np.deg2rad(28+t*(57-14*u*u))
    w=20.68-5.6*t**3
    def arc3(radius):
        r=radius-3.1*u*u
        return np.stack([r*np.cos(a),RR+r*np.sin(a),w*u],-1)
    cover=panel(arc3(58.06),arc3(60.91))
    skirt=slab([(39.1,74.84),(53,74.84),(52.9,82.76),(47.74,89.42),(36.6,99.27),(38.7,92.68)],17.49,21.66,1.57)
    skirt+=slab([(39,74.85),(53,74.85),(52.35,78.7),(39.1,78.7)],17.6,29.6,1.14)
    skirt+=vertical_pins(MOUNT,74.99,-6.31,2.05)
    skirt-=bar(43,82,46.03,84.6,1.4,18.65,24)
    put('C07','后轮弧形内挡泥板',join(cover,skirt,mir(skirt)),black,(90,0,0),UP,support=True)
def rear():
    from chassis import bores
    arm=slab([(-8.36,50.2),(3.25,48.94),(11,44.89),(41.7,44.62),(55.3,47.22),(73.72,58.43),(91,63),(94,77),
         (78.8,83),(55.1,73.69),(39.2,73.08),(21.22,66.82),(10.18,61.4),(-8.52,58.32)],22,30.5,2.48)
    arm=join(arm,disk(0,RR,7.17,22,30.5),disk(*PIVOT,10,22,30.5),disk(12,48,4.53,22,30.5),
        slab([(38,69),(39.5,74.62),(53.3,74.62),(54.24,67)],22,30.5,1.18))
    arm-=bores(MOUNT,67.52,76,2.05)
    arm-=slab([(17.8,48.24),(33.38,58.32),(46.1,60.95),(45.57,52.91),(36.4,49.12)],27.76,33,1.62)
    arm-=slab([(19.19,48.67),(33.48,56.77),(44.76,59.19),(43.91,54.12),(35.44,50.26)],20,34,1.4)
    arm-=slab([(51.87,49.2),(61.46,52.17),(75.56,61.65),(70.73,65.91),(66,65.4),(58.5,64.7),(54,64.2)],28.6,34,1.9)
    arm-=slab([(5.83,60.03),(12.55,61.23),(26.59,67.1),(22.43,61.64)],28.3,33,.85)
    arm-=slab([(-6.25,56.62),(7.23,58.62),(7.55,52.31),(-6.67,51.6)],28.82,33,1.6)
    arm+=ring(0,RR,4.62,6.67,27.88,30.5,56)
    arm+=bar(-8.23,53.98,-1,54,.99,25.05,28.08)
    arm+=tube((-10.52,54,26.64),(-6.7,54,26.64),1.72,n=6)
    arm=drill(arm,[(0,RR),PIVOT],3.77)
    arm=join(arm,disk(12,48,3.1,29.9,38),disk(12,48,4.15,37.2,39),
         pins(LINK,22,-8,2),peg(75,76,22,-8,2.45))
    arm-=disk(12,48,1.77,37.54,40,6)
    arm-=disk(73.91,76,1.48,28.8,34,6)
    arm-=ring(84,71,6.25,8.3,29.03,33)
    put('C01R','右摇臂',sockets(sockets(arm,EXHAUST,rad=2.15),PAD,rad=1.87),alloy,FLIP,R,support=True)
    put('C01L','左摇臂',mir(arm),alloy,HOME,L,support=True)
    hugger()
    block=sockets(box(55.9,56,69.45,68,-18.55,21.75),LINK,rad=2)
    block-=vrod(62,0,2.67,64.2,70)
    put('C02','后减震下支座',block,grey,HOME,DOWN)
    # A printed coil on a backing sleeve surrounds the separate damper rod.
    shock=join(vrod(62,0,2.5,64.45,114.9),vrod(62,0,6.9,68.2,71.5),vrod(62,0,3.8,71,105.5))
    put('C03','减震芯轴',shock,alloy,(90,0,0),UP,support=True)
    base=ring(0,0,4.08,5.41,0,33.2)
    helix=np.linspace(0,15*pi,351)
    loop=np.linspace(0,2*pi,21)[:-1]
    coil=rings_solid([[((5.85+1.35*cos(u))*cos(t),(5.85+1.35*cos(u))*sin(t),1.43+30.34*t/(15*pi)+1.36*sin(u))
                      for u in loop] for t in helix])
    spring=join(base,coil,ring(0,0,4.08,7,0,1.69),ring(0,0,4.08,7,31.52,33.2)).rotate((-90,0,0)).translate((62,71.7,0))
    put('C04','螺旋后减震簧套',spring,red,(90,0,0),UP)
    pad=join(bar(12,57.15,19,56.7,3.18,30.75,34.4),bar(18.72,57.2,25.68,51,2.95,30.75,34.32),
           bar(25.68,51,24.72,38,2.95,30.75,34.32),bar(24.72,38,22.84,36.97,3.19,27.2,34.32),
           bar(22.84,37,9.41,35.2,3.72,22.5,30.56),
           *(disk(x,y,4.14,22.63,29.1,36) for x,y in [(8.74,34.4),(15.77,35.6)]),
           *(disk(x,y,2.33,27.3,30.6,10) for x,y in [(8.74,34.4),(15.77,35.6)]),pins(PAD,30.75,-6.3,1.87))
    pad=drill(pad,[(8.74,34.4),(15.77,35.6)],1.16,29.38,32,6)
    pad=drill(pad,PAD,1.15,33.13,36,6)
    feed=[(22.38,38.16,30.19),(27.67,39.46,32.14),(30.42,42.41,32.57),
          (36.73,45.92,32.46),(44.78,48.06,32.53),(51.62,50.61,32.14)]
    nodes=[M.sphere(1.08,quality=20).translate(u) for u in feed]
    pad+=join(*((a+b).hull() for a,b in zip(nodes,nodes[1:])))
    pad+=tube(feed[-2],feed[-1],1.59,n=8)
    pad+=disk(8.74,34.4,2.08,30.12,30.92,12)-disk(8.74,34.4,1.16,29.38,32,6)
    put('C05','后制动卡钳与油管',pad,grey,FLIP,R,support=True)
    # The roller centres follow both common tangents and the pitch circle.
    a=np.arctan2(8,62);h=np.arccos(11.45/np.hypot(62,8))
    def p(t,r=20.74,b=(0,RR)):return np.array(b)+r*np.array([cos(t),sin(t)])
    q1,q2=a+h,a-h+2*pi
    back=[p(t) for t in np.linspace(q1,q2,18)]
    front=[p(t,9.29,(62,62)) for t in np.linspace(q2,q1+2*pi,8)]
    links=back+list(np.linspace(back[-1],front[0],16)[1:-1])+front+list(np.linspace(front[-1],back[0],16)[1:-1])
    chain=join(*(bar(*a,*b,1.19,18.98,21.08+(i%2)*.25) for i,(a,b) in enumerate(zip(links,links[1:]+links[:1]))))
    chain+=join(*(disk(x,y,1.61,18.94,21.29,24) for x,y in links))
    chain+=join(*(disk(x,y,1.312,21.17,21.77,32) for x,y in links))
    chain+=disk(62,62,9.63,18.91,21.66)
    chain-=disk(56.74,62,1.47,19.84,22,12)
    chain-=join(*(disk(x,y,.431,21.38,22.17,20) for x,y in links))
    chain=drill(chain,LINK,2.28)
    put('C06','传动链与小链轮',mir(chain),grey,FLIP,L)
    axle('C1','后摇臂',*PIVOT,-30.65,30.65)
def stand():
    # A slender bent-tube stand with separate press-on rollers at the contact line.
    leg=join(pipe([(-62,7.37,34),(-54.63,3.11,34),(-42.7,2.82,34),(13.75,2.82,34),
               (20.85,6.9,34),(20.12,12.8,34),(12.28,43.1,34)],2.66),
             pipe([(-9,2.91,34),(-3.12,6.32,34),(15.8,29.62,34)],1.92),
             bar(12,43.34,12,48,5.72,31.35,36.69),disk(20.84,6.94,4.66,31.35,36.7),
             disk(-62,7.37,6.28,31.35,36.7),box(-47,.0,-32.41,1.65,32.44,35.56))
    leg=leg^box(-74,-1,33,59,31.41,36.61)
    leg-=disk(12,48,3.4,30,38)+box(8.6,48,15.4,57,30,38)
    leg=drill(leg,[(-62,7.37)],3.75)
    leg=sockets(leg,[(20.84,6.94)],rad=2.1)
    pair('S01','弯管驻车架侧轨',leg,red,HOME,R,support=True)
    axle('S1','驻车架',-62,7.37,-36.86,36.86)
    put('S02','驻车架横套管',ring(-62,7.37,3.76,6.13,-31.12,31.12),black)
    wheel=join(disk(20.84,6.94,6.94,36.95,41.86),disk(20.84,6.94,3.42,41.56,42.52,12),peg(20.84,6.94,36.95,-5.29,2.1))
    wheel-=ring(20.84,6.94,3.54,5.65,40.15,43)
    wheel-=disk(20.84,6.94,1.68,41.16,43,6)
    pair('S03','驻车架脚轮',wheel,black,FLIP,R,support=True)
