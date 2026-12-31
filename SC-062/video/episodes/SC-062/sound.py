# SC-062 の音。曲は assets/bgm.wav(添付 SC062_Giggle.wav)を0秒から等速で使い、32秒以降は同じ曲の笑い声のない部分(24〜30秒、6〜秒)を拍を合わせてつなぐ
LOUD=();HOT=(0,0);LOFI=None;BGD=.33;END=Z('7c')+.12
VG={'6a':1.15,'6b':1.1,'7a':1.0,'7b':.62,'7c':1.25}
def extend():
    r,w=wavfile.read(f'{ep}/assets/bgm.wav');w=resample_poly(w/32768.,160,147,axis=0);o=np.zeros((N,2));x=int(.012*SR)
    for src,dst,ln in((0,0,32),(24,32,6),(6,38,6)):
        a,b=int(src*SR),int(dst*SR);n=min(int(ln*SR)+x,N-b,len(w)-a);s=w[a:a+n].copy()
        if dst:s[:x]*=np.linspace(0,1,x)[:,None]
        if n>int(ln*SR):s[-x:]*=np.linspace(1,0,x)[:,None]
        o[b:b+n]+=s
    k=[(0,.62),(.25,.42),(28.0,.42),(28.6,.26),(31.0,.26),(31.25,.5),(32.0,.5),(32.3,.13),(35.0,.13),(35.5,.42),(39.6,.42),(40.4,.12),(END-.03,.12),(END,0),(99,0)]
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
    sfx('ding',A('4a')+2.0,.2);sfx('whoosh',A('4b')+.75,.26);sfx('thud',A('4b')+1.55,.26);sfx('whoosh',A('5')-.2,.16)
    put(leaves(.7),A('6a')-.1,.16);put(leaves(.8),A('6b')-.1,.16)
    sfx('whoosh',A('7a')-.65,.12);put(leaves(.4),A('7b')-.75,.12);put(leaves(.25),A('7b')-.03,.16)
