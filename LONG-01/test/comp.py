# 煙を光の散乱として描き、背景・球と重ねる(すべて明るさの実数のまま計算し、最後に現像)
import numpy as np,OpenEXR,sys,os,glob,time
import PyOpenColorIO as oc
from numba import njit,prange
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
from traj import traj
L='/tmp/claude-0/s/109520994677/scratchpad/lab/';H=1.25
import bpy;bpy.utils.expose_bundled_modules()
from splat import splat,N,h,O
CAMS={'mid':((1.78,.46,1.50),(.35,.10,1.185),42),'near':((.86,.60,1.42),(.24,.035,1.222),50),'wide':((4.3,3.1,1.62),(-3.2,-.9,2.35),23)}
cfg=oc.Config.CreateFromFile(glob.glob(L+'../bl/lib/python3.11/site-packages/bpy/4.5/datafiles/colormanagement/config.ocio')[0])
lt=oc.LookTransform();dv=oc.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX');dv.setLooksBypass(True)
g=oc.GroupTransform();lk=oc.LookTransform();lk.setSrc('Linear Rec.709');lk.setDst('Linear Rec.709');lk.setLooks('AgX - Medium High Contrast')
try:
    lv=oc.LegacyViewingPipeline();lv.setDisplayViewTransform(dv);lv.setLooksOverrideEnabled(True);lv.setLooksOverride('AgX - Medium High Contrast');cpu=lv.getProcessor(cfg).getDefaultCPUProcessor()
except Exception as e:print('look',e);cpu=cfg.getProcessor(dv).getDefaultCPUProcessor()
def develop(a):
    b=np.ascontiguousarray(a,np.float32).copy();cpu.applyRGB(b);return b
def exr(f):
    c=OpenEXR.File(f,separate_channels=True).parts[0].channels;d={k:v.pixels for k,v in c.items()}
    k=[x for x in d if x.endswith('Combined.R')][0][:-1]
    rgb=np.stack([d[k+x] for x in'RGB'],-1).astype(np.float32);A=d.get(k+'A');z=[d[x] for x in d if 'Depth' in x]
    return rgb,A,(z[0].astype(np.float32) if z else None)
def camera(p,t,lens):
    p=np.array(p,float);f=np.array(t,float)-p;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);return p,f,r,np.cross(r,f),lens/36*2
KEY=np.array([-2.6,2.6,3.2-H]);SIG=.5;SHEET=(-.032,.042)
@njit(parallel=True,fastmath=True)
def shade(G,h,o,key,sig,q):
    # 主光が煙の中を通るあいだの弱まり(4分の1の細かさ)
    n0,n1,n2=[s//q for s in G.shape];S=np.ones((n0,n1,n2),np.float32)
    for i in prange(n0):
        for j in range(n1):
            for k in range(n2):
                x=(i+.5)*q;y=(j+.5)*q;z=(k+.5)*q;dx=(key[0]-o[0])/h-x;dy=(key[1]-o[1])/h-y;dz=(key[2]-o[2])/h-z;r=(dx*dx+dy*dy+dz*dz)**.5;dx/=r;dy/=r;dz/=r;t=0.
                st=4.
                for m in range(160):
                    x+=dx*st;y+=dy*st;z+=dz*st;I=int(x);J=int(y);K=int(z)
                    if I<0 or J<0 or K<0 or I>=G.shape[0] or J>=G.shape[1] or K>=G.shape[2]:break
                    t+=G[I,J,K]
                S[i,j,k]=np.exp(-t*sig*st*h)
    return S
@njit(parallel=True,fastmath=True)
def march(G,S,q,h,o,cp,f,r,u,fl,W,Hh,Z,zb,sig,x0,x1,y0,y1,ks,ba):
    # 出力: 手前側(球まで)と奥側の [明るさ(主光), 明るさ(環境), 透け具合]
    F=np.zeros((Hh,W,3),np.float32);B=np.zeros((Hh,W,3),np.float32);F[:,:,2]=1;B[:,:,2]=1
    n0,n1,n2=G.shape
    for j in prange(y0,y1):
        for i in range(x0,x1):
            a=((i+.5)/W*2-1)/fl;b=-((j+.5)/Hh*2-1)*Hh/W/fl
            d0=f[0]+a*r[0]+b*u[0];d1=f[1]+a*r[1]+b*u[1];d2=f[2]+a*r[2]+b*u[2];ln=(d0*d0+d1*d1+d2*d2)**.5
            tn=0.;tf=Z[j,i]   # tは光軸方向の奥行き
            for c in range(3):
                dd=(d0,d1,d2)[c];pp=cp[c]-o[c]
                if abs(dd)<1e-9:continue
                t1=-pp/dd;t2=((n0,n1,n2)[c]*h-pp)/dd
                if t1>t2:t1,t2=t2,t1
                tn=max(tn,t1);tf=min(tf,t2)
            if tn>=tf:continue
            st=h*1.1/ln;t=tn+.5*st;T=1.;La=0.;Lb=0.;split=False
            while t<tf:
                if not split and t>=zb:
                    F[j,i,0]=La;F[j,i,1]=Lb;F[j,i,2]=T;T=1.;La=0.;Lb=0.;split=True
                x=(cp[0]+t*d0-o[0])/h-.5;y=(cp[1]+t*d1-o[1])/h-.5;z=(cp[2]+t*d2-o[2])/h-.5
                I=int(x);J=int(y);K=int(z)
                if I>=0 and J>=0 and K>=0 and I<n0-1 and J<n1-1 and K<n2-1:
                    p=x-I;s=y-J;w=z-K
                    g=((G[I,J,K]*(1-p)+G[I+1,J,K]*p)*(1-s)+(G[I,J+1,K]*(1-p)+G[I+1,J+1,K]*p)*s)*(1-w)+((G[I,J,K+1]*(1-p)+G[I+1,J,K+1]*p)*(1-s)+(G[I,J+1,K+1]*(1-p)+G[I+1,J+1,K+1]*p)*s)*w
                    if g>.02:
                        e=1-np.exp(-g*sig*st*ln);La+=T*e*S[min(I//q,S.shape[0]-1),min(J//q,S.shape[1]-1),min(K//q,S.shape[2]-1)];Lb+=T*e;T*=1-e
                t+=st
            if split:B[j,i,0]=La;B[j,i,1]=Lb;B[j,i,2]=T
            else:F[j,i,0]=La;F[j,i,1]=Lb;F[j,i,2]=T
    return F,B
tr=traj()
def pos(t):return np.array([np.interp(t,tr[:,0],tr[:,k]) for k in(1,2,3)])
_c={}
def smoke(i):
    if _c.get('i')!=i:
        P=np.load(L+f'vdb/p{i:04d}.npy');G=np.zeros(N,np.float32);splat(P,G,h,*O);G=np.maximum(gaussian_filter(G,.7,truncate=2)*11.-3,0);zz=O[2]+(np.arange(N[2])+.5)*h;G*=(.05+.95*np.exp(-((zz-SHEET[0])/SHEET[1])**4)).astype(np.float32)[None,None,:];_c.update(i=i,G=G,S=shade(G,h,O.astype(float),KEY,SIG,4))
    return _c['G'],_c['S']
def HG(f,l,g=.45):
    c=-np.dot(f,l)*-1;return (1-g*g)/(4*np.pi*(1+g*g-2*g*c)**1.5)
def frame(n,i,plate,z,ballf,kcol=(2.1,1.62,1.15),gain=2.6,cm=None):
    Hh,W=z.shape;p,f,r,u,fl=camera(*(cm or CAMS[n]));cp=p-np.array([0,0,H])
    G,S=smoke(i);b=pos(i*5e-4);zb=float(np.dot(b-cp,f)) if ballf else 1e9
    # 主光は奥から手前へ: 前方散乱で明るい
    ld=np.array([.25,.1,-.03])-KEY;ld/=np.linalg.norm(ld);cosv=np.dot(ld,-f);ph=(1-.2)/(4*np.pi*(1.2-2*.447*cosv)**1.5)
    A=np.array(kcol)*ph*gain;E=np.array([.16,.19,.22])*gain*.9
    F,B=march(G,S,4,h,O.astype(float),cp,f,r,u,fl,W,Hh,z,zb,SIG,0,W,0,Hh,1.,1.)
    c=plate*B[...,2:]+B[...,:1]*A+B[...,1:2]*E
    if ballf and os.path.exists(ballf):
        rgb,a,_=exr(ballf);a=np.clip(a,0,1)[...,None];c=c*(1-a)+rgb
    return (c*F[...,2:]+F[...,:1]*A+F[...,1:2]*E).astype(np.float32)
def crop(a,s,cx=.5,cy=.5,W=1920):
    # なめらかなズーム(光学ズームと同じ)
    from scipy.ndimage import map_coordinates
    Hh,Ww=a.shape[:2];w=Ww/s;hh=Hh/s;x0=(Ww-w)*cx;y0=(Hh-hh)*cy;import cv2
    M=np.float32([[W/w,0,-x0*W/w],[0,W/w,-y0*W/w]]);return cv2.warpAffine(a,M,(W,W*9//16),flags=cv2.INTER_AREA if w>W*1.5 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def finish(lin,seed=0):
    # レンズのにじみ、周辺減光、フィルムの粒
    import cv2
    k=lin.shape[1]/1920;br=np.maximum(lin-1.2,0);gl=cv2.GaussianBlur(br,(0,0),14*k)*.5+cv2.GaussianBlur(br,(0,0),50*k)*.3;x=lin+gl*.22
    yy,xx=np.mgrid[-1:1:x.shape[0]*1j,-1:1:x.shape[1]*1j];x=x*(1-.22*(xx**2+.6*yy**2))[...,None].astype(np.float32)
    d=develop(x);rng=np.random.default_rng(seed);d=d+rng.normal(0,.008,d.shape[:2])[...,None];return (np.clip(d,0,1)*255+.5).astype(np.uint8)
