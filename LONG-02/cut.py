"""Build a frame-aligned edit decision list, full subtitles and the dialogue mix."""
import json, sys, wave, re
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.signal import resample_poly
from scipy.io.wavfile import read
A = Path("assets")
def get(name):
    return json.loads((A/(name+'.json')).read_text())
gaps={1:.45,2:.83,3:1.25,4:1.05,5:.38,6:.72,7:2.55,8:.58,10:.38,11:.72,17:1.5,18:2.3,20:1.8,21:.7,23:.9,27:.8,30:.64,31:1.25,34:.5,35:.92,36:.85,37:.84,38:1.6,41:.66,42:1.12,43:.6,44:.46,45:.82,47:.62,49:.86,50:.9,52:1.25,53:.45,54:.78,57:.6,61:1.4,62:3.1,63:1.55,66:1.1,67:2.12,68:.95,69:.78,72:.8,75:.5,76:1.45,77:.82,78:1.24,79:1.95,80:3.25}

def captions(text,align):
    @lru_cache(None)
    def dp(i):
        if i==len(text):return 0,[]
        choices=[]
        for j in range(i+1,min(i+26,len(text))+1):
            if j<len(text) and (text[j] in '。、！？』ー、ゃゅょ' or text[j-1]=='『' or (text[j-1] not in '。！？、　' and (text[j] in 'をがにへはもってよとでし' or text[j-1:j+1]=='もう' or text[j-1:].startswith('できる') or text[j:].startswith(('います','おります','いう'))))):continue
            t=align[j]-align[i]
            if t<=0:continue
            c,r=dp(j)
            cut=0 if j==len(text) or text[j-1] in '。！？、　' else 3 if text[j-1] in 'をはがもにとのてらで' else 12
            choices.append((c+cut+((t-2.65)*1.23)**2+max(0,1.15-t)*18,[(align[i],text[i:j])]+r))
        return min(choices,default=(1e9,[]))
    c,r=dp(0)
    assert ''.join(k for _,k in r)==text,text
    return r

def stamp(t):
    seconds,ms=divmod(round(t*1000),1000)
    return f'00:{seconds//60:02}:{seconds%60:02},{ms:03}'

def edit(n,plan):
    rows=get('plan' if plan else 'voice')[:n]
    align=get('plan_align' if plan else 'align')
    assert len(rows)==n
    clock=.25;subs=[]
    for row in rows:
        i=row['id']; end=clock+row['duration']
        stop=round((end+gaps.get(i,.41))*12)/12
        cues=captions(row['text'],align[str(i)])
        row.update(start=clock,end=end,stop=stop,cues=cues)
        for j,(t,txt) in enumerate(cues):
            e=clock+cues[j+1][0] if j+1<len(cues) else min(stop-.02,end+.3)
            subs.append(f'{len(subs)+1}\n{stamp(clock+t)} --> {stamp(e)}\n{txt.strip()}\n')
        if i==1 or rows[i-2]['ch']!=row['ch']:print(i,row['ch'],stamp(clock))
        clock=stop
    print(n,clock,'sec',len(subs),'captions')
    (A/'timeline.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))
    (A/f'LONG-02-{n}.srt').write_text('\n'.join(subs))

def mix(n):
    rows=get('timeline')[:n]
    s,bed=read(A/f'score{n}.wav',mmap=True)
    assert s==48000 and len(bed)==round(rows[-1]['stop']*s)
    with wave.open(str(A/f'mix{n}.wav'),'wb') as out:
        out.setparams((2,2,s,0,'NONE','not compressed'))
        at=0
        for r in rows:
            i=r['id'];rate,x=read(A/'voice'/f'{i}.wav')
            assert abs(len(x)/rate-r['duration'])<.001
            x=resample_poly(x.astype(float)/32768,s,rate)
            # Keep the three voices near the same active speech level.
            level=np.sqrt(np.mean(x[np.abs(x)>.012]**2))
            x=x*.135/level
            stop=round(r['stop']*s)
            y=bed[at:stop].astype(float)/32768
            a=round(s*r['start'])-at
            y[a:a+len(x)]+=x[:,None]
            out.writeframesraw((np.tanh(y)*32767).astype('<i2').tobytes())
            at=stop
if __name__=='__main__':
    task=sys.argv[1];n=int(sys.argv[2])
    if task=='mix':mix(n)
    else:edit(n,task=='plan')
