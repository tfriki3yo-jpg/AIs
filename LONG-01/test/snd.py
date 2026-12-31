# 環境音・風・発射・すれ違いを合成(48kHz)
import numpy as np,wave
from scipy.signal import butter,sosfilt
sr=48000;n=239;T=n/24+.6;N=int(T*sr);t=np.arange(N)/sr;r=np.random.default_rng(3)
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
st=[]
for ch in(0,1):
    w=r.standard_normal(N);hum=.05*np.sin(2*np.pi*50*t)+.03*np.sin(2*np.pi*100*t+ch)+.012*np.sin(2*np.pi*150*t);room=bp(w,40,220)*.5
    lfo=np.interp(t,np.linspace(0,T,40),.7+.3*r.random(40));wind=(bp(w,180,900)*.55+bp(r.standard_normal(N),900,3800)*.16)*lfo
    g=np.interp(t,[0,1.55,1.65,3.7,3.8,6.7,6.8,T],[.16,.2,.42,.5,.95,1.,.5,.3]);st.append(hum+room*.5+wind*g*.5)
s=np.array(st)
def add(t0,x,p=0,g=1):
    a=int(t0*sr);m=min(len(x),N-a);s[0,a:a+m]+=x[:m]*g*(1-max(0,p));s[1,a:a+m]+=x[:m]*g*(1+min(0,p))
# 低い「ドン」(場面の切り替え)と、球の風切り
u=np.arange(int(1.6*sr))/sr
for t0,g in((38/24,.55),(90/24,.45),(162/24,.4)):add(t0,np.sin(2*np.pi*(38*u+22*(1-np.exp(-u*9))/9*3))*np.exp(-u*3.2),0,g)
v=np.arange(int(3.1*sr))/sr;e=np.exp(-((v-2.3)/.55)**2);add(162/24,bp(r.standard_normal(len(v)),250,1400)*e*(1+.4*np.sin(2*np.pi*9*v)),-.2,1.1)
v=np.arange(int(3*sr))/sr;e=np.sin(np.pi*v/3)**2;add(90/24,bp(r.standard_normal(len(v)),120,600)*e*(1+.5*np.sin(2*np.pi*7*v)),0,1.0)
v=np.arange(int(2.5*sr))/sr   # 静かな持続音
s*=np.interp(t,[0,.25,T-.7,T],[0,1,1,0]);s=np.tanh(s/np.abs(s).max()*1.6)*.7
wave_=(s.T*32767).astype(np.int16);w=wave.open('snd.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(wave_.tobytes());w.close()
