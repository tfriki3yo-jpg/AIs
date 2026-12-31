# 摩擦も空気抵抗もゼロの日本で、東京→大阪をおならだけで進む計算（第3案）
from math import sqrt,radians,sin,cos,asin
def dist(a,b):
    a1,o1,a2,o2=map(radians,(*a,*b));return 2*6371e3*asin(sqrt(sin((a2-a1)/2)**2+cos(a1)*cos(a2)*sin((o2-o1)/2)**2))
T=(35.6812,139.7671);D=dist(T,(34.7025,135.4959));print(f'東京駅→大阪駅 {D/1e3:.0f}km 富士山 {dist(T,(35.3606,138.7274))/1e3:.0f}km')
gas=dict(N2=(65.1,28.01),O2=(2.3,32),CO2=(9.9,44.01),H2=(2.9,2.016),CH4=(14.4,16.04))   # 2022年のまとめ研究の平均（合計94.6%なので割り戻す）
mol=sum(p*m for p,m in gas.values())/sum(p for p,_ in gas.values());rho=mol/1000*101325/8.314/310.15
print(f'平均分子量 {mol:.1f} 重さ {rho:.2f}kg/m3（空気の{mol/28.97:.0%}）')
M=60
print(f'1発90mL: 1時間に{.09e-3*rho*3/M*3600*100:.1f}cm')
def go(n,h,v=3,rho=rho,show=0):
    a=rho*h*1e-6*v/M/3600;t=sqrt(2*D/a)/86400;print(f'{n} {h}mL/時 秒速{v} 重さ{rho:.2f}: {t:.0f}日={t/30.44:.1f}か月, 到着時 時速{a*t*86400*3600:.0f}m')
    if show:
        for d in(30.44,91.3,152.2,182.6):print(f'   {d/30.44:.0f}か月後 {.5*a*(d*86400)**2/1e3:.0f}km')
go('ふつう',15);go('豆だらけ',176,show=1);go('豆 秒速1m',176,v=1);go('豆 水素が多い',176,rho=.67)
