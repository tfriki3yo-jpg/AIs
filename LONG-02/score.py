"""LONG-02 | 自作の伴奏と効果音。python score.py 11 または python score.py 80
台詞を含まない48 kHzステレオ。楽器、環境音、短い残響も数式と乱数から作る。
"""
from functools import lru_cache
from pathlib import Path
import argparse
import json
import wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
TAU = np.pi * 2
ROOT = Path(__file__).resolve().parent / "assets"


def time_axis(d):
    return np.arange(round(d*SR))/SR


def noise(d, lo, hi, seed):
    data = np.random.default_rng(seed).normal(size=round(SR*d))
    out = sosfilt(butter(2, (lo, hi), 'bandpass', fs=SR, output='sos'), data)
    return out/out.std()


def ramp(t, a, r):
    return np.minimum(1, t/a)*np.minimum(1, (t[-1]-t)/r)


def chirp(a, b, d, decay=1, onset=.002):
    t = time_axis(d)
    ph = TAU*np.cumsum(a*(b/a)**(t/d))/SR
    return np.sin(ph)*ramp(t, onset, .018)*np.exp(-decay*t)


@lru_cache(maxsize=360)
def sample(kind, midi=60):
    """Additive modal synthesis; short plucks, felt, glass, brushed drums."""
    hz = 440 * 2**((midi-69)/12)
    dur = {'pad': 2.59, 'tine': 1.95, 'vibe': 1.47, 'pluck': .51, 'bass': .85,
           'kick': .32, 'rim': .19, 'hat': .11, 'brush': .31, 'wood': .13}
    d = dur[kind]
    t = time_axis(d)
    ph = TAU * hz * t
    a, r = .004, .035
    if kind == 'bass':
        ph += .38*(1-np.exp(-60*t))
        x = (np.sin(ph)+.48*np.sin(2*ph)+.25*np.sin(3*ph)*np.exp(-8*t)
             +.08*np.sin(5*ph)*np.exp(-30*t))*np.exp(-4*t)
    elif kind == 'pluck':
        ph += .16*(1-np.exp(-65*t))
        x = (np.sin(ph)+.46*np.sin(2.003*ph)*np.exp(-6*t)
             +.27*np.sin(3.015*ph)*np.exp(-12*t)+.11*np.sin(5.06*ph)*np.exp(-30*t)
             +.15*noise(d,520,4300,midi)*np.exp(-85*t))*np.exp(-9*t)
        a = .001
    elif kind == 'tine':
        x = (.71*np.sin(ph+.66*np.exp(-7*t)*np.sin(ph*2))+.29*np.sin(ph*1.003)
             +.18*np.sin(ph*2.001)*np.exp(-2*t)+.09*np.sin(ph*6.915)*np.exp(-6*t)
             +.023*noise(d,200,2700,midi)*np.exp(-74*t))*np.exp(-2.2*t)
        a = .008
    elif kind == 'pad':
        x = (np.sin(ph)+np.sin(ph*.996)+.55*np.sin(ph*2.005)+.09*np.sin(ph*3.007))
        x *= .45*np.sin(np.pi*t/d)**1.7
    elif kind == 'vibe':
        x = (np.sin(ph)+.21*np.sin(4.008*ph)*np.exp(-8*t)
             +.1*np.sin(ph*8.81)*np.exp(-28*t))*np.exp(-3.6*t)
        x *= .9+.1*np.cos(34*t)
    elif kind == 'wood':
        x = (np.sin(ph)+.57*np.sin(ph*2.67)+.36*noise(d,700,4600,midi))*np.exp(-41*t)
        a = .0007
    elif kind == 'kick':
        ph = TAU*(57*t+2.2*(1-np.exp(-45*t)))
        x = (np.sin(ph)+.27*np.sin(2*ph)+.14*noise(d,300,2600,4)*np.exp(-60*t))*np.exp(-14*t)
    elif kind == 'rim':
        x = (.5*np.sin(TAU*420*t)*np.exp(-24*t)+.28*np.sin(TAU*820*t)
             +.37*noise(d,600,6600,5))*np.exp(-33*t)
        a = .001
    elif kind == 'hat':
        x = noise(d,6400,12400,midi)*np.exp(-40*t)
        a = .001
    elif kind == 'brush':
        x = (.75*noise(d,850,6200,midi)+.23*np.sin(TAU*205*t))*np.exp(-16*t)
        a = .009
    return (x*ramp(t,a,r)).astype('f')


def add(dst, when, sound, gain, pan=0):
    k = round(when*SR)
    if k < 0:
        sound = sound[-k:]
        k = 0
    n = min(len(sound),len(dst)-k)
    if n > 0:
        for chan, p in enumerate([-pan,pan]):
            dst[k:k+n,chan] += sound[:n]*(gain*(1+p)**.5)


# ベース音と鍵盤のボイシング。上声は拍を外して置き、台詞と競わない。
CHORD = {
    'A': (45,57,61,64,71), 'D': (38,54,57,61,64), 'F': (42,57,61,64,68),
    'B': (47,54,57,62,66), 'E': (40,56,59,62,66), 'C': (37,56,59,64,68),
    'G': (43,55,59,62,69), 'e': (40,55,59,62,66), 'H': (42,54,58,64,67),
    'J': (37,53,59,62,68), 'L': (45,55,59,62,64), 's': (40,57,59,64,66),
}
PROG = {
    'ask':   'BFDeGCHBBDFFeLDE',
    'light': 'ADCEFDAEBDCFGeLE',
    'night': 'FDBCGDeJFBGDBeHJ',
    'home':  'ADsABeDA',
}
# 拍の位置、和音内の音、オクターブ。2小節ごとに問いと答えを交替。
MOTIFS = (
    ((0,3,12),(.73,4,12),(1.52,1,12),(3.24,2,12)),
    ((.52,3,12),(1.03,2,12),(2.54,4,0)),
    ((1,4,0),(1.54,3,0),(2.78,3,12),(3.24,4,12)),
    ((0,2,12),(.57,1,12),(2,4,0)),
    ((.53,3,0),(1,4,0),(2.28,2,12),(2.56,3,12),(3.55,2,12)),
    ((0,4,0),(.76,2,12),(1.52,3,12)),
    ((0,1,12),(1.26,4,0),(1.52,3,0),(2.54,4,0)),
    ((.57,2,12),(1.5,1,12)),
)
# 第1台詞、終了台詞、BPM、編曲、進行、転調、終止の減衰時間
SECTIONS = [
    (1,2,122,'tip','ask',0,.13),
    (5,7,114,'walk','ask',0,.33),
    (8,11,116,'ride','light',0,.72),
    (12,15,109,'tip','home',0,.69),
    (16,18,91,'sway','night',0,.61),
    (19,20,104,'hint','light',0,.33),
    (22,25,115,'walk','light',0,.45),
    (26,28,105,'orbit','night',2,.85),
    (29,31,108,'tip','ask',2,.48),
    (32,34,97,'sway','night',2,.35),
    (35,36,121,'ride','ask',2,.15),
    (38,42,112,'orbit','light',2,.89),
    (46,49,116,'walk','home',2,.33),
    (50,50,132,'big','light',2,.12),
    (52,53,119,'ride','light',2,.25),
    (55,57,99,'sway','night',0,.56),
    (58,61,109,'walk','ask',0,.85),
    (62,64,117,'tip','light',0,.65),
    (65,66,102,'hint','home',0,.78),
    (67,67,111,'tip','ask',0,.14),
    (69,70,105,'sway','night',-2,.92),
    (71,75,98,'orbit','light',-2,.93),
    (76,76,118,'tip','ask',0,.23),
    (77,78,88,'home','home',0,1.16),
]


def phrase(buf, seq, bpm, style, prog, shift, fade):
    rng = np.random.default_rng(seq+379)
    q = 60/bpm
    n = len(buf)
    dur = n/SR
    for bar in range(int(np.ceil(dur/(4*q)))):
        t = 4*q*bar
        c = [v+shift for v in CHORD[PROG[prog][bar % len(PROG[prog])]]]
        root = c[0]
        busy = style in ('ride','walk','big')
        dream = style in ('sway','orbit','home')
        drums = busy and (bar%16 < 12 or style=='big')
        rest = bar%8 == 7
        # Half-time answers in the second 16 bars of longer explanations.
        answer = (bar//16)%2 and bar%8<4
        if answer:
            drums = False
        def play(kind, beat, note, vol, pos=0):
            offset = t + beat*q + rng.uniform(-.008,.008)
            add(buf,offset,sample(kind,note),vol*rng.uniform(.91,1.05),pos)
        if dream:
            for j in range(1,5):
                play('pad',0,c[j],.16 if style=='orbit' else .12,.28*(-1)**j)
            for j in range(1,4):
                play('tine',.12*(j-1),c[j],.19,.11*(j-2))
        elif style != 'hint':
            for j in range(1,5):
                play('pluck' if style=='tip' else 'tine',.53+.012*j,c[j],.2,-.24)
                if not rest and j<4:
                    play('tine' if style=='walk' else 'pluck',2.52+.019*j,c[j],.17,.19)
        if style != 'hint':
            play('bass',0,root,.58)
            if not rest:
                play('bass',2 if style!='ride' else 1.76,root+(7 if root<43 else -5),.41)
                if busy:
                    play('bass',3.52 if bar%2 else 2.78,root+12,.26)
        if drums:
            for beat in (0, 2.56 if bar%2 else 2):
                play('kick',beat,60,.55)
            for beat in (1,3):
                play('brush' if style!='ride' else 'rim',beat,60,.23,-.1)
            for j in range(8 if not rest else 3):
                play('hat',j*.5+(.05 if j%2 else 0),60+j,.06 if j%2 else .03,.2)
        elif style in ('tip','orbit','sway'):
            for beat in (1.54,3.03):
                play('wood' if style=='tip' else 'brush',beat,71,.085,.28)
        if style == 'orbit' or (style=='ride' and bar%16 in (8,9,10,11,12,13)):
            for j, tone in enumerate([1,2,4,3,2,4,1,3]):
                play('pluck',.5*j,c[tone]+(12 if j in (3,5) else 0),.135,.38*np.sin(j*.78))
        if style in ('tip','walk','big','ride','hint') or bar%4 in (0,2):
            lead = ('tine' if style=='home' else 'vibe' if dream or style=='hint' or
                    (bar//4)%2 else 'pluck')
            if answer:
                lead = 'tine'
            idx = (bar+2*(seq%4)+3*(bar//16))%8
            if bar%16 >= 8:
                idx = (idx+3)%8
            for beat,tone,octave in MOTIFS[idx]:
                if (not rest or beat<1.3) and (not answer or beat<1.6):
                    play(lead,beat,c[tone]+octave,.19 if lead!='pluck' else .31,.11)
        if style=='big':
            for beat in range(4):
                play('kick',beat,60,.61)
                for j in range(1,5):
                    play('pluck',beat,c[j]+12,.22,.22*(-1)**j)
    # 小さな部屋の初期反射と、奥行きを出す左右のディレイ。
    for delay,gain in ((.027,.094),(.046,.065),(.073,.042),(.76*q,.064 if dream else .032)):
        k=round(delay*SR)
        if k<n:
            buf[k:] += buf[:-k,::-1]*gain
    f = min(n,round(fade*SR))
    buf[-f:] *= np.linspace(1,0,f,dtype='f')[:,None]
    # Keep section average consistent at cuts; fixed 48 kHz K weighting.
    filt = np.array([[1.53512486,-2.69169619,1.19839281,1,-1.69065929,.73248077],
                     [1,-2,1,1,-1.99004745,.99007225]], dtype='f')
    power = 0
    for chan in (0,1):
        weighted = sosfilt(filt,buf[:,chan])
        power += np.mean(weighted*weighted)
    lu = -.691+10*np.log10(max(1e-12,power))
    target = -29.2 + (1.1 if style in ('big','tip') else -.9 if dream else 0)
    buf *= 10**((target-lu)/20)


def foley(dst, lines):
    def at(i,p=0):
        a = lines[i]
        return a['start'] + (a['end']-a['start'])*p
    def sound(t, data, level=.12, pos=0):
        add(dst,t,data,level/max(1e-5,np.max(np.abs(data))),pos)
    def ping(t,m=76,level=.099,pos=0):
        sound(t,sample('vibe',m)[:SR//2]*np.linspace(1,0,SR//2),level,pos)
    def tick(t, level=.094, m=70, pos=0):
        sound(t,sample('wood',m),level,pos)
    def send(t):
        sound(t,chirp(465,1090,.143,8),.107)
        ping(t+.07,81,.076)
    def swish(t,d=.6,level=.12,seed=10):
        a=time_axis(d)
        sound(t,noise(d,330,3800,seed)*np.sin(np.pi*a/d)**2,level)
    def paper(t,seed,pos=0):
        d = .47
        a=time_axis(d)
        friction = noise(d,540,6500,seed)
        folds = (.53+.29*np.sin(128*a+9*np.sin(7*a))+.16*np.cos(208*a))
        flutter = noise(d,110,1870,seed+1)*np.sin(36*a-14*a*a)
        sound(t,(.5*friction*folds+flutter)*ramp(a,.087,.21),.129,pos)
        tick(t+.315,.088,58,pos)
    def reverse(t,d):
        sound(t,chirp(1800,210,d,0,.07)*np.sin(np.pi*time_axis(d)/d)**2,.056)
        swish(t,d,.171)
        for j in range(12):
            tick(t+d*(1-(.96-j*.08)**1.44),.079,82-j*2,.25-j*.04)
    if 1 in lines:
        for j,p in enumerate((.25,.54,.79)):
            tick(at(1,p),.1,71+2*j,-.16)
    if 2 in lines:
        send(at(2,.935))
    if 5 in lines:
        ping(at(5),76)
    if 7 in lines:
        ping(at(7,.33),78)
        ping(at(7,.33)+.133,81)
        cut=lines[7]['stop']
        d=max(.1,min(2,cut-at(7,1)))
        reverse(cut-d,.69*d)
        sound(cut-.3*d,chirp(320,72,.32,10),.13)
    if 8 in lines:
        paper(at(8,.41),22,.12)
    if 9 in lines:
        for j,p in enumerate((.31,.46,.61,.81)):
            paper(at(9,p),30+j,.32-.21*j)
    if 11 in lines:
        swish(at(11,.36),1.16)
        paper(at(11,.71),52,-.21)
        paper(at(11,.88),79,.21)
    if 12 in lines:
        paper(at(12,.125),20)
    if 14 in lines:
        swish(at(14,.38),.38)
        tick(at(14,.38)+.38,.12,58)
        paper(at(14,.57),72,.22)
    for i in (18,20):
        if i in lines:
            a=lines[i]
            for j in range(int((a['stop']-a['end'])/.5)):
                tick(a['end']+j*.5+.07,.069,79-j%2*4)
    for i in (19,21):
        if i in lines:
            ping(at(i),81 if i==19 else 74)
    for i,p in ((23,.51),(24,.22),(26,.59),(27,.18),(28,.64),(33,.59),(46,.78),(61,.51)):
        if i in lines:
            for j,m in enumerate([62,64,69,73]):
                tick(at(i,p)+.125*j,.083,m,.12*j-.2)
    if 28 in lines:
        # 同じ袋の中でも赤と青で別の音色。
        for j in range(10):
            tick(at(28,.67+.008*j),.057,64 if j<7 else 77,.05*j-.21)
    if 32 in lines:
        reverse(at(32,.18),.71)
        paper(at(32,.53),40)
    if 35 in lines:
        send(at(35,.24))
    if 36 in lines:
        # Offsets measured from each utterance in production.md (VOICEVOX).
        tick(at(36)+6.7,.128,68)
        ping(at(36)+6.7,78,.086)
        for j in range(19):
            tick(at(36)+10.5+.45*j,.091,58+j,.16*np.sin(j*.33))
        ping(at(36)+18.6,81)
    if 38 in lines:
        tick(at(38,.30),.119,52)
        for j in range(11):
            tick(at(38,.61+.34*j/10),.06,74)
    if 41 in lines:
        paper(at(41,.16),46,-.22)
    if 44 in lines:
        for j,n in enumerate((57,64,69,73,76,81)):
            sound(at(44)+.1*j,sample('pluck',n),.086,.28*(-1)**j)
        swish(at(44),.57,.091)
    if 47 in lines:
        send(at(47,.66))
    if 51 in lines:
        sound(at(51,.18),chirp(400,132,.28,4),.074)
    if 52 in lines:
        for off,key in ((11.09,69),(13.73,74),(17.37,81),(21.67,76)):
            ping(at(52)+off,key)
    if 55 in lines:
        reverse(at(55,.82),.82)
    if 59 in lines:
        paper(at(59,.49),80)
    if 60 in lines:
        paper(at(60,.41),81)
    if 62 in lines:
        for j in range(2):
            paper(at(62,.77+.072*j),37+j,.43*(-1)**j)
    if 63 in lines:
        ping(at(63)+12.52,76)
        for j in range(12):
            tick(at(63)+15.76+.17*j,.081,63+j,-.23+.04*j)
        sound(at(63)+17.8,chirp(472,166,.25,4),.102)
    if 64 in lines:
        for j in range(2):
            paper(at(64,.38+.068*j),55+j,.35*(-1)**j)
    if 67 in lines:
        # Short, dry snap, then tiny fragments falling unequally onto a plate.
        t=at(67)+6.35
        for j,off in enumerate((0,.011,.024,.044,.071,.102,.175,.234,.341)):
            a=time_axis(.101)
            layer=noise(.101,1350+j*113,9800,43+j)+.73*noise(.101,390,2200,20+j)
            sound(t+off,layer*np.exp(-79*a)*ramp(a,.00075,.013),.28*.82**j,.21*(-1)**j)
        tick(t,.162,57)
        tick(t+.22,.086,84,.21)
    if 70 in lines:
        for j in range(6):
            tick(at(70,.36+.057*j),.069,64+2*j,.05*j)
    if 72 in lines:
        swish(at(72,.23),1.32,.104,32)
    if 77 in lines:
        paper(at(77,.28),77)
    if 80 in lines:
        t=lines[80]['end']+.21
        sound(t,chirp(222,85,.17,25),.102)
        a=time_axis(.121)
        sound(t,noise(.121,350,3400,80)*np.exp(-37*a)*ramp(a,.002,.05),.113)


def render(count, timeline):
    raw = json.loads(timeline.read_text())[:count]
    assert [i['id'] for i in raw]==list(range(1,count+1))
    lines = {i['id']:i for i in raw}
    total = raw[-1]['stop']
    data = np.zeros((round(SR*total),2),dtype='f')
    for seq,(start,last,bpm,style,prog,key,fade) in enumerate(SECTIONS):
        if start>count:
            break
        a = 0 if start==1 else lines[start]['start']
        b = lines[min(count,last)]['end']
        if last==67:
            b = a + .72*(b-a)
        if b>a:
            phrase(data[round(SR*a):round(SR*b)],seq,bpm,style,prog,key,fade)
    foley(data,lines)
    data[-2400:] *= np.linspace(1,0,2400,dtype='f')[:,None]
    peak = max(data.max(),-data.min())
    out = ROOT / f'score{count}.wav'
    assert np.isfinite(peak) and 0<peak<1
    with wave.open(str(out),'wb') as file:
        file.setparams((2,2,SR,len(data),'NONE','not compressed'))
        for k in range(0,len(data),SR):
            file.writeframesraw(np.rint(data[k:k+SR]*32767).astype('<i2').tobytes())
    print(out, len(data), 'samples', round(total,3), 's', round(float(20*np.log10(peak)),2), 'dBFS')


if __name__ == '__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('count',type=int)
    args.add_argument('--timeline',type=Path,default=ROOT/'timeline.json')
    opt=args.parse_args()
    render(opt.count,opt.timeline)
