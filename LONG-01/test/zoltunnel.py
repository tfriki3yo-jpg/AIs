# 冒頭: 黒い光線（自作デザイン）が、LEDの六角トンネルのガラスを次々に割り、最後の1枚で止まる。全部演出で、計算ではない
# python zoltunnel.py <f|e> <コマ開始> <終了> <間隔> <幅> <サンプル> <出力の頭文字>   f=正面から迫る e=最後の1枚が止める
import json,sys,os,math,time,types
A=sys.argv[1:];sys.argv=['barrier.py','Z'];import barrier as B,bpy,numpy as np
from mathutils import Vector
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'magic.py');src=open(p).read().split("if __name__=='__main__':")[0]
src=src.replace("A=sys.argv[1:];sys.argv=['barrier.py','M' if A[0]=='magic' else 'E'];","A=['magic'];").replace("head=-.012 if t>=0 else max(-4.9,-.012+t*9)","head=-.012").replace("**.5 if t<0 else 1+","**.5 if FLY else 1+").replace("(head-xs)/.05,.0,1)","(head-xs)/.11,.0,1)")
M=types.ModuleType('mg');exec(compile(src,p,'exec'),M.__dict__);M.cam=lambda *a:None
D=B.D;S=.52;NL=B.NL;I0=68;V0=40.;XL=B.LX(NL-1);SL=40.;NF=int((XL-B.LX(I0)+.07)/V0*24*SL)   # NF=最後の1枚に当たるコマ
T=lambda i:(B.LX(i)-B.LX(I0)+.05)/V0
B.TC=[-9. if i<I0 else T(i) for i in range(NL)];B.ball=lambda t:(B.LX(I0)-.05+V0*min(t,T(NL-1)),V0)
def build():
    X=B.build();s=bpy.context.scene;s.cycles.transparent_max_bounces=40;s.cycles.max_bounces=3
    for o in X['hide']:o.hide_render=True
    X['ball'].hide_render=True
    for c in X['ball'].children:c.hide_render=True
    m=M.mat;Y=dict(dy=[],lay=[],mem=[D.objects.new('dummy',None)],ln=[types.SimpleNamespace(data=types.SimpleNamespace(energy=0)) for _ in(0,1)])
    Y['bl']=m('blk',(.50,.16,1.),9.,p=7.);Y['bf']=m('bf',(.34,.08,1.),1.6,p=3.);Y['gl']=m('gl',(1.,.86,.62),14,(1.,.92,.8),1.,14);Y['vi']=m('vi',(.55,.28,1.),3.4,(.60,.36,1.),1.,3.4)
    Y['fl']=M.smoke('fl',(.55,.80,1.),7.,.75,0.);Y['s1']=M.smoke('s1',(.22,.06,.85),1.25,.34,2.6);Y['s2']=M.smoke('s2',(.002,.001,.006),1.,2.6,2.2);Y['s3']=M.smoke('s3',(.50,.26,1.),1.5,.55,3.4);X['Y']=Y
    d=D.lights.new('pv','POINT');d.color=(.45,.20,1.);d.shadow_soft_size=.04;X['pv']=D.objects.new('pv',d);bpy.context.collection.objects.link(X['pv']);return X
def state(X,k):
    t=k/24/SL;x,_=B.ball(t);hit=(k-NF)/24
    for i,o in enumerate(X['mem']):o.hide_render=t>=B.TC[i]-.00005
    if X['sh']:me=X['sh'].data;D.objects.remove(X['sh']);D.meshes.remove(me);X['sh']=None
    V,F,Mi,G=B.shards(t)
    if V:X['sh']=B.mesh('sh',np.concatenate(V),F,[X['gf'],X['ge']],Mi,G)
    e=sum(math.exp(-(t-c)/.0022) for c in B.TC if 0<=t-c<.03);X['pt'].location=(x+.03,-.03,.05);X['pt'].data.energy=.55*min(e,1.4)
    X['pv'].location=(x-.03,-.055,.06);X['pv'].data.energy=2.4+(2.*math.exp(-hit/.15) if hit>=0 else 0)
    M.FLY=hit<0;M.state(X['Y'],M.HIT+(k-NF if hit>=0 else 8+k));hx=x+.030 if hit<0 else XL-.002
    for o in X['Y']['dy']:   # 飛んでいる間は、先から弾ける筋と糸を枠の中におさめ、ガラスが見えるように煙は出さない
        q=o.name.split('.')[0];o.hide_render=hit<0 and q in('sp','fl','rg','h');w=S*(.62 if hit<0 and q=='v' else 1);o.scale=(S,w,w);o.location=(hx+.012*S,0,0)
    r=np.random.default_rng(int(k*4));j=r.normal(0,1,3)*(.0016 if hit<0 else .004*math.exp(-hit/.18))
    if A[0]=='f':u=k/NF;B.setcam(X,(x+.40-.10*u+j[0],.050+j[1],.046+j[2]),(x-.15,0,-.002),21,(x+.02,0,0),5)
    else:u=max(0,hit);B.setcam(X,(XL+.20+.03*u+j[0],-.34+j[1],.085+j[2]),(XL-.085,0,-.004),24,(XL-.01,0,0),5)
if __name__=='__main__':
    X=build();s=bpy.context.scene;W,H_=(map(int,A[4].split('x')) if 'x' in A[4] else (int(A[4]),int(A[4])*9//16));s.render.resolution_x=W;s.render.resolution_y=H_;s.render.resolution_percentage=100;s.cycles.samples=int(A[5]);print('NF',NF)
    KL=json.load(open(A[7])) if len(A)>7 else None   # 8つ目に時刻の表を渡すと、拍に合わせた速さで描く（short/teaser1c/beatk.py）
    for n in range(int(A[1]),int(A[2]),int(A[3])):
        k=n if KL is None else KL[n];f=B.L+f'{A[6]}{n:03d}.exr'
        if os.path.exists(f):continue
        z=time.time();state(X,k);s.render.filepath=f;bpy.ops.render.render(write_still=True);print('RENDER',n,round(time.time()-z,1),flush=True)
