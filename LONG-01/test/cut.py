# 全コマを合成。 python cut.py 番号の余り 分割数
from comp import *
import cv2
from PIL import ImageDraw,ImageFont
# (カメラ, 空気の番号, ズームの進み, 速さの表示)
SEQ=[('wide',i,k/38,80) for k,i in enumerate(range(12,50))]+[('mid',i,k/170,80) for k,i in enumerate(range(52,104))]+[('near',i,k/72,80) for k,i in enumerate(range(104,176))]+[('mid',i,(72+k)/150,40) for k,i in enumerate(range(176,330,2))]
ZM={'wide':(1.0,1.10,.32,.72),'mid':(1.0,1.10,.38,.62),'near':(1.0,1.12,.38,.5)}
FN=['/tmp/claude-0/s/109520994677/scratchpad/lab/font/package/500Medium/NotoSansJP_500Medium.ttf']
def project(n,p,W,Hh):
    c,f,r,u,fl=camera(*CAMS[n]);d=np.array(p,float)+[0,0,H]-c;z=d@f;return ((d@r)/z*fl+1)/2*W,(1-(d@u)/z*fl*W/Hh)/2*Hh
def view(n,q,x,y,W,Hh):
    a,b,cx,cy=ZM[n];s=a+(b-a)*q;return (x-(W-W/s)*cx)*s*1920/W,(y-(Hh-Hh/s)*cy)*s*1920/W
def label(im,n,i,q,sp,k,W,Hh,data=True):
    S=2;ov=Image.new('RGBA',(1920*S,1080*S));d=ImageDraw.Draw(ov);F=lambda z:ImageFont.truetype(FN[0],z*S)
    def tx(x,y,t,z,c,an='la'):
        for o in(3,):d.text((x*S,y*S),t,font=F(z),fill=c,anchor=an,stroke_width=o,stroke_fill=(0,0,0,130))
    tx(1856,44,'CG｜計算の結果をもとに作成（実際の実験ではありません）',26,(255,255,255,215),'ra')
    tx(1856,84,f'約{sp}分の1の速さ',26,(255,255,255,215),'ra')
    if data and n=='mid' and i>=176:
        base=traj(0.);wt=traj();t=i*5e-4
        def path(tt,a,b,c,w,dash):
            idx=np.where((tt[:,1]>=a)&(tt[:,1]<=b))[0][::60];P=[view(n,q,*project(n,tt[j,1:4],W,Hh),W,Hh) for j in idx]
            for m in range(len(P)-1):
                if not dash or m%6<3:d.line([P[m][0]*S,P[m][1]*S,P[m+1][0]*S,P[m+1][1]*S],fill=c,width=w*S)
            return P
        xb=np.interp(t,wt[:,0],wt[:,1]);al=int(230*min(1,(i-176)/24))
        path(wt,-.40,xb-.02,(120,225,255,al),4,False);path(base,-.40,min(.965,xb+.0),(255,170,60,al),4,True)
        if i>=296:
            a=int(255*min(1,(i-296)/8));zb=float(np.interp(1.,base[:,1],base[:,3]))
            A=view(n,q,*project(n,(1,0,zb+.045),W,Hh),W,Hh);B=view(n,q,*project(n,(1,.1405,zb+.045),W,Hh),W,Hh)
            d.line([A[0]*S,A[1]*S,B[0]*S,B[1]*S],fill=(255,255,255,a),width=3*S)
            for p in(A,B):d.line([p[0]*S,(p[1]-9)*S,p[0]*S,(p[1]+9)*S],fill=(255,255,255,a),width=3*S)
            tx((A[0]+B[0])/2+55,(A[1]+B[1])/2-62,'約14cm',40,(255,255,255,a),'ma')
            tx(B[0]+70,B[1]+10,'横風で曲がった軌道（理論値）',28,(120,225,255,a));tx(B[0]+70,B[1]+52,'風がない場合の軌道',28,(255,170,60,a))
    ov=ov.resize((1920,1080),Image.LANCZOS);im=Image.fromarray(im).convert('RGBA');return np.array(Image.alpha_composite(im,ov).convert('RGB'))
_p={}
def make(k,data=True):
    n,i,q,sp=SEQ[k]
    if n not in _p:
        pl,_,z=exr(L+f'out/P_{n}.exr')
        if n=='mid':
            q0,al,_=exr(L+'out/fix_mid.exr');m=(np.abs(q0).sum(-1)>0).astype(np.float32);m=np.clip((cv2.GaussianBlur(m,(0,0),5)-.5)*2,0,1)[...,None];print('patch',m.mean());pl=pl*(1-m)+q0*m
        _p[n]=(pl,z)
    pl,z=_p[n];Hh,W=z.shape;c=frame(n,i,pl,z,L+f'out/B_{n}_{i:04d}.exr' if n!='wide' else None)*1.3
    a,b,cx,cy=ZM[n];c=np.maximum(crop(c,a+(b-a)*q,cx,cy),0);im=finish(c,k);return im,label(im,n,i,q,sp,k,W,Hh)
if __name__=='__main__':
    ks=[int(x) for x in sys.argv[2].split(',')] if sys.argv[1]=='k' else range(int(sys.argv[1]),len(SEQ),int(sys.argv[2]))
    for k in ks:
        if os.path.exists(f'fr/l{k:04d}.png'):continue
        t=time.time();a,b=make(k);Image.fromarray(a).save(f'fr/c{k:04d}.png',compress_level=2);Image.fromarray(b).save(f'fr/l{k:04d}.png',compress_level=2);print(k,round(time.time()-t,1),flush=True)
