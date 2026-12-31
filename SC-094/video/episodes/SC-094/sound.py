# SC-094 の音。曲は全部このファイルで作るオリジナル（既存曲・放送の音は使わない）
LOUD=();HOT=(0,0);LOFI=None;BGD=.42
VG={'0m':1.15,'5c':1.25,'3w':.55,'3u':.6,'3g':.75,'2x':1.1,'5d':.95}
nt=lambda n:440*2**((n-69)/12)
def cem(n,d=.5,g=1): # チェンバロ風：はじく音＋細かい倍音
    y=tone(nt(n),d,.0015,7,(1,.75,.6,.45,.35,.25,.18,.12));y[:120]+=rng.standard_normal(120)*.25;return y*g*.3
def syn(n,d=.16):t=T(d);return (np.sign(np.sin(2*np.pi*nt(n)*t))*.35+np.sin(2*np.pi*nt(n)*t)*.6)*np.exp(-9*t)*np.minimum(t/.003,1)*.4
def pad(ns,d):t=T(d);return sum(np.sin(2*np.pi*nt(n)*t+i)+.4*np.sin(2*np.pi*nt(n)*1.004*2*t) for i,n in enumerate(ns))*np.minimum(t/.06,1)*np.minimum((d-t)/.08,1)*.1
def compose():
    m=np.zeros(N)
    def put(y,t,g=1):add(m,y,t,g)
    def fade(b,a,z): # a〜zだけ鳴らし、終わりを短く切る
        e=np.interp(np.arange(N)/SR,[a-.001,a,z-.05,z],[0,1,1,0]);return b*e
    def menuet(a,z,bpm=132,key=62,seed=0,g=1,mode=(0,4,7),drum=False):
        nonlocal m
        b=np.zeros(N);q=60/bpm;pr=[(0,4,7),(5,9,12),(7,11,14),(0,4,7),(9,12,16),(2,5,9),(7,11,14),(0,4,7)];mel=[12,16,14,12,11,14,None,19,17,16,14,16,12,None,14,11];t=a;i=0
        while t<z:
            c=pr[(i//8+seed)%8];k=(0,2,1,2)[i%4];add(b,cem(key-12+c[k],.4),t,.5)
            if i%2==0:
                n=mel[(i//2+seed*3)%16]
                if n is not None:add(b,cem(key+n,.7),t,.85)
            if drum:
                if i%4==0:add(b,sweep(130,48,.16,16),t,.4)
                if i%4==2:add(b,noise(.09,1200,6000,38),t,.13)
            t+=q/2;i+=1
        m+=fade(b,a,z)*g
    def pop4(a,z,bpm,keyf,prog,g=1,dense=True,dark=False):
        nonlocal m
        b=np.zeros(N);q=60/bpm/4;t=a;i=0
        while t<z:
            K0=keyf(t);c=[K0+x for x in prog[(i//8)%len(prog)]]
            if i%4==0:add(b,sweep(150,46,.17,14),t,.75)
            if i%8==4:add(b,noise(.14,900,6500,26),t,.42)
            if i%2==1:add(b,noise(.03,7000,14000,110),t,.12)
            if i%(3 if dark else 2)==0:add(b,tone(nt(c[0]-24),.2,.004,8,(1,.6,.3,.2)),t,.5)
            if dense or i%4 in(0,3):add(b,syn(c[(i*(5 if dark else 7)+i//8)%3]+12+(12 if i%4==3 and not dark else 0)),t,.42)
            if i%8==0:add(b,pad(c,q*8),t,.8)
            t+=q;i+=1
        m+=fade(b,a,z)*g
    M=[(0,4,7),(7,11,14),(9,12,16),(5,9,12)];Mi=[(0,3,7),(-4,0,3),(3,7,10),(-2,2,5)];M2=[(5,9,12),(7,11,14),(4,7,11),(9,12,16)]
    # 導入：速すぎるチェンバロ＋ドラム。カットの変わり目で調も変わる
    pop4(0,A('1b')-.1,184,lambda t:[62,65,63,67,66,62][sum(t>=c for c in(.42,.78,1.12,1.45,1.78))],M,1.0)
    for k in range(int((A('1b')-.15)/.055)):put(cem(74+[0,4,7,12,11,7,5,2][k%8]+(k//8)%3*2,.2),k*.055,.55)
    menuet(A('1b')-.1,A('2a')-.14,184,62,3,.9,drum=True)
    # 1組目：画面の床と同じ所で レ→ミ♭→ド→ミ と転調する
    T0=A('2b')-.11;ks=[(0,62),(T0+1.17,63),(T0+1.95,60),(A('2x')-.02,64)]
    pop4(A('2a')-.14,A('2d')-.12,150,lambda t:[k for a,k in ks if t>=a][-1],M,1.05)
    menuet(A('2d')-.12,A('2g')-.12,126,64,1,.55);menuet(A('2g')-.12,A('3a')-.14,132,64,4,.7)
    pop4(A('3a')-.14,A('3c')-.05,128,lambda t:57,Mi,1.0,dark=True)
    pop4(A('3e')-.12,A('3w')-.08,104,lambda t:57,Mi,.5,dense=False,dark=True)
    pop4(A('4a')-.14,A('4c')-.1,138,lambda t:60,M2,.95)
    menuet(A('4c')-.1,A('4d')-.12,112,65,2,.75);menuet(A('4e')-.05,A('4g')-.15,140,65,0,.65,drum=True)
    menuet(A('3i')-.3,Z('3i')+.1,132,57,2,.6)
    # 「今だ。」：猛スピードの作曲
    a=A('4g')-.12;run=[0,2,4,5,7,9,11,12,14,16,17,19,21,23,24,26]
    for k in range(int((A('5a')-.15-a)/.05)):put(cem(65+run[k%16]-(12 if (k//16)%2 else 0),.3),a+k*.05,.5+.4*(k%4==0))
    menuet(A('5a')-.1,Z('5b')+.05,104,62,5,.5) # 歌う直前で音楽を止める。以後は最後まで無音
    m/=np.abs(m).max();return np.stack([m,np.concatenate([np.zeros(300),m[:-300]])],1)*.40
def cues():
    global BGM2
    BGM2=compose()
    put=lambda x,t,g:add(fx,x/np.abs(x).max(),t,g)
    S1=Z('5c');TU=S1+1.25;TW=TU+.35;TP=TW+1.25;TC=TP+.3
    crash=lambda d=.7:noise(d,900,12000,6)+sum(tone(f,d,.001,9) for f in(523,811,1307,2093))*.25
    put(sweep(90,700,.4,1),0,.22);sfx('thud',.0,.5);put(crash(.6),.02,.24)
    sfx('thud',.42,.45);sfx('boing',.44,.3)
    for k in range(6):sfx('clack',.79+k*.055,.24)
    put(crash(.4),.80,.14);sfx('ding',1.14,.22)
    put(sweep(300,1500,.33,1),1.45,.12);sfx('whoosh',1.45,.3);sfx('whoosh',1.62,.3)
    sfx('thud',1.78,.5);put(crash(.9),1.78,.26);sfx('brass',1.8,.26)
    for k in range(10):sfx('pop',.8+k*.13,.09)
    sfx('shutter',A('1b')-.12,.3);sfx('thud',A('1b')-.08,.4)
    TM=A('1b')+1.75;sfx('whoosh',TM-.05,.28);sfx('thud',TM,.3)
    for k in range(9):sfx('pop',TM+.05+k*.16,.09)
    sfx('shutter',A('1c')-.1,.2)
    for i in('2a','3a','4a'):
        sfx('whoosh',A(i)-.2,.28);sfx('thud',A(i)-.08,.4);c=FX['cheer'](1.1);put(c*np.exp(-1.2*T(1.1)),A(i)-.05,.12)
    T0=A('2b')-.11;sfx('shutter',T0,.25)
    for k in range(int((A('2x')-T0)/.165)):sfx('step',T0+.05+k*.165,.09)
    for d in(1.17,1.95):sfx('boing',T0+d,.26);sfx('ding',T0+d+.03,.1)
    sfx('boing',A('2x')-.02,.4);sfx('whoosh',A('2x')+.05,.3)
    sfx('sad',A('2e')+.0,.07);sfx('clack',A('2f')+1.1,.16)
    sfx('whoosh',A('2g')-.15,.22);sfx('pop',A('2g')+.4,.1);sfx('pop',A('2g')+.7,.1)
    sfx('shutter',A('3e')-.12,.25)
    for i in('3w','3u','3g'):sfx('pop',A(i)-.05,.18)
    sfx('ding',Z('3g')+.02,.22);sfx('whoosh',A('3i')-.3,.25);sfx('boing',A('3i')-.15,.28);sfx('ding',A('3i')+.05,.16)
    sfx('shutter',A('4b')-.1,.25)
    for k in range(3):sfx('pop',A('4b')+.15+k*.75,.15)
    sfx('shutter',A('4c')-.1,.22);sfx('boing',A('4d')-.1,.28)
    for k in range(22):sfx('zipper',A('4g')-.05+k*.05,.05)
    sfx('whoosh',A('4g')+.1,.25);sfx('pop',A('4g')+.2,.12)
    sfx('sniff',Z('5b')+.08,.16) # 息を吸う
    # 沈黙：部屋のごく小さな環境音だけを敷く（ぶつ切れに聞こえないように）
    rm=filt(rng.standard_normal(int((tl['dur']-S1+.1)*SR)),'lowpass',350);put(rm*np.minimum(np.arange(len(rm))/SR/.2,1),S1-.05,.010)
    sfx('tick',S1+.55,.05);sfx('tick',S1+.92,.09)
    put(sweep(180,520,.4,3),TU,.10)
    for k in range(5):sfx('step',TW+.05+k*.24,.18)
    for k in range(6):sfx('step',TW+.35+k*.16,.05)
    put(sweep(900,160,.28,6),TP+.05,.16);sfx('pop',TC-.02,.16)
