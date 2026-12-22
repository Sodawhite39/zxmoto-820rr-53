"""Outer windscreen patch interpolation error, before foot booleans, trim cuts and slicing."""
import json,sys
sys.path.insert(0,'src')
from nose import *
from low_screen import low_surface
def visible(s,t,low):
    if low:return low_surface(s,t)
    lift=np.sin(np.pi*np.clip((t-.115)/.885,0,1))**2*ease((.89-np.abs(s))/.67)
    return canopy(s,t)+lift[...,None]*[1.11,1.58,0]
def measure(u,v,low,ndiv=4):
    s,t=np.meshgrid(u,v)
    pts=visible(s,t,low)
    peak=0;loc=None;n=0
    for i in range(ndiv+1):
        for j in range(ndiv+1):
            a=i/ndiv;b=j/ndiv
            if a in [0.,1.] and b in [0.,1.]:continue
            p=pts[:-1,:-1]*(1-max(a,b))+pts[1:,1:]*min(a,b)+pts[:-1,1:]*max(0,a-b)+pts[1:,:-1]*max(0,b-a)
            x,y=np.meshgrid(u[:-1]+a*np.diff(u),v[:-1]+b*np.diff(v))
            delta=np.linalg.norm(p-visible(x,y,low),axis=-1)
            n+=delta.size
            k=np.unravel_index(delta.argmax(),delta.shape)
            if delta[k]>peak:
                peak=float(delta[k]);loc=(float(x[k]),float(y[k]))
    return dict(s_points=len(u),t_points=len(v),samples=n,max_mm=round(peak,7),location=loc)
if __name__=='__main__':
    results={}
    for k,low in [('H06',False),('H06S',True)]:
        old=measure(np.linspace(-1,1,113),np.linspace(-.36,1,69),low,8)
        after=measure(*screen_grid(),low,8)
        assert after['max_mm']<.02
        results[k]=dict(V3=old,X2D=after)
        print(k,results[k],flush=True)
    output=dict(unit="mm",target=0.02,description="对裁切及合并插脚之前的外表面，各网格单元按 8 等分取 77 个非顶点位置，比较参数曲面和实际对角线划分的分片线性插值。给出采样最大值，不包含切片、材料、机械误差，不能作为精度保证。",screens=results)
    (KIT/'核验'/'风挡曲面采样.json').write_text(json.dumps(output,ensure_ascii=False,indent=2))
