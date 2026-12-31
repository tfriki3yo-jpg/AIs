"""BGM・効果音をすべて合成で作り、声と混ぜる。 python studio/tools/mix.py episodes/SC-069"""
import sys,json,os,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
ep=sys.argv[1];out=f'{ep}/out';tl=json.load(open(f'{out}/timeline.json'));SR=48000;N=int(tl['dur']*SR);L={l['id']:l for l in tl['lines']}
rng=np.random.default_rng(69);A=lambda i:L[i]['t0'];Z=lambda i:L[i]['t1']
def filt(x,k,f):return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def T(d):return np.arange(int(d*SR))/SR
def tone(f,d,a=.005,dec=6,h=(1,)):t=T(d);return sum(g*np.sin(2*np.pi*f*(i+1)*t) for i,g in enumerate(h))*np.minimum(t/a,1)*np.exp(-dec*t)
def sweep(f0,f1,d,dec=4):t=T(d);f=f0*(f1/f0)**(t/d);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-dec*t)*np.minimum(t/.004,1)
def noise(d,lo,hi,dec=8,a=.003):t=T(d);return filt(rng.standard_normal(len(t)),'bandpass',[lo,hi])*np.exp(-dec*t)*np.minimum(t/a,1)
def add(b,x,t,g=1):
    i=int(t*SR)
    if i>=N:return
    x=x[:N-i];b[i:i+len(x)]+=x*g
# 部品
FX=dict(
 whoosh=lambda:noise(.35,500,5000,5,.12)*1.2, thud=lambda:sweep(150,45,.35,9)*1.3+noise(.35,80,900,30), clack=lambda:noise(.08,900,6000,55)+tone(420,.08,.001,50),
 pop=lambda:sweep(320,1100,.09,18), ding=lambda:tone(1318,.9,.002,5,(1,.4,.2)), tick=lambda:noise(.03,2500,9000,120), sniff=lambda:np.concatenate([noise(.13,1200,6500,6,.06),np.zeros(int(.04*SR)),noise(.16,1500,7500,5,.07)])*.9,
 boing=lambda:np.sin(2*np.pi*np.cumsum(170+90*np.sin(2*np.pi*11*T(.5))*np.exp(-6*T(.5)))/SR)*np.exp(-7*T(.5)), drop=lambda:sweep(700,1900,.07,20), shutter=lambda:noise(.05,1500,9000,60),
 brass=lambda:sum(tone(f,.75,.02,3.2,(1,.6,.45,.3,.2,.1)) for f in(261.6,329.6,392,523.3))*.28, sad=lambda:np.concatenate([tone(f,.2 if i<1 else .5,.02,4,(1,.5,.35,.2)) for i,f in enumerate((233,196))])*.6,
 cheer=lambda d=2:filt(rng.standard_normal(int(d*SR)),'bandpass',[500,3200])*(.75+.25*np.sin(2*np.pi*7*T(d)))*np.minimum(T(d)/.15,1), zipper=lambda:noise(.32,2500,8000,1,.02)*(.6+.4*np.sign(np.sin(2*np.pi*60*T(.32)))), step=lambda:noise(.05,150,900,60)*.9, door=lambda:noise(.55,60,500,3,.05)*1.5+tone(98,.55,.03,4,(1,.5)))
os.makedirs(f'{out}/sfx',exist_ok=True)
for k,g in FX.items():y=g();wavfile.write(f'{out}/sfx/{k}.wav',SR,(y/np.abs(y).max()*.8*32767).astype(np.int16))
music=np.zeros(N);fx=np.zeros(N)
def sfx(n,t,g=.25):
    x=FX[n]();add(fx,x/max(1e-6,np.abs(x).max()),t,g)
exec(open(f'{ep}/sound.py').read())
# --- BGM: 軽いマリンバ+ベース+クラップ(126BPM) ---
bpm=126;q=60/bpm;m=lambda n:440*2**((n-69)/12)
prog=[(60,64,67),(57,60,64),(65,69,72),(67,71,74)];b=0
def loud(t): # 曲を鳴らす区間
    for a,z in LOUD:
        if a<=t<z:return z
    return None
t=0;i=0
while t<tl['dur']:
    if loud(t):
        c=prog[(i//16)%4];s=i%16;hot=HOT[0]<=t<HOT[1]
        if s in(0,3,6,10,12):add(music,tone(m(c[0]-24),.28,.004,9,(1,.35,.1)),t,.42)
        if s in(0,2,3,6,8,10,11,14):n=c[(s*5+i//16)%3]+(12 if s%4==3 else 0);add(music,tone(m(n),.35,.002,13,(1,0,0,.35)),t,.2)
        if s%4==0:add(music,sweep(130,48,.16,16),t,.5 if hot else .3)
        if s%8==4:add(music,noise(.11,900,5000,38),t,.3 if hot else .16)
        if s%2==0:add(music,noise(.03,6000,14000,120),t,.09)
        if hot and s%8==0:
            for n in c:add(music,tone(m(n+12),.3,.01,8,(1,.7,.5,.3)),t,.07)
    t+=q/4;i+=1
gate=np.array([1. if loud(k/200) else 0. for k in range(int(tl['dur']*200)+2)]);gate=np.interp(np.arange(N)/SR,np.arange(len(gate))/200,gate);gate=filt(gate,'lowpass',60);music*=np.clip(gate,0,1)
# --- 効果音 ---
cues()
# --- 声 ---
voice=np.zeros(N)
for l in tl['lines']:
    r,x=wavfile.read(f"{out}/voice/{l['id']}.wav");x=x.astype(float);x/=32768 if np.abs(x).max()>2 else 1
    if l['fx']=='anon': # 声を下げる(長さは保つ)
        import subprocess;f=f"{out}/voice/{l['id']}"
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.wav','-af','asetrate=48000*0.84,aresample=48000,atempo=1.190476',f+'_low.wav'],check=True)
        y=wavfile.read(f+'_low.wav')[1].astype(float)/32768;n0=len(x);x=np.pad(y,(0,max(0,n0-len(y))))[:n0]
    if l['fx']=='lofi':x=filt(filt(x,'bandpass',[420,2300]),'lowpass',2300);x=np.repeat(x[::7],7)[:len(x)];x=np.round(x*28)/28;x=filt(x,'lowpass',3000)
    act=x[np.abs(x)>.02];x=x/(np.sqrt((act**2).mean())+1e-9)*.15;x=np.tanh(x*1.5)/1.5;add(voice,x,l['t0'],globals().get('VG',{}).get(l['id'],1))
env=sosfiltfilt(butter(1,5,'lowpass',fs=SR,output='sos'),np.abs(voice));duck=1-.6*np.clip(env/.06,0,1);duckf=1-.35*np.clip(env/.06,0,1)
pan=lambda x,d:np.stack([x,np.concatenate([np.zeros(d),x[:-d]])],1)
music=music/max(1e-9,np.abs(music).max())*.30*duck
if LOFI:lo=slice(int(LOFI[0]*SR),int(LOFI[1]*SR));fx[lo]+=filt(rng.standard_normal(lo.stop-lo.start),'bandpass',[300,2000])*.012
BG=globals().get('BGM2');MU=pan(music,380) if BG is None else BG*(BGD+(1-BGD)*(1-np.clip(env/.05,0,1)))[:,None] # 添付BGM(ステレオ)があれば使う
st=MU+pan(fx*duckf*.8,140)+voice[:,None]
f=np.ones(N);n=int(.03*SR);f[-n:]=np.linspace(1,0,n);st*=f[:,None];st/=max(1,np.abs(st).max()/.95)
wavfile.write(f'{out}/mix_raw.wav',SR,(st*32767).astype(np.int16))
# BGMなし版
nb=pan(fx*.8,140)+voice[:,None];nb*=f[:,None];nb/=max(1,np.abs(nb).max()/.95);wavfile.write(f'{out}/mix_nobgm.wav',SR,(nb*32767).astype(np.int16))
mu=MU;wavfile.write(f'{out}/bgm.wav',SR,(mu/np.abs(mu).max()*.8*32767).astype(np.int16))
wavfile.write(f'{out}/voice_only.wav',SR,(voice*32767).clip(-32767,32767).astype(np.int16))
