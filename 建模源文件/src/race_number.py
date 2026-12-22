from core import *
# Italic plate digits are independent printable inserts, including on the left.
# The same two strokes drive the front recesses and the smaller side numbers.
five=[(.47,17),(11.16,17),(11,13.68),(3.77,13.68),(3.7,10.58),(4.95,11.32),
      (6.28,11.65),(8.45,11.65),(9.59,11.33),(10.39,10.57),(10.88,9.29),(11,7.89),
      (10.92,4.08),(10.64,2.95),(10.05,2.15),(9.06,1.54),(7.32,1.16),
      (2.37,-.05),(1.31,-.05),(.65,.26),(.21,.93),(.05,1.95),(.04,4.13),
      (3.65,5.03),(3.68,3.55),(7.3,4.41),(7.3,8.26),(6.78,8.49),(5.2,8.15),
      (3.24,7.34),(.03,6.65)]
three=[(.09,12.22),(.09,14.03),(.31,15.17),(.84,16.03),(1.61,16.64),(2.69,16.94),
       (4.36,17),(7.3,17),(8.59,16.91),(9.69,16.54),(10.43,15.88),(10.9,14.86),
       (11,13.48),(10.99,11.05),(10.7,10.15),(10.15,9.4),(9.17,8.87),(10.13,8.56),
       (10.79,7.85),(11.12,6.68),(11.07,3.86),(10.86,2.61),(10.34,1.62),(9.39,.9),
       (8.29,.58),(6.91,.51),(3.06,.53),(1.79,.68),(.84,1.12),(.24,2.08),(0,3.32),
       (0,5.71),(3.7,5.88),(3.82,4.04),(7.27,4.04),(7.27,7.5),(3.67,7.5),
       (3.69,10.46),(7.32,10.46),(7.32,13.63),(3.85,13.63),(3.78,12.22)]
def digits(id,height,at,plate,convert,bed,pull,side=''):
    r=height/16
    holes=[]
    for j,p in enumerate([five,three]):
        def point(x,y):
            return ((x-10.75+j*11.5+.112*(y-8))*r,(y-8)*r)
        xy=[point(5,1.86),point(5,14.12)]
        radius=1.18 if side else 1.56
        thick=1.19 if side else 2
        depth=1.99 if side else 3.16
        stroke=[point((x-5.5)*.937+5+.063*(y-8.5),y*16/17) for x,y in p]
        letter=slab(stroke,at+.19,at+.19+thick,.36)
        letter+=pins(xy,at+.19,-depth,radius)
        put(id+str(j+1)+side,('前' if not side else ('右' if side=='R' else '左'))+'号码 '+str(5-2*j),
            convert(letter),navy,bed,pull)
        holes+=xy
    return plate-convert(join(*(disk(x,y,radius+.07,at-depth-1.1,at+.8,36) for x,y in holes)))
def side_numbers():
    from fairing import SLOPE,ANGLE
    for sign,side in [(1,'R'),(-1,'L')]:
        item=parts['J05'+side]
        def transform(obj):
            o=obj.translate((90.5,34.41,0)).transform([[1,0,0,0],[0,1,0,0],[0,SLOPE,1,-51*SLOPE]])
            if sign<0:
                o=mir(o.mirror(X).translate((181,0,0)))
            return o
        item.geo=digits('J1',12.8,40.87,item.geo,transform,(180-ANGLE,0,0) if sign>0 else (ANGLE,0,0),(0,0,sign),side)
