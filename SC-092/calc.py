# おならで前進する条件の計算（第2案）。1発の勢いを全場面で同じにして、何発いるかだけを数える
M=60;g=9.8;rho=.92;V=.09e-3;v0=3.0;day=.705e-3   # 体重kg 重力 気体の重さkg/m3 1発m3 速さm/s 1日の量m3
def run(v0,rho):
    J=rho*V*v0;print(f'--- 秒速{v0}m 重さ{rho} 1発の勢い{J:.2e}N・s')
    for n,mu in(('床',.5),('氷',.005)):print(n,f'{mu*M*g/J:,.0f}発/秒')
    print(f'無重力で1発 {J/M*3600*100:.2f}cm/時')
    L=lambda kmh:M*(kmh/3.6)/(rho*v0)/day/365.25
    print(f'時速4kmまで {L(4):.0f}年分 / 81.35年分で時速{4*81.35/L(4):.1f}km')
run(v0,rho)
run(3.0,.96)   # Geminiの条件
run(3.0,1.14)  # 空気と同じ重さなら
run(1.0,rho)
