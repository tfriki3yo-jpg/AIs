# SC-095 必要最低限のバフの計算。python3 SC-095/calc.py
# もとにした考え方: https://eodg.atm.ox.ac.uk/user/dudhia/rowing/physics/weight.html の7章「余分な重さ(Deadweight)と船の速さ」
#   船の形は変わらず、少し深く沈む分だけ水にふれる面積 A が増える → dA/A = (1/2)dW/W
#   必要な出力 P ∝ A・V^3 なので
#   同じ速さに必要な出力 P'/P = (W'/W)^(1/2)   同じ出力での速さ V'/V = (W'/W)^(-1/6)
# 多めの見積もり: 船全体が相似形で大きくなると考えると 1/2→2/3、1/6→2/9 (同じページの5章の考え方)
import itertools,math
def buff(M,m,a=1/2):return ((M+m)/M)**a-1
def slow(M,m,a=1/2):return 1-((M+m)/M)**(-a/3)
def show(name,n,w,boat,m):
    M=n*w+boat;s=slow(M,m)
    print(f'{name}: 全体{M:.0f}kg +{m}kg → 必要な出力 +{buff(M,m)*100:.2f}% / 速さ -{s*100:.3f}% / 1km先で {1000*s:.2f}m 遅れ')
print('== 採用値 ==');show('採用',50,60,2000,35)
print('== 仮定を動かしたとき ==')
B=[];D=[]
for a,n,w,b,m in itertools.product((1/2,2/3),(40,50,60),(55,60,65),(1000,2000,3000,4000),(30,35,40)):
    M=n*w+b;B.append(buff(M,m,a)*100);D.append(1000*slow(M,m,a))
print(f'必要な出力 +{min(B):.2f}〜{max(B):.2f}% / 1km先の遅れ {min(D):.2f}〜{max(D):.2f}m')
print('== 検算: エイト(ページの例は800kg)に10kg → ページの答えは速さ0.2%低下、2000mで4m ==')
print(f'この式では -{slow(800,10)*100:.2f}%、2000mで{2000*slow(800,10):.1f}m')
print(f'多めの見積もり(2/3乗)なら 必要な出力 +{buff(5000,35,2/3)*100:.2f}%、1km先で {1000*slow(5000,35,2/3):.2f}m')
print('== 船の重さの見積もり(資料が見つからないので木の体積から) ==')
for L,B_,t,r in((25,1.3,.04,700),(30,1.4,.05,835),(40,1.5,.06,835)):
    # 断面を半円、前後が細くなる分を0.75倍とみなす
    print(f'長さ{L}m 幅{B_}m 厚さ{t*100:.0f}cm 密度{r}: {math.pi*B_/2*L*.75*t*r:.0f}kg')
print('== 沈む深さ = 重さ / (水の密度 × 水面での船の面積) ==')
for L,B_,c in((25,1.3,.6),(30,1.4,.7),(40,1.5,.8)):
    print(f'長さ{L}m 幅{B_}m 面積係数{c}: {35/(1000*L*B_*c)*1000:.2f}mm')
