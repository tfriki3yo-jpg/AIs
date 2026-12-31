# 簡易3次元流体計算(非圧縮, 格子5mm, 数値粘性による粗い渦の計算) + 煙の粒子
import numpy as np,scipy.fft as sf,time,sys
from numba import njit,prange,set_num_threads
from traj import traj
set_num_threads(4)
h=.005;O=np.array([-.10,-.25,-.27]);N=(180,180,100)   # z は球の発射高さを0とする
nx,ny,nz=N;dt=2.5e-4;U=15.
X=O[0]+(np.arange(nx)+.5)*h;Y=O[1]+(np.arange(ny)+.5)*h;Z=O[2]+(np.arange(nz)+.5)*h
def edge(a,lo,hi,s=.006):return .5*(np.tanh((a-lo)/s)-np.tanh((a-hi)/s))
prof=(U*edge(X,0,.5)[:,None]*edge(Z,-.17,.13)[None,:]).astype(np.float32)
kx=2*np.pi*sf.fftfreq(nx,h);ky=2*np.pi*sf.fftfreq(ny,h);kz=2*np.pi*sf.rfftfreq(nz,h)
KX,KY,KZ=[a.astype(np.float32) for a in np.meshgrid(kx,ky,kz,indexing='ij')]
K2=KX**2+KY**2+KZ**2;K2[0,0,0]=1
@njit(fastmath=True)
def samp(f,x,y,z):
    nx,ny,nz=f.shape
    i=int(np.floor(x));j=int(np.floor(y));k=int(np.floor(z));a=x-i;b=y-j;c=z-k
    i%=nx;j%=ny;k%=nz;I=(i+1)%nx;J=(j+1)%ny;L=(k+1)%nz
    return ((f[i,j,k]*(1-a)+f[I,j,k]*a)*(1-b)+(f[i,J,k]*(1-a)+f[I,J,k]*a)*b)*(1-c)+((f[i,j,L]*(1-a)+f[I,j,L]*a)*(1-b)+(f[i,J,L]*(1-a)+f[I,J,L]*a)*b)*c
@njit(parallel=True,fastmath=True)
def adv(f,u,v,w,s,out):
    nx,ny,nz=f.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                a=i-.5*s*u[i,j,k];b=j-.5*s*v[i,j,k];c=k-.5*s*w[i,j,k]
                out[i,j,k]=samp(f,i-s*samp(u,a,b,c),j-s*samp(v,a,b,c),k-s*samp(w,a,b,c))
@njit(parallel=True,fastmath=True)
def corr(f,f1,f2,u,v,w,s,out):
    nx,ny,nz=f.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x=int(np.floor(i-s*u[i,j,k]));y=int(np.floor(j-s*v[i,j,k]));z=int(np.floor(k-s*w[i,j,k]))
                lo=1e9;hi=-1e9
                for a in(0,1):
                    for b in(0,1):
                        for c in(0,1):
                            q=f[(x+a)%nx,(y+b)%ny,(z+c)%nz];lo=min(lo,q);hi=max(hi,q)
                out[i,j,k]=min(hi,max(lo,f1[i,j,k]+.5*(f[i,j,k]-f2[i,j,k])))
@njit(parallel=True,fastmath=True)
def move(P,n,u,v,w,h,O,dt,bx,by,bz,R):
    for q in prange(n):
        x=(P[q,0]-O[0])/h-.5;y=(P[q,1]-O[1])/h-.5;z=(P[q,2]-O[2])/h-.5;s=dt/h
        a=x+.5*s*samp(u,x,y,z);b=y+.5*s*samp(v,x,y,z);c=z+.5*s*samp(w,x,y,z)
        P[q,0]+=dt*samp(u,a,b,c);P[q,1]+=dt*samp(v,a,b,c);P[q,2]+=dt*samp(w,a,b,c)
        dx=P[q,0]-bx;dy=P[q,1]-by;dz=P[q,2]-bz;r=np.sqrt(dx*dx+dy*dy+dz*dz)
        if r<R and r>1e-6:
            P[q,0]=bx+dx*R/r;P[q,1]=by+dy*R/r;P[q,2]=bz+dz*R/r
def project(V):
    F=[sf.rfftn(a,workers=4) for a in V]
    d=(KX*F[0]+KY*F[1]+KZ*F[2])/K2
    return [sf.irfftn(f-k*d,s=N,workers=4).astype(np.float32) for f,k in zip(F,(KX,KY,KZ))]
rng=np.random.default_rng(1)
# 入口の乱れ(約3%)
def noise():
    n=rng.standard_normal((3,nx,nz)).astype(np.float32)
    f=sf.rfft2(n,axes=(1,2));kk=np.hypot(kx[:,None],kz[None,:]);n=sf.irfft2(f*np.exp(-(kk*.012)**2),s=(nx,nz),axes=(1,2));return (n/n.std()).astype(np.float32)
SP=float(sys.argv[1]) if len(sys.argv)>1 else .12
tr=traj();TT=.165
V=[np.zeros(N,np.float32) for _ in range(3)];V[1][:]=prof[:,None,:]*np.exp(-Y/.5)[None,:,None].clip(0,1)
V=project(V);nb=6;na=noise();nn=noise()
fr=np.zeros(ny,np.float32);fr[:nb]=1;fr[-14:]=np.linspace(0,1,14);sp=np.zeros(ny);sp[-14:]=1
P=np.zeros((9_000_000,3));C=np.zeros(9_000_000,np.uint8);np_=0
# 煙の筋: 吹き出し口の後ろに並べた細い出口
px=np.linspace(.025,.475,16);pz=np.array([-.135,-.09,-.045,0,.045,.09])
steps=int((SP+TT)/dt);t0=time.time();log=[];fi=0
tmp=[np.empty(N,np.float32) for _ in range(3)]
for n in range(steps):
    t=n*dt-SP;s=dt/h
    new=[]
    neg=[-a for a in V]
    for f in V:
        a,b,c=[np.empty(N,np.float32) for _ in range(3)]
        adv(f,*V,s,a);adv(a,*neg,s,b);corr(f,a,b,*V,s,c);new.append(c)
    V=new
    if n%12==0:na=nn;nn=noise()
    q=(n%12)/12;pn=(na*(1-q)+nn*q)
    m=(prof/U)[:,None,:];F=fr[None,:,None]
    tgt=[.45*pn[0][:,None,:]*m,(prof+.45*pn[1]*prof/U)[:,None,:],.45*pn[2][:,None,:]*m]
    for c in range(3):V[c]=V[c]*(1-F)+tgt[c]*F
    b=np.array([9.,9,9]);bv=None
    if t>=0:
        r=[np.interp(t,tr[:,0],tr[:,i]) for i in range(1,7)];b=np.array(r[:3]);bv=r[3:]
        d=np.sqrt((X-b[0])[:,None,None]**2+(Y-b[1])[None,:,None]**2+(Z-b[2])[None,None,:]**2)
        chi=np.clip((.02-d)/h+.5,0,1).astype(np.float32)
        for c in range(3):V[c]=V[c]*(1-chi)+chi*bv[c]
        # 球の周り(半径4〜6cm)の風を記録
        sh=(d>.035)&(d<.06)
        log.append([t,*b,*( [float(a[sh].mean()) for a in V] if sh.any() else [0,0,0])])
    V=[a.astype(np.float32) for a in V];V=project(V)
    # 粒子
    k=60
    gx,gz=np.meshgrid(px,pz,indexing='ij');cnt=gx.size*k
    if t>-.075 and np_+cnt<len(P):
        a=rng.normal(0,.0016,(cnt,2));P[np_:np_+cnt,0]=np.repeat(gx.ravel(),k)+a[:,0];P[np_:np_+cnt,2]=np.repeat(gz.ravel(),k)+a[:,1]
        P[np_:np_+cnt,1]=O[1]+.012+rng.random(cnt)*dt*U;np_+=cnt
    if np_:
        move(P,np_,*V,h,O,dt,b[0],b[1],b[2],.0205)
        if n%20==0:
            keep=(P[:np_,1]<.60)&(np.abs(P[:np_,0]-.35)<.44)&(np.abs(P[:np_,2]+.02)<.245);z=P[:np_][keep];np_=len(z);P[:np_]=z
    if t>=-1e-9 and n%2==0:   # 0.5ミリ秒ごとに保存
        np.save(f'vdb/p{fi:04d}.npy',P[:np_].astype(np.float32));fi+=1
    if n%40==0:print(n,steps,f't={t:.4f} max={max(abs(a).max() for a in V):.1f} 中心の風(y=0)={V[1][70,50,54]:.1f} 粒子{np_} {time.time()-t0:.0f}s',flush=True)
np.save('wind_log.npy',np.array(log));print('done',fi)
