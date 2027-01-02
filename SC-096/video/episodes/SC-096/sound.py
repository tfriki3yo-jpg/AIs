# SC-096 の音。BGM・効果音ともすべて自作（外部の曲は使わない）
LOUD=();HOT=(0,0);LOFI=None;BGD=.5
VG={'a1':1.2,'i1':1.1,'f3':1.1,'i2':1.2,'j1':.95,'j2':.9,'k1':.75,'k2':.75,'k3':.95,'k4':.95}
def cues():
    global BGM2
    b=np.zeros((N,2));mm=lambda n:440*2**((n-69)/12)
    def put(x,t,g,p=0):
        i=int(t*SR)
        if i<0 or i>=N:return
        x=x[:N-i];b[i:i+len(x),0]+=x*g*(1-max(0,p));b[i:i+len(x),1]+=x*g*(1+min(0,p))
    box=lambda n,d=1.1:tone(mm(n),d,.003,4.5,(1,.0,.25,.12))
    piz=lambda n,d=.3:tone(mm(n),d,.003,13,(1,.45,.25,.1))
    bass=lambda n,d=.3:tone(mm(n),d,.006,8,(1,.5,.15))
    br=lambda n,d=.35:tone(mm(n),d,.02,5,(1,.7,.5,.35,.2))
    def padn(n,d):t=T(d);return sum(np.sin(2*np.pi*mm(n)*(1+e)*t) for e in(-.002,0,.002))/3*np.minimum(t/.4,1)*np.minimum((d-t)/.4,1)
    kick=lambda:sweep(130,45,.18,14);hat=lambda:noise(.03,6000,14000,120);clap=lambda:noise(.11,900,5000,38)
    c0=A('c1')-.15;g0=A('g1')-.15;h0=A('h1')-.15;i0=A('i1')-.12;ts=Z('i2')+.06;k0=A('k1')-.3
    # 1 静かな夜：オルゴール
    q=.42
    for k,n in enumerate([69,72,76,74,72,71,69,64,65,69,72]):
        if .05+k*q<k0-.1:put(box(n),.05+k*q,.20,(-1)**k*.3);(k%4==0) and put(padn([45,41,40][k//4],1.7),.05+k*q,.10)
    # 2 分析：しのび足（四つの原因）
    bpm=116;e=60/bpm/2;k=0;t=c0;prog=[(57,60,64),(53,57,60),(50,53,57),(52,56,59)]
    while t<g0-.1:
        c=prog[(k//8)%4];s=k%8
        if s in(0,3,6):put(bass(c[0]-12),t,.36)
        if s in(2,4,5,7):put(piz(c[(k*2+s)%3]+12),t,.20,(-1)**k*.45)
        if s in(1,5) :put(piz(c[1]+24,.2),t,.07,-.4)
        if s in(0,4):put(kick(),t,.28)
        if s in(2,6):put(clap(),t,.09)
        put(hat(),t,.07 if s%2 else .04,.3);t+=e;k+=1
    # 3 全部のしかかる：低い音
    for j,n in enumerate((45,44,43,40)):put(br(n-12,.6),g0+.28+j*.4,.19);put(br(n,.6),g0+.28+j*.4,.16)
    put(padn(40,h0-g0),g0,.16)
    # 4 対策：明るく
    e=60/112/2;t=h0;k=0;prog=[(60,64,67),(65,69,72),(62,65,69),(67,71,74)]
    while t<i0-.15:
        c=prog[(k//8)%4];s=k%8;put(box(c[(0,1,2,1,2,1,2,0)[s]]+12,.7),t,.15,(-1)**k*.35)
        if s in(0,4):put(bass(c[0]-24+12,.4),t,.28);put(kick(),t,.18)
        if s in(2,6):put(clap(),t,.06)
        t+=e;k+=1
    # 5 大喜び → ぴたっと止まる
    e=60/150/2;t=i0;k=0;n0=int(ts*SR)
    while t<ts-.02:
        c=prog[(k//4)%4]
        if k%2==0:
            put(kick(),t,.24)
            for n in c:put(br(n,.3),t,.07)
        else:put(clap(),t,.10)
        put(piz(c[k%3]+24,.2),t,.10,.3);put(bass(c[0]-24+12,.2),t,.16);put(hat(),t,.1);t+=e;k+=1
    b[n0:]=0;f=int(.02*SR);b[n0-f:n0]*=np.linspace(1,0,f)[:,None]
    # 6 町の明かり：あたたかく
    d=2.15;prog=[(53,57,60,64),(55,59,62,67),(52,55,59,64),(57,60,64,67),(53,57,60,64),(55,59,62,65),(48,55,60,64)]
    for t,t9,k in((k0+.1,c0-.1,0),(A('l2')-.25,tl['dur'],5)):
      while t<t9-.3:
        L1=min(d+.3,t9-t)
        if L1>.9:
            for n in prog[k%7]:put(padn(n,L1),t,.075)
            put(bass(prog[k%7][0]-12,1.2),t,.16)
        for j in range(4):(t+j*d/4<t9-.15) and put(box(prog[k%7][j]+12),t+j*d/4,.13,(-1)**j*.35)
        t+=d;k+=1
    BGM2=b*.62
    # ---- 効果音 ----
    amb=filt(rng.standard_normal(N),'lowpass',320);add(fx,amb/np.abs(amb).max(),0,.014)
    for k in range(3):sfx('tick',.45+k*.9,.05)
    T1=A('b1')-.2;sfx('zipper',T1+.15,.08)
    for k in range(4):sfx('step',T1+.2+k*.2,.1)
    sfx('whoosh',T1+1.1,.26);sfx('boing',T1+1.2,.34);sfx('pop',T1+.1,.1)
    for i in('c1','d1','e1','f1'):sfx('whoosh',A(i)-.3,.26);sfx('ding',A(i)-.08,.17);sfx('pop',A(i),.1)
    C=A('c2')-.05
    for k in range(6):sfx('clack',C+.3+k*.11,.05)
    sfx('sad',C+1.55,.12)
    D=A('d2')-.05;sfx('ding',D+1.3,.1);sfx('thud',D+1.6,.38)
    sfx('whoosh',A('d3')-.1,.28);add(fx,sweep(220,620,1.1,1),A('d3'),.05);sfx('boing',A('d3')+.5,.18)
    E=A('e2')-.05;add(fx,sweep(260,760,.75,.5),E+.15,.05);sfx('pop',E+.75,.18)
    for k in range(22):sfx('step',A('e3')-.05+k*.045,.11)
    F=A('f2')-.05
    for k in range(9):sfx('pop',F+1.75+k*.07,.13)
    G=A('f3')-.1;sfx('whoosh',G-.1,.22)
    for k in range(20):
        if G+.05+k*.073<A('f4')-.12:sfx('clack',G+.05+k*.073,.13)
    add(fx,sweep(90,180,2.6,.3),A('f4')+.4,.07);sfx('ding',A('f4')-.05,.1)
    for k in range(4):sfx('thud',A('g1')-.15+.3+k*.4,.5)
    sfx('pop',A('g1')+1.85,.2)
    sfx('ding',A('h1')-.12,.18)
    for k in range(5):sfx('zipper',A('h1')+.1+k*.33,.035)
    sfx('shutter',A('h2')-.05,.16)
    for k in range(3):sfx('pop',A('h2')+.2+k*.4,.09)
    sfx('ding',A('h2')+1.85,.18)
    I=A('i1')-.12;sfx('brass',I,.2);c=FX['cheer'](ts-I);add(fx,c/np.abs(c).max()*np.minimum((ts-I-T(ts-I))/.03,1)[:len(c)],I,.08)
    for k in range(5):sfx('boing',I+.1+k*.37,.11)
    sfx('door',ts+.22,.3);sfx('clack',ts+.48,.25)
    sfx('whoosh',A('j2')-.55,.14);sfx('thud',A('j2')-.35,.1)
    for i in('k1','k2','k3'):sfx('pop',A(i)-.03,.14)
    for k in range(7):sfx('pop',A('k3')+.2+k*.07,.08)
    for k in range(12):sfx('tick',A('k1')-.2+k*.15,.03)
    sfx('thud',A('k4')+.3,.2);sfx('ding',A('l1')+1.2,.15);sfx('ding',A('l2')-.03,.1)
