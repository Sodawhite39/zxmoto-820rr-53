"""Physical part placements for exploded views and assembly pages. Internal dimensions are mm."""
from livery import *
from front import V,U

def vec(*pairs):
    return tuple(float(t) for t in sum(np.array(d)*k for k,d in pairs))
def side(n):
    return -1 if n.endswith('L') or n in ['E11','C06'] else 1
def slide(n,mm):
    return vec((mm,parts[n].remove))
def mechanical_spread(n):
    tag=n[:3];g=n[0];s=side(n)
    if g in 'AB':
        t=int(tag[1:])
        return ({'A':196,'B':-175}[g],0 if t!=12 else 33,{1:33*s,2:107*s,3:166*s,4:204*s,11:268,12:-216}[t])
    if g=='C':
        return (-56,{'C02':-35,'C03':4,'C04':75,'C05':18,'C07':63,'C12':30}.get(n,0),{'C01R':32,'C01L':-53,'C06':-24,'C05':62,'C11':127,'C12':-74}.get(n,0))
    if g=='D':
        rise={'D02':23,'D06':47,'D03':70,'D07':91,'D10':106,'D08':175,'D09':61}.get(tag,0)
        outward={'D01':20,'D02':20,'D03':20,'D04':51,'D11':49,'D10':37}.get(tag,0)
        return vec((118,X),(25,UP),(rise,V),(outward*s,R),(28 if tag=='D09' else 0,U))
    if g=='E':
        return (0,25 if n[-1]=='2' and len(n)==3 else 10,(54*s if tag=='E02' else 0) if n.startswith('E0') else ((-82 if n=='E11' else 82) if n.endswith('1') else (75 if n=='E12' else -75)))
    if g=='F':
        return ({'F04':38,'F05':20}.get(tag,0),{'F02':-116,'F04':-61,'F05':-98}.get(tag,-75),52*s if tag=='F03' else 0)
    if g=='S':
        return (-133,-125 if n!='S12' else -101,{'S01R':32,'S01L':-32,'S03R':67,'S03L':-67,'S11':77,'S12':-59}.get(n,0))
    if g=='K':
        return (-114,167 if tag=='K03' else 120,{'K01':27,'K04':64}.get(tag,0)*s)
    if g=='G':
        return (-56 if n=='G01' else -27,{'G01':148,'G03':161}.get(tag,122),38*s if tag=='G04' else 0)
    if g=='H':
        return ({'H03':225,'H07':102,'H02':182,'H21':218,'H22':218,'H09':211,'H08':184,'H04':168}.get(tag,146),
            {'H06':231,'H02':204,'H21':232,'H22':232,'H05':137,'H09':163,'H08':196}.get(tag,177),
            {'H04':29,'H05':30,'H09':54,'H08':42}.get(tag,0)*s)
    if g=='J':
        return ({'J11':-6*s,'J12':4*s,'J05':-4,'J06':-10}.get(tag,0),{'J06':-188,'J07':75,'J02':51,'J03':19,'J04':-7,'J05':-26,'J11':-34,'J12':-34}.get(tag,-2),{'J06':0,'J01':149,'J07':296,'J02':237,'J03':238,'J04':240,'J05':239,'J11':284,'J12':284}.get(tag,0)*s)
    if g=='L':
        return ({'L01':-40,'L02':-72,'L03':-97,'L04':-120,'L07':-85}.get(tag,-36),{'L01':-89,'L02':-67,'L03':-53,'L04':-39,'L07':26}.get(tag,43),{'L01':107,'L02':129,'L03':129,'L04':129,'L07':109,'L05':137,'L06':154}[tag]*s)
    raise KeyError(n)

def offset(n):
    # Keep the hierarchy legible from the overall camera by spacing the modules in its view plane.
    a=mechanical_spread(n)
    g=n[0]
    dx,dy={'A':(134,-14),'B':(-100,8),'C':(-82,-17),'D':(45,-9),'E':(0,0),
        'F':(23,29),'S':(-144,105),'K':(-113,-28),'G':(-103,-4),'J':(0,0),'H':(148,-8),'L':(-81,39)}[g]
    if g=='J' and n!='J06':
        dx,dy=((-65,110) if n.endswith('R') else (-62,-125))
        if n.startswith('J01'):dx+=19 if n.endswith('R') else -20
    if n=='J06':dx,dy=84,65
    if n=='L01':dx,dy=-88,173
    if n.startswith('L05') or n.startswith('L06'):
        dx,dy=((-150,-95) if n.endswith('R') else (-205,-9))
    if n.startswith('D04'):dx+=30
    if n.startswith('G04L'):dx+=18;dy-=7
    return vec((1,a),(dx,(.93,0,-.55)),(dy,(.23,-.97,.39)))

def pics():
    imgs={}
    def ids(groups):
        return [n for n in parts if n[0] in groups]
    def both(tag):
        return [tag+'R',tag+'L']
    def add(name,focal,positions,view,context=(),ratio=1.7):
        c=list(dict.fromkeys([*focal,*context]))
        imgs[name]=dict(offsets={n:positions.get(n,HOME) for n in c},focal=focal,camera=view,aspect=ratio)
    def move(spec):
        return {n:slide(n,v) for m,v in spec.items() for n in (both(m[:-1]) if m.endswith('*') else [m])}
    add('exploded',list(parts),{n:offset(n) for n in parts},(.59,.54,1),ratio=1.64)
    add('frame',['E01','F01',*both('E02')],{**move({'E02*':47}),'F01':(0,-35,0)},(.68,.42,1))
    add('fasteners',[n for n in ids('E') if n[1]!='0'],dict(**move({'E11':80,'E21':80,'E31':80,'E41':80}),
        E12=(0,20,32),E22=(0,21,-40),E32=(0,17,-42),E42=(0,17,-42)),(.95,.65,1),['E01','F01',*both('E02')])
    add('motor',['F03R','F03L','F02','F05','F04'],move({'F02':24,'F03*':39,'F05':35,'F04':30}),(.83,.50,1),['F01'])
    for k in 'BA':
        names=[n for n in ids(k) if n[1]=='0']
        add('wheel'+k,names,{n:slide(n,{'1':20,'2':80,'3':117,'4':147}[n[2]]) for n in names},(1,.22,.50),ratio=2.04)
    add('shock',['C03','C04','C02','C01R'],{'C03':(-45,6,0),'C04':(-45,54,0),'C02':(-45,-15,0),'C01R':(0,0,47)},(-.86,.37,1),['E01'])
    add('chain',['C06','C01L','C11','C12','B11','B12','C05','C07'],{'C06':(0,0,-32),'C01L':(0,0,-66),
        'C11':(0,0,82),'C12':(0,24,-89),'B11':(0,0,82),'B12':(0,24,-89),'C05':(-62,-3,37),'C07':(0,56,0)},(-.83,.56,-1),
        [n for n in ids('B') if n[1]=='0']+['C01R','C02','C03','C04'])
    fork=['D05',*both('D01'),*both('D02'),'D06',*both('D03'),'D07',*both('D10')]
    off=move({'D01*':29,'D02*':39,'D06':69,'D03*':91,'D07':112,'D10*':57})
    for n in both('D10'):off[n]=vec((1,off[n]),(123,V))
    add('fork',fork,off,(.69,.66,1),ratio=1.37)
    add('axle',['A11','A12','D04R','D04L','D11R','D11L'],{'A11':(0,0,78),'A12':(0,24,-27),**move({'D04*':35,'D11*':36})},
        (-.97,.45,1),[n for n in ids('A') if n[1]=='0']+['D01R','D01L','D05','D02R','D02L'])
    add('steering',['D08','D09'],move({'D08':59,'D09':46}),(.75,.34,1),fork+['E01'])
    add('stand',ids('S'),move({'S01*':34,'S03*':64,'S11':99})|{'S12':(0,23,-54)},(.81,.57,1))
    add('seat',ids('K')+['G01'],move({'K01*':30,'K04*':60,'K03':40,'G01':26}),(-.68,.34,1))
    add('tank',['G02','G03','G04R','G04L'],move({'G03':29,'G04*':50}),(.69,.51,1))
    head=dict(H01=(0,0,0),H06=(-10,24,63),H07=(-51,14,105),H03=(47,-18,0),
              H02=(45,63,-56),H21=(81,74,-98),H22=(81,74,-98))
    for ss,factor in [('R',1),('L',-1)]:
        for tag,x,y,z in [('H04',24,1,39),('H08',36,16,45),('H09',68,4,78),('H05',2,-39,24)]:
            head[tag+ss]=(x,y,z*factor)
    add('nose',ids('H'),head,(1.52,.53,.002),ratio=1.48)
    # The small head diagrams show the actual insertion directions.
    add('eyes',['H04R','H08R','H09R'],
        {'H04R':(23,0,0),'H09R':(46,0,0),'H08R':(36,6,0)},(.65,.39,1),['H01','H03'],ratio=1.38)
    add('crest',['H02','H21','H22','H06'],move({'H06':49,'H02':32,'H21':58,'H22':58}),
        (.81,.45,1),['H01','H03',*both('H04'),*both('H08'),*both('H09')],ratio=1.31)
    add('inner',['L01','J06','J01L','J01R'],move({'J06':55,'L01':35,'J01*':83}),(.72,-.30,1),
        ids('EF')+['H01','H03','H06','H02','H21','H22'])
    for ss,factor in [('R',1),('L',-1)]:
        ns=[t+ss for t in ('J02','J07','J03','J04','J05','J11','J12')]
        pos={n:(0,{'J02':47,'J07':76,'J04':-35,'J05':-35,'J11':-35,'J12':-35}.get(n[:3],0),factor*{'J02':60,'J07':104,'J11':109,'J12':109}.get(n[:3],73)) for n in ns}
        add('skin'+ss,ns,pos,(-.77,.34,factor),['J01'+ss],ratio=1.32)
    add('pipe',ids('L')[1:],{'L07':(0,28,21),'L02':(0,0,40),'L03':(-26,15,40),'L04':(-44,25.4,40),
               **move({'L05*':34,'L06*':72})},(-.77,.57,1),['L01','C01R','E02R','E02L'])
    add('bare',ids('ABCDEFS'),{},(.59,.36,1),ratio=1.86)
    add('body',ids('ABCDEFGHSK')+['J06','J01R','J01L','L01'],{},(.59,.36,1),ratio=1.86)
    add('barekit',list(parts),{},(.59,.33,1),ratio=1.68)
    return imgs

if __name__=='__main__':
    complete()
    p=pics()
    offsets=p['exploded']['offsets']
    errors=[]
    for key,image in p.items():
        q={n:parts[n].geo.translate(tuple(x)) for n,x in image['offsets'].items()}
        for (i,a),(j,b) in itertools.combinations(q.items(),2):
            if hit(a,b)>.0001:errors.append((key,i,j))
    print('View overlaps:',errors)
    print('Missing from steps',set(parts)-set(n for k,v in p.items() if k not in ['exploded','bare','body','barekit'] for n in v['focal']))
    (WORK/'diagrams').mkdir(exist_ok=True)
    (WORK/'views.json').write_text(json.dumps(p,indent=1))
    if not any(o[0]=='exploded' for o in errors):
        dec=markings()
        offsets.update({n:offsets[a.group] for n,a in dec.items()})
        export_scene(WORK/'exploded.glb',{**parts,**dec},offsets)
