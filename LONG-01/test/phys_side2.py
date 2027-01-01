import numpy as np
def run(m,wind,L,v0=10,X=1.,dt=1e-5,Cd=.47):
    k=.5*1.2*Cd*np.pi*.02**2/m;x=y=v=t=0.;u=v0
    while x<X:
        w=wind if x<L else 0;s=np.hypot(u,v-w);x+=u*dt;y+=v*dt;u-=k*s*u*dt;v-=k*s*(v-w)*dt;t+=dt
    return y*1000
print('速さ別(15m/s,50cm)',{v:round(run(.0027,15,.5,v)) for v in(5,10,20,30)})
print('厚み10cm, 風別',{w:round(run(.0027,w,.1)) for w in(15,30,40)}, '27g 40m/s 10cm',round(run(.027,40,.1),1),'27g 50cm 30/40',round(run(.027,30,.5)),round(run(.027,40,.5)))
print('出力 0.01m2 40m/s W',.5*1.2*.01*40**3,'10msあたりJ',.5*1.2*.01*40**3*.01)
print('Cd',[round(run(.0027,15,.5,Cd=c)) for c in(.4,.47,.55)])
print('盾 30m/s 10cm: 2.7g',run(.0027,30,.1),'27g',run(.027,30,.1),'15m/s5cm',run(.0027,15,.05))
W=.5*1.2*.01*27000;print('1枚',W,'W 0.05秒',W*.05,'J; 15Whの電池で',15*3600/(W*.05),'発; 全身15m/s kW',.5*1.2*12.566*3375/1000)
print('音 0.084g 3m/s /40mN cm',.5*.000084*9/.04*100,' 2.7g 10m/s m',.135/.04)
