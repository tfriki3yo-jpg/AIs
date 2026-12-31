# おならで前進する条件の計算。動画に出す数字はすべてここから
from math import sqrt
M=60;g=9.8;rho=1.14;V=.06e-3;v0=3.0;A=1e-4;day=.705e-3   # 体重kg 重力 37℃の空気kg/m3 1発m3 速さm/s 出口m2 1日の量m3
for n,mu in(('床',.5),('氷',.005)):
    F=mu*M*g;v=sqrt(F/(rho*A));Q=v*A;print(n,f'力{F:.1f}N 速さ{v:.0f}m/s 毎秒{Q*1e3:.1f}L = {Q/V:.0f}発/秒')
dv=rho*V*v0/M;print(f'無重力で1発 {dv*3600*100:.2f}cm/時')
for v in(3.0,1.0):
    vol=M*(4/3.6)/(rho*v);print(f'歩く速さ(時速4km) 噴出{v}m/s: {vol*1e3:.0f}L {vol/day/365.25:.1f}年分')
