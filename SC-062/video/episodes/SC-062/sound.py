# SC-062 の音。曲は assets/bgm.wav(添付 SC062_Giggle.wav)を0秒から等速で使う。数字の場面を延ばした分、笑い声のない1小節(2秒)だけくり返し、「誰？」で止める
CUT=28.47
LOUD=();HOT=(0,0);LOFI=None;BGD=.33;END=Z('7c')+.12
VG={'6a':1.15,'6b':1.1,'7a':1.0,'7b':.62,'7c':1.25}
def extend():
    r,w=wavfile.read(f'{ep}/assets/bgm.wav');w=resample_poly(w/32768.,160,147,axis=0);o=np.zeros((N,2));x=int(.012*SR)
    for src,dst,ln in((0,0,CUT),(CUT-2,CUT,34-CUT)):
        a,b=int(src*SR),int(dst*SR);n=min(int(ln*SR)+x,N-b,len(w)-a);s=w[a:a+n].copy()
        if dst:s[:x]*=np.linspace(0,1,x)[:,None]
        if n>int(ln*SR):s[-x:]*=np.linspace(1,0,x)[:,None]
        o[b:b+n]+=s
    e=Z('5')+.04;k=[(0,.62),(.25,.42),(30.3,.42),(30.8,.3),(e-.01,.36),(e+.05,0),(99,0)] # 「誰？」の言い終わりで完全に止める
    return o*np.interp(np.arange(N)/SR,[a for a,_ in k],[b for _,b in k])[:,None]
def put(x,t,g):add(fx,x/np.abs(x).max(),t,g)
def leaves(d=.5):return noise(d,2500,9000,5,.06)*(.5+.5*np.sin(2*np.pi*13*T(d)))
def cues():
    global BGM2
    BGM2=extend()
    for k in range(6):sfx('step',.25+k*.35,.10)
    put(leaves(.6),.15,.10);put(leaves(.35),2.8,.12);put(leaves(.5),4.78,.22)
    sfx('whoosh',5.85,.2);sfx('pop',6.3,.16)
    for k in range(3):sfx('pop',A('2b')+.6+k*.42,.24);sfx('ding',A('2b')+.75+k*.42,.08)
    sfx('pop',A('2c')+.55,.15)
    sfx('whoosh',A('3z')-.15,.2);sfx('ding',A('3z')+.05,.14);sfx('pop',A('3a')+.25,.2);sfx('pop',A('3a')+1.35,.2);sfx('whoosh',A('3b')-.7,.32);sfx('ding',A('3b')+1.35,.24)
    for k in range(10):sfx('tick',A('4a')-.62+k*.05,.10);sfx('pop',A('4b')+.12+k*.07,.12)
    sfx('ding',A('4a')+2.2,.2);sfx('whoosh',A('4c')-.45,.26);sfx('pop',A('4c')-.05,.14);sfx('thud',A('4c')+.45,.26);sfx('whoosh',A('5')-.2,.16)
    put(leaves(.7),A('6a')-.1,.16);put(leaves(.8),A('6b')-.1,.16)
    sfx('whoosh',A('7a')-.65,.12);put(leaves(.4),A('7b')-.75,.12);put(leaves(.25),A('7b')-.03,.16)
    # 庭のごく小さな生活音(風と鳥)。雑草がしゃべる前に消える
    g0=A('7a')-.6;g1=A('7b')-.75;d=g1-g0;t=T(d);put(filt(rng.standard_normal(len(t)),'bandpass',[200,900])*np.minimum(t/.3,1)*np.minimum((d-t)/.3,1),g0,.018)
    for u,f in((.15,3300),(.3,3700),(3.75,3500)):put(sweep(f,f*1.25,.09,8),g0+u,.022)
