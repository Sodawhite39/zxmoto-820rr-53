from core import *

def rubber_profile(rad,w):
    # The wide recess is outboard. A conical seat is printable flat on the equator.
    outer=[(40.34+(rad-40.34)*cos(t)**1.17,w*sin(t)**.89) for t in np.linspace(0,pi/2,71)]
    return [(36.32,0)]+outer+[(40.08,w-.31),(39.49,w-.31),(39.24,w-.05),(38.38,w-.05),(38.38,w-1.78),(36.32,w-3.84)]
def rim_profile(w):
    return [(33.75,0),(36,0),(36,w-3.84),(38,w-1.84),(38,w-.15),
            (36.9,w-.15),(36.25,w-.88),(35.66,w-.88),(35.43,w-1.24),(34.92,w-1.24),(34.66,w-.88),(34.35,w-.88),(33.75,w-1.6)]
def slick(rad,w):
    # Shoulder arrows, three wear witnesses and a pair of concentric sidewall rings.
    blank=revolve(rubber_profile(rad,w),320)
    r0=44.72 if w<11 else 46.65
    def depth(r):
        q=np.clip((r-40.34)/(rad-40.34),0,1)**(1/1.17)
        return w*(1-q*q)**.445
    def mould(cs):
        def bend(a):
            x,y,z=a.T
            t=.808+x/r0
            r=r0-y
            return np.column_stack([r*np.cos(t),r*np.sin(t),depth(r)+z-.22])
        return cs.extrude(.48).refine_to_length(.59).warp_batch(bend)
    arrow=shape([(-7.81,-.48),(2.65,-.48),(1.17,-1.49),(3.21,-1.49),(6.71,0),
             (3.21,1.49),(1.17,1.49),(2.65,.48),(-7.81,.48)],.23)
    ribs=join(*(revolve([(r-.62,depth(r-.62)-.21),(r-.47,depth(r-.47)+.185),
                    (r+.47,depth(r+.47)+.185),(r+.61,depth(r+.61)-.21)],320)
                    for r in (r0+2.2,42.53)))
    ribs-=turn(box(33,-13.8,r0+1.36,13.8,-1,20),-119.18)
    witness=tube((rad-1.96,0,w*.417),(rad+1.,0,w*.417),.61,.79,32)
    return join(blank,ribs,mould(arrow))-array(witness,3,57)

def wheels():
    for front,x,y,w,g in [(True,WB,FR,10,'A'),(False,0,RR,16.5,'B')]:
        pos=(x,y,0)
        tire=slick(y,w)
        hub=9.9 if front else 15.45
        end=16.7 if front else 21.7
        shoulder=26.5 if front else 30.5
        pair(g+'01','光头胎',tire.translate(pos),rubber)
        core=join(ring(0,0,3.75,8.6,0,hub),ring(0,0,7,10,0,3.6),
            *(disk(u,0,1.25,hub-.4,hub+1.5,24) for u in [-6.1,6.1]))
        # A rib rises from each forked spoke into the dish of the hub.
        fork=shape([(6.14,-2.71),(14.38,-.98),(22.94,-1.32),(31.62,-4.09),(33.95,-5.61),(34.67,-.78),
               (31.96,-1.62),(21.26,1.13),(19.43,2.62),(26.64,7.61),(31.86,9.45),(33.15,9.36),
               (31.66,13.04),(28.29,10.82),(22.25,8.02),(15.74,4.19),(7.22,2.39)],.69)
        spoke=fork.extrude(2.23)+fork.offset(-.51).extrude(3.12)
        spoke+=taper([(6.33,-1.97),(15.74,.47),(24.37,7.42),(20.72,6.17),(7.44,2.33)],1.6,4.16,.69,-2,0,.88)
        rim=join(core,revolve(rim_profile(w),320),array(spoke,5,14))
        rim+=turn(join(tube((32.1,0,2.17),(34.5,0,2.17),1.44,n=8),
              tube((30.61,0,2.17),(33,0,2.17),.98,n=16)),49)
        rim-=array(disk(8.12,0,1.03,1.96,4.99,16),5,48)
        pair(g+'02','五组分叉轮毂',rim.translate(pos),black)
        def rotor(radius):
            root=radius-(5.51 if front else 5.81)
            boss=ring(0,0,3.75,8.76,hub+.1,hub+2.3)
            if front:
                # Six floating buttons, six hub fixing points and the shallow brake track.
                bridge=join(bar(9.88,-5.7,19.77,0,1.36,hub+.1,hub+1.99,1.65),
                            bar(9.88,5.7,19.77,0,1.36,hub+.1,hub+1.99,1.65),
                            bar(6.84,-4.12,10.44,-6.24,1.69,hub+.1,hub+1.99,2.37),
                            bar(10.44,-6.24,10.44,6.24,1.28,hub+.1,hub+1.98),
                            disk(10.44,-6.24,2.14,hub+.1,hub+2.29,24),disk(20.12,0,3.24,hub+.1,hub+1.99,48))
                flange=join(ring(0,0,root,radius,hub+.1,hub+1.84,256),boss,array(bridge,6,30))
                flange+=array(disk(20.12,0,2.49,hub+1.45,hub+2.3,48),6,30)
                flange-=array(M.cylinder(.43,1.093,1.62,quality=48).translate((20.12,0,hub+2.01)),6,30)
                # Speed pickup ring. Vent slots stop below the outer face of the retaining screws.
                pickup=ring(0,0,7.64,10.61,hub+.1,hub+2.3,144)
                flange+=pickup
                slots=join(*(array(turn(bar(8.68,0,9.23,0,.435,hub+1.59,hub+3),a),6)for a in [9,23,37,51]))
                flange-=slots
                flange-=array(disk(20.12,0,1.14,hub+1.15,hub+3,24),6,30)
                flange-=array(disk(10.44,-6.24,.92,hub+1.26,hub+3,6),6,30)
            else:
                spoke=bar(6,1,root+.6,2,2.4,hub+.1,hub+1.99,1.73)
                flange=join(ring(0,0,root,radius,hub+.1,hub+1.99,208),boss,array(spoke,8))
                flange+=array(disk(10.28,1.47,2.19,hub+1.54,hub+2.3,32),8)
                flange-=array(disk(10.28,1.47,.731,hub+1.58,hub+3,6),8)
            flange-=array(join(disk(radius-1.71,0,.755,hub-1,hub+3,20),
                        turn(disk(radius-(3.8 if front else 4.04),0,.742,hub-1,hub+3,20),4.7)),36 if front else 22)
            # A pair of shallow countersinks around each row of cooling holes.
            outer=radius-1.71
            inner=radius-(3.8 if front else 4.04)
            height=hub+(1.84 if front else 1.99)
            def bevel(x):
                return M.cylinder(.4,.692,.987,quality=20).translate((x,0,height-.228))
            flange-=array(join(bevel(outer),turn(bevel(inner),4.7)),36 if front else 22)
            return drill(flange,[(-6.1,0),(6.1,0)],1.48)
        def spacer(start):
            return join(ring(0,0,3.75,5.55,start,end),ring(0,0,3.75,7.15,start,start+1.35))
        if front:
            pair('A03','前浮动盘',rotor(27.5).translate(pos),alloy)
            pair('A04','前轴隔套',spacer(hub+2.4).translate(pos),grey)
        else:
            put('B03R','后刹车盘',rotor(18.4).translate(pos),alloy)
            put('B04R','刹车侧隔套',spacer(hub+2.4).translate(pos),grey)
            sprocket=join(ring(0,0,3.75,8.7,hub+.1,hub+3.1),ring(0,0,13.7,16.8,hub+.1,hub+3.1),
                array(bar(7,0,14,.9,1.6,hub+.1,hub+3.1),6),array(bar(16,0,17.8,0,1.14,hub+.1,hub+3.1,.86),28))
            sprocket-=array(disk(15.21,0,.685,hub+1.92,hub+4,16),6,30)
            sprocket=drill(sprocket,[(-6.1,0),(6.1,0)],1.48)
            put('B03L','后牙盘',mir(sprocket.translate(pos)),grey,FLIP,L)
            put('B04L','链侧隔套',mir(spacer(hub+3.2).translate(pos)),grey,FLIP,L)
        axle(g+'1','前轮' if front else '后轮',x,y,-shoulder,shoulder)
def coupons():
    s,k=lock(14)
    put('T01','间隙尺·竖孔',join(*(box(i*12,0,i*12+12,12,0,7)-
        disk(i*12+6,6,2.6+i*.05,-1,8,56) for i in range(4)))-
        join(*(disk(i*12+6+(j-i/2)*2.5,1.62,.55,6,8,16) for i in range(4) for j in range(i+1))),grey)
    put('T02','间隙尺·横孔',parts['T01'].geo.translate((0,20,0)),grey,(90,0,0))
    put('T03','五毫米量销',join(disk(58,6,2.5,0,20),disk(58,6,5,0,3,6)),grey)
    put('T04','试轴',s.translate((75,6,0)),grey)
    put('T05','试锁片',k.translate((89,6,-14)),grey)
    put('T06','轴套试件',ring(75,24,3.75,8,0,14),grey)
    wedge=slab([(0,0),(60,-16),(60,16)],-1,20)
    put('T07','前轮胎圈截段',(slick(50,10)^wedge).translate((-33,56,0)),grey)
    put('T08','前轮辋截段',(revolve(rim_profile(10),320)^wedge).translate((0,56,0)),grey)


def pilot_test():
    pts=[(6,86),(23,86)]
    put('T09','外壳插柱试片',box(0,80,29,92,0,3)+pins(pts,3,6),grey)
    put('T10','外壳插座试片',sockets(box(0,100,29,112,0,7),[(x,y+20) for x,y in pts]),grey)
    gauges()
def gauges():
    # Same 60-sided bores and three-land pilot as the fairing. Nominal diameter is the middle station.
    plate=slab([(0,0),(77.4,0),(77.4,11.4),(2.64,11.4),(0,8.76)],0,5.6,.55)
    for i in range(9):
        x=5.1+8.4*i
        plate-=disk(x,5,(5.03+i*.02)/2,-1,7,60)
        if i==4:
            plate-=slab([(x-1.64,10.52),(x+1.64,10.52),(x,8.36)],4.94,6.22,.16)
        else:plate-=disk(x,9.59,.62,4.93,6.22,28)
    put('T11','九档孔尺 · 竖孔',plate.translate((0,121,0)),grey)
    put('T12','九档孔尺 · 横孔',plate.translate((0,139,0)),grey,(90,0,0))
    key=disk(0,0,5.81,0,3.4,8)+peg(0,0,3.4,6)
    key-=bar(-1.14,3.96,1.14,3.96,.418,2.83,4.1)
    put('T13','三棱定位试销',key.translate((89,126,0)),grey)
