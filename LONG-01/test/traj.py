# 球の軌道: 相対速度の2乗に比例する空気抵抗＋重力。風は 0<=x<0.5 で横(+y)に15m/s
import numpy as np
RHO,CD,D,M=1.2,.47,.04,.0027
K=.5*RHO*CD*np.pi*D*D/4/M
def traj(wind=15.,g=9.81,x0=-.45,dt=2e-5,T=.2,W=None):
    # 筒の出口(x0)から出し、x=0で前向き10m/sになる初速を逆算
    v0=10.*np.exp(K*(0-x0))
    p=np.array([x0,0.,0.]);v=np.array([v0,0.,0.]);out=[]
    def a(p,v):
        w=np.zeros(3)
        if W is not None:w=W(p)
        elif 0<=p[0]<.5:w[1]=wind
        r=v-w;return -K*np.linalg.norm(r)*r-np.array([0,0,g])
    n=int(T/dt)
    for i in range(n):
        out.append(np.r_[i*dt,p,v]);a1=a(p,v);vm=v+a1*dt/2;pm=p+v*dt/2;p=p+vm*dt;v=v+a(pm,vm)*dt
    return np.array(out)
def at(tr,x,c):return np.interp(x,tr[:,1],tr[:,c])
if __name__=='__main__':
    for g in(0,9.81):
        a=traj(g=g);b=traj(0,g=g)
        print(g,'横ずれ mm',(at(a,1,2)-at(a,0,2))*1000,'落下',at(a,1,3)*1000,'風なし落下',at(b,1,3)*1000,'t0,t1',at(a,0,0),at(a,1,0))
