# SC-004 の音の割り当て。mix.py が読み込む。戦闘曲・ドラムロール・水音もすべてここで合成（外部素材なし）
TF=A('1a')-.3;TS=.5;F0=A('4b')-.75;F1=Z('4b')-.35;B0=A('5a')-.75;G0=A('6a')-.18;GR=Z('6a')+.05;GS=Z('6a')+1.25;GO=Z('6a')+1.85;C0=A('7a')-1.2;CS=Z('7a')+.42;PL=Z('7b')+.42
LOUD=((A('2a')-.1,A('4a')-.2),(A('4a')-.05,Z('5b')+.1));HOT=(0,0);LOFI=None
VG={'7a':1.35,'1a':1.15}
def taiko(d=.6):return sweep(120,42,d,7)*1.2+noise(d,60,700,22)*.8
def battle(t0,t1,end=True): # 独自の戦闘曲(ニ短調・150BPM)。t1で断ち切る
    n=int((t1-t0)*SR);b=np.zeros(N);q=60/150/2;k=0;bass=(38,38,34,36);mel=(74,77,81,79,77,74,72,69,74,77,81,86,84,81,77,79)
    while t0+k*q<t1:
        t=t0+k*q;r=bass[(k//8)%4]
        add(b,tone(m(r),.2,.004,8,(1,.7,.5,.35,.25,.15)),t,.34)
        if k%8 in(0,3,6):add(b,taiko(),t,.85)
        if k%2:add(b,noise(.05,4000,12000,60),t,.13)
        if k%8==0:
            for n0 in(r+12,r+19,r+24,r+27 if r!=36 else r+28):add(b,tone(m(n0),q*8,.04,.9,(1,.6,.4,.28,.18,.1)),t,.085)
        add(b,tone(m(mel[k%16]),.26,.006,7,(1,.5,.6,.2,.25)),t,.13);k+=1
    i=int(t1*SR);b[i:]=0;b[max(0,i-150):i]*=np.linspace(1,0,min(150,i));return b
def wet(d,lo=250,hi=2600,a=.1): # 流れる水
    t=T(d);w=filt(rng.standard_normal(len(t)),'bandpass',[lo,hi]);mod=.6+.4*np.interp(t,np.arange(0,d+.1,.05),rng.random(len(np.arange(0,d+.1,.05))));return w*mod*np.minimum(t/a,1)*np.minimum((d-t)/.08,1)
def put(x,t,g):add(fx,x/np.abs(x).max(),t,g)
def cues():
    global music
    music*=.62;music+=battle(0,TF)*1.15+battle(C0+.05,CS)*1.15
    # 1 戦闘→停止
    sfx('whoosh',.02,.35);put(noise(.5,1500,9000,7),.42,.4);put(taiko(.8),.46,.75);put(wet(TF-TS,150,3500,.15),TS,.5);sfx('whoosh',1.1,.3);sfx('whoosh',1.65,.35)
    y=sweep(75,190,TF-1.2,0)*.6+filt(rng.standard_normal(int((TF-1.2)*SR)),'bandpass',[90,420])[:int((TF-1.2)*SR)];d=len(y)/SR;put(y*np.minimum(T(d)[:len(y)]/.3,1),1.2,.36) # 龍の唸り
    sfx('tick',TF,.3)                                   # ここで全部止まる
    for k in range(3):sfx('step',TF+.15+k*.13,.09)
    for k in range(5):sfx('step',A('1b')+k*.2,.06)
    sfx('pop',A('1b')+.45,.22)
    # 2-3 測定
    put(sweep(300,1500,.5,1),A('2a')-.2,.12);sfx('zipper',A('2a')+.7,.14);sfx('ding',A('2a')+1.2,.2)
    sfx('whoosh',A('2b')-.1,.2)
    for k in range(12):sfx('tick',A('2b')+.18+k*.1,.12)
    # 2.5 映像を止めて線を引く
    sfx('whoosh',A('2c')-.2,.18);sfx('shutter',A('2c')+.75,.4);sfx('zipper',A('2d')+.1,.16);sfx('pop',A('2d')+.7,.2);sfx('tick',A('2d')+1.25,.2);put(sweep(500,1300,.9,.5),A('2e')-.27,.08)
    for k in range(5):sfx('pop',A('2e')+.23+k*.24,.2)
    sfx('ding',A('2e')+1.5,.18)
    sfx('whoosh',A('3a')-.2,.18);sfx('zipper',A('3a')+.15,.14);sfx('clack',A('3a')+.62,.32)
    sfx('whoosh',A('3b')-.1,.2);put(sweep(400,900,1.3,.3)*np.sin(2*np.pi*12*T(1.3)).clip(0),A('3b')+.35,.07);sfx('ding',A('3b')+1.25,.16)
    sfx('whoosh',A('3c')-.25,.35);put(sweep(200,1300,.9,.5),A('3c')-.2,.12);sfx('boing',A('3c')+.72,.2);sfx('ding',A('3c')+1.0,.22)
    # 4 水
    sfx('drop',A('4a')+.2,.2);sfx('drop',A('4a')+.42,.2);put(wet(F1-F0-.1,120,3000,.2),F0+.15,.42);put(sweep(260,620,F1-F0-.2,.1)*(.5+.5*np.sin(2*np.pi*9*T(F1-F0-.2))),F0+.2,.04);sfx('thud',F1,.35);sfx('ding',F1+.02,.24)
    # 5 浴槽
    put(wet(2.35,300,3200,.1),B0+.05,.28)
    for i in range(4):sfx('pop',B0+.05+i*.6+(.57 if i<3 else .27),.2+.02*i)
    sfx('ding',B0+.05+1.8+.36,.24)
    u0=A('5b')+.05;u1=Z('5b')-.45;put(wet(u1-u0,500,4200,.1),u0,.13)
    for k in range(int((u1-u0)/.125)):sfx('tick',u0+k*.125,.13)
    for k in range(3):sfx('ding',u1+k*.12,.2)
    # 6 発表
    for k,(n0) in enumerate((62,65,69,74)):put(tone(m(n0-12),1.4,.05,1.4,(1,.6,.45,.3,.2,.1)),G0+.05,.16)
    put(taiko(.9),G0+.05,.4)
    d=GS-G0-.35;ln=T(d);roll=np.zeros(len(ln));k=0
    while k<d-.06:
        z=noise(.07,180,6000,45);i=int(k*SR);z=z[:len(roll)-i];roll[i:i+len(z)]+=z*(.8+.4*rng.random());k+=.036
    amp=np.where(ln<GR-G0-.35,.35,.35+.65*np.clip((ln-(GR-G0-.35))/1.1,0,1));put(roll*amp,G0+.35,.42)
    sfx('whoosh',GR-.05,.35);put(taiko(.9),GR+.2,.7)
    sfx('ding',GO,.3)                                   # 静寂のあと、小さく「チン」だけ
    for k in range(8):sfx('tick',GO+.48+k*.07,.12);put(tone(3100+137*(k%3),.18,.001,28,(1,.4)),GO+.48+k*.07,.09)
    # 7 風呂場
    sfx('whoosh',C0+.05,.3);sfx('zipper',C0+.4,.1);put(noise(.5,2500,11000,6),C0+.5,.16)
    put(noise(.5,1500,9000,7),A('7a')+.3,.4);put(taiko(.8),A('7a')+.34,.75);put(wet(CS-A('7a')-.35,150,3500,.1),A('7a')+.35,.42)
    put(wet(PL-CS,900,5000,.05),CS+.02,.055)            # 蛇口の水音だけが残る
    for k in range(4):sfx('step',CS+.08+k*.14,.12)
    g=sum(np.concatenate([np.zeros(int(j*.16*SR)),sweep(170+30*(j%2),90,.14,10),np.zeros(int((5-j)*.16*SR))]) for j in range(6));put(g,PL-.42,.2) # ゴボゴボ
    t=T(.24);sq=np.sin(2*np.pi*np.cumsum(900+1100*(t/.24)**.7+60*np.sin(2*np.pi*70*t))/SR)*np.minimum(t/.01,1)*np.minimum((.24-t)/.03,1);put(sq+.25*noise(.24,1500,6000,6),PL,.42);sfx('thud',PL-.01,.18)
