from core import *
from chassis import FEET
from rear import EXHAUST
from seat import HANGER
CAN=(39,72.32,43.9)
OUT=(-cos(pi/6),.5,0)
OUTBED=(90,60,0)
def can(s):
    return s.rotate((0,90,150)).translate(CAN)
def elbows(points,r):
    circles=[M.sphere(r,quality=36).translate(v) for v in points]
    return join(*((a+b).hull() for a,b in zip(circles,circles[1:])))
def detail():
    pipe0=join(disk(141.5,31,3.68,10.24,17.9),
        peg(141.5,31,10.24,-6),elbows([(141.5,31,15),(132,31,22.8),(103,32.5,22),
           (90,35,22),(78,42,23),(68,48,25)],3.65),
           disk(68,48,4.65,23,32))
    pipe0-=disk(68,48,2.56,25,35)
    put('L01','排气中段',pipe0,grey,HOME,R,support=True)
    bends=[(68,48,40),(66.8,51.29,42.4),(63,54.33,43.9),(55,59.21,43.9),
           (50.5,64.69,43.9),(44.75,69,43.9),(39.61,71.97,43.9)]
    mid=join(disk(68,48,4.55,32.25,43.75),peg(68,48,32.25,-6),
        pipe(bends,4.56),can(disk(0,0,5.68,-8.15,-.25)),can(disk(0,0,5.04,-1,7.6)),
        bar(33,66.5,45,64.42,3.49,30.7,34.56),bar(39.15,66.21,44.68,68.74,3.54,33.1,41.45),
        *(disk(a,b,3.49,30.7,34.56) for a,b in EXHAUST),pins(EXHAUST,30.7,-6.2,2.15))
    for t in [-7.56,-3.12]:
        mid+=can(disk(0,0,6.12,t,t+1.07))
    for i in [2,3,4]:
        a,b=np.array(bends[i-1]),np.array(bends[i+1])
        t=(b-a)/np.linalg.norm(b-a)
        mid+=tube(bends[i]-.54*t,bends[i]+.54*t,4.98)
    mid-=can(disk(0,0,11.97,-.24,16.8))
    mid+=can(disk(0,0,5.04,-.61,7.6))
    put('L02','排气弯管及吊架',mid,grey,HOME,R,support=True)
    barrel=revolve([(5.1,0),(6.53,0),(9.87,3.12),(10.56,4.67),(11.38,5.44),(11.38,8.66),
        (10.76,9.04),(10.76,39.79),(11.42,40.26),(11.42,43.48),(10.86,43.91),(10.86,45.3),(5.1,45.3)])
    for t in [7.05,41.86]:
        cup=tube((10.75,0,t),(11.79,0,t),.69,1.24,32)
        barrel-=array(cup,9,10)
        rivet=tube((10.55,0,t),(11.14,0,t),.532,.46,8)
        barrel+=array(rivet,9,10)
    put('L03','铆接消声器筒身',can(barrel),alloy,OUTBED,OUT)
    # Deep bore and the angled carbon extension are one removable part.
    tip=revolve([(4,38.7),(5.04,38.7),(5.04,45.55),(10.77,45.55),(10.91,47.2),
        (10.86,58.3),(9.47,58.3),(9.24,47.51),(6.51,47.51),(5.62,54.77),(4,54.77)])
    tip-=array((tube((3.87,0,50.22),(6.72,0,50.22),.67,n=22)+
                      tube((3.87,0,52.52),(6.45,0,52.52),.67,n=22)),12)
    tip-=box(-18,-18,18,18,54.7,72).transform([[1,0,0,0],[0,1,0,0],[0,.32,1,0]])
    put('L04','斜切排气尾嘴',can(tip),black,OUTBED,OUT,support=True)
    arm=slab([(17.3,91.12),(23.48,94.93),(44.34,124.64),(60.5,120.4),(59.3,113.44),
              (31.7,97.41),(24.4,89.44)],30.78,33.76,1.64)
    arm-=slab([(30.28,100.65),(43.68,116.38),(52.44,113.83)],28,38,1.27)
    arm-=slab([(36.61,105.03),(40.12,114.17),(45.48,112.02)],30,34)
    arm+=pins(HANGER,30.78,-3.88,1.82)
    arm+=join(*(disk(x,y,3.04,30.78,34.23) for x,y in HANGER))
    arm+=disk(22.22,92.63,3.67,30.78,34.06)
    arm=drill(arm,[*HANGER,(22.22,92.63)],1.21,32.96,35,6)
    put('L07','消声器上吊架',arm,alloy,HOME,R,support=True)
    # Forged rearset, heel plate, machined peg and toe pedal.
    fx,fy=62.8,68.52
    bracket=slab([(57.93,67.1),(60.16,82.29),(66.51,90.52),(74.32,93.35),
                 (84,98.14),(98.64,90.4),(91.45,83),(79.17,73.06),(64.4,64.73)],32.15,36.07,2.76)
    bracket-=slab([(69.78,73.75),(77.26,84.21),(91.48,87.82),(88.55,83.75),(78.81,76.44)],29,40,1.23)
    bracket-=slab([(63.34,83.12),(67.52,89.2),(80.27,93.26),(74.36,86.33)],34.11,38,1.27)
    bracket-=slab([(61.78,74.3),(63.36,76.09),(67.25,74.59),(65.84,72.47)],34.75,39,.7)
    bracket-=disk(84,71,8.29,26,42)
    support=join(bracket,disk(fx,fy,4.82,32.15,36.07),disk(68,80.52,4.51,35.33,37.23),
          *(disk(x,y,3.52,26.55,37.38) for x,y in FEET),pins(FEET,26.55,-6.2,2.05))
    support=drill(support,[*FEET,(68,80.52)],1.57,36.05,39,6)
    support=sockets(support,[(fx,fy)],rad=2.2)
    pair('L05','脚踏支架',support,alloy,HOME,R,support=True)
    foot=join(disk(fx,fy,4.07,36.31,39.48),disk(fx,fy,2.77,38,52,18),
        *(disk(fx,fy,3.36,i,i+.87,16) for i in np.arange(39.87,51.8,1.86)),
         peg(fx,fy,36.31,-3.83,2.2),bar(fx,fy,70.43,66.03,2.29,36.34,39,1.49),
         bar(70.43,66.03,85.2,65.83,1.51,36.34,39.16,1.94),disk(85.2,65.83,2.36,36.35,45.73,12))
    foot-=disk(fx,fy,1.67,41.5,54,16)
    foot-=disk(85.2,65.83,1.11,43.49,46.22,6)
    pair('L06','脚踏与踏杆',foot,black,HOME,R,support=True)
