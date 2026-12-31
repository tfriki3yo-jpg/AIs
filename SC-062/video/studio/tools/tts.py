"""台本(script.json) → 音声wavと timeline.json。使い方: tts.py episodes/SC-069"""
import sys,json,urllib.request,urllib.parse,io,os
import numpy as np
from scipy.io import wavfile
ep=sys.argv[1]; S=json.load(open(f'{ep}/script.json')); out=f'{ep}/out'; os.makedirs(out+'/voice',exist_ok=True)
B='http://localhost:50021'
def post(p,d=None):
    r=urllib.request.Request(B+p,data=json.dumps(d).encode() if d is not None else b'',headers={'Content-Type':'application/json'}); return urllib.request.urlopen(r).read()
t=0; tl=[]
for l in S['lines']:
    v={**S['voices'][l['s']],**l.get('voice',{})}
    q=json.loads(post(f"/audio_query?speaker={v['id']}&text="+urllib.parse.quote(l['tts'])))
    if l.get('kana'):q['accent_phrases']=json.loads(post(f"/accent_phrases?speaker={v['id']}&is_kana=true&text="+urllib.parse.quote(l['kana'])))  # アクセントを手動指定
    q.update(speedScale=v['speed'],pitchScale=v['pitch'],intonationScale=v['into'],prePhonemeLength=.02,postPhonemeLength=.03,outputSamplingRate=48000,outputStereo=False,pauseLengthScale=.55)
    sr,w=wavfile.read(io.BytesIO(post(f"/synthesis?speaker={v['id']}",q))); w=w.astype(np.float32)/32768
    if w.ndim>1: w=w[:,0]
    wavfile.write(f"{out}/voice/{l['id']}.wav",sr,w)
    d=len(w)/sr; t=max(t,l['at']) if 'at' in l else t+l.get('pre',0)
    h=sr//30; env=[float(np.sqrt(np.mean(w[i:i+h]**2))) for i in range(0,len(w),h)]; m=max(env) or 1
    tl.append(dict(id=l['id'],s=l['s'],cap=l['cap'],t0=round(t,4),t1=round(t+d,4),fx=l.get('fx'),env=[round(e/m,2) for e in env]))
    print(l['id'],f"{t:.2f}-{t+d:.2f}",l.get('kana') or q['kana']); t+=d+l.get('post',.2)
json.dump(dict(dur=round(t,3),fps=S['fps'],lines=tl),open(f'{out}/timeline.json','w'),ensure_ascii=False); print('total',t)
