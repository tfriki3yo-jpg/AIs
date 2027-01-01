import numpy as np
rho=1.2;Cd=.47;D=.04;A=np.pi*D*D/4
def run(m,wind=15,L=.5,cpl=True,g=0,v0=10,dt=1e-6,X=1.0):
    x=y=0.;u=v0;v=0.;k=.5*rho*Cd*A/m;t=0
    while x<X and t<2:
        w=wind if x<L else 0
        def f(u,v):
            a,b=u,v-w;s=np.hypot(a,b) if cpl else None
            return (-k*s*a,-k*s*b-g) if cpl else (0.,-k*abs(b)*b-g)
        a1=f(u,v);um=u+a1[0]*dt/2;vm=v+a1[1]*dt/2;a=f(um,vm);x+=um*dt;y+=vm*dt;u+=a[0]*dt;v+=a[1]*dt;t+=dt
    return y*1000,t,u,v
for m in(.0027,.027):
    for n,c,g in(('相対速度で計算',True,0),('横だけ別々に計算',False,0),('重力あり(風は上向き)',True,9.81)):
        print(f'{m*1000:.1f}g {n}: %.2fmm t=%.4fs 前%.2f 横%.2f m/s'%run(m,cpl=c,g=g,dt=5e-6))
    print('  風なし重力だけ %.2fmm'%run(m,wind=0,g=9.81,dt=5e-6)[0])
print('幅を変える 2.7g');
for L in(.05,.1,.2,.5):print(L,'%.1fmm'%run(.0027,L=L,dt=5e-6)[0])
print('抗力係数 .40/.55: ',[round((globals().__setitem__('Cd',c),run(.0027,dt=5e-6)[0])[1],1) for c in(.4,.55)]);Cd=.47
print('Re',rho*18*.04/1.8e-5)
print('運動量 2.7g %.4f 27g %.3f Ns / エネルギー %.3f %.2f J'%(.027,.27,.5*.0027*100,.5*.027*100))
print('空気の送風の力(吹き出し口0.5x0.5m,15m/s): %.0f W, 流量 %.2f m3/s'%(.5*rho*.25*15**3,.25*15))
print('止めるのに必要な力 0.5mで: 2.7g %.2fN 27g %.2fN'%(.135/.5,1.35/.5))
for F in(.0078,.0408):
    a=F/.0027;t=.05;print(f'超音波 {F*1000:.1f}mN: 0.5m区間ずっと横から押せた場合 1m先のずれ {(a*t*t/2+a*t*t)*1000:.1f}mm / 正面から止まる距離 {.135/F:.1f}m')
print('球を浮かせる力 2.7g = %.1f mN'%(.0027*9.81*1000))
# 部分展開
R=1;full=4*np.pi*R*R;hx=3*np.sqrt(3)/2*.1**2
print('全身の球(半径1m) %.2fm2, 六角形(1辺10cm) %.4fm2 → 1/%.0f, 7枚で1/%.0f'%(full,hx,full/hx,full/hx/7))
print('連続と0.1秒/1回(10秒に1発)で時間はさらに1/100')
print('空気が0.5m届く時間 %.0fms / 超音波 0.3m %.2fms'%(500/15,300/343))
# 渦輪(空気砲)
d=.2;vol=np.pi/4*d*d*.15;print('空気砲: 直径20cm 押し出し長15cm 出口10m/s → 空気%.1fg 運動量%.3fNs'%(vol*rho*1000,vol*rho*10))
