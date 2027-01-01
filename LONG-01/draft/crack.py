# バリアが割れる音の候補。全部、計算で作った音（録音や外部の素材は使わない）。 one(種類, 番号, 強さ0〜1, 最後か) → ステレオ
# A=分厚いガラス  B=魔法の結晶  C=雷と氷。1回の音 = 衝撃(ドン) + ひび(バリッ) + 破片 + 響き
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000;T=lambda d:np.arange(int(d*sr))/sr
def F(x,a=None,b=None,o=2):return sosfilt(butter(o,[a,b] if a and b else a or b,'band' if a and b else 'high' if a else 'low',fs=sr,output='sos'),x,axis=0)
def rev(d,dec,lo,hi,seed):
    r=np.random.default_rng(seed);t=T(d);x=r.standard_normal((len(t),2))*(10**(-3*t/dec))[:,None];x=F(x,lo,hi);x[:int(.012*sr)]*=.25;return x/np.sqrt((x**2).sum(0))
RV=dict(A=rev(1.5,1.1,180,6000,1),B=rev(2.6,2.3,350,9000,2),C=rev(1.8,1.3,150,7000,3))
def thump(f0,f1,d,dr):
    t=T(d);f=f1+(f0-f1)*np.exp(-t/.022);x=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*6.5/d);return np.tanh(x*dr)/np.tanh(dr)   # 少しつぶして、スマホでも聞こえる倍音を出す
def crackle(r,d,n,dec,a,b):
    # ひび: 短いパルスが、最初に密集して、だんだんまばらになる
    x=np.zeros(int(d*sr));p=(r.exponential(dec,n)*sr).astype(int);p=p[p<len(x)-1];x[p]+=r.normal(0,1,len(p))*np.exp(-p/sr/(dec*2.2));x+=r.standard_normal(len(x))*np.exp(-T(d)/(dec*.55))*.10;return F(x,a,b)
def shard(r,f,d,hard=1.):
    t=T(d);x=0
    for k,(m,g) in enumerate(((1,1),(2.32,.55),(4.25,.30),(6.63,.16))):
        q=f*m*(1+r.normal(0,.012))
        if q<15000:x=x+g*np.sin(2*np.pi*q*t+r.random()*6.28)*np.exp(-t*(5.5+2.8*k)/d)
    return x*np.minimum(t/.0006,1)*hard
def put(o,x,t,g,p=0.):
    i=int(t*sr);x=x[:len(o)-i];a=(p+1)*np.pi/4;o[i:i+len(x),0]+=x*g*np.cos(a)*1.41;o[i:i+len(x),1]+=x*g*np.sin(a)*1.41
def one(k,i,v=1.,last=False):
    r=np.random.default_rng(1000*ord(k)+i);L=3.6 if last else 1.9;o=np.zeros((int(L*sr),2));pi=2**(r.uniform(-2,2)/12);big=1.45 if last else 1.;n=lambda q:int(q*(2.2 if last else .55+.45*v))
    if k=='A':
        put(o,thump(210*pi,58,.42*big,2.6),0,.85*big);put(o,F(r.standard_normal(int(.16*sr)),160,900)*np.exp(-T(.16)*20),0,1.1)
        put(o,crackle(r,.30*big,n(420),.020*big,500,7500),0,1.25,-.15);put(o,crackle(r,.26*big,n(200),.045*big,1200,9000),.018,.65,.35)
        for _ in range(n(70)):put(o,shard(r,r.uniform(1100,5200)*pi,r.uniform(.05,.30)),  .012+r.exponential(.13*big),.13*r.uniform(.3,1),r.uniform(-.8,.8))
        for f in(430,655,910):put(o,shard(r,f*pi,.20),0,.20,0)
        w=.24
    if k=='B':
        put(o,thump(165*pi,49,.55*big,2.2),0,.75*big);put(o,crackle(r,.22*big,n(260),.016*big,900,10000),0,.9)
        for j,f in enumerate((587.3,880,1174.7,1318.5,1760,2349.3)):put(o,shard(r,f*(1 if last else 2**(((i*5)%7-3)/12)),.95*big+.2*r.random()),.002*j,.17/(1+.25*j),(-1)**j*.45)
        for _ in range(n(54)):put(o,shard(r,r.choice([1174.7,1318.5,1760,1975.5,2349.3,2637,3520,3951])*r.uniform(.997,1.003),r.uniform(.10,.55)),.02+r.exponential(.16*big),.050*r.uniform(.3,1),r.uniform(-.9,.9))
        t=T(.5*big);put(o,F(r.standard_normal(len(t)),2500,9000)*np.sin(np.pi*np.minimum(t/t[-1],1))**2*np.exp(-t*4),.01,.14)
        w=.34
    if k=='C':
        put(o,thump(260*pi,44,.60*big,3.6),0,.95*big);t=T(.42*big);z=np.sign(np.sin(2*np.pi*np.cumsum(92+70*np.exp(-t/.05)+r.standard_normal(len(t))*55)/sr))*r.choice([0.,1.],len(t)//220+1,p=[.38,.62]).repeat(220)[:len(t)]
        put(o,F(z*np.exp(-t*9/big),260,5200),0,.42,.2);put(o,crackle(r,.45*big,n(520),.038*big,350,6500),0,1.35,-.2)
        for _ in range(n(40)):put(o,shard(r,r.uniform(700,2600)*pi,r.uniform(.03,.13)),.01+r.exponential(.07*big),.12*r.uniform(.3,1),r.uniform(-.8,.8))
        put(o,F(r.standard_normal(int(.9*big*sr)),90,520)*np.exp(-T(.9*big)*4.5),.01,.38)
        w=.28
    o=.32*F(o,None,170)+F(o,170)*(1.5 if k=='A' else 1.35 if k=='B' else 1.6)   # 重さは残しつつ、スマホで聞こえる帯域を前に出す
    R=np.stack([fftconvolve(o[:,c],RV[k][:,c])[:len(o)] for c in(0,1)],1);o=o+R*w*(1.5 if last else 1);o*=np.minimum(1,(len(o)-np.arange(len(o)))/sr/.3)[:,None]
    return np.tanh(o/np.abs(o).max()*1.5)/np.tanh(1.5)
if __name__=='__main__':
    import sys,json,soundfile as sf
    O=sys.argv[1]
    for k in 'ABC':
        x=np.concatenate([one(k,i)[:int(1.1*sr)] for i in range(3)]+[one(k,9,last=True)]);sf.write(f'{O}/test_{k}.wav',x*.8,sr)
        m=one(k,0).mean(1);P=abs(np.fft.rfft(m))**2;q=np.fft.rfftfreq(len(m),1/sr);e=np.cumsum(m**2);print(k,'%200Hz以下 200-2k 2k以上'.replace('%',''),*[round(100*P[(q>=a)&(q<b)].sum()/P.sum()) for a,b in((0,200),(200,2000),(2000,1e5))],'90%%まで%.2f秒'%(np.searchsorted(e,.9*e[-1])/sr))
