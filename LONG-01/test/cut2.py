# 音に合わせた品質確認用。python cut2.py 余り 分割  /  python cut2.py k 1,2,3
import cut;from cut import *
S0=7.2;ON=[2.43,3.31,3.41,3.50,3.74,3.83,3.92];LOCK=S0+4.0
SEQ=[('wide',None,k/122,0,1.,1.10,None) for k in range(123)]+[('egg',None,k/48,0,1.,1.05,None) for k in range(48)]+[('near',None,k/115,0,1.0,1.10,None) for k in range(115)]
SEQ+=[('mid',270+k,k/40,80,1.0,1.02,0) for k in range(40)]+[('near',300+k,k/29,80,1.10,1.13,0) for k in range(29)]
SEQ+=[('mid',i,k/78,40 if i<52 else 80,1.02,1.06,1) for k,i in enumerate([*range(0,52,2),*range(52,104)])]+[('near',i,k/72,80,1.0,1.12,1) for k,i in enumerate(range(104,176))]+[('mid',i,k/77,40,1.06,1.11,1) for k,i in enumerate(range(176,330,2))]+[('wide',i,k/60,80,1.10,1.12,0) for k,i in enumerate(range(0,60))]
assert len(SEQ)==642,len(SEQ)
_q={}
def up(a,W,Hh):return cv2.resize(a,(W,Hh),interpolation=cv2.INTER_CUBIC).clip(0)
def plates(n):
    if n not in _q:
        pl,_,z=exr(L+f'out/P_{n}.exr')
        if n=='mid':
            q0,_,_=exr(L+'out/fix_mid.exr');m=(np.abs(q0).sum(-1)>0).astype(np.float32);m=np.clip((cv2.GaussianBlur(m,(0,0),5)-.5)*2,0,1)[...,None];pl=pl*(1-m)+q0*m
        Hh,W=z.shape;U=[up(exr(L+f'out/U_{n}_{j}.exr')[0],W,Hh) for j in range(7 if n=='near' else 1)];_q[n]=(pl,z,U)
    return _q[n]
def level(t):
    # 7枚の明るさ。点灯の瞬間に強く光って落ち着く。固定で全体が一度光る
    o=[]
    for a in ON:
        d=t-S0-a;v=0 if d<0 else .50+1.1*np.exp(-d*7);o.append(v)
    o=np.array(o)
    if t>=LOCK:o=o*0+.50+2.3*np.exp(-(t-LOCK)*4.5)
    return o
def caption(im,k,n,sp,t):
    S=2;ov=Image.new('RGBA',(1920*S,1080*S));d=ImageDraw.Draw(ov)
    def tx(x,y,s,z,c,an='la'):d.text((x*S,y*S),s,font=ImageFont.truetype(FN[0],z*S),fill=c,anchor=an,stroke_width=3,stroke_fill=(0,0,0,130))
    tx(1856,44,'CG｜計算の結果をもとに作成（実際の実験ではありません）',26,(255,255,255,215),'ra')
    l=([f'約{sp}分の1の速さ'] if sp else [])+(['六角形の光と音は演出'] if t>=S0+ON[0] else [])
    if l:tx(1856,84,'｜'.join(l),26,(255,255,255,215),'ra')
    for a,b,s in((.75,4.5,'これより、防御魔法の起動実験を始めます。'),(5.62,8.2,'守るのは、生卵ひとつ。')):
        if a<=t<b:tx(960,960,s,48,(190,236,255,255),'ma')
    ov=ov.resize((1920,1080),Image.LANCZOS);return np.array(Image.alpha_composite(Image.fromarray(im).convert('RGBA'),ov).convert('RGB'))
def make2(k):
    nm,i,q,sp,a,b,ball=SEQ[k];n='mid' if nm=='egg' else nm;t=(k+.5)/24;pl,z,U=plates(n);Hh,W=z.shape;lv=level(t)
    c=pl.copy()
    if lv.max()>0:
        g=sum(u*v for u,v in zip(U,lv)) if len(U)==7 else U[0]*lv.mean()
        # 直接見えている光る面はまぶしすぎないように抑え、金属の縁だけを明るく残す
        y=g.max(-1,keepdims=True);d=np.clip((y/max(lv.max(),.05)-2.)/3.,0,1);rim=np.clip(cv2.GaussianBlur(pl.max(-1),(0,0),.6)/(.10 if n!='mid' else .08),0,1)[...,None]
        pk=.045+2.3*rim**2;pk=pk*np.minimum(lv.max()/.5,2.6)
        c+=g*(1-d)*.55+d*g/np.maximum(y,1e-4)*pk
    if i is not None:
        f=None
        if ball:
            f=L+f'out/B_{n}_{i:04d}.exr';v=L+f'out/V_{n}_{i:04d}.exr'
            if os.path.exists(f) and os.path.exists(v):
                _q['add']=exr(v)[0]*lv.mean()
            else:_q['add']=None
        # 煙も六角形の光で少し青く照らす
        c=frame2(n,i,c,z,f,lv.mean())
    c=c*1.3;s=a+(b-a)*q;cx,cy=ZM[n][2:]
    if nm=='egg':s*=1.75;cx,cy=.02,1.0
    c=np.maximum(crop(c,s,cx,cy),0);im=finish(c,k);return caption(im,k,n,sp,t)
def frame2(n,i,pl,z,f,glow):
    Hh,W=z.shape;p,fw,r,u,fl=camera(*CAMS[n]);cp=p-np.array([0,0,H]);G,S=smoke(i);b=pos(i*5e-4);zb=float(np.dot(b-cp,fw)) if f else 1e9
    ld=np.array([.25,.1,-.03])-KEY;ld/=np.linalg.norm(ld);ph=(1-.2)/(4*np.pi*(1.2-2*.447*np.dot(ld,-fw))**1.5);A=np.array((2.1,1.62,1.15))*ph*2.6;E=np.array([.16,.19,.22])*2.6*.9+np.array([.05,.30,.48])*glow*.75
    Fm,Bm=march(G,S,4,h,O.astype(float),cp,fw,r,u,fl,W,Hh,z,zb,cut.SIG if hasattr(cut,'SIG') else .5,0,W,0,Hh,1.,1.)
    c=pl*Bm[...,2:]+Bm[...,:1]*A+Bm[...,1:2]*E
    if f and os.path.exists(f):
        rgb,a,_=exr(f);a=np.clip(a,0,1)[...,None]
        if _q.get('add') is not None:rgb=rgb+_q['add']
        c=c*(1-a)+rgb
    return (c*Fm[...,2:]+Fm[...,:1]*A+Fm[...,1:2]*E).astype(np.float32)
if __name__=='__main__':
    os.makedirs('fr2',exist_ok=True);ks=[int(x) for x in sys.argv[2].split(',')] if sys.argv[1]=='k' else range(int(sys.argv[1]),len(SEQ),int(sys.argv[2]))
    for k in ks:
        f=f'fr2/{k:04d}.png'
        if os.path.exists(f):continue
        t=time.time();Image.fromarray(make2(k)).save(f,compress_level=2);print(k,round(time.time()-t,1),flush=True)
