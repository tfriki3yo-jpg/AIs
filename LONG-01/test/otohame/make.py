# 音ハメのお試し映像の時間軸。 python make.py <出力フォルダ>（先に kyrie.py。stack は既存の timeline.json から写す）
import json,sys
O=sys.argv[1];g=json.load(open(O+'/song.wav.json'));T,B0=g['T'],g['b0'];S0=json.load(open(sys.argv[2]));SK=S0['stack'];B=lambda b:round(B0+b*T,4) if b else 0.
TB=[next((j for j,p in enumerate(SK) if p[0]>=(i+.5)*.1-.037),0)*5e-4 for i in range(86)];T3=.409;out=[];V=lambda n,**k:['vcg',dict(s=n,**k)]
def s(a,b,v,fx=None):out.append(dict(i=900+len(out),s='-',ch='',v=v,new=True,b='none',fx=fx,at=B(a),end=B(b)))
sb=g['sub'];cs=g['cs']
# 低い主題の1音ごとに1カット
for i,(a,b) in enumerate(zip(sb[:4],sb[1:5])):s(a,b,['cnt',dict(i=i)],None)
s(4,8,V('X',k=5))
H=lambda a,c:'hits:'+','.join('%.4f'%((q-a)*T) for q in c)
# 速い主題の1音ごとに盾が1枚割れる
c1=[q+8 for q in cs];s(8,20,V('P',hold=.0,mp=[[0,-.0040],[(c1[0]-8)*T,TB[0]]]+[[(q-8)*T,TB[i]] for i,q in enumerate(c1) if i]+[[12*T,TB[len(c1)+5]]]),H(8,c1))
s(20,24,['black',dict(q='来るぞ。')],'blackout')
s(24,28,V('M',side=1),None)
c2=[q+24 for q in cs];n=len(c1)+6;s(28,36,V('P',mp=[[0,TB[n]-3e-4]]+[[(q-28)*T,TB[n+i]] for i,q in enumerate(c2)]+[[6.25*T,T3],[7.3*T,TB[84]],[8*T,T3+50/1440]]),H(28,c2))
s(36,41,['black',{}],None)
h=sb[:8]+[8,20,24,25.5,27,28,32,34,35,36]
t=dict(win=S0['win'],lines=out,dur=17.0,ch=[[0,'試し']],stack=SK,beat=[B0,T],hits=[B(x) for x in h]);json.dump(t,open(O+'/timeline.json','w'),ensure_ascii=False);print('長さ',t['dur'],'1回目',len(c1),'2回目',len(c2),n)
