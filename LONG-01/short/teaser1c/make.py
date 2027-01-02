# 音ハメ版の時間軸。 python make.py <出力フォルダ>（先に tts.py）
# 曲（動画には入れない。YouTubeの編集画面で付ける）の拍: テンポ104、1拍目は0.036秒。りきの録画から測った値
import json,sys
O=sys.argv[1];t=json.load(open(O+'/timeline.json'));src={l['cap']:l for l in t['lines'] if 'cap' in l}
T=60/104;B=lambda b:round(.036+b*T,4) if b else 0.
SK=t['stack'];TB=[next((j for j,p in enumerate(SK) if p[0]>=(i+.5)*.1-.037),0)*5e-4 for i in range(86)]
T3=.409;out=[]
def s(a,b,v,fx=None,cap=None,d=0.):
    e=dict(i=900+len(out),s='-',ch='',v=v,new=True,b='none',fx=fx,at=B(a),end=B(b))
    if cap:
        q=src[cap];n=q['t1']-q['t0'];e.update(i=q['i'],s=q['s'],cap=cap,t0=round(B(a)+d,3),t1=round(B(a)+d+n,3),env=q['env'])
    out.append(e);return e
def more(a,b,fx=None,cap=None,d=0.):e=s(a,b,out[-1]['v'],fx,cap,d);e['new']=False
V=lambda n,**k:['vcg',dict(s=n,**k)]
# りきの希望（もやもやの修正）: お母さんの場面を外し、魔法で盾が拍ごとに割れる→6拍目で受け止める。CGの時刻は beatk.py
MB=[i/2 for i in range(6)]+[3+i/4 for i in range(11)]
s(0,4,V('M',beat=1),'magic:%.4f:'%(6*T)+','.join('%.4f'%(b*T) for b in MB),'ゾルトラーク。',.05);more(4,8,None,'止まれえええ！',.0)
s(8,12,['words',{}],'hit')
for i in range(3):s(12+i,13+i,['fail',dict(n=i+1,x=T/2)],'thud@%.3f'%(T/2))
s(15,18,['egg',dict(a=.75-T,big=1)],'egghit:%.3f'%T)
s(18,24,V('X',k=5),'tick');more(20,24,'hit');out[-2]['end']=B(20)
s(24,28,['cnt',{}],'thud');[more(b,b+1,'thud' if b<27 else 'hit') for b in(25,26,27)];
for k,e in enumerate(out[-4:]):e['end']=B(25+k)
s(28,30,['room',dict(cam='ore',mood=1,arms='up',jump=1)],None,'いっけえええ！',.0)
s(30,32,V('P',hold=1),'hush')
# 盾: 最初の12枚を16分音符ごとに割る → 早送り → 残り2枚 → 最後の1枚に迫る
n=12;mp=[[i*T/4,TB[i]] for i in range(n)]+[[3*T,TB[n]-2e-4],[4*T,T3],[6*T,TB[84]],[8*T,T3+50/1440]]
s(32,35,V('P',mp=mp),'hits:'+','.join('%.4f'%(i*T/4) for i in range(n)))
more(35,36,f'stack:{TB[n]-2e-4:.5f}:{T3}:{T:.4f}');more(36,38,'hits:0');more(38,40,'hits:0!')
s(40,44,['black',{}],'blackout');more(41,44,None,'止まるのか。',.0);out[-2]['end']=B(41)
s(44,48,['end',dict(go=1)],'hit');more(45,48,None,'続きは、本編で！',.2);out[-2]['end']=B(45)
s(48,50,['room',dict(cam='eggplay',dt=T-.42)],'paw@%.3f'%(T-.2));more(50,52,'egg')
t.update(glass=[round(.036+b*T,4) for b in MB],hits=[B(x) for x in(6,7,16,20,27,32,38,44)],lines=out,dur=round(B(52)+.1,3),beat=[.036,T]);json.dump(t,open(O+'/timeline.json','w'),ensure_ascii=False);print('長さ',t['dur'],[l['cap'] for l in out if 'cap' in l and l['t1']>l['end']])
