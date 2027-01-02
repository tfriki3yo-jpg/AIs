# 音ハメのお試し曲。モーツァルト「レクイエム」キリエの2つの主題（1791年。著作権は切れている）を、全部こちらの合成音で鳴らす
# 音の高さと長さは Wikipedia "Requiem (Mozart)" の譜例どおり。太鼓、低音、間の取り方、最後の和音は今回の編曲。 python kyrie.py <出力.wav>
import sys,json,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;BPM=144;T=60/BPM;B0=.05;DUR=17.2;N=int(DUR*sr);rng=np.random.default_rng(7)
# (音, 長さ[拍]) 低い主題 a4. a8 f4 bes | cis4. cis8 d4 r8 d | e4. d16 e f8 e16 f g8 f16 g | a8
SUB=[(57,1.5),(57,.5),(53,1),(58,1),(49,1.5),(49,.5),(50,1),(None,.5),(50,.5),(52,1.5),(50,.25),(52,.25),(53,.5),(52,.25),(53,.25),(55,.5),(53,.25),(55,.25),(57,.5)]
# 速い主題 r8 e e e f16 g f e f g e f | g a g f g a f g a8 bes16 a g f e d | cis8
CS=[(None,.5),(64,.5),(64,.5),(64,.5)]+[(p,.25) for p in(65,67,65,64,65,67,64,65,67,69,67,65,67,69,65,67)]+[(69,.5)]+[(p,.25) for p in(70,69,67,65,64,62)]+[(61,.5)]
def ev(seq,b):
    o=[]
    for p,d in seq:
        if p:o.append((b,p,d))
        b+=d
    return o
L=np.zeros((N,2));DRY=np.zeros((N,2));hz=lambda m:440*2**((m-69)/12)
def flt(x,a,b,o=2):
    if a:x=sosfilt(butter(o,a,'hp',fs=sr,output='sos'),x,axis=0)
    if b:x=sosfilt(butter(o,b,'lp',fs=sr,output='sos'),x,axis=0)
    return x
def put(y,b,g,wet=1.,dry=1.):
    i=int((B0+b*T)*sr);n=min(len(y),N-i)
    if n<=0:return
    if y.ndim==1:y=y[:,None]*[1,1]
    L[i:i+n]+=y[:n]*g*wet;DRY[i:i+n]+=y[:n]*g*dry
def env(n,a,r):
    e=np.ones(n);na=min(n,int(a*sr));nr=min(n,int(r*sr));e[:na]=np.linspace(0,1,na);e[-nr:]*=np.linspace(1,0,nr);return e
def saws(m,d,k=7,det=.12):
    n=int(d*sr);t=np.arange(n)/sr;y=np.zeros((n,2))
    for i in range(k):
        c=(i/(k-1)-.5)*2;f=hz(m+det*c);s=2*((t*f+rng.random())%1)-1;y+=s[:,None]*[.5-.4*c,.5+.4*c]
    return y/np.sqrt(k)
def strings(m,d):y=flt(saws(m,d,7,.09),120,min(9000,hz(m)*9));return y*env(len(y),.008,.06)[:,None]
def choir(m,d):   # 「アー」に近い3つの山を通した合唱風
    n=int(d*sr);t=np.arange(n)/sr;y=np.zeros((n,2))
    for i in range(8):
        c=(i/7-.5)*2;f=hz(m+.10*c)*(1+.006*np.sin(2*np.pi*(5+.5*c)*t+i));ph=np.cumsum(f)/sr;y+=(2*((ph+rng.random())%1)-1)[:,None]*[.5-.4*c,.5+.4*c]
    o=sum(g*sosfilt(butter(2,[a*.85,a*1.18],'bp',fs=sr,output='sos'),y,axis=0) for a,g in((620,1.),(1050,.8),(2700,.35),(3400,.2)));return o*env(n,.03,.10)[:,None]
def brass(m,d):
    y=saws(m,d,5,.05);n=len(y);t=np.arange(n)/sr;a=np.exp(-t*3.);return (flt(y,80,900)+flt(y,500,4200)*(.25+.9*a)[:,None])*env(n,.012,.08)[:,None]
def sub(m,d):
    n=int(d*sr);t=np.arange(n)/sr;f=hz(m);return np.tanh(1.6*np.sin(2*np.pi*f*t)+.35*(2*((t*f*2)%1)-1))*env(n,.005,.04)
def kick():t=np.arange(int(.38*sr))/sr;return np.tanh(2.2*np.sin(2*np.pi*(48*t+ 9*(1-np.exp(-t*34)))) )*np.exp(-t*9)+.25*np.exp(-t*900)
def snare():t=np.arange(int(.32*sr))/sr;return flt(rng.standard_normal(len(t)),900,9500)*np.exp(-t*17)*.8+np.sin(2*np.pi*(190*t+4*(1-np.exp(-t*40))))*np.exp(-t*22)*.7
def hat(o=0):t=np.arange(int((.22 if o else .06)*sr))/sr;return flt(rng.standard_normal(len(t)),7500,0)*np.exp(-t*(16 if o else 75))
def taiko(g=1):t=np.arange(int(1.5*sr))/sr;return np.tanh(1.9*np.sin(2*np.pi*(52*t+6*(1-np.exp(-t*20)))))*np.exp(-t*3.6)+flt(rng.standard_normal(len(t)),150,1800)*np.exp(-t*26)*.5
def crash():t=np.arange(int(2.6*sr))/sr;return flt(rng.standard_normal((len(t),2)),3500,0)*np.exp(-t*2.3)[:,None]
K,SN=kick(),snare();KT=[]
def kk(b,g=.95):put(K,b,g,.05);KT.append(b)
# 1〜2小節: 低い主題を、1音ごとに太鼓と一緒に落とす
for s0,oc,g in((0,0,1.),(8,0,.85),(24,0,1.)):
    for b,p,d in ev(SUB,s0):
        if s0==0 and b>=8:break
        D=d*T*(.96 if d<1 else .98);put(strings(p-12,D),b,.20*g);put(strings(p,D),b,.17*g);put(brass(p-12,D),b,.30*g);put(choir(p,D),b,.30*g);put(sub(p-24 if p-24>=30 else p-12,D*.95),b,.26*g,.1)
        if s0==24:put(strings(p+12,D),b,.10)
        if s0==0:put(taiko(),b,.75 if d>=1 else .5,.7)
# 速い主題: 2回目は写しのまま、3回目は上の音も重ねる
for s0,g in((8,1.),(24,1.15)):
    for b,p,d in ev(CS,s0+4):
        D=d*T*.92;put(strings(p,D),b,.22*g);put(strings(p+12,D),b,.10*g);put(choir(p,D),b,.12*g)
        if s0==24:put(flt(saws(p+12,D,9,.16),300,11000)*env(int(D*sr),.003,.03)[:,None],b,.13)
# 3〜5小節: 四つ打ちでためていく
for b in range(8,20):
    kk(b,.85);put(hat(),b+.5,.20,.2)
    if b>=12:put(SN,b+.0,.0);[put(hat(),b+q/4,.11,.1) for q in range(4)]
for i in range(16):put(SN,18+i/8,.10+.035*i,.3)
# 6小節目: 急に静か。心臓の音と、せり上がる風
for b in(20.0,):put(taiko(),b,.9,1.);put(crash(),b,.10)
for b in(21,21.5,22,22.5):put(flt(K,0,160),b,.55,.4)
n=int(2.2*T*sr);t=np.linspace(0,1,n);r=flt(rng.standard_normal((n,2)),500,7000)*(t**2.6)[:,None];put(r,21.75,.22,.3)
# 7〜9小節: 爆発。半分のテンポの太鼓 → 速い連打
put(taiko(),24,1.);put(crash(),24,.20);put(crash(),28,.14)
for b in(24,25.5,26.5,28,29.5,30.5,32,33,33.5,34,34.5,35,35.25,35.5,35.75):kk(b)
for b in(25,27,29,31,33,34,35):put(SN,b,.55,.35)
for b in np.arange(24,35.5,.25):put(hat(),b,.16 if b%1==.5 else .09,.1)
for b in(24.5,26.5,28.5,30.5,32.5):put(hat(1),b,.16,.2)
# 和音の支え（今回足したもの）: ニ短調とその属和音だけ
for b,d,ch in((24,4,(50,57,62,65)),(28,2,(49,57,61,64)),(30,2,(50,57,62,65)),(32,2,(49,57,61,64)),(34,1.9,(50,57,62,65))):
    for p in ch:put(strings(p,d*T),b,.055);put(choir(p+12,d*T),b,.05)
# 最後の一撃
for p in(38,50,57,62,65,74):y=(strings(p,1.1)+brass(p,1.1))*np.exp(-np.arange(int(1.1*sr))/sr*2.2)[:,None];put(y,36,.17);put(choir(p,1.0),36,.10)
put(taiko(),36,1.1);put(crash(),36,.22);put(K,36,1.)
# 響き + キックのたびに少し沈ませる
t=np.arange(int(1.9*sr))/sr;ir=flt(rng.standard_normal((len(t),2)),250,6500)*np.exp(-t*3.6)[:,None];ir/=np.sqrt((ir**2).sum(0))
W=np.stack([fftconvolve(L[:,c],ir[:,c])[:N] for c in(0,1)],1);tt=np.arange(N)/sr;du=np.ones(N)
for b in KT:
    u=tt-(B0+b*T);du*=np.where(u>=0,1-.22*np.exp(-np.clip(u,0,9)*14),1)
y=DRY*du[:,None]+.26*W*du[:,None];y=flt(y,28,0);y=y-.38*flt(y,0,130)+1.1*flt(y,450,2600,1)+1.3*flt(y,1200,5000,1);# 旋律を前に出す
y/=np.percentile(np.abs(y),99.9);y=np.tanh(y*1.15)*.8;y[-int(.5*sr):]*=np.linspace(1,0,int(.5*sr))[:,None]
wavfile.write(sys.argv[1],sr,(y*32767).astype(np.int16))
json.dump(dict(T=T,b0=B0,dur=DUR,sub=[b for b,_,_ in ev(SUB,0)],cs=[b for b,_,_ in ev(CS,4)]),open(sys.argv[1]+'.json','w'));print('長さ',DUR,'連打の音数',len(ev(CS,0)))
