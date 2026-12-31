# SC-095 の音。曲は自作のゲームふう(134BPM)。『夜の踊り子』のメロディーは使っていない。STOPで完全に止める
LOUD=();HOT=(0,0);LOFI=None;BGD=.40
TO=Z('15c')+.35;TX=A('16')-.5;STOP=TX-3.1;TB=STOP-1.9;BT=60/134
VG={'16':.9}
def put(x,t,g):add(fx,x/np.abs(x).max(),t,g)
def sq(f,d,duty=.5,dec=5):
    t=T(d);x=sum(np.sin(np.pi*k*duty)/k*np.cos(2*np.pi*f*k*t) for k in range(1,12) if f*k<14000);return x*np.exp(-dec*t)*np.minimum(t/.003,1)
def song():
    o=np.zeros(N);q=BT/4;M=lambda n:440*2**((n-69)/12)
    ch=[(57,60,64),(53,57,60),(55,59,62),(52,55,59)] # Am F G Em
    me=[76,None,74,72,None,72,74,None,69,None,None,67,69,None,72,None, 77,None,76,72,None,69,72,None,74,None,None,72,69,None,None,None, 74,None,74,71,None,67,71,None,79,None,77,None,74,None,71,None, 71,None,72,71,None,67,64,None,67,None,71,None,76,None,None,None]
    i=0;t=0
    while t<STOP:
        c=ch[(i//16)%4];s=i%16
        full=t<A('2')-.15 or A('6')-.2<=t<A('8')-.2 or t>=TO;mid=not full
        hot=t>=TO
        if s%4==0:add(o,sweep(135,46,.2,13),t,.75 if full else .4)
        if s%8==4 and full:add(o,noise(.13,900,6000,30),t,.4)
        if s%4==2:add(o,noise(.05,6000,14000,70),t,.2)
        if hot and s%2==1:add(o,noise(.03,7000,15000,120),t,.12)
        if s%4!=0 or mid and s%8==0:add(o,sq(M(c[0]-24),q*.95,.5,6),t,.34)
        if s%2==0:add(o,sq(M(c[(s//2)%3]+12),.16,.25,14),t,.12)
        n=me[i%64]
        if n and full:add(o,sq(M(n),.26,.25,5),t,.26);add(o,sq(M(n)*1.004,.26,.25,5),t+.004,.14)
        if n and hot:add(o,sq(M(n-12),.22,.5,6),t,.16)
        i+=1;t=i*q
    o/=np.abs(o).max();c=int(STOP*SR);o[c:]=0;o[c-240:c]*=np.linspace(1,0,240);o*=.34
    return np.stack([o,np.concatenate([np.zeros(260),o[:-260]])],1)
def coin(t,g=.16):add(fx,sq(988,.08,.5,8),t,g);add(fx,sq(1319,.35,.5,7),t+.07,g)
def cur(t,g=.12):add(fx,sq(880,.05,.25,20),t,g)
def fan(t,g=.17):
    for k,(n,d) in enumerate(((67,.09),(72,.09),(76,.09),(79,.5))):
        for h in(0,4 if n<79 else 5):add(fx,sq(m(n+h),d+.12,.25,5),t+k*.095,g)
def cues():
    global BGM2
    BGM2=song()
    for a in(.15,.55,1.0,1.6):sfx('pop',a,.2)
    put(noise(3.4,300,2600,.2,.2),.0,.05)
    sfx('whoosh',A('2')-.2,.25);sfx('ding',A('2')+.45,.13);sfx('pop',A('2')+.2,.14);sfx('pop',A('2')+.7,.14)
    sfx('whoosh',A('3')-.32,.22);cur(A('3')+.28);cur(A('4')+.22);cur(A('4')+.75);sfx('thud',A('5')+.4,.4);cur(A('5')+.42)
    for k in range(5):add(fx,sq(m(72+k*3),.09,.25,12),A('5b')+.5+k*.045,.12)
    cur(A('5b')+.98,.16)
    a,b=A('6')-.2,A('8')-.2;put(noise(b-a,250,2400,.05,.3),a,.06)
    for q in(.35,.9,1.5,2.0):sfx('pop',A('6')+q,.17)
    sfx('ding',A('7')+.75,.14)
    for k in range(6):add(fx,sq(m(67+k*2),.1,.25,12),A('7')+1.9+k*.06,.11)
    a=A('8');sfx('shutter',a-.2,.22);sfx('thud',a+.55,.5);sfx('drop',a+.75,.2);sfx('whoosh',a+1.15,.2);sfx('ding',a+1.95,.16)
    a=A('9');sfx('shutter',a-.13,.22);put(noise(1.4,300,3000,1.2,.1),a-.05,.12);sfx('whoosh',a+1.4,.2);sfx('sad',a+1.55,.2)
    sfx('boing',A('9b')-.1,.25);sfx('thud',A('9b')-.1,.3)
    a=A('10');sfx('shutter',a-.18,.2)
    for k in range(28):sfx('tick',a+1.5*k/28,.09)
    sfx('ding',a+1.45,.12);sfx('whoosh',A('11')+.05,.2);sfx('thud',A('11')+1.17,.55)
    a=A('13a');sfx('whoosh',a-.2,.25)
    for k in range(30):cur(a+.5+k*.03,.045)
    for k in range(26):add(fx,sq(m(60+k*.7),.05,.25,16),a+1.0+1.9*k/26,.09)
    fan(a+2.9);coin(A('13b')+1.2)
    sfx('ding',Z('13b')+.42,.26);sfx('pop',Z('13b')+.4,.2)
    a=A('15a')-.12;b=A('15c')+.25;x=noise(b-a,200,2200,.02,.1)+.4*sum(np.sin(2*np.pi*f*T(b-a)) for f in(196,392));put(x,a,.045)
    sfx('pop',A('15a')+.35,.15);sfx('pop',A('15a')+.9,.15);sfx('pop',A('15b')+.2,.15);sfx('clack',b,.16)
    sfx('whoosh',TO-.05,.25)
    k=0;t=TO
    while t<STOP:sfx('clack',t,.05+.05*rng.random());t+=.045+.05*rng.random()
    coin(TO+1.25,.18)
    for k in range(9):sfx('step',TB+k*.13,.3)
    for f in(98,104):add(fx,sq(f,.9,.5,2.5),TB+.45,.2)
    # 音楽停止 → 静けさ(空調だけ)。気づかず踊る足音が2つ、キュッ、時計
    sfx('clack',STOP,.3);d=TX-STOP;t=T(d);put(filt(rng.standard_normal(len(t)),'lowpass',300)*np.minimum(t/.05,1),STOP,.022)
    for q in(.12,.55):sfx('step',STOP+q,.22)
    t=T(.16);put(np.sin(2*np.pi*np.cumsum(1500+900*t/.16)/SR)*np.exp(-9*t)*np.minimum(t/.01,1),STOP+1.0,.07)
    for q in(1.5,2.0,2.5,3.0):sfx('tick',STOP+q,.10)
    sfx('thud',TX,.4)
