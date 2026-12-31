# SC-093 の音。曲は自作(三味線ふう+太鼓、132BPM)。「できます！！」のあとで完全に止める
LOUD=();HOT=(0,0);LOFI=None;BGD=.42
VG={'1b':.8,'14':.85,'12':.8,'10':1.15,'13':1.1}
def put(x,t,g):add(fx,x/np.abs(x).max(),t,g)
def shami(f,d=.5):
    n=int(SR/f);b=rng.uniform(-1,1,n);k=int(d*SR);o=np.zeros(k);b=np.convolve(b,np.ones(3)/3,'same')
    for i in range(0,k,n):
        e=min(n,k-i);o[i:i+e]=b[:e];b=.5*(b+np.roll(b,1))*.985
    return o+noise(d,1500,5000,70)*.35
def taiko(g=1):return sweep(120,52,.4,9)+noise(.4,80,500,25)*.4
def song():
    o=np.zeros(N);q=60/132/2;M=lambda n:440*2**((n-69)/12);e=Z('10')+.12
    me=[62,None,65,67,69,None,67,65,62,None,60,62,65,None,None,None,69,None,72,74,72,None,69,67,65,67,69,None,62,None,None,None]
    ba=[38,38,45,38,41,41,36,38]
    skip=[(A('1b')-.15,A('2')-.2),(A('6')-.72,A('6')-.05)]
    i=0;t=0
    while t<e:
        if not any(a<=t<b for a,b in skip):
            n=me[i%32];hot=A('8')-4.35<=t
            if n:add(o,shami(M(n)),t,.5)
            if n and hot:add(o,shami(M(n+12),.3),t,.22)
            if i%4==0:add(o,tone(M(ba[(i//4)%8]),.4,.004,6,(1,.4,.15)),t,.5)
            if i%8==0 or i%8==5:add(o,taiko(),t,.65)
            if i%4==2:add(o,noise(.06,1800,6000,60),t,.22)
            if hot and i%2==1:add(o,noise(.03,4000,12000,120),t,.14)
        i+=1;t=i*q
    o/=np.abs(o).max();en=np.ones(N);c=int(e*SR);en[c-int(.02*SR):c]=np.linspace(1,0,int(.02*SR));en[c:]=0
    for a,b in skip:en[int(a*SR):int(b*SR)]=0
    en=filt(en,'lowpass',80);o=o*np.clip(en,0,1)*.36
    return np.stack([o,np.concatenate([np.zeros(300),o[:-300]])],1)
def cues():
    global BGM2
    BGM2=song()
    sfx('whoosh',.02,.2)
    for k in range(7):sfx('pop',.12+k*.14,.13)
    for k in range(5):sfx('pop',A('1b')-.0+k*.12,.10)
    for a in('1b','14'):
        t=T(Z(a)-A(a));put(np.sin(2*np.pi*np.cumsum(2300+500*np.sin(2*np.pi*3*t))/SR)*np.minimum(t/.1,1)*np.minimum((t[-1]-t)/.05,1),A(a)+.05,.035);sfx('pop',A(a)+.16,.14)
    sfx('sad',A('2')-.3,.12)
    sfx('shutter',A('3a')-.2,.28);sfx('zipper',A('3a')+.05,.08);sfx('pop',A('3b')-.02,.18);sfx('pop',A('3b')+.85,.18)
    for k in range(14):sfx('tick',A('3b')+.3+k*.15,.09)
    sfx('thud',A('3c')+.38,.32);sfx('sad',A('3c')+.75,.16)
    sfx('whoosh',A('4')-.15,.24)
    sfx('shutter',A('5a')-.2,.25)
    for k in range(34):sfx('tick',A('5a')+.15+k*.043,.08)
    sfx('ding',A('5a')+2.1,.26)
    sfx('shutter',A('5b')-.2,.22);t=A('5b')-.1
    while t<A('5c')+.8:sfx('clack',t,.10);t+=1/3.2
    sfx('thud',A('5c')-.35,.22);sfx('brass',A('5c')+.92,.28);sfx('ding',A('5c')+.95,.16)
    for k,n in enumerate((84,88,91,96)):add(fx,tone(m(n),.6,.002,7,(1,.3)),A('6')-.68+k*.09,.10)
    sfx('thud',A('6')-.1,.32)
    sfx('shutter',A('7a')-.2,.25)
    for k in range(30):sfx('clack',A('7a')+.05+2.65*(k/30),.10)
    sfx('brass',A('7a')+2.75,.3);ch=FX['cheer'](1.2);put(ch,A('7a')+2.75,.13)
    sfx('shutter',A('7b')-.2,.25);a,b=A('7b')+.1,A('7c')+.7
    for k in range(40):sfx('tick',a+(b-a)*k/40,.08)
    sfx('thud',A('7c')+1.12,.45);sfx('sad',A('7c')+1.3,.12)
    sfx('whoosh',A('7d')-.15,.24);sfx('shutter',A('7e')-.2,.25)
    for q in(0,.08,.16):sfx('pop',A('7e')-.15+q,.12)
    for q in(.18,.55):sfx('pop',A('7e')+q,.18)
    sfx('sad',A('7e')+1.3,.2);sfx('whoosh',A('7f')-.12,.2);sfx('ding',A('7f')-.05,.14)
    s0=A('8')-4.35
    for k in range(4):sfx('whoosh',s0+k*1.02-.05,.16)
    sfx('clack',s0+.42,.4);sfx('boing',s0+.45,.22)
    x=noise(.7,60,900,6);put(x,s0+1.12,.28);put(x,s0+1.45,.28);sfx('drop',s0+1.5,.16)
    sfx('clack',s0+2.04+.56,.38);sfx('ding',s0+2.04+.6,.14)
    for q in(.28,.79):sfx('clack',s0+3.06+q,.38)
    sfx('thud',A('8')-.05,.36)
    sfx('clack',A('9')-.15,.4)
    for k,n in enumerate((72,76,79,84,88)):add(fx,tone(m(n),1.0,.01,3,(1,.4,.2)),A('9')-.1+k*.04,.08)
    for k in range(5):sfx('step',A('10')-.9+k*.15,.26)
    sfx('door',A('10')-.16,.6);sfx('thud',A('10')-.14,.5)
    # 音楽が止まったあと: ごく小さな会場の空気とほうきの音
    g0=A('11')-.72;g1=A('13')-.95;d=g1-g0;t=T(d);put(filt(rng.standard_normal(len(t)),'lowpass',400)*np.minimum(t/.05,1)*np.minimum((d-t)/.05,1),g0,.03)
    for q in(0,.4):put(noise(.3,2500,8000,6,.08),g0+.05+q,.16)
    u=A('12')-1.12+.35
    sfx('clack',u+.3,.42);sfx('clack',u+.62,.16);sfx('clack',u+.8,.08)
    h=A('13')-.95;d=tl['dur']-h;t=T(d);put(filt(rng.standard_normal(len(t)),'lowpass',500),h,.018)
    put(noise(.45,900,5000,3,.12)*(1+.5*np.sin(2*np.pi*24*T(.45))),h+.08,.16) # そばをすする
    put(noise(.3,900,4500,1,.25),Z('13')+.2,.12) # 息を吸う
