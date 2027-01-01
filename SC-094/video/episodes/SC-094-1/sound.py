# SC-094 1〜3話の音。BGMなし（曲はYouTubeの「サウンドを追加」で付ける）。効果音と声だけ
LOUD=();HOT=(0,0);LOFI=None;BGD=.42
VG={'0m':1.15,'5c':1.25,'3w':.55,'3u':.6,'3g':.75,'2x':1.1,'5d':.95}
A=lambda i:L[i]['t0'] if i in L else 1e9
Z=lambda i:L[i]['t1'] if i in L else 1e9
def cues():
    global BGM2
    BGM2=np.full((N,2),1e-9)
    put=lambda x,t,g:add(fx,x/np.abs(x).max(),t,g)
    S1=Z('5c');TU=S1+1.25;TW=TU+.35;TP=TW+1.25;TC=TP+.3
    sfx('whoosh',A('1a')-.2,.16);sfx('ding',A('1a')-.08,.14)
    sfx('shutter',A('1b')-.12,.3);sfx('thud',A('1b')-.08,.2)
    TM=A('1b')+1.75;sfx('whoosh',TM-.05,.28);sfx('thud',TM,.3)
    for k in range(9):sfx('pop',TM+.05+k*.16,.09)
    sfx('shutter',A('1c')-.1,.2)
    for i in('2a','3a','4a'):
        sfx('whoosh',A(i)-.2,.28);sfx('thud',A(i)-.08,.4);c=FX['cheer'](1.1);put(c*np.exp(-1.2*T(1.1)),A(i)-.05,.12)
    T0=A('2b')-.11;sfx('shutter',T0,.25)
    for k in range(int((A('2x')-T0)/.165)):sfx('step',T0+.05+k*.165,.06)
    for i in('2p','2q'):sfx('boing',A(i)+.15,.26);sfx('ding',A(i)+.18,.1)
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
    for a,z,g in((A('2a'),A('2b')-.1,.05),(A('2j')-.1,tl['dur'],.03)):
        if a<1e8:
            n=z-a;y=FX['cheer'](n);put(y*np.minimum((n-T(n))/.15,1),a,g)
            for k in range(int(n*2.3)):sfx('clack',a+k/2.3,.05)
    sfx('whoosh',A('2l')-.1,.28);sfx('boing',A('2l')+.3,.26);sfx('ding',A('2l')+.35,.14);sfx('whoosh',A('2m')-.1,.2);sfx('sad',A('2n')+.9,.05)
    sfx('boing',A('2h')-.1,.24);sfx('sad',A('2i')+.05,.07);sfx('ding',A('2j')-.05,.12);sfx('clack',A('2j')+.85,.16);sfx('whoosh',A('3l')-.1,.16);sfx('boing',A('4x')-.05,.14)
    sfx('sniff',Z('5b')+.08,.16) # 息を吸う
    # 沈黙：部屋のごく小さな環境音だけを敷く（ぶつ切れに聞こえないように）
    if '5c' in L:rm=filt(rng.standard_normal(int((tl['dur']-S1+.1)*SR)),'lowpass',350);put(rm*np.minimum(np.arange(len(rm))/SR/.2,1),S1-.05,.010)
    sfx('tick',S1+.55,.05);sfx('tick',S1+.92,.09)
    put(sweep(180,520,.4,3),TU,.10)
    for k in range(5):sfx('step',TW+.05+k*.24,.18)
    for k in range(6):sfx('step',TW+.35+k*.16,.05)
    put(sweep(900,160,.28,6),TP+.05,.16);sfx('pop',TC-.02,.16)
