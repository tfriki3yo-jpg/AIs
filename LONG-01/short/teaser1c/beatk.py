# 冒頭の魔法を拍に合わせるための、コマごとのCGの時刻。 python beatk.py <出力.json> → test/zoltunnel.py の8つ目に渡す
# 盾i が割れるCGの時刻は 1.2+2.4*i（zoltunnel.py の T(i)*24*SL）。最初の6枚は半拍ずつ、次の11枚は4分の1拍ずつ、最後の1枚は6拍目
import json,sys
T=60/104;b=[i/2 for i in range(6)]+[3+i/4 for i in range(11)]+[6];H=[.036+x*T for x in b];K=[1.2+2.4*i for i in range(18)];out=[]
for n in range(200):
    t=n/24+1e-6
    if t>=H[-1]:break
    i=max([j for j in range(18) if H[j]<=t],default=-1)
    if i<0:out.append(1.15);continue
    u=(t-H[i])/(H[i+1]-H[i]);f=.45*u+.55*(1-(1-u)**2.5)   # 割れた瞬間に加速して、次の盾の手前でゆっくり
    out.append(round(K[i]+.03+(2.4-.08)*f,3))
json.dump(out,open(sys.argv[1],'w'));print(len(out),out)
