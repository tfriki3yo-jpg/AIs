# ブロワなしの「魔法版」: 飛んでくる野球ボールの前に、六角形の盾が次々に現れて止める。全部演出で、計算ではない
# python magicball.py <wide|slow> <コマ開始> <終了> <間隔> <幅> <サンプル> <出力の頭文字>
import sys,os,math,time
A=sys.argv[1:];sys.argv=['magic.py','magic'];import magic as M,bpy,numpy as np
from mathutils import Vector
B=M.B;D=B.D;K=2.2;NS=6;GAP=.36;X1=-.05   # K=盾の大きさ（半径約25cm）、GAP=盾の間(m)、X1=最後の盾の場所
XS=[X1-GAP*(NS-1-i) for i in range(NS)];rb=B.rb
V0=40.;XE=X1-rb-.012;XB=XS[0]-rb;L=XE-XB;TE=2*L/V0   # 1枚目に当たってから、同じ強さの減速で止まるまで
def ball(t):   # t=0 で1枚目に当たる
    if t<0:return XB+V0*t,V0
    if t>=TE:return XE,0.
    return XB+V0*t-V0*V0/(4*L)*t*t,V0-V0*V0/(2*L)*t
def thit(x):u=(x-rb-XB)/L;return TE if u>=.985 else TE*(1-math.sqrt(max(0,1-u)))
TH=[thit(x) for x in XS]
# 割れ方は barrier.py の shards() を、この6枚の場所と時刻で使う（大きさ1/Kの世界で計算して、あとでK倍する）
B.NL=NS;B.TC=TH;B.LX=lambda i:XS[i]/K;B.ball=ball
MODE=A[0];N=dict(wide=96,slow=152)[MODE];SL=dict(wide=1,slow=34)[MODE];HIT=dict(wide=30,slow=26)[MODE]
HX=.62   # 「俺」の位置
def tof(k):
    t=(k-HIT)/24/SL
    if MODE=='slow':   # 止まったら、ふつうに近い速さへ戻して、ぽとんと落とす
        e=TE+.012
        if t>e:q=(t-e)*SL;t=e+q*q/(q+.25)/3.0
    return t
def grow(d):   # 盾が現れる: 小さい光から、少し行き過ぎて広がる
    if d<=0:return 0.
    u=min(1,d);return 1+2.2*(u-1)**3+1.2*(u-1)**2
def build():
    B.bpy.ops.wm.read_factory_settings(use_empty=True);X=B.build();s=bpy.context.scene;s.cycles.transparent_max_bounces=40;s.cycles.max_bounces=3
    for o in X['mem']:o.hide_render=True
    q=M.sky();q.hide_render=True;bpy.ops.mesh.primitive_uv_sphere_add(radius=30,segments=48,ring_count=24);o=bpy.context.object;o.name='dome';o.data.materials.append(q.data.materials[0]);o.rotation_euler=(.5,.3,2.1)
    [setattr(o,'hide_render',True) for o in D.objects if o.name.split('.')[0] in('fl','a')]
    n0=set(D.objects);M.hero();h=D.objects['hero'];h.location=(HX,.02,-.06);h.scale=(1.25,)*3
    for o in D.objects:
        if o not in n0 and o.type=='LIGHT':o.location.x+=HX-.46;o.data.energy*=1.3
    me=X['mem'][0].data;X['fc']=M.face();X['gold']=M.mat('se',(1.,.70,.34),3.4,(1.,.70,.34),1.,3.4);X['S']=[]
    for i in range(NS):
        o=X['mem'][i];o.data=me.copy();o.data.materials[0]=X['fc'];o.data.materials[1]=X['gold'];o.location=(XS[i],0,0);X['S'].append(o)
    X['rg']=M.mat('rg',(1.,.86,.62),14,(1.,.92,.8),1.,14);X['tr']=M.mat('tr',(1.,.55,.25),5.,(1.,.55,.25),1.,5.);X['dy']=[]
    def li(c,e,z):d=D.lights.new('k','POINT');d.color=c;d.energy=e;d.shadow_soft_size=z;o=D.objects.new('k',d);bpy.context.collection.objects.link(o);return o
    X['fl_']=li((1.,.80,.55),0,.05);X['key']=li((.75,.78,1.),26,.35);X['key'].visible_glossy=False;X['key'].location=(-1.2,-1.5,1.1);X['k2']=li((.60,.50,1.),16,.3);X['k2'].location=(-.9,1.2,.6);[setattr(o,'visible_glossy',False) for o in D.objects if o.type=='LIGHT'];return X
def state(X,k):
    t=tof(k);ta=t if MODE=='slow' else t
    for o in X['dy']:d=o.data;D.objects.remove(o);(D.meshes if isinstance(d,bpy.types.Mesh) else D.curves).remove(d)
    X['dy']=[];x,v=ball(t);b=X['ball'];z=0
    # 止まったあと、少しだけ宙で止まり、手前へぽとんと落ちる
    hold=.02 if MODE=='slow' else .30;tf=max(0,t-TE-hold);g=9.8;z=-.5*g*tf*tf;b.location=(x-.10*tf,0,z);b.rotation_euler=(.5,-min(t,TE)*(60 if MODE=='slow' else 25)-tf*6,.35);b.hide_render=False
    for c in b.children:c.hide_render=False
    lead=.028 if MODE=='slow' else .10   # 当たる少し前に現れる
    ap=.0055 if MODE=='slow' else .13;G=[]
    for i,o in enumerate(X['S']):
        st=TH[i]-lead-(0 if MODE=='slow' else .16-.03*i);u=grow((t-st)/ap);o.hide_render=u<=.01 or t>=TH[i]-.00005;o.scale=(K*max(u,1e-3),)*3;o.rotation_euler=(.9*(1-min(1,max(0,(t-st)/ap)))*(-1)**i,0,0)
        d=(t-st)/(ap*1.5)
        if 0<d<1:   # 現れる時の光の輪
            q=np.linspace(0,6.2832,90);r=B.R*K*(.3+.75*d);G.append((np.c_[np.full(90,XS[i]),r*np.cos(q),r*np.sin(q)],np.full(90,(.0016 if MODE=='slow' else .0022)*(1-d))))
        d=(t-TH[i])/(.012 if MODE=='slow' else .13)
        if 0<d<1:
            q=np.linspace(0,6.2832,90);r=.05+.20*d**.6;G.append((np.c_[np.full(90,XS[i]),r*np.cos(q),r*np.sin(q)],np.full(90,(.0018 if MODE=='slow' else .0022)*(1-d)**1.5)))
    if G:X['dy'].append(M.curves('rg',G,X['rg']))
    V,F,Mi,Gv=B.shards(t) if t>TH[0]-.00005 else([],)*4
    if V:
        o=B.mesh('sh',np.concatenate(V),F,[X['gf'],X['ge']],Mi,Gv);o.scale=(K,)*3;X['dy'].append(o)
    if v>1:   # 球の後ろの光の尾
        n=24;l=(.30 if MODE=='slow' else .75)*v/V0;q=np.linspace(0,1,n);X['dy'].append(M.curves('tr',[(np.c_[x-.02-l*q,np.full(n,a*(1-.5*q)),np.full(n,c*(1-.5*q))],.0016*(1-q)**1.3) for a,c in((.026,.0),(-.026,.0),(0,.027),(0,-.027),(.018,.019),(-.018,-.019),(.018,-.019),(-.018,.019))],X['tr']))
    e=sum(math.exp(-(t-h)/(.0035 if MODE=='slow' else .05)) for h in TH if t>=h);X['fl_'].location=(x-.02,-.10,.10);X['fl_'].data.energy=16*min(e,1.3)
    u=k/(N-1);ez=lambda q:(lambda w:w*w*(3-2*w))(min(1,max(0,q)))
    if MODE=='wide':B.setcam(X,(-2.75+.14*u,-2.15+.14*u,.46),(-.60+.05*u,0,-.02),34,(-.5,0,0),11)
    else:
        w=ez((t/TE-.72)/.45);xx=max(x,XB-.9)
        p0=Vector((xx-.62,-.30,.15));q0=Vector((xx+.55,.02,.0));p1=Vector((XE-.52,-.62,.10));q1=Vector((XE+.16,0,-.01))
        B.setcam(X,tuple(p0.lerp(p1,w)),tuple(q0.lerp(q1,w)),27,(x,0,0),7)
if __name__=='__main__':
    X=build();s=bpy.context.scene;W=int(A[4]);s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100;s.cycles.samples=int(A[5])
    for k in range(int(A[1]),min(N,int(A[2])),int(A[3])):
        f=B.L+f'{A[6]}{k:03d}.exr'
        if os.path.exists(f):continue
        z=time.time();import OpenEXR;ac=0;SB=6 if MODE=='wide' and HIT-4<=k<=HIT+7 else 1   # 速い所だけ、動きのぶれ
        for j in range(SB):
            g=f[:-4]+f'_{j}.tmp.exr';state(X,k+(j+.5)/SB-.5);s.render.filepath=g;bpy.ops.render.render(write_still=True);c=OpenEXR.File(g,separate_channels=True).parts[0].channels;ac=ac+np.stack([c[q].pixels for q in 'RGB']).astype(np.float32).clip(0,60)/SB;os.remove(g)
        OpenEXR.File(dict(type=OpenEXR.scanlineimage),{q:ac[i].copy() for i,q in enumerate('RGB')}).write(f);print('RENDER',k,round(time.time()-z,1),flush=True)
