"""台本(script.json) → 音声wavと timeline.json。使い方: tts.py episodes/SC-069"""
import sys,json,urllib.request,urllib.parse,io,os
import numpy as np
from scipy.io import wavfile
ep=sys.argv[1]; S=json.load(open(f'{ep}/script.json')); out=f'{ep}/out'; os.makedirs(out+'/voice',exist_ok=True)
B='http://localhost:50021'
def post(p,d=None):
    r=urllib.request.Request(B+p,data=json.dumps(d).encode() if d is not None else b'',headers={'Content-Type':'application/json'}); return urllib.request.urlopen(r).read()
SR=48000;TARGET=220. # 「ラ」= A3
def sing(kind,vid):
    """歌声。高さは1/93.75秒ごとに指定。'bad'は音程が外れた歌、ほかは発声の聞き比べ用のイメージ音"""
    n=dict(bad=215).get(kind,52);ly='ラ' if kind=='bad' else 'ア'
    notes=[dict(key=None,frame_length=8,lyric=''),dict(key=57,frame_length=n,lyric=ly),dict(key=None,frame_length=8,lyric='')]
    q=json.loads(post('/sing_frame_audio_query?speaker=6000',dict(notes=notes)));N=len(q['f0']);u=np.linspace(0,1,N);tt=np.arange(N)/93.75
    if kind=='bad': # 低く入る→届かない→行き過ぎ→ひっくり返る→落ちる（半音単位）
        st=np.interp(u,[0,.12,.3,.45,.6,.68,.7,.78,.8,1],[-3.2,-2.4,-1.2,-1.8,1.5,2.3,8.5,8.,1.2,-4.5])+.55*np.sin(2*np.pi*4.3*tt)*np.interp(u,[0,.3,1],[.2,1,1.3])
        f=TARGET*2**(st/12)
    else: f=np.full(N,dict(whisper=170.,falsetto=440.,growl=150.)[kind])*(1+.01*np.sin(2*np.pi*5.5*tt))
    q['f0']=[float(a) if b>0 else 0. for a,b in zip(f,q['f0'])]
    q['volume']=[max(v,.0) for v in q['volume']];q.update(outputSamplingRate=SR,outputStereo=False,volumeScale=1.0)
    sr,w=wavfile.read(io.BytesIO(post(f'/frame_synthesis?speaker={3000+vid}',q)));w=w.astype(np.float32)/32768
    if w.ndim>1:w=w[:,0]
    if kind=='whisper': # 高さの成分を消して息の音だけにする
        from scipy.signal import stft,istft,butter,sosfilt
        _,_,Z=stft(w,SR,nperseg=512);r=np.random.default_rng(1);_,w=istft(np.abs(Z)*np.exp(2j*np.pi*r.random(Z.shape)),SR,nperseg=512);w=sosfilt(butter(2,700,'highpass',fs=SR,output='sos'),w)
    if kind=='growl': # 1オクターブ下のゆれとザラつきを足す
        k=np.arange(len(w))/SR;w=w/np.abs(w).max();w=np.tanh(w*4)*(1-.5*(.5+.5*np.sin(2*np.pi*75*k)))
    w=(w/np.abs(w).max()*.6).astype(np.float32)
    if kind=='bad':json.dump(dict(target=TARGET,fps=93.75,f0=[round(a,1) for a in q['f0']]),open(f'{out}/sing.json','w'))
    return SR,w
t=0; tl=[]
for l in S['lines']:
    v={**S['voices'][l['s']],**l.get('voice',{})}
    q={'kana':''}
    if l.get('sing'): sr,w=sing(l['sing'],v['id'])
    if not l.get('sing'):
        q=json.loads(post(f"/audio_query?speaker={v['id']}&text="+urllib.parse.quote(l['tts'])))
        if l.get('kana'):q['accent_phrases']=json.loads(post(f"/accent_phrases?speaker={v['id']}&is_kana=true&text="+urllib.parse.quote(l['kana'])))  # アクセントを手動指定
        if l.get('scream'): # 叫び声: 音の高さ(log Hz)と長さを1音ずつ指定
            ms=[m for ph in q['accent_phrases'] for m in ph['moras']]
            for m,(pt,ln) in zip(ms,l['scream']):m['pitch']=pt;m['vowel_length']=ln
        q.update(speedScale=v['speed'],pitchScale=v['pitch'],intonationScale=v['into'],prePhonemeLength=.02,postPhonemeLength=.03,outputSamplingRate=48000,outputStereo=False,pauseLengthScale=.55)
        sr,w=wavfile.read(io.BytesIO(post(f"/synthesis?speaker={v['id']}",q))); w=w.astype(np.float32)/32768
        if w.ndim>1: w=w[:,0]
        if l.get('scream'): # だんだん高く、震わせて、ザラつかせる
            n=len(w);u=np.arange(n)/n;tt=np.arange(n)/sr;r=(1.14+.2*np.minimum(u*2.2,1))*(1+.035*np.sin(2*np.pi*8.5*tt)*np.minimum(u*3,1));pos=np.cumsum(r);pos=pos[pos<n-1]
            w=np.interp(pos,np.arange(n),w);tt=np.arange(len(w))/sr;w=w/np.abs(w).max();w=np.tanh(w*3.2)*(1-.22*(.5+.5*np.sin(2*np.pi*62*tt)));w=(w*.6).astype(np.float32)
    wavfile.write(f"{out}/voice/{l['id']}.wav",sr,w)
    d=len(w)/sr; t=max(t,l['at']) if 'at' in l else t+l.get('pre',0)
    h=sr//30; env=[float(np.sqrt(np.mean(w[i:i+h]**2))) for i in range(0,len(w),h)]; m=max(env) or 1
    tl.append(dict(id=l['id'],s=l['s'],cap=l['cap'],t0=round(t,4),t1=round(t+d,4),fx=l.get('fx'),env=[round(e/m,2) for e in env]))
    print(l['id'],f"{t:.2f}-{t+d:.2f}",l.get('kana') or q['kana']); t+=d+l.get('post',.2)
json.dump(dict(dur=round(t,3),fps=S['fps'],lines=tl),open(f'{out}/timeline.json','w'),ensure_ascii=False); print('total',t)
