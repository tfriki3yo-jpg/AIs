# script.py → 声(wav) と timeline.json。 python tts.py <出力フォルダ>
import sys,json,urllib.request as U,urllib.parse as P,io,os,numpy as np
from scipy.io import wavfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from script import L
out=sys.argv[1];os.makedirs(out+'/voice',exist_ok=True);B='http://localhost:50021'
VO=dict(o=(11,1.2,0.,1.35),w=(16,1.1,0.,.8),n=(8,1.18,.02,1.3))
def post(p,d=None):return U.urlopen(U.Request(B+p,data=json.dumps(d).encode() if d is not None else b'',headers={'Content-Type':'application/json'})).read()
def voice(a):
    i,l=a
    if l[0] not in VO:return None
    id_,sp,pi,it=VO[l[0]];k=l[6];key=json.dumps([l[0],l[2],k.get('soft'),k.get('big'),VO[l[0]]],ensure_ascii=False);f=f'{out}/voice/{i}'
    if os.path.exists(f+'.key') and open(f+'.key').read()==key:sr,w=wavfile.read(f+'.wav');return w,'(同じ)'
    q=json.loads(post(f'/audio_query?speaker={id_}&text='+P.quote(l[2])))
    if k.get('soft'):sp,it=1.06,.85
    if k.get('big'):it=1.7
    q.update(speedScale=sp,pitchScale=pi,intonationScale=it,prePhonemeLength=.02,postPhonemeLength=.03,outputSamplingRate=48000,outputStereo=False,pauseLengthScale=.65)
    sr,w=wavfile.read(io.BytesIO(post(f'/synthesis?speaker={id_}',q)));w=w.astype(np.float32)/32768;wavfile.write(f'{out}/voice/{i}.wav',sr,w);open(f+'.key','w').write(key);return w,q['kana']
with ThreadPoolExecutor(2) as ex:R=list(ex.map(voice,enumerate(L)))
t=0;tl=[];ch='';v=['black',{}];b='none';chs=[]
for i,(l,r) in enumerate(zip(L,R)):
    if l[0]=='#':ch=l[1];chs.append([round(t,2),ch]);continue
    st=t;nv=l[4] is not None;v=l[4] or v;b=l[5] or b;e=dict(i=i,s=l[0],ch=ch,v=v,new=nv,b=b,fx=l[6].get('fx'),at=round(st,3))
    if r:
        w,k=r;t+=l[3];h=4000;env=[float(np.sqrt(np.mean(w[j:j+h]**2))) for j in range(0,len(w),h)];m=max(env);e.update(cap=l[1],t0=round(t,3),t1=round(t+len(w)/48000,3),env=[round(x/m,2) for x in env]);t+=len(w)/48000+.12;print(f'{i} {e["t0"]:.1f} {k}')
    else:t+=l[1]
    e['end']=round(t,3);tl.append(e)
def stack(m=.145,d=.074,v=40.,U=106.,cd=.341):
    # 正面の風（秒速106m）の中を進む野球ボール。空気の抵抗だけの計算。0.5ミリ秒ごとの[位置,速さ]
    k=.5*1.2*cd*3.14159265*d*d/4;x=t=0.;dt=5e-6;o=[];n=0
    while v>0:
        if n%100==0:o.append([round(x,4),round(v,3)])
        v-=k*(U+v)**2/m*dt;x+=v*dt;n+=1
    return o+[[round(x,4),0]]
json.dump(dict(stack=stack(),dur=round(t+.3,3),lines=tl,ch=chs),open(out+'/timeline.json','w'),ensure_ascii=False);print('合計',t,'声',sum(len(r[0]) for r in R if r)/48000);print(chs)
