"""Portimao 53. Reference geometry in mm, X towards front, Y up, Z rider right."""
from core import *
from fairing import NOSE
from chassis import bores,vertical_pins
from scipy.interpolate import PchipInterpolator


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def flip_pair(v):
    return v+mir(v)
def outline(half,r=0):
    return shape([*half,*[(-u,v) for u,v in reversed(half) if u]],r)
def ext(art,a,b):
    return art.extrude(b-a).translate((0,0,a))

# The white centre and its two inserts follow the same crowned surface.
ANG=40.
CA=cos(radians(ANG)); SA=sin(radians(ANG))
normal=(CA,SA,0)
facebed=(90,ANG-90,0)
def face(g):
    return g.rotate((0,90,ANG)).translate((241.8,151.,0))
def crown(u,v):
    return -.0039*v*v-.070*np.sqrt(u*u+1)-.00765*u*u
def crest_plate():
    return outline([(0,22.05),(7,21.45),(14.8,19.45),(20,12.9),(19.5,9.5),(10.02,-23.5),
        (9.19,-25.88),(7.7,-21.75),(0,-22.45)],.57)
def number_shapes():
    from race_number import five,three
    for j,curve in enumerate([five,three]):
        def xy(x,y):
            return ((x-11.57+j*12.16)*(1.012+.0164*y)+.147*(y-8.5)+1.01,1.519*y-13.29)
        holes=[xy(5.46,2.33),xy(5.46,15.34)]
        yield shape([xy(x,y) for x,y in curve],.85),holes,xy(5.65,8.93 if j else 10.04)
def raceplate(hood):
    art=crest_plate()
    u,v=np.meshgrid(np.linspace(-21,21,65),np.linspace(-27.3,23.1,81))
    def skin(rise,back):
        return panel(xyz(u,v,crown(u,v)+rise),xyz(u,v,back))
    # The two mounting pins are on the cowl. No support is needed on the white face.
    key=[(0,-16.6),(0,16.85)]
    pit=ext(art.offset(.245),-9.64,7)
    hood-=face(pit)
    # Open the saddle at the upper edge, leaving a robust seat under the brow.
    hood-=face(ext(outline([(0,21.8),(7.4,21.08),(14.7,19),(16.45,21.07),(16.45,29),(0,29)]),-7.4,4))
    hood+=face(pins(key,-9.65,5.65,2.08))
    dish=skin(.14,-9.39)^ext(art,-11,1)
    dish=sockets(dish,key,-12,-3.55,2.08)
    for j,(outline0,posts,access) in enumerate(number_shapes()):
        glyph=skin(.55,-5.48)^ext(outline0,-7,2)
        glyph=sockets(glyph,posts,-7,-2.84,1.305)
        dish-=ext(outline0.offset(.235),-5.67,4)
        dish+=pins(posts,-5.68,2.59,1.305)
        dish-=disk(*access,1.23,-11,-5.32)
        put('H2'+str(j+1),'前号码 '+('5' if not j else '3'),face(glyph),navy,facebed,normal)
    dish=face(dish)-box(225,122,263,131.04,-7.82,7.82)
    put('H02','曲面号码座',dish,white,facebed,normal)
    return hood,face(pit)
def surf(u,y):
    v=(CA-np.sqrt(CA**2-4*SA*.0039*(y-151-SA*crown(u,0))))/(2*SA*.0039)
    return 241.8-SA*v+CA*crown(u,v)

# X as a function of width and height. The changes of slope at the cheek and
# lower eyebrow are intentional. The seat below the screen is cut separately.
width=PchipInterpolator([116.55,118.6,123,128,134,139,144,149,154,159.5,163,166.8],
    [29.9,31.7,34.69,38.43,41.55,41.72,39.3,35.3,32.3,28.1,23.25,17.3])
rearwall=PchipInterpolator([116.55,125,136,141,146.5,149.4,158.5,163,166.8],
    [219.4,219.1,216.5,215.2,210.3,206.03,206.03,210,216.3])
def eyeplane(u,y):
    return 253.19-1.002*(u-10.5)+.233*(y-129)
def forward(u,y):
    w=width(y)
    proj=surf(u,y)-.23-.0105*np.maximum(0,u-19)**2
    lower=255.25+.31*(y-130)-.08*u
    a=ease((u-8.8-.405*np.maximum(0,y-130))/5.3)
    b=ease((y-(133.3+.33*(u-11)))/12.7)
    x=np.minimum(proj,lower)
    x=x*(1-a*(1-b))+(eyeplane(u,y)-.57)*a*(1-b)
    return x-6.6*(u/w)**18+.342*np.exp(-((u-10.95)/2.26)**2-((y-132.05)/2.1)**2)
def shell():
    # The two continuous shoulders flow into the blue side seam. Use many
    # stations around the handlebar opening so that the return has no steps.
    rear_edge=PchipInterpolator([116.55,121,125.63,126.4,132.2,136.5,138.04,139.17,139.72,140.44,
                    142.8,145.6,148.2,153,157,161.6,166.8],
        [225.71,225.59,225.52,223.59,206.51,193.89,189.6,188.11,189.87,195,
         206.88,211.73,212.6,211.4,208.78,205.22,213.35])
    yrow=np.unique(np.r_[np.linspace(116.55,166.8,103),[125.66,126.03,138.88,139.17,139.73,140.44,146.4]])
    z,y=np.meshgrid(np.linspace(-1,1,121),yrow)
    w=width(y)
    u=z*w
    x=forward(abs(u),y)
    edge=rear_edge(y)
    limit=np.minimum(228.56,edge+2.83)
    x+=np.maximum(0,limit-forward(w,y))*z**10
    mix=ease((abs(u)-13.4)/(w-14.24))
    back=rearwall(y)*(1-mix)+edge*mix
    back=np.minimum(back,x-1.7)
    # Round the junction between the lateral return and the forward face.
    du=.96*(1-ease((y-158.)/7.7))+.2
    skewed=z*du
    rearz=u-skewed*z**12
    shell=panel(xyz(x,y,u),xyz(back,y,rearz))
    cheek=slab([(211.32,122),(211.89,113.2),(223,113.2),(224.15,129),(222,137.7),
          (213.7,139.1),(211.86,134)],28.37,34.69,1.85)
    cheek+=join(*(disk(x,y,4.73,25.16,34.65) for x,y in NOSE))
    shell=join(shell,cheek,mir(cheek))
    shell-=box(181,99,216.5,134.9,-25.13,25.13)
    lip=slab([(60,48),(225.37,48),(225.37,125.61),(185,139.34),(60,145)],34.71,55)
    shell-=flip_pair(lip)
    shell=drill(shell,NOSE,3.77,31.29,50)
    shell=drill(shell,NOSE,3.77,-50,-31.29)
    return sockets(shell,NOSE,rad=2)-box(185,87,230,113.41,-45,45)
def cluster(hood):
    cluster=slab([(-11.5,148),(-10.5,159.37),(10.5,159.37),(11.5,148)],201.55,205.65,2.2)
    cluster-=slab([(-9.7,149.65),(-9.3,157.05),(9.3,157.05),(9.7,149.65)],198,202.64,.8)
    # The rev-light row is above the display label, so it can be painted separately.
    cluster-=join(*(disk(i*1.75,158.21,.31,201.21,201.98,18)for i in range(-4,5)))
    cluster+=pins([(-7,152),(7,152)],205.65,7.6,1.85)
    put('H07','座舱仪表',cluster.rotate((0,90,0)),black,(0,-90,0),(-1,0,0),support=True)
    hood-=box(190,146.9,205.95,159.6,-12.8,12.8)
    for z in [-7,7]:hood-=tube((204,152,z),(215,152,z),1.91)
    return hood

# A removable trapezoidal intake. Its internal walls taper back to a deep dark base.
def aimfront(m):
    return m.transform([[0,0,1,0],[0,1,0,0],[1,0,0,0]])
def intake(hood,pit):
    duct=outline([(0,116.54),(10.86,116.54),(12.12,118.3),(10.23,129.5),(9.5,130.35),
        (0,130.73)],.61)
    opening=outline([(0,118.13),(10.85,118.27),(8.04,128.43),(0,128.94)],.7)
    def tilt(m):return aimfront(m).transform([[1,.28,0,-.28*129],[0,1,0,0],[0,0,1,0]])
    intake=tilt(ext(duct,229,254.07))^box(236.4,114,259,140,-18,18)
    intake-=aimfront(ext(opening,238.85,265))
    # A dark, recessed protective grille is printed into the back of the open intake.
    cells=[]
    for sign in (-1,1):
        for i in range(-4,5):
            cells.append(md.CrossSection.square((39,.94),center=True).rotate(sign*37).translate((0,123.51+i*3.45)))
    grille=md.CrossSection.batch_boolean(cells,md.OpType.Add)^opening.offset(.43)
    intake+=aimfront(ext(grille,238.59,239.72))
    intake+=tube((229.5,123.25,0),(237.7,123.25,0),2.49)
    # Retain the bridge below the number panel notch with 0.27 mm side relief.
    intake-=pit-box(225,122,263,130.74,-7.55,7.55)
    hood-=aimfront(ext(duct.offset(.21),236.14,264))
    hood-=box(251.2,129.4,264,132.76,-8.48,8.48)
    hood-=tube((228,123.25,0),(237,123.25,0),2.555)
    put('H03','内凹中央进气道',intake,black,(0,-90,0),X,support=True)
    return hood

def eyeart():
    frame=shape([(12.98,128.63),(35.12,135.25),(34.98,132.74),(30.4,123.3),
        (28.27,121.21),(25.61,119.71),(14.08,117.24)],.92)
    lamp=shape([(14.11,127.37),(32.52,132.92),(28.63,124.56),(26.62,122.74),
        (24.9,121.7),(15.2,119.84)],.93)
    slit=shape([(14.2,131.14),(15.14,134.02),(16.45,134.98),(33.7,140.07),
        (35.42,139.31),(34.32,136.99),(32.73,136.25)],.82)
    return frame,lamp,slit
def eye(m):
    return m.transform([[-1.002,.233,1,eyeplane(0,0)],[0,1,0,0],[1,0,0,0]])
angle=math.degrees(math.atan2(-.233,1.002))
roll=-math.degrees(math.atan2(1,math.hypot(.233,1.002)))
eyeup=(angle,roll,0)
eyedown=(angle+180,-roll,0)
def lights(hood):
    frame,lamp,slit=eyeart()
    eyelets=[(16.6,123.93),(25.9,126.68)]
    # Silver retaining insert through the black surround. Its lip traps the frame.
    border=ext(frame,-5.46,.91)
    border-=ext(lamp.offset(.234),-2.09,3.2)
    seal=lamp.offset(.84)^frame.offset(-1.03)
    border-=ext(seal,.52,1.12)
    border=drill(border,eyelets,1.81)
    lens=ext(lamp,-1.87,.19)
    facet=shape([(16.66,126.59),(23.51,128.51),(22.46,122.15),(17.1,121)],.65)
    outer=shape([(24.33,128.8),(31.36,131.42),(27.68,124.98),(25.25,123.18),(23.71,123.1)],.56)
    # Short flutes between the reflectors keep bridges narrow with the lens face down.
    grooves=md.CrossSection.batch_boolean([md.CrossSection.square((1.32,16)).translate((16.82+j*2.24,118))
                                          for j in range(6)],md.OpType.Add)
    lens-=ext((outer+facet)^lamp.offset(-.98)^grooves,-.338,1.6)
    lens+=pins(eyelets,-1.88,-9.42,1.62)
    void=ext(frame.offset(.23),-5.69,10)
    void+=join(*(disk(x,y,1.675,-12,2) for x,y in eyelets))
    # Thin blades pull straight out. Place their pegs towards the thick ends.
    points=[(17.8,133.57),(29.55,137.04)]
    blade=ext(slit,-1.99,.77)+pins(points,-1.99,-5.75,1.27)
    ridges=md.CrossSection.batch_boolean([md.CrossSection.square((.52,4.89),center=True).rotate(-7)
              .translate((16.44+1.48*i,133.29+.438*i))for i in range(12)],md.OpType.Add)
    blade-=ext(ridges^slit.offset(-.877),.42,1.19)
    void+=ext(slit.offset(.24),-2.23,12)
    void+=join(*(disk(x,y,1.33,-8.65,2) for x,y in points))
    hood-=flip_pair(eye(void))
    pair('H04','灯形黑框',eye(border),black,eyeup,X,support=True)
    pair('H08','窄灯眉',eye(blade),alloy,eyedown,X)
    pair('H09','双腔灯形嵌件',eye(lens),alloy,eyedown,X,support=True)
    return hood
def wings(hood):
    # Small planar attachment pads, flowing into swept, turned-down outer fins.
    pts=[(229.15,22.75),(234.1,16.75)]
    boxroot=shape([(226,29),(226.1,22.35),(232,14.1),(247.9,12.55),(251.2,13.18),(249,26),
          (244.3,34.1),(230.5,38)],1.65)
    block=ext(boxroot,-116.24,-113.64).rotate((90,0,0))
    block+=vertical_pins(pts,116.18,4.56,1.82)
    def strip(stations):
        return rings_solid([[(front,y+dy,z),(back,y+dy+rise,z),(back-1,y+rise+dy*.46,z),
                        (back-.4,y+rise,z),(front,y,z),(front+.54,y+.6*dy,z)]
                     for z,front,back,y,rise,dy in stations])
    wing=strip([(13.3,251,241.6,114.2,.1,1.94),(20,251.85,232,113.58,.9,2.16),
          (28,252.65,227.23,112.92,1.53,2.38),(37.5,253.4,227.1,112.16,2.1,2.45),
          (46,253.38,231.1,111.49,2.4,2.4),(52.55,252.75,234.4,110.95,2.53,2.28),
          (53.74,251.98,235.74,110.46,2.59,1.88),(54.38,250.26,237.55,110.23,2.59,1.48)])
    # Air channel between the lower return and the upper foil.
    def end_plate():
        # The return stretches aft to the side bodywork, preserving a duct under the wing.
        base=[(210.4,101.26,35.9),(210.4,101.26,43.6),(226.4,101.26,43.6),(226.4,101.26,35.9)]
        def loop(y,x0,x1,z0,z1):
            return [(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)]
        return rings_solid([base,loop(102.93,210.8,229.8,35.9,44.75),
             loop(103.74,213.1,231.9,41.67,45.45),loop(108.02,224.36,244.22,46.57,50.53),
             loop(110.94,231.37,251.35,50.14,53.72),loop(112.72,236.32,250.04,51.82,53.22)])
    # Set the two bosses back from the visible upper plane.
    block=(block^box(224,111,240.15,125,14.3,30.2))
    wing=join(block,wing-box(203,116.24,264,125,0,60),end_plate())
    cut=ext(boxroot.offset(.27),-116.51,-104).rotate((90,0,0))
    hood-=flip_pair(cut+bores(pts,115,121.31,1.82))
    pair('H05','回折式定风翼',wing,blue,(90,0,0),DOWN,support=True)
    return hood


# Clear shell. The section at the lip rolls over more quickly than the root,
# giving a double curvature and long, low returns over the clip-ons.
def contour(s,t):
    s2=s*s
    b=(1-np.sqrt(1-.943*s2))/(1-np.sqrt(.057))
    x0=226.19-.62*s2-7.42*s**6+1.10*(1-s**6)
    y0=167.89-2.47*s2-3.12*s**6+1.28*(1-s**6)
    x1=202.1-22.04*b
    y1=196.35-14.34*b
    f=np.clip(1+t/.36,0,1)
    z0=18.85*s
    v0=(241.8-x0)*SA+(y0-151)*CA
    d0=(x0-241.8)*CA+(y0-151)*SA
    z=s*(17.84+1.01*f)
    v=(1-f)*(9.72+8.02*s2)+f*v0
    d=crown(z,v)+2.92+f**(1.85+1.18*s2)*(d0-crown(z0,v0)-2.92)
    a=4*t*(1-t)
    return xyz(np.where(t<0,241.8+CA*d-SA*v,(1-t)*x0+t*x1+.91*a*(1-s2)),
               np.where(t<0,151+CA*v+SA*d,(1-t)*y0+t*y1+.99*a*(1-s2)),
               np.where(t<0,z,s*(18.85+6.65*t+.47*a)))
def canopy(s,t):
    # Fair the transition from the number-covering apron to the tall bubble.
    w=.119*ease((.30-abs(t))/.15)
    return sum(contour(s,t+i*w/4)*weight for i,weight in enumerate([1,3,5,7,8,7,5,3,1],-4))/40
def clear_skin(s,t):
    q=canopy(s,t)
    inward=np.cross(canopy(s+.0001,t)-canopy(s-.0001,t),canopy(s,t+.0001)-canopy(s,t-.0001))
    inward/=np.linalg.norm(inward,axis=-1,keepdims=True)
    return q,q+inward*1.55
def runner():
    # Swept wraparound rail. X stations around each handlebar opening.
    table=np.array([ # x, top, inner halfwidth, outer, bottom
        [178.95,179.66,24,26.8,177.13],[179.85,181.44,22.62,28.34,175.84],
        [182.6,180.66,22.21,29.03,174.05],[191,176.47,20,28.63,170.68],
        [199.35,172.25,17.65,27.85,167.18],[205,169.57,15.83,27.48,161.63],
        [209.85,167.19,13.95,27.53,155.2],[212.4,165.99,13.2,27.76,149.9],
        [216,164,12.9,28.77,145.65],[220,161.8,12.3,28.15,142],[224,157,13,25.4,140]])
    curves=PchipInterpolator(table[:,0],table[:,1:],axis=0)
    sections=[]
    for x in np.unique(np.r_[table[:,0],np.linspace(178.95,224,107)]):
        h,lo,w,a=curves(x)
        b=h-a
        sections.append([(x,h-.46,lo),(x,h,w-1.55),(x,h-.48,w-.62),
            (x,h-.96,w),(x,a+.35*b,w-.38),(x,a+.62,w-.95),(x,a,w-1.68),(x,a,lo+.65),(x,a+.74,lo)])
    return rings_solid(sections)
def tongue(rad,y0,y1):
    p=(212.67,-18.31,216.71,-17.55)
    return flip_pair(bar(*p,rad,y0,y1).rotate((-90,0,0)))
def screen_grid():
    # Concentrate samples where the side return steepens, and include every join in the fairing kernel.
    u=np.linspace(-1,1,173)
    edge=np.sin(1.443*u)/np.sin(1.443)
    t=np.unique(np.round(np.r_[np.linspace(-.36,1,137),[-.3,-.15,.15,.3],np.arange(-4,5)*.119/4],8))
    return edge,t
def shield(hood):
    s,t=np.meshgrid(*screen_grid())
    front,inside=clear_skin(s,t)
    # Keep the original feet and landing. Thin the optical area in the normal direction.
    blend=ease((t-.155)/.785)
    lift=np.sin(np.pi*np.clip((t-.115)/.885,0,1))**2*ease((.89-np.abs(s))/.67)
    bubble=lift[:,:,None]*[1.11,1.58,0]
    screen=panel(front+bubble,front+bubble+(inside-front)*(1-.36*blend[:,:,None]))
    # Opaque side rails hide two long, narrow tabs. There are no bosses in the sight line.
    under=panel(front-[0,.62,0],front*[1,0,1]+[0,148,0])
    foot=tongue(1.37,154.83,178)^under
    foot+=tongue(1.47,155.47,160.85)
    screen=join(screen,foot)-box(170,195.994,240,206,-34,34)
    hood+=flip_pair(runner())
    # Vertical escape corridor: the windscreen slides out before the number panel.
    # The inner surface is steep near the edges. Extend its exact
    # footprint through the front fillet and both sides without undercuts.
    floor=inside.copy()
    floor[:, :, 1]-=.4+.42*s**4
    floor[:,:,2]-=.08*s**3
    floor[:,:,0]+=.12*(1-t)**2
    edge=floor[:, -1:]
    extension=edge+[0,0,1.99]
    floor=np.concatenate([extension*[1,1,-1],floor,extension],axis=1)
    lead=floor[0].copy()
    lead[:,0]+=2.25+3.81*(lead[:,2]/19.2)**6
    lead[[0,-1],0]-=2.6
    floor=np.concatenate([lead[None,:,:],floor,floor[-1:]-[1,0,0]],axis=0)
    slot=panel(floor+[0,-.375,0],floor*[1,0,1]+[0,214,0])
    hood-=slot
    hood-=tongue(1.54,154.6,179)
    hood-=box(204.9,164.4,222.32,188,-19.97,19.97)
    put('H06','双曲面风挡',screen,glass,(90,0,0),UP,support=True)
    return hood
def ferrules(hood):
    # Recessed heads for the two fasteners below the side rails.
    y,z=154.7,24.14
    p=np.array([forward(z,y),y,z])
    axis=np.array([1.,(forward(z,y-.1)-forward(z,y+.1))/.2,(forward(z-.1,y)-forward(z+.1,y))/.2])
    axis/=np.linalg.norm(axis)
    seat=tube(p-1.13*axis,p+2*axis,2.39)
    cap=tube(p-1.25*axis,p+.16*axis,1.45,n=32)-tube(p-.87*axis,p+.7*axis,.54,n=6)
    return (hood-flip_pair(seat))+flip_pair(cap)
def nose():
    hood=cluster(shell())
    hood=shield(hood)
    hood,pit=raceplate(hood)
    hood=intake(hood,pit)
    hood=lights(hood)
    hood=ferrules(wings(hood))-box(174,181.275,192,188,-51,51)
    put('H01','环抱式赛车头罩',hood.simplify(.002),red,(90,0,0),UP,support=True)
