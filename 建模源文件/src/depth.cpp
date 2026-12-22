// Continuous ray clearance for two closed, oriented meshes. Projected triangles are
// packed as (x,y,z) triples in a frame whose third axis is the outward travel.
// An exit is clear if every back face of A lies ahead of every front face of B
// wherever their XY interiors overlap. Depth differences on each clipped
// polygon are affine, so testing its vertices suffices, including thin rims.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct XY {double x,y;};
struct Face {
    double lo[3],hi[3],x,y,z,sx,sy;
    XY pt[3];
    explicit Face(const double *p) {
        for(int k=0;k<3;++k){
            lo[k]=min({p[k],p[3+k],p[6+k]}); hi[k]=max({p[k],p[3+k],p[6+k]});
            pt[k]={p[3*k],p[3*k+1]};
        }
        x=p[0]; y=p[1]; z=p[2];
        const double a=p[3]-x,b=p[4]-y,c=p[5]-z,d=p[6]-x,e=p[7]-y,f=p[8]-z;
        const double den=a*e-b*d;
        sx=(c*e-b*f)/den; sy=(a*f-c*d)/den;
    }
    double depth(XY q) const {return z+(q.x-x)*sx+(q.y-y)*sy;}
};
static double cross(XY a,XY b,XY p){return (b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x);}
static double overlap(const Face &a,const Face &b){
    XY p[10],q[10]; int n=3;
    copy(a.pt,a.pt+3,p);
    for(int k=0;k<3 && n>=3;++k){
        XY l=b.pt[k],r=b.pt[(k+1)%3],v=p[n-1];
        double cv=cross(l,r,v);
        int m=0;
        for(int i=0;i<n;++i){
            XY w=p[i]; double cw=cross(l,r,w);
            if((cv>0 && cw<0)||(cv<0 && cw>0)){
                double t=cv/(cv-cw);
                q[m++]={v.x+(w.x-v.x)*t,v.y+(w.y-v.y)*t};
            }
            if(cw>=0)q[m++]=w;
            v=w; cv=cw;
        }
        n=m; copy(q,q+m,p);
    }
    if(n<3)return 0;
    double area=0,gap=0;
    for(int i=0;i<n;++i){
        if(i>=2)area+=cross(p[0],p[i-1],p[i]);
        gap=max(gap,b.depth(p[i])-a.depth(p[i]));
    }
    return abs(area)>1e-11 ? gap:0;
}
struct Tree {
    int begin,end,left=-1,right=-1;
    double lo[3],hi[3];
    Tree(const vector<Face>&faces,int l,int r):begin(l),end(r){
        for(int k=0;k<3;++k){
            lo[k]=faces[l].lo[k]; hi[k]=faces[l].hi[k];
            for(int i=l+1;i<r;++i){lo[k]=min(lo[k],faces[i].lo[k]);hi[k]=max(hi[k],faces[i].hi[k]);}
        }
    }
};
static int build(vector<Tree>&t,vector<Face>&faces,int l,int r){
    int here=int(t.size());t.emplace_back(faces,l,r);
    if(r-l>12){
        int k=(t[here].hi[1]-t[here].lo[1]>t[here].hi[0]-t[here].lo[0]);
        int m=(l+r)/2;
        nth_element(faces.begin()+l,faces.begin()+m,faces.begin()+r,[k](const Face&a,const Face&b){
            return a.lo[k]+a.hi[k]<b.lo[k]+b.hi[k];
        });
        int a=build(t,faces,l,m),b=build(t,faces,m,r);
        t[here].left=a; t[here].right=b;
    }
    return here;
}
template<typename Box>
static bool candidate(const Face&a,const Box&b,double best){
    return b.hi[2]>a.lo[2]+best && b.hi[0]>a.lo[0] && b.lo[0]<a.hi[0]
           && b.hi[1]>a.lo[1] && b.lo[1]<a.hi[1];
}
static void query(const Face&a,const vector<Tree>&tree,const vector<Face>&f,int j,double &best){
    const Tree&b=tree[j]; if(!candidate(a,b,best))return;
    if(b.left<0){
        for(int i=b.begin;i<b.end;++i)if(candidate(a,f[i],best))best=max(best,overlap(a,f[i]));
    }else{
        query(a,tree,f,b.left,best);query(a,tree,f,b.right,best);
    }
}
extern "C" double sweep(const double *a,int na,const double *b,int nb){
    if(!na||!nb)return 0;
    vector<Face> f; vector<Tree> t; f.reserve(nb);
    for(int i=0;i<nb;++i)f.emplace_back(b+9*i);
    build(t,f,0,nb);
    double best=0;
    for(int i=0;i<na;++i)query(Face(a+9*i),t,f,0,best);
    return best;
}
