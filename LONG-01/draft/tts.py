# script.py → 声(wav) と timeline.json。 python tts.py <出力フォルダ>
import sys,json,urllib.request as U,urllib.parse as P,io,os,numpy as np
from scipy.io import wavfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.environ.get('SCRIPT_DIR') or os.path.dirname(os.path.abspath(__file__)));from script import L
out=sys.argv[1];os.makedirs(out+'/voice',exist_ok=True);B='http://localhost:50021'
VO=dict(o=(11,1.2,0.,1.35),w=(16,1.32,0.,.85),n=(8,1.18,.02,1.3),c=(13,1.28,0.,1.05))   # c=猫の解説（青山龍星）
def post(p,d=None):return U.urlopen(U.Request(B+p,data=json.dumps(d).encode() if d is not None else b'',headers={'Content-Type':'application/json'})).read()
def voice(a):
    i,l=a
    if l[0] not in VO:return None
    id_,sp,pi,it=VO[l[0]];k=l[6];key=json.dumps([l[0],l[2],k.get('soft'),k.get('big'),VO[l[0]]]+([k['kana'],k.get('sp')] if 'kana' in k else [k['sp']] if 'sp' in k else []),ensure_ascii=False);f=f'{out}/voice/{i}'
    if os.path.exists(f+'.key') and open(f+'.key').read()==key:sr,w=wavfile.read(f+'.wav');return w,'(同じ)'
    q=json.loads(post(f'/audio_query?speaker={id_}&text='+P.quote(l[2])))
    if k.get('soft'):sp,it=1.18 if l[0]=='w' else 1.06,.85
    if k.get('big'):it=1.7
    sp=k.get('sp') or sp
    if 'kana' in k:q['accent_phrases']=json.loads(post(f'/accent_phrases?speaker={id_}&is_kana=true&text='+P.quote(k['kana'])));sp=k.get('sp') or sp   # 読みとアクセントを直接決める
    q.update(speedScale=sp,pitchScale=pi,intonationScale=it,prePhonemeLength=.02,postPhonemeLength=.03,outputSamplingRate=48000,outputStereo=False,pauseLengthScale=.65)
    sr,w=wavfile.read(io.BytesIO(post(f'/synthesis?speaker={id_}',q)));w=w.astype(np.float32)/32768;wavfile.write(f'{out}/voice/{i}.wav',sr,w);open(f+'.key','w').write(key);return w,q['kana']
with ThreadPoolExecutor(2) as ex:R=list(ex.map(voice,enumerate(L)))
TAIL=[('力は、4倍',.4),('約3倍の力',.4),('約14センチ、それました',.4),('ほとんど遅くならず',.4),('受け止めてはくれません',.5),('約350倍',.5),('押し返す力は、ほとんど',.4),
 ('約3.4メートル',.6),('秒速9.5メートル',.6),('約0.2秒',.7),('約0.1秒',.6),('3.1メートル',1.2),('わずか30センチ',.5),('卵は割れて',1.0),('距離は、\n1メートル',.4),('卵に届きます',.5),('約48センチ',.8),('8.5メートル。',.4),('10センチ後ろ',.5),('半分もありません',.6),('守れました',.7),('約12センチ',.5),('50倍以上です',.4),('平均は、約0.34',.3),('押されやすい、という',.4),('約245メートル',.6),('約25倍',.6),
 ('時速1.1キロ',.3),('110キロ',.5),('よく効きます',.5),('まだ、時速70キロ',.4),('0キロ。',.9),('90枚。',.4),('約420倍',.6),('約35分の1',.6),('風を集めます',.5),('1割から2割',.4),('10センチおきに並べます',.4),
 ('バケツリレー',.4),('横へ逃がします',.4),('約14軒分',.5),('ときだけ、回します',.4),('最後の1枚です',.7),('約7キロだけ',.5),('風が止めています',.5),('風の量は、6倍',.5),('計算では、超えました',.4),('0.48秒です',.5),('速く動く、空気です',.4),('時速、約356キロ',.4),('計算する。',.4),('約719万円',.4),('約76万円',.3),('約33万円',.3),('430万円',.3),('150万円',.3),('約2480万円',1.0)]
t=0;tl=[];ch='';v=['black',{}];b='none';chs=[]
for i,(l,r) in enumerate(zip(L,R)):
    if l[0]=='#':ch=l[1];chs.append([round(t,2),ch]);continue
    st=t;nv=l[4] is not None;v=l[4] or v;b=l[5] or b;e=dict(i=i,s=l[0],ch=ch,v=v,new=nv,b=b,fx=l[6].get('fx'),at=round(st,3))
    if r:
        w,k=r;t+=l[3];h=4000;env=[float(np.sqrt(np.mean(w[j:j+h]**2))) for j in range(0,len(w),h)];m=max(env);e.update(cap=l[1],t0=round(t,3),t1=round(t+len(w)/48000,3),env=[round(x/m,2) for x in env]);t+=len(w)/48000+.12;print(f'{i} {e["t0"]:.1f} {k}')
    else:t+=l[1]
    if r:t+=next((x for k_,x in TAIL if k_ in l[1]),0)   # 大事な数字のあとの間（絵と曲はそのまま続く）
    e['end']=round(t,3);tl.append(e)
def stack(m=.145,d=.074,v=40.,U=99.,cd=.341):
    # 正面の風（秒速99m）の中を進む野球ボール。空気の抵抗だけの計算。0.5ミリ秒ごとの[位置,速さ]
    k=.5*1.2*cd*3.14159265*d*d/4;x=t=0.;dt=5e-6;o=[];n=0
    while v>0:
        if n%100==0:o.append([round(x,4),round(v,3)])
        v-=k*(U+v)**2/m*dt;x+=v*dt;n+=1
    return o+[[round(x,4),0]]
SK=stack();tc=lambda i:next(j for j,p in enumerate(SK) if p[0]>=(i+.5)*.1-.037)*5e-4
# 本番CGの時刻の範囲（test/barrier.py の SH と同じ）。台本の stack:@B などを数字に置きかえる
WN=dict(B=(tc(36)-.02,60),C=(tc(66)-.0009,600),D=(len(SK)*5e-4-5e-4-.070,30),I=(.0654,60),J=(.1057,15.5),K=(.1433,60),O=(.18705,11.3),Q=(.2449,50),R=(.3132,40),W=(-16/24,1))
for e in tl:
    if (e['fx'] or '').startswith('stack:@'):k=e['fx'][7];D_=float(e['fx'][9:]);e['fx']=f'stack:{WN[k][0]:.5f}:{WN[k][0]+D_/WN[k][1]:.5f}:{D_}'
def eg_(n):   # scenes.js の trial と同じ式: n枚の盾を出た球が、10cm後ろの卵に当たる時刻
    j=next(j for j,q in enumerate(SK) if q[0]>=n*.1);return .3+1.2/40*4.6+(j*5e-4+.1/SK[j][1])*4.6
for e in tl:
    if (e['fx'] or '').startswith('egghit:@'):e['fx']=f"egghit:{eg_(int(e['fx'][8:])):.3f}"
json.dump(dict(win=WN,stack=SK,dur=round(t+.3,3),lines=tl,ch=chs),open(out+'/timeline.json','w'),ensure_ascii=False);print('合計',t,'声',sum(len(r[0]) for r in R if r)/48000);print(chs)
