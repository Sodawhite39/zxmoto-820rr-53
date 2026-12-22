"""Optional gauge cut directly from the two finished parts. Use in an empty trial folder."""
from nose import nose
from core import *
import pack
def sample():
    nose()
    # Cut matching pieces. A clipped corner on both pieces indicates orientation.
    def strip(y0,y1):
        return slab([(209.8,-21.58),(219.8,-21.58),(219.8,19.22),(217.44,21.58),(209.8,21.58)],
                    y0,y1).rotate((-90,0,0))
    low,top=152.14,160.98
    lower=(parts['H01'].geo^strip(low,top)).simplify(0.00001)
    upper=(parts['H06'].geo^strip(154.53,162.03))+strip(161.85,164.15)
    assert hit(lower,parts['H06'].geo)<1e-5
    segment=strip(154.6,160.97)
    assert ((parts['H06'].geo^segment)-upper).volume()<1e-5
    assert ((upper^segment)-parts['H06'].geo).volume()<1e-5
    assert len(upper.decompose())==1 and len(lower.decompose())==1
    assert hit(lower,upper)==0
    gap=lower.min_gap(upper,.15)
    assert .068<gap<.071,gap
    for e in np.arange(0,6.31,.1):
        assert hit(lower,upper.translate((0,e,0)))<.0001
    print('Fit check, minimum distance mm:',gap)
    pack.parts={
        'V01':Piece(lower,'风挡插座截段',grey,(90,0,0),DOWN,'V',True),
        'V02':Piece(upper,'风挡插脚截段',grey,(90,0,0),UP,'V',True)}
    pack.WORK=WORK/'gauge'/'work'
    pack.KIT=WORK/'gauge'
    for path in (pack.WORK,pack.KIT/'parts',pack.KIT/'plates'):path.mkdir(parents=True,exist_ok=True)
    pack.build()
if __name__=='__main__':sample()
