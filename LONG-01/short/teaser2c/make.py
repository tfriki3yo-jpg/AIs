# 予告編2 音ハメ版の時間軸。 python make.py <出力フォルダ>（先に tts.py）
# 曲（動画には入れない）: テンポ87.2。h=半拍、小節の頭は 7,15,23,…番目の半拍。りきの録画から測った値
import json,sys
O=sys.argv[1];t=json.load(open(O+'/timeline.json'));src={l['cap']:l for l in t['lines'] if 'cap' in l}
h=.344155;O0=.038-.398   # O0=曲の頭の位置。りきが付けた曲が0.398秒進んでいたので（録画から測定）、動画を曲に合わせる
B=lambda b:round(O0+b*h,4) if b else 0.
SK=t['stack'];TB=[next((j for j,p in enumerate(SK) if p[0]>=(i+.5)*.1-.037),0)*5e-4 for i in range(86)]
T3=.409;out=[]
def s(a,b,v=None,fx=None,cap=None,d=0.):
    e=dict(i=900+len(out),s='-',ch='',v=v or out[-1]['v'],new=bool(v),b='none',fx=fx,at=B(a),end=B(b))
    if cap:
        q=src[cap];n=q['t1']-q['t0'];e.update(i=q['i'],s=q['s'],cap=cap,t0=round(B(a)+d,3),t1=round(B(a)+d+n,3),env=q['env'])
    out.append(e)
V=lambda n,**k:['vcg',dict(s=n,**k)]
R=lambda cam,**k:['room',dict(cam=cam,**k)];UP=dict(mood=1,arms='up',jump=1)
HT=lambda n:'hits:'+','.join('%.4f'%(i*h/2) for i in range(n))
# つかみ: 盾を半拍に2枚ずつ割る
HD=[max(0,round(B(1)+i*h/2,4)) for i in range(12)]
s(0,7,V('P',mp=[[q,TB[i]] for i,q in enumerate(HD)]+[[B(7),TB[12]-2e-4]]),'hits:'+','.join(map(str,HD)),'フリーレンの防御魔法、\n作ると……',.05)
s(7,13,['cost',dict(q=1,go=1)],'hit','約2480万円！')
s(13,15,R('wife'),None,'……は？',.08)
s(15,19,R('ore',**UP),None,'じゃ、作りまーす！')
s(19,23,['egg',dict(a=.75-2*h)],'egghit:%.3f'%(2*h))
s(23,28,R('wife'),None,'それ、今日の晩ごはん。',.05)
s(28,31,R('ore',**UP),None,'盾、86枚！')
s(31,33,['cnt',dict(b=2*h)],'thud');s(33,35,None,'thud');s(35,37,None,'thud');s(37,39,None,'hit')
m=6;s(39,42,V('P',mp=[[i*h/2,TB[12+i]] for i in range(m)]+[[3*h,TB[12+m]-2e-4],[4*h,T3],[6*h,TB[84]],[8*h,T3+50/1440]]),HT(m))
s(42,43,None,f'stack:{TB[12+m]-2e-4:.5f}:{T3}:{h:.4f}');s(43,45,None,'hits:0');s(45,47,None,'hits:0!')
s(47,52,V('G'),'lights','……ブロワ、516台。')
s(52,55,R('wife'),None,'それ、',.25)
s(55,57.5,R('wife',pi=1),'beep')
s(57.5,63,R('wife'),None,'で、よくない？',h/2)
s(63,71,R('cat',solo=1,end='答えは',go=2*h),'ding')
t.update(lines=out,dur=round(B(71)*24)/24,beat=[round(B(1),4),2*h],hits=[B(x) for x in(7,21,31,33,35,37,39,43,45,47)],room=.012);json.dump(t,open(O+'/timeline.json','w'),ensure_ascii=False)
print('長さ',t['dur'],'はみ出し',[(l['cap'],round(l['t1']-l['end'],2)) for l in out if 'cap' in l and l['t1']>l['end']])
