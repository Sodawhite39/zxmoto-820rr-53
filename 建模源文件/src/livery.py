"""The coloured layers are paper markings. They never enter the STL or plate export."""
from allparts import *
from front import f,guard_height,guard_border,GUARD
import nose as bodywork
from fairing import skin_z,zone,camber
from seat import tail_taper
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from functools import lru_cache
from collections import defaultdict
class Outline(BasePen):
    def __init__(self,gs):
        super().__init__(gs)
        self.paths=[]
    def _moveTo(self,p):
        self.paths.append([p])
    def _lineTo(self,p):
        self.paths[-1].append(p)
    def _qCurveToOne(self,p,q):
        a=np.array(self.paths[-1][-1])
        for t in [.2,.4,.6,.8,1]:
            self._lineTo((1-t)**2*a+2*t*(1-t)*np.array(p)+t*t*np.array(q))
    def _curveToOne(self,p,q,r):
        a=np.array(self.paths[-1][-1])
        for t in np.linspace(1/6,1,6):
            self._lineTo((1-t)**3*a+3*t*(1-t)**2*np.array(p)+3*t*t*(1-t)*np.array(q)+t**3*np.array(r))
    def _closePath(self):pass
    def _endPath(self):pass
@lru_cache(maxsize=4)
def font(weight):
    if weight=='Han':return TTFont('/System/Library/Fonts/STHeiti Medium.ttc',fontNumber=0)
    return TTFont('/System/Library/Fonts/Supplemental/Arial '+weight+'.ttf')
@lru_cache(maxsize=120)
def glyphs(txt,weight='Bold'):
    ff=font(weight)
    gs=ff.getGlyphSet();cm=ff.getBestCmap()
    data=[];dx=0
    for char in txt:
        glyph=gs[cm[ord(char)]]
        pen=Outline(gs)
        glyph.draw(pen)
        for line in pen.paths:
            data.append(np.asarray(line[::-1])+[dx,0])
        dx+=glyph.width+42
    obj=md.CrossSection(data)
    a,b,c,d=obj.bounds()
    return obj.translate((-(a+c)/2,-(b+d)/2)).scale((1/(c-a),1/(d-b)))
def badge(txt,x,y,w,h,angle=0,font='Bold',slant=.18):
    s=glyphs(txt,font).scale((w,h)).transform([[1,slant,0],[0,1,0]])
    return s.rotate(angle).translate((x,y))
def rect(x,y,w,h,a=0):
    return md.CrossSection.square((w,h),center=True).rotate(a).translate((x,y))
def disk2(x,y,r):
    return md.CrossSection.circle(r,48).translate((x,y))
def reflect(o,x):
    return o.transform([[-1,0,2*x],[0,1,0]])
def label_art():
    dec=defaultdict(list)
    snow='#fcfcfa';yellow='#ffd21f';carbon='#171d27';ocean='#009be1';crimson='#ec172b'
    for side in ['R','L']:
        def mark(n,c,p):
            dec[n+side].append((c,p))
        def word(n,c,txt,x,y,w,h,a=0,weight='Bold',slant=.16):
            p=badge(txt,0,0,w,h,0,weight,slant)
            if side=='L':p=reflect(p,0)
            mark(n,c,p.rotate(a).translate((x,y)))
        # Portuguese-round colours, corrected individually for the two outward views.
        mark('J07','#065baa',sec([(96,103),(180,139),(224,123.64),(230,126),(197,136.2),(176,138.27)]))
        mark('J07','#082c60',sec([(96,102.18),(111,102.95),(151,118.06),(180,126.12),(188,126.37),(135,108.02)]))
        mark('J02','#aa0b19',sec([(97,102),(145,113.42),(186,126.91),(168,118.56),(118,99.19)]))
        mark('J02','#800b18',sec([(113,94.75),(120,98.67),(184,121.18),(180,118.92),(132,101.1)]))
        mark('J02','#a2071c',sec([(176.1,104.9),(204.57,121.59),(224,120.47),(189.1,90.38)]))
        mark('J02','#64091a',sec([(180.42,104.71),(213.21,120.74),(196.35,108.31),(193.67,103.75)]))
        mark('J02','#cf0f25',sec([(117.15,97.68),(194.1,74.54),(181.75,63.71),(101,76.33)]))
        for i in range(4):
            y=88.2+i*1.48
            mark('J02',ocean,rect(143.67-i*1.23,y,51-i*1.1,.69,-19.23))
        mark('J02',snow,disk2(161.29,107.23,5.48)-disk2(161.29,107.23,4.64))
        mark('J02',snow,sec([(164.67,111.8),(158.43,106.75),(161.07,106.01),(157.37,102.16),(164.92,107.17),(161.92,107.72)]))
        word('J02',snow,'SAFE',180.79,99.52,28.19,5.34,-21,'Bold',.22)
        word('J02',snow,'BRAKES',179.64,95.42,19.18,1.87,-21)
        word('J02',snow,'GLM',171.01,80.76,23.54,4.04,-19.3,'Black',.31)
        word('J02',snow,'SKF',177.69,111.86,12.3,3.11,-18,'Black')
        word('J02',snow,'bitubo',207.74,112.12,12.4,2.98,-17)
        word('J02',snow,'GT',196.95,118.29,9.18,3.68,-18,'Black',.24)
        word('J02',snow,'EVAN BROS',200.86,108.7,10.67,1.43,-19)
        word('J02',snow,'利通工业',189.92,113.86,12.31,2.16,-18,'Han')
        word('J02',snow,'东鹏特饮',212.49,117.11,12.91,2.23,-18,'Han')
        mark('J02',snow,sec([(170.54,95.19),(174,94.6),(177.11,92.78),(178.31,88.16),(179.76,87.58),
             (184.14,90.11),(190.18,89.2),(185.51,86.84),(180.22,86.18),(181.34,84.11),(177.7,85.85),(176.34,87.4),(174.73,91.76)]))
        mark('J02','#490e14',rect(182.48,110.11,.27,34.1,8.6))
        # The large marque is divided at the leading emblem, preserving the wide tracking.
        mark('J03','#005eab',sec([(101,82),(139,63.33),(186,47.17),(183,43.4),(90,60)]))
        mark('J03','#086ab0',sec([(150,86),(178,73.1),(186,69.56),(189,74.74)]))
        mark('J03','#acd6ec',rect(147.6,74.28,90,.21,-20.85))
        zflash=sec([(-7.7,3.49),(6.41,3.49),(4.66,.89),(-1.68,-1.11),(4.91,-1.11),
                   (2.66,-3.49),(-7.9,-3.49),(-6.22,-1.49),(-.34,1.31),(-5.76,1.31)])
        mark('J03',snow,(zflash if side=='R' else reflect(zflash,0)).rotate(-20.54).translate((123.21,86.41)))
        word('J03',snow,'ZXMOTO',154.66,74.58,52.22,6.26,-20.5,'Bold',.21)
        word('J03',snow,'EXTREME PASSION',147.2,70.41,62.8,3.12,-20.55,'Bold',.21)
        word('J04','#b91021','CHOHO',120.23,54.67,14.23,2.74,-6,'Black')
        word('J04','#353c4b','SUTER',108.27,63.46,8.21,1.87,-9,'Black')
        word('J04','#353c4b','CLUTCH',108.67,61.5,7.14,1.26,-9)
        mark('J04',crimson,disk2(168.18,51.64,4.15))
        mark('J04',yellow,disk2(168.18,51.64,3.57))
        for a in [-54,-32,-11,11,32,54]:mark('J04',crimson,rect(0,1.78,.27,3.36,a).translate((168.18,50.14)))
        mark('J04',yellow,rect(140.51,52.1,17.24,4.74,-5.7))
        word('J04',crimson,'PIRELLI',140.51,52.1,15.32,2.64,-5.7,'Black',.07)
        word('J04','#b91021','DEGANG',106.12,55.43,9.91,1.69,-6.3,'Bold')
        # Black belly pan and the low-mounted number are independent.
        mark('J01','#2a303a',shape([(123,46.48),(130,47.36),(149.7,45.45),(147.68,39.14),(122.4,41.24)],1.24))
        word('J01',yellow,'ARROW',136.85,43.42,20.49,3.54,-5.6,'Black')
        word('J01','#d3293c','ROKFORM',113.23,46.38,16.61,2.28,-5)
        word('J01',snow,'PERREL',111.92,41.01,12.01,2.5,-4.8)
        word('J01',snow,'SPIDER',126.42,37.7,12.76,2.72,-4.8)
        word('J01',snow,'DIAG',112.67,34.69,11.17,3.31,-3,'Black')
        word('J01',snow,'R O S S E T',115,29.17,18.3,1.56,-2)
        word('J01',snow,'SAMCO',132.7,32.71,11.89,2.52,-2,'Black')
        word('J01',snow,'SPORT',133,30.52,8.7,1.51,-2)
        word('J01',snow,'MITICK',148.7,31.69,12.67,2.3,-2)
        word('J01',snow,'BERING',173.51,28.46,12.65,2.01,-2,'Black')
        word('J01',snow,'PECCLER',144.88,27.12,17.91,1.36,-2)
        mark('J01',snow,rect(144.63,37.35,12.18,3.28,-3.3))
        word('J01',carbon,'McTronic',144.64,37.34,11.34,1.84,-3.3)
        mark('J01',crimson,rect(174.4,40.28,15.75,4.2,-5.7))
        word('J01',snow,'bitubo',174.4,40.28,12.6,2.8,-5.7,'Black')
        word('J01',snow,'2G',158.1,35.91,9.37,3.74,-3.2,'Black')
        word('J01',snow,'PRINTING',158,32.96,9.34,1.39,-3.2)
        word('J01',snow,'4D',174.4,34.75,7.42,2.62,-3.6,'Black')
        mark('K04','#03569f',sec([(-23,168),(8,151),(17.36,145.18),(34,134),(57,128),(41,120),(-22,152)]))
        mark('K04','#121b2a',sec([(-22,166),(17,137),(36,130),(61,128),(58,114),(-10,127)]))
        word('K04',snow,'PANZERI',8.1,154.16,16.61,2.98,-15)
        word('K04',snow,'TECHNOLOGY',8.61,151.69,13.15,1.21,-15)
        word('K04',snow,'FEST SERVICE',14.32,144.18,14.63,1.73,-20)
        word('K04',snow,'RACE SEATS',31.59,137.04,9.27,1.26,-19,'Black')
        mark('D11',yellow,rect(15,36.39,33,13.16,-22.3))
        mark('D11','#bbc511',rect(14.76,29.13,33.8,4.71,-22.3))
        word('D11',crimson,'PIRELLI',18.56,34.63,13.16,2.89,-22,'Black',.04)
        word('D11',navy,'GALFER',16.37,27.73,14.14,3.5,-22,'Black')
        word('D11',snow,'GALFER',16.37,27.73,13.82,2.82,-22,'Black')
        word('D11',snow,'HEL',14.12,22.37,6.63,2.61,-22,'Black')
        mark('D11',snow,(disk2(0,0,3.6)-disk2(0,0,3.32)).scale((1.35,.69)).rotate(-22).translate((14.12,22.37)))
        for x,y in GUARD:
            mark('D11',carbon,disk2(x,y,1.58))
            mark('D11','#c1c3c6',disk2(x,y,.95))
            mark('D11',carbon,disk2(x,y,.55))
        # Small racing flash on the upper tank.
        zed=sec([(-5,2.6),(5,2.6),(4,1.1),(-1.45,-1.2),(4.15,-1.2),(3.1,-2.6),
                 (-5,-2.6),(-4,-1),(1.4,1.1),(-5.65,1.1)])
        mark('G02',snow,(zed if side=='R' else reflect(zed,0)).rotate(-8).translate((132,154)))
    dec['L03']=[(carbon,shape([(-7.5,-6),(7.5,-6),(7.5,6),(-7.5,6)],.82)),
         (yellow,badge('A',.37,.95,7.92,6.37,0,'Black',.14)),(yellow,rect(-3.09,.52,4.43,.76,5)),
         (snow,badge('ARROW',0,-3.91,11,1.72))]
    lcd=shape([(-9.7,149.65),(-9.3,157.2),(9.3,157.2),(9.7,149.65)],.8).offset(-.16)
    dec['H07']=[('#071120',lcd),('#07c69d',rect(-5.8,152.8,4.2,3.93)),(carbon,badge('N',-5.85,152.86,2.8,2.97)),(snow,badge('0',-.7,152.97,3.1,3.61)),
        (snow,badge('KM/H',3.9,151.64,4.27,.98)),(yellow,badge('53',6.26,153.86,3.2,1.66))]
    for j in range(16):dec['H07'].append((['#08cae2',yellow,crimson][int(j>=10)+int(j>=13)],rect(-8.15+j*1.08,155.84,.81,.83)))
    return dec
def borders(k):
    if k.startswith('D11'):
        return guard_border().offset(-.23)
    if k=='H07':return shape([(-9.7,149.65),(-9.3,157.2),(9.3,157.2),(9.7,149.65)],.8).offset(-.16)
    if k=='L03':return rect(0,0,15,12)
    if k=='G02':return rect(132,154,13,7,-8)
    g=parts[k].geo.project().simplify(.035)
    if k.startswith('J01'):
        g=g^zone(0,0,63.55,-.105)^rect(145.37,36,80.86,24)
    if k.startswith('K04'):g=g^rect(21,146,76,39)
    return g.offset(-.24)
def layers():
    for k,items in label_art().items():
        side=-1 if k.endswith('L') else 1
        key=k[:-1] if k.startswith('G02') else k
        outline=borders(key)
        items=[(c,s^outline) for c,s in items]
        yield key,side,outline,items
def head_layers():
    """Head decoration in local coordinates shared with the actual-size paper sheet."""
    snow='#f8fafd';ash='#5e7484';yellow='#ffcf16';indigo='#074495'
    ink='#0e151f';scarlet='#e21d27';sky='#158fe1';silver='#b3bbc5'
    def layer(p):
        return p.extrude(.014)
    def badge3(p,h):
        m=layer(p).refine_to_length(.85)
        def warp(q):
            u,v,d=q.T
            return bodywork.xyz(u,v,d+.14+bodywork.crown(u,v)+h)
        return bodywork.face(m.warp_batch(warp))
    cap=bodywork.crest_plate().offset(-.33)^bodywork.outline([(0,15.76),(8,15.21),(17.4,13.2),
        (17.4,25),(0,25)])
    emblem=sec([(-6.8,18.5),(-5.68,20.29),(-3.32,20.29),(-2.15,18.5),(-3.32,16.7),(-5.68,16.7)])
    a=[(sky,cap),(indigo,cap^rect(0,21.3,44,.55)),(scarlet,emblem),
       (snow,badge('K',-4.51,18.48,2.36,2.68,8,'Black',.19)),(snow,badge('tools',3.55,18.71,10.19,2.96,0,'Bold',.02))]
    yield 'H02','crest',1,cap,a,[[1.033,0,0],[0,1.012,0]],badge3

    _,lens,slit=bodywork.eyeart()
    for side,sg in [('R',1),('L',-1)]:
        def word(txt,x,y,w,h,a=0,font='Bold',facing=1,slant=.11):
            p=badge(txt,0,0,w,h,0,font,slant)
            if facing<0:p=reflect(p,0)
            return p.rotate(a).translate((x,y))
        def smooth(m,func,sz=1.3):
            return layer(m).refine_to_length(sz).warp_batch(func)
        # Plane basis of the two lights, unrolled without shear on the paper copy.
        ax=np.hypot(1.002,1)
        k=-1.002*.233/ax
        basis=[[-sg*ax,-sg*k,0],[0,math.sqrt(1+.233**2-k**2),0]]
        sl=slit.offset(-.09)
        line=sl.offset(-.32)
        a=[(ink,sl),('#63747e',line),('#e0ebf6',line.offset(-.22)),
           ('#fafdff',rect(25,136.07,24,.64,16.6))]
        a.append(('#92a7bd',md.CrossSection.batch_boolean([rect(17+.69*j,133.66+.20*j,.093,1.61,-9)
                  for j in range(24)],md.OpType.Add)^line))
        yield 'H08'+side,'drl'+side,sg,sl,a,basis,lambda art,h:bodywork.eye(layer(art).translate((0,0,.77+h)))
        cut=lens.offset(-.15)
        lo=shape([(16.24,126.51),(23.62,128.91),(22.38,122.13),(17.1,120.8)],.64)
        hi=shape([(24.22,129.22),(31.55,131.63),(27.47,124.35),(26,123.5),(23.28,122.72)],.62)
        chambers=lo+hi
        a=[(ink,cut),('#586977',cut.offset(-.32)),('#161b22',cut.offset(-.54)),('#c5ced6',chambers),
           ('#3d454c',chambers.offset(-.23)),('#222835',chambers^rect(22,128.3,22,3,16)),
           ('#777e8c',chambers^sec([(16,121),(16.6,123.7),(19.3,122.6),(20.8,123.7),(22.6,122.8),
                                  (23.6,125.4),(24.9,123.8),(28.7,128.8),(30.9,127),(27,122),(17,120)])),
           ('#909ca8',lo^sec([(17.2,120.91),(19.4,121.64),(18.84,125.6),(17.45,125.89)])),
           ('#a3aebb',hi^sec([(26.8,124.2),(28.96,129.99),(29.98,130.31),(28.45,124.9)])),
           ('#0e121a',chambers^rect(24.1,127.68,18,2.7,17)),
           ('#a1a9b4',chambers^rect(23.5,125.82,17,.18,16.7)),
           ('#13161d',lo^sec([(18,126.11),(21.9,127.62),(22,124.37),(21.43,123.7),(19.49,123.1)])),
           ('#5c6e81',lo^rect(20.42,124.4,2.76,1.16,17)),
           ('#c2cbd6',lo^rect(20.62,123.87,2.34,.21,17)),
           ('#2b2e3a',hi^rect(26.05,126.83,3.66,2.2,16.5)),
           ('#86919b',hi^rect(26.06,126.21,3.32,.73,16.5)),
           ('#dbe9f7',chambers^rect(23.6,127.18,19,.19,16.6)),
           ('#e7e8ee',(lo^rect(18.8,121.8,4.5,.26,14))+(hi^rect(27.3,124.82,4,.23,50)))]
        a.append(('#9daabe',chambers^md.CrossSection.batch_boolean([
            rect(16.72+j*.55,122.23+j*.146,.075,2.31,-3.7) for j in range(19)],md.OpType.Add)))
        yield 'H09'+side,'lamp'+side,sg,cut,a,basis,lambda art,h:bodywork.eye(layer(art).translate((0,0,.19+h)))
        # Warm white marque and model script on red, above the narrow light strips.
        def brow(m,h):
            def warp(q):
                z,y,d=q.T
                return bodywork.xyz(bodywork.forward(z,y)+h-d+.064,y,z)
            return smooth(m,warp,.59)
        label=shape([(16.7,137.28),(31.4,141.9),(30.3,146.22),(21.3,146.61),(17.8,144.7)],.39)
        a=[(snow,word('ZXMOTO' if sg==1 else '820RR',24.01,141.42,13.28,2.13,17,'Bold',-sg,.19)),
           (snow,word('S.Anelli',24.8,144.47,8.3,1.53,15,'Bold',-sg,.13))]
        yield 'H01','brow'+side,sg,label,a,[[-sg*1.35,.0,0],[0,1,0]],brow

        # Lower black margin of the transparent screen. Local t follows the red rail.
        def edge(m,h):
            def warp(q):
                u,v,d=q.T
                t=-u/42.97
                a=1-v/(43+7*t+15*t*t)
                top,inner=bodywork.clear_skin(a,t)
                return top+(top-inner)*((d+h)/1.55)[:,None]
            return smooth(m,warp,.52)
        trim=shape([(-42.24,.34),(-.94,.34),(-3.52,3.65),(-38.85,3.93)],.44)
        a=[('#0f1926',trim),(silver,rect(-23.5,1.05,38,.16)),(snow,word('DEBISE',-32.25,2.28,9.15,1.94,0,'Black',sg)),
           (sky,word('TV',-25.12,2.28,3.09,1.8,0,'Black',sg)),
           (snow,word('RACING',-14.23,2.08,8.6,1.27,0,'Bold',sg))]
        for i,col in enumerate([indigo,snow,scarlet]):
            a.append((col,rect(-9.38+sg*i*.78,2.23,.77,1.56,-7)))
        yield 'H06','edge'+side,sg,trim,a,[[sg,0,0],[0,1,0]],edge
        def rail(m,h):
            dx=m.extrude(11).translate((0,0,21))
            shell=parts['H01'].geo
            return (dx^shell.translate((0,0,h+.021)))-shell.translate((0,0,h))
        patch=rect(193.56,172.01,22.39,3.65,-26.7)
        emblem=word('东鹏特饮',193.51,172.03,18.56,3.1,-26.7,'Han',sg,.08)
        a=[(snow,emblem)]
        yield 'H01','rail'+side,sg,patch,a,[[sg,0,0],[0,1,0]],rail
        # Wing artwork viewed from above. Each decal stays on its own foil.
        def top(m,h):
            dx=m.extrude(8).rotate((-90,0,0)).translate((0,110,0))
            wing=parts['H05R'].geo
            return (dx^wing.translate((0,h+.016,0)))-wing.translate((0,h,0))
        patch=shape([(233,-38.5),(246.4,-35.13),(249.43,-45.1),(236.29,-48.04)],1.04)
        logo=md.CrossSection.circle(4.32,64).scale((1.33,.72)).rotate(-17).translate((242.1,-43.72))
        first=word('Evan',240.7,-39.41,10.6,3.95,13,'Black',sg,.24)
        last=word('Bros',241.65,-43.78,10.63,3.92,13,'Black',sg,.24)
        a=[(indigo,logo.offset(.45)),(scarlet,logo),(indigo,(first+last).offset(.36)),(yellow,first),('#1ca3e2',last)]
        yield 'H05'+side,'wing'+side,sg,patch,a,[[sg,0,0],[0,1.003,0]],top


def mechanical_layers():
    """Small independent stencils in unrolled millimetres."""
    snow='#f8f8f6';coal='#13151b';scarlet='#cd0a1b';foil='#9ea0a1';redink='#ce0b13'
    paper=[[1.,0.,0.],[0.,1.,0.]]
    def foil3(p):return p.extrude(.013).refine_to_length(.53)
    # The mudguard flash uses the same section law as the part, including the central crown.
    def fender(p,h):
        def warp(q):
            x,y,d=q.T
            a=np.deg2rad(49.16)+y/56.99
            w=13
            for _ in range(5):
                u=-x/w
                t=(np.rad2deg(a)-31.58-13.5*u*u)/(121.62-25.94*u*u)
                w=15.28-3.52*(1-t)**5-3.24*t**4
            r=56.99+.56*np.exp(-7*u*u)-4.39*u*u+d+h
            return np.stack([r*np.cos(a),r*np.sin(a),-x],axis=1)
        return f(foil3(p).warp_batch(warp))
    flash=sec([(-5.3,4.7),(5.1,4.7),(4.1,3.34),(-.97,1.26),(4.77,1.26),(3.72,-.71),
              (-5.74,-.71),(-4.62,1.11),(.95,3.04),(-4.17,3.04)])
    yield 'D05','crown',1,rect(0,0,17.91,12),[(snow,flash),(snow,badge('ZXMOTO',0,-3.18,15.6,2.27))],paper,fender
    yield 'J06','under',1,rect(0,0,78,16),[(snow,badge('ZXMOTO',0,0,73.47,10.84,0,'Bold',.24))],paper,lambda p,h:p.extrude(.013).rotate((90,0,0)).translate((124.5,24.4-h,0))
    for side,sg in [('R',1),('L',-1)]:
        def collar(p,h):
            if sg<0:p=reflect(p,0)
            def warp(q):
                x,y,d=q.T
                t=x/4.73
                return np.stack([(4.73+h+d)*np.sin(t),13.55+y,21.75+(4.73+h+d)*np.cos(t)],axis=1)
            return f(foil3(p).warp_batch(warp))
        cut=rect(0,0,11.07,3.34)
        yield 'D01'+side,'cuff'+side,sg,cut,[(scarlet,cut),(snow,badge('bitubo',0,0,9.46,2.34,0,'Black'))],paper,collar
        def on_pad(p,h):
            if sg<0:p=reflect(p,0)
            return f(p.rotate(71.71).translate((-21.61,10.25)).extrude(.013).translate((0,0,29.12+h)))
        yield 'D04'+side,'pad'+side,sg,rect(0,0,8.41,3.07),[(redink,badge('brembo',0,0,8.08,1.99,0,'Bold',.01))],paper,on_pad
        def flat(x,y,z,t):
            def wrapper(p,h):
                if sg<0:p=reflect(p,0)
                return p.rotate(t).translate((x,y)).extrude(.013).translate((0,0,z+h))
            return wrapper
        a=[(coal,badge('CHT',-1.9,-.75,7.45,2.9,-3,'Bold',.26)),(coal,badge('SKF',4.5,1.02,4.3,1.64,-3,'Black'))]
        yield 'C01'+side,'arm'+side,sg,rect(0,0,15.35,5.36),a,paper,flat(38.11,64.04,30.5,9)
        a=[(snow,badge('KYB',0,0,10.34,2.91,0,'Black',.27).offset(.165)),(scarlet,badge('KYB',0,0,10.34,2.91,0,'Black',.27))]
        yield 'K01'+side,'tail'+side,sg,rect(0,0,11.98,3.83),a,paper,flat(29.4,128.79,30.5,-20.72)
        def binding(p,h):
            saddle=parts['G01'].geo
            band=p.extrude(31).translate((0,0,5))
            return (band^saddle.translate((0,0,h+.012)))-saddle.translate((0,0,h))
        upper=[(x,131.77+.166*max(0,61-x)+.0027*(x-58)**2) for x in np.linspace(29.2,80,35)]
        welt=sec(upper+[(x,y-.91) for x,y in upper[::-1]])
        yield 'G01','welt'+side,sg,welt,[(scarlet,welt)],[[sg,0,0],[0,1,0]],binding
        for g,px,py,w in [('A',WB,FR,10.),('B',0.,RR,16.5)]:
            radius=42.76 if g=='A' else 44.65
            def rubberwrap(p,h):
                if sg<0:p=reflect(p,0)
                def warp(q):
                    x,y,d=q.T
                    # Map tangential coordinates onto the elliptical slick sidewall.
                    r=radius-y
                    t=-2.08+x/radius
                    a=np.clip((r-40.34)/(py-40.34),.0001,.9999)**(1/1.17)
                    z=w*(1-a*a)**.445
                    return np.stack([px+r*np.cos(t),py+r*np.sin(t),z+h+d],axis=1)
                return foil3(p).warp_batch(warp)
            word=badge('PIRELLI',0,0,16.14,2.39,0,'Black',.1)
            line=rect(-.5,1.58,14.44,.38)
            a=[('#4a4846',word+line),('#bdbbb3',rect(-9.7,.04,1.21,2.45)),
               ('#726e69',rect(-11,-.27,.54,1.86)),('#484744',badge('SC',10.24,.04,2.81,1.53))]
            yield g+'01'+side,'rubber'+g+side,sg,rect(0,0,24.14,3.97),a,paper,rubberwrap
def markings():
    result={}
    for k,side,o,items in layers():
        a=k[:3]
        for i,(c,p) in enumerate(items):
            if p.is_empty():continue
            h=.087+.008*i
            if a in ['J02','J03','J04','J01','J07','K04','D11']:
                z={'J07':44.21,'K04':33.04,'D11':28.52}.get(a,skin_z(a,0))
                dy=skin_z(a,1)-skin_z(a,0)
                m=p.extrude(.014).transform([[1,0,0,0],[0,1,0,0],[0,dy,1,z+h]])
                if a.startswith('J'):
                    def wrap(q):
                        x,y,z=q.T
                        return np.stack([x,y,z+camber(x,y)],axis=1)
                    m=m.refine_to_length(1.25).warp_batch(wrap)
                if a=='D11':
                    def winglet(q):
                        x,y,z=q.T
                        return np.stack([x,y,z+guard_height(x)-28.52],axis=1)
                    m=f(m.refine_to_length(.66).warp_batch(winglet))
                if a=='K04':
                    m=m.refine_to_length(2).warp(lambda q:(q[0],q[1],q[2]-tail_taper(q[0])))
            elif a=='G02':
                panel=parts['G02'].geo
                m=(p.extrude(34).translate((0,0,8))^panel.translate((0,0,h+.03)))-panel.translate((0,0,h))
            elif a=='H07':
                m=p.extrude(.014).rotate((0,-90,0)).translate((202.64-h,0,0))
            elif a=='L03':
                m=p.extrude(.015).refine_to_length(1.2)
                m=m.warp(lambda q:(q[0],q[1],q[2]+h+(10.76**2-q[1]**2)**.5))
                m=turn(m,-30).translate((11.29,88.32,43.9))
            if side<0:m=mir(m)
            if m.is_empty():continue
            result['decal_'+k+('L' if a=='G02' and side<0 else '')+'_'+str(i)]=Piece(m,'贴花',c,HOME,R,k,False)
    for k,code,sgn,o,items,paper,wrap in itertools.chain(head_layers(),mechanical_layers()):
        for i,(color,art) in enumerate(items):
            cut=art^o
            if cut.is_empty(): continue
            line=wrap(cut,.069+.018*i)
            if sgn<0:line=mir(line)
            if line.is_empty():continue
            assert line.status()==md.Error.NoError and line.volume()>0,(k,code,i)
            result['decal_'+k+'_'+code+str(i)]=Piece(line,'贴花',color,HOME,R,k,False)
    return result
if __name__=='__main__':
    complete()
    graphics=markings()
    print('Artwork items:',len(graphics))
    drawing={**parts,**graphics}
    export_scene(WORK/'dressed.glb',drawing)
    (WORK/'paint.json').write_text(json.dumps({k:p.colour for k,p in graphics.items()}))
