"""Render separate beds and effects for Claude's timeline, preserving narration."""
from pathlib import Path
import sys,json,wave
import numpy as np
from build_fx import build,S
from functools import lru_cache
out,root=map(Path,sys.argv[1:3])
tl=json.loads((out/'timeline.json').read_text())
if not (root/'V5/Cue.tsv').exists():build(root)
full=(root/'B2_Research.wav').exists()
N=round(tl['dur']*S)
@lru_cache(None)
def read(name):
    with wave.open(str(root/(name+'.wav')),'rb') as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(2,3,S)
        b=np.frombuffer(w.readframes(w.getnframes()),'u1').reshape(-1,3)
        a=np.zeros((len(b),4),'u1')
        a[:,1:]=b
        return a.view('<i4').reshape(-1,2).astype('f')/np.float32(2147483648)
log=['track\tstart_s\tfile\tgain']
def put(name,start,g,end=None):
    x=read(name)
    i=round(start*S)
    j=max(0,-i)
    n=min(len(x)-j,N-max(i,0),round((end-start)*S)-j if end!=None else N)
    if n<=0:return
    y=x[j:j+n]*g
    f=min(n//2,480)
    if f:y[-f:]*=np.linspace(1,0,f)[:,None]
    buf[max(i,0):max(i,0)+n]+=y
    log.append(f'{track}\t{start:.5f}\t{name}\t{g}')
def write():
    peak=np.max(abs(buf))
    gain=min(1,.78/max(peak,1e-8))
    print(track,'peak before trim',peak,'gain',gain)
    with wave.open(str(out/(track+'.wav')),'wb') as w:
        w.setparams((2,3,S,0,'NONE',''))
        for i in range(0,N,S):
            w.writeframes(np.rint(buf[i:i+S]*gain*8388607).astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
buf=np.zeros((N,2),'f')
lines=tl['lines']
track='v5_fx'
egg=0
for l in lines:
    a,b=l['at'],l['end']
    tag=l.get('fx') or ''
    name,_,offset=tag.partition('@')
    t=a+float(offset or 0)
    if name.startswith('stack:'):
        lo,hi,d=map(float,name.split(':')[1:])
        P=np.array(tl['stack'])
        for i in range(int(np.floor(P[-1,0]*10))):
            j=np.searchsorted(P[:,0],(i+.5)/10)
            if j==len(P):continue
            sec=j*.0005
            if lo<=sec<hi:
                at=a+(sec-lo)*d/(hi-lo)
                put('V5/Pane%d'%(i%7),at,.19)
                put('V5/LED%d'%(i%7),at,.052)
        stop=(len(P)-1)*.0005
        if lo<=stop<=hi:put('V5/Catch',a+(stop-lo)*d/(hi-lo),.32)
        continue
    if name=='egg':
        put('V5/Contact',t,.23)
        if full:put('A7/Egg_Crack_%d'%(egg%4+1),t+.015,.41)
        egg+=1
    elif name=='lights':
        for i in range(int(l.get('plates',int(tl['stack'][-1][0]*10)+1))):
            put('V5/LED%d'%(i%7),a+.9*(b-a)*i/l.get('plates',int(tl['stack'][-1][0]*10)+1),.046,b)
    elif name in ('pass','pass2','pass3'):
        p=a+{'pass':64/76*(b-a),'pass2':178/190*(b-a),'pass3':64.5/24}[name]
        put('A6/Light' if full else 'V5/Jet',p-.5,.22,b)
    elif name in ('brk','brkzap','zap'):
        if name!='zap':put('V5/Pane3',t,.28)
        if name!='brk':put('V5/LED2',t,.14)
    elif name=='shield' and full:put('A1_Shield_Single',a+33/24-.15,.26)
    elif full and name in ['paw','blackout','ding','clack','tick','pop','brass','win','thud']:
        put(dict(paw='C4_Cat_Paw',blackout='B5_Blackout',ding='C2/OK',clack='C2/Select',tick='C2/Count',pop='C2/Show',brass='B4_Too_Much_Joy',win='A5_Success',thud='C2/Fail')[name],t,.06 if name=='paw' else .15,b if name in ['brass','win'] else None)
    elif name:
        f=dict(shot='Launch',launch='Launch',frontstop='Jet',fling='Jet',hit='Catch',sensor='Sensor',receipt='Receipt',bounce='Bounce',hush='Home',whoosh='Blower',boom='Catch',fly='Jet',shield='LED6',sizzle='Jet',ding='LED0',blackout='Contact',thud='Contact',tick='Sensor',pop='LED1',clack='Contact',paw='Contact').get(name)
        if f:put('V5/'+f,t,.05 if name in ['sizzle','hush','paw'] else .2,b)
write()
if full:
    buf.fill(0)
    track='v5_music'
    groups=[]
    for l in lines:
        k=l['b']
        if groups and groups[-1][0]==k:groups[-1][2]=l['end']
        else:groups.append([k,l['at'],l['end']])
    for k,a,b in groups:
        f=dict(pop='B2_Research',night='B6_Night',brief='B3_Briefing_Alt',brief2='B3_Briefing_Alt',brief3='B3_Briefing_Alt',idea='A5_Success',grand='B4_Too_Much_Joy',win='C1_Ending',tension='A4_Tension_Bed').get(k)
        if not f:continue
        if a>=tl['dur']-30:f='C1_Ending'
        put(f,a,.12,b)
        if f in ['B2_Research','A4_Tension_Bed']:
            for u in np.arange(a+len(read(f))/S,b,len(read(f))/S):put(f,u,.12,b)
    write()
else:print('FX only. Supply extracted ZIP for egg cracks and music.')
(out/'v5_events.tsv').write_text('\n'.join(log)+'\n')
