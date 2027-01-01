import numpy as np
# 家の扇風機: 風速は仮定 3〜5m/s, 風の幅30cm。落とす実験(高さ1m)と投げる実験(秒速3m, 1m先)
def drop(m,d,w,Cd=.47,Hh=1.0,top=.3,L=.3):
    k=.5*1.2*Cd*np.pi*(d/2)**2/m;x=z=u=v=0.;dt=1e-4
    while z<Hh:
        a=w if top<z<top+L else 0;s=np.hypot(u-a,v);u-=k*s*(u-a)*dt;v+=(9.81-k*s*v)*dt;x+=u*dt;z+=v*dt
    return x*100
for n,m,d,cd in(('ティッシュ半分を丸めた球 直径4cm 約0.5g',.0005,.04,.5),('ティッシュ1枚 約1g 直径4cm',.001,.04,.5),('コピー用紙1/4を丸めた球 約1g 4cm',.001,.04,.5),('コピー用紙1枚 約4g 直径5cm',.004,.05,.5),('アルミ箔の球 約4g 直径2.5cm',.004,.025,.5),('風船 約2.5g(中の空気の重さ込みで約3g) 直径20cm',.003,.20,.47),('卓球の球',.0027,.04,.47)):
    print(n,[round(drop(m,d,w,cd),1) for w in(2,3,4,5)],'cm')
print('--- すき間の厚さの比較(ティッシュ1枚の球1g, 風4m/s)')
for L in(.30,.10,.05):print(L,round(drop(.001,.04,4,.5,L=L),1),'cm', '半分0.5g',round(drop(.0005,.04,4,.5,L=L),1))
print('--- 風3m/s');[print(n,[round(drop(m,d,3,.5,L=L),1) for L in(.3,.05)]) for n,m,d in(('1枚1g',.001,.04),('半分0.5g',.0005,.04),('アルミ4g',.004,.025))]
