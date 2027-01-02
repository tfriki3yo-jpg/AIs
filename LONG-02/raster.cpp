// Deterministic orthographic rasterizer for Three.js BufferGeometry.
// Matrices are column-major. Larger z faces the viewer.
#include <algorithm>
#include <vector>
#include <cmath>
#include <cstdint>
using namespace std;
struct V {float x,y,z,r,g,b;};
static vector<float> depth;
static vector<V> verts;
static int W,H;
static uint32_t *rgba;
extern "C" void clearFrame(int w,int h,uint32_t *dst){
    W=w;H=h;rgba=dst;depth.assign(W*H,-1e7f);fill(dst,dst+W*H,0);
}
inline float sat(float f){return min(1.f,max(f,0.f));}
inline unsigned chan(float f){return min(255u,(unsigned)max(f,0.f));}
extern "C" void surface(float *xyz,float *norm,int count,unsigned *idx,int size,double *m,double *n,int c){
    float r=(c>>16)&255,g=(c>>8)&255,b=c&255;
    float scale=W/12.8f;
    verts.resize(count);
    for(int i=0;i<count;i++,xyz+=3,norm+=3){
        auto P=[&](int j){return float(xyz[0]*m[j]+xyz[1]*m[4+j]+xyz[2]*m[8+j]+m[12+j]);};
        auto N=[&](int j){return float(norm[0]*n[j]+norm[1]*n[3+j]+norm[2]*n[6+j]);};
        float x=N(0),y=N(1),z=N(2),s=1/sqrtf(x*x+y*y+z*z+1e-12f);
        x*=s;y*=s;z*=s;
        float light=sat(-.48f*x+.70f*y+.53f*z+.12f);
        float rim=sat(.80f*x+.36f*y-.50f*z+.1f);
        float hi=sat(-.32f*x+.4f*y+.86f*z);
        hi*=hi;hi*=hi;hi*=hi;hi*=hi;hi*=hi;
        float f=.62f+.42f*light+.085f*y,k=hi*30;
        verts[i]={W*.5f+P(0)*scale,3.32f*scale-P(1)*scale,P(2),
            r*f+k+6+rim*19,g*(.07f+f*.92f)+k+4+rim*95,b*(.22f+f*.79f)+k+9+rim*105};
    }
    for(int i=0;i<size;i+=3){
        const V &a=verts[idx?idx[i]:i],&v=verts[idx?idx[i+1]:i+1],&w=verts[idx?idx[i+2]:i+2];
        float dx=v.x-a.x,dy=v.y-a.y,ex=w.x-a.x,ey=w.y-a.y,det=dx*ey-dy*ex;
        if(det>-.00001f)continue;
        int l=max(0,int(min({a.x,v.x,w.x}))),h=min(W-1,int(max({a.x,v.x,w.x})));
        int top=max(0,int(min({a.y,v.y,w.y}))),bot=min(H-1,int(max({a.y,v.y,w.y})));
        float du=ey/det,dv=-dy/det;
        for(int y=top;y<=bot;y++){
            float u=(l+.5f-a.x)*du-(y+.5f-a.y)*ex/det,q=(l+.5f-a.x)*dv+(y+.5f-a.y)*dx/det;
            for(int x=l;x<=h;x++,u+=du,q+=dv){
                if(u<-.00001f||q<-.00001f||u+q>1.00001f)continue;
                int j=y*W+x;
                #define L(f) a.f+u*(v.f-a.f)+q*(w.f-a.f)
                float z=L(z);if(z<depth[j])continue;
                depth[j]=z;
                rgba[j]=chan(L(r))|(chan(L(g))<<8)|(chan(L(b))<<16)|0xff000000;
            }
        }
    }
}
