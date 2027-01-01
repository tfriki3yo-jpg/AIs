"""LONG-01 additional dry Foley. Python 3 + numpy + scipy."""
from pathlib import Path
import sys,wave
import numpy as np
from scipy.signal import butter,sosfilt
S=48000
def build(root):
    out=Path(root)/'V5'
    out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(77)
    rows=['file\tduration_s\tpeak_s\tpeak_sample\tdBFS\trms_dBFS']
    def save(name,x):
        x*=np.minimum(1,t/.001)*np.clip((t[-1]-t)/.012,0,1)
        x*=10**(-3.1/20)/np.max(abs(x))
        p=np.argmax(abs(x))
        rows.append(f'{name}\t{len(x)/S:.4f}\t{p/S:.6f}\t{p}\t-3.10\t{10*np.log10(np.mean(x*x)):.2f}')
        pcm=np.repeat(np.rint(x*8388607).astype('<i4'),2).view('u1').reshape(-1,4)[:,:3]
        with wave.open(str(out/(name+'.wav')),'wb') as w:
            w.setparams((2,3,S,0,'NONE',''))
            w.writeframes(pcm.tobytes())
    def noise(lo,hi):
        return sosfilt(butter(3,[lo,hi],fs=S,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    def ring(f,k,delay=0):
        u=np.maximum(t-delay,0)
        return np.sin(2*np.pi*f*u)*np.exp(-k*u)
    for i in range(7):
        t=np.arange(20160)/S
        f=780+37*i
        save('LED%d'%i,ring(f,24)+.43*ring(f*2.01,17,.017)+noise(800,4200)*np.exp(-100*t))
        save('Pane%d'%i,noise(1500,9400)*np.exp(-44*t)+.39*ring(f*1.84,19)+.23*ring(f*2.66,16,.014)+.33*ring(310,34))
    t=np.arange(S)/S
    save('Catch',ring(98,6)+.48*ring(294,9)+.32*ring(588,6,.038)+noise(170,1200)*np.exp(-15*t))
    save('Contact',ring(534,86)+noise(380,4300)*np.exp(-150*t))
    save('Sensor',ring(1700,54)+.7*ring(2020,63,.068))
    save('Receipt',sum(np.exp(-62*np.maximum(0,t-u))*(t>u)*noise(450,5200) for u in np.arange(.02,.48,.043))+.28*ring(1280,11,.55))
    save('Launch',noise(300,4900)*np.exp(-22*t)+.5*ring(128,17))
    t=np.arange(3*S)/S
    save('Jet',(noise(150,2300)+.1*noise(2500,7200))*np.interp(t,[0,.04,.2,2.6,3],[0,1,.56,.47,0]))
    save('Blower',(noise(90,730)+.07*np.sin(2*np.pi*236*t))*np.sin(np.pi*t/3)**.4)
    save('Bounce',sum(ring(410+25*j,60,d)+.4*ring(815,76,d) for j,d in enumerate([0,.38,.62,.77,.86])))
    for room in ['Lab','Home']:
        t=np.arange(10*S)/S
        save(room,(noise(100,550 if room=='Lab' else 350)+.05*noise(600,2100))*np.minimum(1,t/.2)*np.minimum(1,(10-t)/.2))
    (out/'Cue.tsv').write_text('\n'.join(rows)+'\n')
if __name__=='__main__':build(sys.argv[1])
