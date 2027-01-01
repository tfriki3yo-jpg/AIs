# 音の設計: 48kHz。場面ごとに距離・向き・残響を変える。 出力: 完成ミックスと、素材別(音楽/効果音/環境/声)
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000;FPS=24;T=642/FPS;N=int(T*sr);r=np.random.default_rng(5);B='../bs/'
f2=lambda f:f/FPS
def F(x,a,b=None,kind='band',o=2):return sosfilt(butter(o,[a,b] if kind=='band' else a,kind,fs=sr,output='sos'),x,axis=0)
Z=lambda:np.zeros((N,2));bus={k:Z() for k in('mus','sfx','amb','vo','send')}
def put(b,t,x,g=1.,pan=0.,send=0.):
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414
    a=int(round(t*sr));s=max(0,-a);a=max(a,0);m=min(len(x)-s,N-a)
    if m<=0:return
    bus[b][a:a+m]+=x[s:s+m]*g
    if send:bus['send'][a:a+m]+=x[s:s+m]*g*send
db=lambda d:10**(d/20);t=np.arange(N)/sr
# --- 場面の境目(秒)
c=dict(A=0,B=f2(123),C=f2(171),D=f2(286),E=f2(326),F=f2(355),G=f2(433),H=f2(505),I=f2(582));S0=7.2;LOCK=S0+4.0
# --- 大きな建物の響き: 幅22m・奥行38m・高さ12mの初期反射 + 2.8秒の残響
M=int(3.4*sr);ir=np.zeros((M,2));v=np.arange(M)/sr
for d,g,p in((12,.5,-.2),(21,.38,.7),(24,.34,-.8),(37,.26,.3),(44,.2,-.5),(58,.15,.6),(75,.1,-.3)):
    k=int(d/343*sr);ir[k,0]+=g*(1-p)/2*1.4;ir[k,1]+=g*(1+p)/2*1.4
nz=r.standard_normal((M,2));tail=sum(F(nz,a,b)*np.exp(-v*6.91/rt)[:,None]*g for a,b,rt,g in((60,300,3.0,.9),(300,1500,2.6,1.),(1500,7000,1.3,.8)))
ir+=tail*.022*np.clip((v-.03)/.05,0,1)[:,None]
# --- 声
for f,tt in(('v1.wav',.75),('v2.wav',5.62)):
    x,_=sf.read(f);x=F(x,90,kind='high');e=np.abs(x);x=np.tanh(x/np.abs(x).max()*1.5)*.55;put('vo',tt,x,1.0,0,.035)
vo_env=np.convolve((np.abs(bus['vo'][:,0])>.01).astype(float),np.hanning(int(.35*sr))/np.hanning(int(.35*sr)).sum(),'same')
# --- 音楽 Briefing: 説明のあいだだけ。声の下では下げ、装置の起動前に消し切る
x,_=sf.read(B+'Briefing.wav');x=x[:N]*np.array([1.12,.9]);x=np.vstack([x,np.zeros((N-len(x),2))]) if len(x)<N else x
g=np.interp(t,[0,.05,5.6,7.0],[1,1,1,0])**1.5;duck=1-.48*np.clip(vo_env,0,1);bus['mus']+=x*(g*duck)[:,None]*db(5)
# --- 環境: 施設の空気、変圧器のうなり、遠くの水滴
amb=F(r.standard_normal((N,2)),35,260)*.030+F(r.standard_normal((N,2)),300,2400)*.0035
hum=(np.sin(2*np.pi*100*t)*.010+np.sin(2*np.pi*200*t+.4)*.006+np.sin(2*np.pi*300*t)*.0025)[:,None]*np.array([.9,1.1])
bus['amb']+=amb+hum
for tt,p in((2.35,.8),(6.95,-.7)):
    u=np.arange(int(.12*sr))/sr;put('amb',tt,np.sin(2*np.pi*(1500*u+2600*u*u))*np.exp(-u*55),.035,p,1.6)
# --- 送風機: 固定(LOCK)のあと回り始める。カメラとの距離と左右で変える
lv=np.interp(t,[S0,S0+.6,LOCK,LOCK+.5,c['D'],c['D']+.01,c['E'],c['E']+.02,c['F'],c['F']+.01,c['G'],c['G']+.01,c['H'],c['H']+.01,c['I'],c['I']+.02,T],
                [0,.05,.15,.75,.8,.55,.55,.30,.16,.5,.5,1.,1.,.55,.45,.16,.13])
pn=np.interp(t,[c['D'],c['E'],c['E']+.01,c['F'],c['F']+.01,c['G'],c['G']+.01,c['H'],c['H']+.01,T],[-.45,-.45,-.3,-.3,-.45,-.45,-.15,-.15,-.45,-.35])
sl=.82+.18*np.convolve(r.standard_normal(N//4800+40),np.hanning(7)/3,'same').repeat(4800)[:N].clip(-1,1);sl=np.convolve(sl,np.hanning(4801)/np.hanning(4801).sum(),'same')
w=(F(r.standard_normal(N),110,420)*.42+F(r.standard_normal(N),420,1600)*.30+F(r.standard_normal(N),1600,5500)*.13)*sl*lv
br=F(r.standard_normal(N),150,3000)*.05*lv
W=np.stack([w*np.cos((pn+1)*np.pi/4)+br,w*np.sin((pn+1)*np.pi/4)-br],1)*.36;bus['amb']+=W;bus['send']+=W*.10
mot=np.cumsum(np.interp(t,[S0,LOCK+.4,T],[18,116,116]))/sr;bus['amb']+=(np.sin(2*np.pi*mot)*.5+np.sin(4*np.pi*mot)*.35+np.sin(6*np.pi*mot)*.2)[:,None]*(lv*.035)[:,None]*np.array([1.1,.8])
# --- Shield: 低音は中央へまとめ、スマホで消えないよう倍音を足す。固定のあとは短く切り上げる
x,_=sf.read(B+'Shield.wav');lo=F(x.mean(1),130,kind='low',o=4);x=F(x,130,kind='high',o=4)*1.35+lo[:,None]*.80
h=F(np.tanh(lo/np.abs(lo).max()*5),160,900)*.17;x+=h[:,None];u=np.arange(len(x))/sr;x*=np.interp(u,[0,4.7,6.2,8],[1,1,.22,0])[:,None];put('sfx',S0,x,db(-1.0),send=.10)
# パネル7枚のカチッという音(映像の点灯と同じ時刻、左右も映像の位置)
ON=[2.43,3.31,3.41,3.50,3.74,3.83,3.92];PX=[-.35,-.6,-.15,-.1,-.15,-.6,-.7]
for k,(o,p) in enumerate(zip(ON,PX)):
    u=np.arange(int(.5*sr))/sr;q=1180*2**([0,3,5,7,10,12,15][k]/12);z=sum(np.sin(2*np.pi*q*m*u)*np.exp(-u*(9+5*j))*a for j,(m,a) in enumerate(((1,.5),(2.76,.3),(5.4,.16))));z+=F(r.standard_normal(len(u)),2500,9000)*np.exp(-u*160)*.5;put('sfx',S0+o,z,.11 if k else .15,p,.5)
u=np.arange(int(1.6*sr))/sr;k=np.sin(2*np.pi*(46*u+5.5*(1-np.exp(-u*14))))*np.exp(-u*3.4);put('sfx',LOCK,np.tanh(k*2.2)*.5+F(r.standard_normal(len(u)),200,1400)*np.exp(-u*26)*.5,.62,-.1,.45)
# --- 発射の直前: 息をのむ静けさ(送風だけを残して、環境も絞る)
dip=np.interp(t,[c['E'],c['E']+.25,c['F']-.02,c['F']],[1,.35,.25,1])
# --- 発射: 空気の抜ける「ポンッ」。正面やや右
u=np.arange(int(.9*sr))/sr;z=np.sin(2*np.pi*(92*u+7*(1-np.exp(-u*38))))*np.exp(-u*13)*.9+F(r.standard_normal(len(u)),350,5200)*(np.exp(-u*32)*.9+np.exp(-u*7)*.16);put('sfx',c['F'],np.tanh(z*1.8)*.62,1.15,.12,.55)
# --- 球が風の中を進む: 近いほど大きい、ゆっくり回る低い風切り
L_=c['H']-c['F'];u=np.arange(int(L_*sr))/sr;e=np.interp(u,[0,.3,c['G']-c['F'],c['G']-c['F']+.02,L_-.35,L_],[0,.12,.22,.55,1,.0]);z=F(r.standard_normal(len(u)),170,760)*e*(1+.45*np.sin(2*np.pi*(5*u+.5*u*u)));put('sfx',c['F'],z,.34,0,.08)
# --- Flyby: 球は画面の右奥から左手前へ来るので、左右を入れ替える。最大点(0.329秒)を卵の横を通る瞬間に合わせる
PASS=c['H']+(305-176)/2/FPS;x,_=sf.read(B+'Flyby.wav');x=x[:int(1.5*sr),::-1].copy();x=F(x,110,kind='high');x[-4800:]*=np.linspace(1,0,4800)[:,None]
d=F(x,300,kind='low')*1.0;put('sfx',PASS-.329,x+d,db(1.5),send=.25)
u=np.arange(int(.5*sr))/sr;put('sfx',PASS-.06,np.sin(2*np.pi*(150*u-70*u*u))*np.exp(-((u-.06)/.05)**2),.35,-.35,.2)
# --- 球が遠くの床ではねる: 間隔が0.8倍ずつ縮む
tb=c['I']+.30;dt=.42;a=.5;k=0
while dt>.035 and tb<T-.1:
    u=np.arange(int(.09*sr))/sr;z=(np.sin(2*np.pi*(1150+18*k)*u)*.7+np.sin(2*np.pi*2480*u)*.3)*np.exp(-u*75)+F(r.standard_normal(len(u)),1500,6000)*np.exp(-u*240)*.4;put('sfx',tb,z,a*.34,-.5-.02*k,1.5);tb+=dt;dt*=.76;a*=.74;k+=1
bus['amb']*=dip[:,None]
wet=np.stack([fftconvolve(bus['send'][:,i],ir[:,i])[:N] for i in(0,1)],1);bus['rev']=F(wet,120,kind='high')*.55;del bus['send']
fade=np.interp(t,[0,.06,T-.45,T],[0,1,1,0])[:,None]
mix=sum(bus.values())*fade
# 仕上げ: 120Hzより下は中央に、ゆるい圧縮、頭打ちは-1.5dB
lo=F(mix.mean(1),120,kind='low',o=4);mix=F(mix,120,kind='high',o=4)+lo[:,None]
e=np.sqrt(np.convolve((mix**2).max(1),np.ones(2400)/2400,'same'));gain=np.where(e>.16,(e/.16)**(-.4),1);gain=np.convolve(gain,np.hanning(4801)/np.hanning(4801).sum(),'same');mix*=gain[:,None]
import pyloudnorm as pl
m=pl.Meter(sr);L0=m.integrated_loudness(mix);mix*=db(-16.5-L0);pk=np.abs(mix).max();lim=.80
if pk>lim:
    p=np.abs(mix).max(1);need=np.minimum(1,lim/np.maximum(p,1e-9));from_=np.lib.stride_tricks.sliding_window_view(np.pad(need,(240,240),constant_values=1),481).min(1);g=np.convolve(np.pad(from_,(240,240),mode='edge'),np.hanning(481)/np.hanning(481).sum(),'valid');mix*=g[:,None]
sf.write('snd2.wav',mix,sr,subtype='PCM_24');print('音量',round(m.integrated_loudness(mix),1),'最大',round(20*np.log10(np.abs(mix).max()),1),'通過',round(PASS,3))
q=db(-16.5-L0)
for k,bb in bus.items():sf.write(f'stem_{k}.wav',bb*fade*q*.9,sr,subtype='PCM_24')
d=lambda a:20*np.log10(np.sqrt(np.mean(a**2))+1e-9)
print('0.5秒ごと',[round(d(mix[i:i+sr//2])) for i in range(0,N-sr//2,sr//2)])
vm=vo_env>.5;print('声と声以外の差(300-4000Hz) %.1fdB'%(d(F(bus['vo'],300,4000)[vm])-d(F(sum(v for k,v in bus.items() if k!='vo'),300,4000)[vm])))
ph=F(mix.mean(1),220,kind='high',o=4);print('スマホ想定(モノラル,220Hz以上) 減り %.1fdB'%(d(ph)-d(mix)), {k:round(d(ph[int(a*sr):int(b*sr)])) for k,a,b in(('起動',S0+2,LOCK),('固定',LOCK,LOCK+.4),('静けさ',c['E']+.3,c['F']-.05),('発射',c['F'],c['F']+.3),('通過',PASS-.15,PASS+.25))})
