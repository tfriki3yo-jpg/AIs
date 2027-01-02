# 下書き用の音。 python mix.py <出力フォルダ> <ChatGPTの初期素材(Shieldなど)> <ChatGPTの納品(LONG-01/audio/materials)>
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
O,BS,MA=sys.argv[1:4];tl=json.load(open(O+'/timeline.json'));sr=48000;N=int(tl['dur']*sr);r=np.random.default_rng(3);LN=tl['lines']
F=lambda x,a,b=None:sosfilt(butter(2,[a,b] if b else a,'band' if b else 'low',fs=sr,output='sos'),x,axis=0)
T=lambda d:np.arange(int(d*sr))/sr
tone=lambda f,d,dec=6,h=(1,):sum(g*np.sin(2*np.pi*f*(i+1)*T(d)) for i,g in enumerate(h))*np.exp(-dec*T(d))*np.minimum(T(d)/.004,1)
nz=lambda d,a,b,dec,at=.003:F(r.standard_normal(len(T(d))),a,b)*np.exp(-dec*T(d))*np.minimum(T(d)/at,1)
def sw(a,b,d,dec):t=T(d);return np.sin(2*np.pi*np.cumsum(a*(b/a)**(t/d))/sr)*np.exp(-dec*t)
def ld(f):return sf.read(f'{BS}/{f}.wav')[0]
def ma(f):return sf.read(f'{MA}/{f}.wav')[0]
# 盾が割れる音は crack.py（計算で作った音）。冒頭の魔法=A、本番の86枚=C（りきが選んだ）
from crack import one as CK;from functools import lru_cache;CK=lru_cache(None)(CK);NL=86;LAST=next(i for i in range(NL,0,-1) if tl['stack'][-1][0]>(i+.5)*.1-.037)
BW=ma('V5/Blower');EC=[ma(f'A7/Egg_Crack_{i}') for i in(1,2,3,4)]
fx=np.zeros((N,2));mu=np.zeros((N,2));vo=np.zeros(N)
def add(b,x,t,g=1.,nm=True):
    i=int(t*sr);x=x if x.ndim==2 else np.stack([x,x],1)
    if nm:x=x/np.abs(x).max()
    x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
fly=ld('Flyby')[:int(1.5*sr),::-1];sh=ld('Shield');sh=sh*np.interp(np.arange(len(sh))/sr,[0,4.7,5.6,8],[1,1,0,0])[:,None]
wind=lambda d,a=200,b=1600:F(r.standard_normal(len(T(d))),a,b)*np.minimum(T(d)/.4,1)*np.minimum((d-T(d))/.3,1)
shot=sw(95,60,.6,12)+nz(.6,350,5000,28)*1.2
E=dict(clack=lambda:nz(.08,900,6000,55),pop=lambda:sw(320,1100,.09,18),ding=lambda:tone(1318,.9,5,(1,.4,.2)),thud=lambda:sw(150,45,.35,9)+nz(.35,80,900,30)*.3,hit=lambda:sw(90,42,1.4,3)+nz(1.4,300,4000,14)*.8+tone(1046,1.4,3,(.2,.1,.1)),
 shot=lambda:shot,egg=lambda:np.concatenate([nz(.05,1500,9000,40),nz(.06,900,7000,45)*.7,nz(.35,300,3500,14)*.5]),blackout=lambda:np.concatenate([nz(.06,200,7000,30)*1.5,sw(220,28,1.1,2.2)*.6]),tick=lambda:np.concatenate([nz(.09,2500,9000,90)]*5),brass=lambda:sum(tone(f,.9,3,(1,.6,.45,.3,.2)) for f in(261.6,329.6,392,523.3)),win=lambda:np.concatenate([sum(tone(f*k,.16 if j<2 else .9,3,(1,.6,.4,.2)) for f in(261.6,329.6,392)) for j,k in enumerate((1,1.122,1.335))]),
 panel=lambda:tone(1180,.5,9,(1,0,.4)),whoosh=lambda:nz(.35,500,5000,5,.12),paw=lambda:np.concatenate([np.zeros(int(.2*sr)),sw(190,90,.12,30)+nz(.12,150,900,45)*.5]),sizzle=lambda:F(r.standard_normal(int(2.2*sr)),3000,11000)*np.minimum(T(2.2)/.3,1)*(.7+.3*np.sin(2*np.pi*3*T(2.2))),hush=lambda:wind(1.3,120,500),lights=lambda:sum(np.pad(tone(700+9*i,.25,16,(1,0,.3)),(int((.3+i*.038)*sr),int((86-i)*.038*sr)))[:int(3.6*sr)] for i in range(86)),fling=lambda:np.concatenate([nz(.9,150,3000,2.2,.02)]),frontstop=lambda:np.concatenate([np.zeros(int(.75*sr)),wind(2.85,200,2600)]))
def brk(ve,i=0):return CK('C',i,.6)[:int(1.5*sr)].mean(1)
def bz(d,s=0):
    # プラズマのビビビ: 低いうなりを細かく切って、パチパチを足す
    t=T(d);q=np.sign(np.sin(2*np.pi*(118+14*np.sin(2*np.pi*9*t))*t+s));g=(np.sin(2*np.pi*27*t)>-.25)*1.;n=r.standard_normal(len(t))*(r.random(len(t))>.985)
    return F(q*g*.5+n*1.6,300,6500)*np.exp(-t*3.2/d*.9)*np.minimum(t/.004,1)
E['purr']=lambda:F(r.standard_normal(int(2.5*sr)),60,420)*(.25+.75*np.clip(np.sin(2*np.pi*24*T(2.5)),0,1))*(.55+.45*np.sin(2*np.pi*.8*T(2.5)))*np.minimum(1,np.minimum(T(2.5),2.5-T(2.5))/.12)   # 猫のゴロゴロ
E['beep']=lambda:np.sin(2*np.pi*1000*T(.8))*np.minimum(1,np.minimum(T(.8),.8-T(.8))/.01)   # オチを隠すピー音
E['vanish']=lambda:sum(np.concatenate([np.zeros(int(q*.16*sr)),tone(f,2.6-q*.16,2.2,(1,.25,.12))]) for q,f in enumerate((784,988,1175,1480,1568,1976,2349,2960,3136)))+F(r.standard_normal(int(2.6*sr)),2500,9000)*np.sin(np.pi*T(2.6)/2.6)**2*.5
E.update(blip=lambda:np.concatenate([tone(1760,.07,12),np.zeros(int(.05*sr)),tone(2349,.35,7,(1,.3))]),air=lambda:np.ones(9)*1e-3,zap=lambda:bz(.75),brk=lambda:brk(.4),blower=lambda:BW*np.minimum(np.arange(len(BW))/sr/.15,1)[:,None]*np.minimum((len(BW)-np.arange(len(BW)))/sr/.6,1)[:,None],brkzap=lambda:(lambda b:np.pad(b/np.abs(b).max(),(0,max(0,len(T(.75))-len(b)))))(brk(.4))+.45*(lambda b:np.pad(b/np.abs(b).max(),(0,int(1.5*sr)-len(b))))(bz(.75)),boom=lambda:sum(np.pad(sw(70,42,.5,7),(int(sr/1.9)*k,int(sr/1.9)*(7-k))) for k in range(8)))
G=dict(purr=.3,beep=.13,vanish=.2,blip=.2,air=0,blower=.22,zap=.26,brk=.5,brkzap=.55,boom=.3,lights=.17,fling=.6,frontstop=.3,hit=.5,shot=.55,egg=.5,blackout=.5,win=.22,brass=.25,paw=.28,sizzle=.10,hush=.06,thud=.4,panel=.2,ding=.16,tick=.12)
for l in LN:
    if not l['fx']:continue
    if l['fx'].startswith('stack:'):
        # 盾が割れる音: 球が1枚ずつ通る時刻に、弱くなるほど低く大きく間をあけて鳴らす
        A_,B_,D_=map(float,l['fx'].split(':')[1:]);P=tl['stack'];add(fx,wind(D_,90,700),l['at'],.15);add(fx,np.tile(BW,(2,1))[:int(D_*sr)]*np.minimum(np.arange(int(D_*sr))/sr/.2,1)[:,None]*np.minimum((int(D_*sr)-np.arange(int(D_*sr)))/sr/.2,1)[:,None],l['at'],.10 if l['v'][1]['s'] in 'ABCDIJKOPQRW' else 0);HT=[]
        for i in range(NL):
            j=next((j for j,p in enumerate(P) if p[0]>=(i+.5)*.1-.037),None)
            if j is None or not A_<=j*5e-4<=B_:continue
            HT.append((i,l['at']+(j*5e-4-A_)/(B_-A_)*D_,P[j][1]/40))
        for m_,(i,tt,ve) in enumerate(HT):
            # 続けて割れる所は、次の音が来たら余韻を早く引いて、濁らせない
            gap=HT[m_+1][1]-tt if m_+1<len(HT) else 2.;la=i==LAST;y=CK('C',99 if la else i%14,1. if la else round(ve,1),la);c=int((min(gap,.5)+.09)*sr)
            if gap<.45 and c<len(y):y=y*np.concatenate([np.ones(c),np.exp(-np.arange(len(y)-c)/sr/.09)])[:,None]
            add(fx,y,tt,(1.25 if la else (.72+.33*(1-ve))*(.34 if gap<.012 else .6 if gap<.1 else 1.))*(.8 if l['v'][1]['s']=='W' else 1),nm=False)
            if gap>.05:add(fx,bz(.9 if B_-A_<.008 else .22,i),tt+.01,.10 if B_-A_<.008 else .05)
            if la and l['v'][1]['s']!='W':add(fx,sw(80,38,1.6,2.5),tt+.25,.5)
        continue
    if l['fx'].startswith('hits:'):   # 盾が割れる音を、決めた時刻に鳴らす（音ハメ用）。!=最後の大きい音
        for m_,q in enumerate(l['fx'][5:].split(',')):
            la=q.endswith('!');y=CK('C',99 if la else m_%14,1. if la else .6,la)
            if ',' in l['fx']:y=y[:int(.3*sr)]*np.exp(-np.arange(min(len(y),int(.3*sr)))/sr/.09)[:,None]
            add(fx,y,l['at']+float(q.rstrip('!')),1.1 if la else .8 if m_%4==0 else .5,nm=False)
        continue
    if l['fx'].startswith('magic:'):   # 音ハメ版の魔法: うなり＋決めた時刻に割れるガラス＋受け止める一撃
        _,h_,q_=l['fx'].split(':');h=float(h_);e_=next(q['at'] for q in LN if q['at']>l['at'] and q['new'])-l['at'];u=T(e_);gr=np.where(u<h,.35+.65*(u/h)**2.2,1.)*np.minimum((e_-u)/.05,1)
        ro=F(r.standard_normal((len(u),2)),70,900)*(.55+.45*np.sin(2*np.pi*(31*u+1.5*np.sin(2*np.pi*3*u))))[:,None]+.35*np.tanh(3*np.sin(2*np.pi*np.cumsum(46+30*gr)/sr))[:,None];add(fx,ro*gr[:,None],l['at'],.36)
        sz=F(r.standard_normal((len(u),2)),2200,9000)*(u>h)[:,None]*(.35+.65*(np.sin(2*np.pi*23*u)*np.sin(2*np.pi*7.3*u)>.1))[:,None]*np.exp(-(u-h).clip(0)*.5)[:,None];add(fx,sz,l['at'],.16);add(fx,CK('A',99,1.,True),l['at']+h,1.15,nm=False)
        for m_,q in enumerate(q_.split(',')):add(fx,CK('A',m_%14,.5)[:int(.3*sr)]*np.exp(-np.arange(int(.3*sr))/sr/.08)[:,None],l['at']+float(q),.75 if m_<6 else .45+.02*m_,nm=False)
        continue
    if l['fx'].startswith('beam:'):
        # 黒い攻撃魔法: 低くうなって近づき、盾に当たって「ドン、バリッ」、あとは押し合う音
        h=float(l['fx'][5:]);e_=next(q['at'] for q in LN if q['at']>l['at'] and q['new'])-l['at'];u=T(e_);gr=np.where(u<h,(u/h)**2.2,1.)*np.minimum((e_-u)/.05,1)
        ro=F(r.standard_normal((len(u),2)),70,900)*(.55+.45*np.sin(2*np.pi*(31*u+1.5*np.sin(2*np.pi*3*u))))[:,None]+.35*np.tanh(3*np.sin(2*np.pi*np.cumsum(46+30*gr)/sr))[:,None];add(fx,ro*gr[:,None],l['at'],.42)
        sz=F(r.standard_normal((len(u),2)),2200,9000)*(u>h)[:,None]*(.35+.65*(np.sin(2*np.pi*23*u)*np.sin(2*np.pi*7.3*u)>.1))[:,None]*np.exp(-(u-h).clip(0)*.5)[:,None];add(fx,sz,l['at'],.16);add(fx,CK('A',99,1.,True),l['at']+h,1.15,nm=False)
        for q in range(17):
            w_=h-1.75+.05+q*.1   # トンネルのガラスが、0.1秒に1枚ずつ割れる（test/zoltunnel.py と同じ）
            if w_>0:add(fx,CK('A',q%14,.5)[:int(.3*sr)]*np.exp(-np.arange(int(.3*sr))/sr/.07)[:,None],l['at']+w_,.10+.30*q/17,nm=False)
        for q in range(7):add(fx,CK('A',q,.4)[:int(.5*sr)]*np.exp(-np.arange(int(.5*sr))/sr/.12)[:,None],l['at']+h+.35+q*.24,.22,nm=False)
        continue
    if l['fx'].startswith('mball:'):
        # 魔法版（ブロワなし）: 冒頭の魔法と同じ音。低いうなりが近づき、小さなバリア9枚が1枚ずつ A（分厚いガラス）で割れる。時刻は test/dream.py と同じ計算
        W_=l['fx'][6:]=='V';L_=.17*8-.012;TE=2*L_/40;sl,h=(1,30/24) if W_ else (34,26/24);HT=[h+sl*(TE if i*.17/L_>=.985 else TE*(1-np.sqrt(max(0,1-i*.17/L_)))) for i in range(9)]
        e_=(2.1 if W_ else 6.4);en=HT[-1];u=T(e_);gr=np.where(u<h,(u/h)**2.2,np.where(u<en,1.,np.exp(-(u-en).clip(0)*3.5)))*np.minimum((e_-u)/.05,1)
        ro=F(r.standard_normal((len(u),2)),70,900)*(.55+.45*np.sin(2*np.pi*(31*u+1.5*np.sin(2*np.pi*3*u))))[:,None]+.35*np.tanh(3*np.sin(2*np.pi*np.cumsum(46+30*gr)/sr))[:,None];add(fx,ro*gr[:,None],l['at'],.34)
        for i,q in enumerate(HT):
            la=i==8;y=CK('A',99 if la else i,1. if la else .6,la)
            if W_ and not la:y=y[:int(.35*sr)]*np.exp(-np.arange(min(len(y),int(.35*sr)))/sr/.08)[:,None]
            add(fx,y,l['at']+q,(1.15 if la else .30 if W_ else .75),nm=False)
        continue
    if l['fx'].startswith('egghit:'):
        # 球が卵に当たる: ふわっと近づく風 → ゴッ、グシャ（超スローなので低く長め）
        q=l['at']+float(l['fx'][7:]);d=l['end']-l['at'];add(fx,wind(d,120,900),l['at'],.12)
        add(fx,sw(170,60,.4,10),q,.35);EI=globals().get('EI',-1)+1;add(fx,EC[EI%4],q,.5)
        continue
    n,_,o=l['fx'].partition('@');a=l['at'];t=a+float(o or 0);d=l['end']-a
    if l['v'][0]=='plasma' and l['v'][1]['k']==2:add(fx,wind(d+.5,150,1400),a-.3,.2)
    if l['v'][0]=='show' and l['v'][1]['k']:add(fx,wind(d,200,2200),a,.13)
    if not o and l.get('t0'):t=a+.02
    if n=='fly':add(fx,wind(d),a,.16)
    elif n in('pass','pass2','pass3'):
        # 球が卵の横を通る時刻に合わせる（映像のコマから計算）
        k=dict(**{'pass':(226-162)/(238-162),'pass2':(226-48)/(238-48)}).get(n);p=a+(d*k if k else 64.5/24);add(fx,fly,p-.329,.55);add(fx,wind(d),a,.13)
    elif n=='shield':add(fx,sh,a+231/24-198/24-2.43,.75)
    elif n=='launch':add(fx,shot,a,.7);add(fx,wind(d),a,.15)
    else:add(fx,E[n](),t,G.get(n,.2))
# 音楽: 区間ごとに。pop=軽い曲(合成) night=静かな音 brief系=ChatGPTのBriefing
m=lambda n:440*2**((n-69)/12);br=ld('Briefing')*np.array([1.12,.85]);zs=[]
# 45秒の曲を、長い場面でも途切れないようにつなぐ。40.0秒の所は7.5秒の所とほぼ同じ音（スペクトルの相関0.95）なので、そこへ戻る
A_,B_,X_=int(40*sr),int(7.5*sr),int(.3*sr);w_=np.linspace(0,1,X_)[:,None]
e_=br[:A_+X_].copy()
for _ in range(3):h=br[B_:A_+X_];e_[-X_:]=e_[-X_:]*np.sqrt(1-w_)+h[:X_]*np.sqrt(w_);e_=np.concatenate([e_,h[X_:]])
br=e_
for l in LN:
    if zs and zs[-1][2]==l['b']:zs[-1][1]=l['end']
    else:zs.append([l['at'],l['end'],l['b']])
OFF=dict(brief=0,brief2=11,brief3=14,idea=23,grand=22);prog=[(60,64,67),(57,60,64),(65,69,72),(67,71,74)]
for a,b,k in zs:
    n=int((b-a)*sr);z=np.zeros((n,2))
    def put(x,t,g):i=int(t*sr);x=x[:max(0,n-i)];z[i:i+len(x)]+=(x*g)[:,None]
    if k=='none':continue
    if k in OFF:
        x=br[int(OFF[k]*sr):];x=x[:n];z[:len(x)]=x*(1.3 if k in('grand','idea') else .85)
    elif k=='pop':
        q=60/118;i=0
        while i*q/4<b-a:
            c=prog[(i//16)%4];s=i%16;t=i*q/4
            if s in(0,6,10):put(tone(m(c[0]-24),.3,8,(1,.35,.1)),t,.10)
            if s in(0,3,6,8,11,14):put(tone(m(c[(s*5+i//16)%3]+(12 if s%4==3 else 0)),.35,12,(1,0,0,.35)),t,.055)
            if s%8==4:put(nz(.06,2000,8000,60),t,.05)
            i+=1
    elif k=='night':
        for j,t in enumerate(np.arange(0,b-a,1.5)):
            c=prog[(j//2)%4];put(tone(m(c[j%3]),2.6,1.6,(1,.25,.08)),t,.07);put(tone(m(c[0]-12),2.8,1.3,(1,.2)),t,.05) if j%2==0 else None
    f=min(.12,(b-a)/4);z*=np.interp(np.arange(n)/sr,[0,f,b-a-.08,b-a],[0 if k!='pop' else .6,1,1,0])[:,None];i=int(a*sr);z=z[:N-i];mu[i:i+len(z)]+=z
from scipy.ndimage import minimum_filter1d,uniform_filter1d
# りきがイヤホンで確認: 曲は全体に小さく、部屋の場面は低音（120Hzより下）を大きく下げる
rm=np.zeros(N)
for l in LN:
    if l['v'][0]=='room':rm[int(l['at']*sr):int(l['end']*sr)]=1
rm=np.clip(uniform_filter1d(rm,int(.08*sr)),0,1)[:,None]
from scipy.signal import butter as bt_,sosfiltfilt as sf_
hp=sf_(bt_(2,140,'high',fs=sr,output='sos'),mu,axis=0);mu=mu*(1-rm)+(hp*.9+mu*.1)*rm;BG=.64
for l in LN:
    if 'cap' in l:
        x,_=sf.read(f"{O}/voice/{l['i']}.wav");ac=x[np.abs(x)>.02];x=np.tanh(x/np.sqrt((ac**2).mean())*.15*1.5)/1.5;i=int(l['t0']*sr);x=x[:N-i];vo[i:i+len(x)]+=x
e=F(np.abs(vo),5);dk=np.clip(e/.05,0,1)[:,None];mu*=1-.58*dk;fx*=1-.35*dk;mix=mu*BG+fx*.62+vo[:,None]
import pyloudnorm as pl
M=pl.Meter(sr);mix*=10**((-15-M.integrated_loudness(mix))/20);p=np.abs(mix).max(1);nd=np.minimum(1,.8/np.maximum(p,1e-9))
mix*=uniform_filter1d(minimum_filter1d(nd,481),241)[:,None];sf.write(O+'/mix.wav',mix,sr)
v=dk[:,0]>.8;R=lambda a:20*np.log10(np.sqrt(np.mean(a**2))+1e-9);print('LUFS %.1f 最大 %.1f 声との差 %.1fdB'%(M.integrated_loudness(mix),20*np.log10(np.abs(mix).max()),R(vo[v])-R((mu*BG+fx*.62)[v])))
