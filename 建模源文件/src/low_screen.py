"""Optional low upper arch. Leaves the tabs, lower apron and side lettering unchanged."""
from nose import *
import pack
from dataclasses import replace

def low_surface(s,t):
    # Reduce the crown and rake the upper edge rearwards, fading to the original side curvature.
    width=np.clip(1-np.abs(s/.895)**2.9,0,1)**1.55
    rise=ease((t-.045)/.955)
    return canopy(s,t)-(width*rise)[...,None]*[4.05,4.96,0.]

def low_screen():
    s,t=np.meshgrid(*screen_grid())
    f=low_surface(s,t)
    direction=np.cross(low_surface(s+.0001,t)-low_surface(s-.0001,t),
                       low_surface(s,t+.0001)-low_surface(s,t-.0001))
    direction/=np.linalg.norm(direction,axis=-1,keepdims=True)
    thickness=1.55*(1-.36*ease((t-.155)/.785))
    shell=panel(f,f+direction*thickness[...,None])
    base=canopy(s,t)
    under=panel(base-[0,.62,0],base*[1,0,1]+[0,148,0])
    foot=tongue(1.37,154.83,178)^under
    foot+=tongue(1.47,155.47,160.85)
    return join(shell,foot)-box(170,191.00,240,206,-34,34)

def fit():
    g=low_screen()
    original=parts['H06']
    # Check symmetric difference over the complete tab and slot region.
    zone=box(207,148,221,161,-22,22)
    assert ((original.geo^zone)-g).volume()<1e-6 and ((g^zone)-original.geo).volume()<1e-6
    assert g.status()==md.Error.NoError and len(g.decompose())==1
    assert hit(g,parts['H01'].geo)<.0001
    gap=g.min_gap(parts['H01'].geo,.25)
    assert .068<gap<.071,gap
    parts['H06']=replace(original,geo=g,title='低弧风挡')
    return gap

if __name__=='__main__':
    nose()
    print('Minimum seat clearance in mm',fit())
    pack.parts={'H06S':parts['H06']}
    pack.KIT=WORK/'low'/'kit'
    pack.WORK=WORK/'low'/'work'
    for path in [pack.KIT/'parts',pack.KIT/'plates',pack.WORK]:path.mkdir(parents=True,exist_ok=True)
    pack.build()
