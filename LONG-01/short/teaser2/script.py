# 予告編2（笑える版）。金額は最初に出し、オチの一言だけピー音で隠す。書き方は ../../draft/script.py と同じ
R=lambda cam='ore',**k:['room',dict(cam=cam,**k)]
V=lambda s,**k:['vcg',dict(s=s,**k)]
T1,T3=.029333,.409;L=[]
def s(who,cap,tts=None,pre=.25,v=None,b=None,**k):L.append((who,cap,tts or str(cap).replace('\n',''),pre,v,b,k))
L.append(('#','予告編2'))
L.append(('n','フリーレンの防御魔法を\n本気で作ると、お値段……','フリーレンのぼうぎょ魔法を、本気で作ると、おねだん、',.05,V('P',hook=1),'none',dict(fx=f'stack:-.004:{T1}:2.0')))
s('n','約2480万円！','やく、にせんよんひゃくはちじゅうまんえん！',.1,['cost',dict(q=1)],'idea',fx='hit')
s('w','……は？','は？',.35,R('wife'),'none')
s('o','じゃ、作りまーす！','じゃ、作りまーす！',.3,R('ore',mood=1,arms='up',jump=1),'pop')
s('-',1.5,v=['egg',dict(a=.3,c=1)],b='none',fx='egghit:.45')
s('w','それ、今日の晩ごはん。','それ、きょうのばんごはん。',.05,R('wife'))
s('-',.8,v=['egg',dict(a=.5,c=2)],fx='egghit:.25')
s('-',.8,v=['egg',dict(a=.5,c=3)],fx='egghit:.25')
s('w','卵、もう3個目だよ。','たまご、もうさんこめだよ。',.1,R('wife'))
s('o','じゃあ、盾を86枚、\n並べまーす！','じゃあ、たてを、八十六枚、並べまーす！',.3,R('ore',mood=1,arms='up',jump=1),'pop')
s('w','……ブロワ、516台。','ブロワ、ごひゃくじゅうろくだい。',.25,V('G'),'none',fx='lights')
s('-',.3)
s('w','それ、','それ、',.3,R('wife'))
s('-',.85,v=R('wife',pi=1),fx='beep')
s('w','で、よくない？','で、よくない？',.05,R('wife'))
s('-',2.4,v=R('cat',solo=1,end='答えは'),fx='ding')
