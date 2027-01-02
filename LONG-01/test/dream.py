# 最後の「想像」: 枠もブロワもない。球が当たる所だけに小さな六角のバリアが出て、割れて消えて、をくり返して止まる。全部演出で、計算ではない
# python dream.py <w|s> <コマ開始> <終了> <間隔> <幅> <サンプル> <出力の頭文字>
import sys,os,math,time,types
A=sys.argv[1:];sys.argv=['barrier.py','D'];import barrier as B,bpy,numpy as np
from mathutils import Vector
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'magic.py');src=open(p).read().split("if __name__=='__main__':")[0].replace("A=sys.argv[1:];sys.argv=['barrier.py','M' if A[0]=='magic' else 'E'];","A=['magic'];")
for a,b in(('(-.115,y*.085,.035)','(-.115,y*.085,-.005)'),('(-.11,y*.085,.034)','(-.11,y*.085,-.006)'),('(-.205,y*.062,.075)','(-.205,y*.066,.012)'),('(-.222,y*.060,.083)','(-.222,y*.064,.016)')):assert a in src;src=src.replace(a,b)   # 顔が見えるように、手を下げる
M=types.ModuleType('mg');exec(compile(src,p,'exec'),M.__dict__)
D=B.D;rb=B.rb;NS=9;GAP=.17;X1=B.LX(85);XS=[X1-GAP*(NS-1-i) for i in range(NS)];RC=.040
V0=40.;XE=X1-rb-.012;XB=XS[0]-rb;L=XE-XB;TE=2*L/V0
def ball(t):   # t=0 で1枚目に当たる。同じ強さで減速して、最後の1枚で止まる
    if t<0:return XB+V0*t,V0
    if t>=TE:return XE,0.
    return XB+V0*t-V0*V0/(4*L)*t*t,V0-V0*V0/(2*L)*t
def thit(x):u=(x-rb-XB)/L;return TE if u>=.985 else TE*(1-math.sqrt(max(0,1-u)))
TH=[thit(x) for x in XS]
def hx(c,r):return [np.array(c)+r*np.array([math.sin(k*math.pi/3),math.cos(k*math.pi/3)]) for k in range(6)]
CC=[(0.,0.)]+[(RC*1.732*math.cos(k*math.pi/3),RC*1.732*math.sin(k*math.pi/3)) for k in range(6)]   # 小さな六角7つ
def crack(seed):
    r=np.random.default_rng(seed);im=r.normal(0,.005,2);o=[]
    for c in CC:
        P0=hx(c,RC);n=16 if c==(0.,0.) else 9;s=np.array(c)+(r.random((n,2))-.5)*RC*1.7
        for i in range(n):
            P=P0
            for j in range(n):
                if j!=i:P=B.clip(P,(s[i]+s[j])/2,s[j]-s[i])
                if len(P)<3:break
            if len(P)>=3:P=np.array(P);m=P.mean(0);o.append((P,m,np.linalg.norm(m-im)))
    return im,o
B.NL=NS;B.TC=TH;B.LX=lambda i:XS[i];B.ball=ball;B.CR=[crack(k+3) for k in range(9)]
SLOW=A[0]=='s';SL=34. if SLOW else 1.;HIT=26 if SLOW else 30;HX=B.EGX+.74
def build():
    X=B.build();s=bpy.context.scene;s.cycles.transparent_max_bounces=40;s.cycles.max_bounces=3
    for o in X['frames']+X['hide']+X['mem']:o.hide_render=True
    n0=set(D.objects);M.hero();h=D.objects['hero'];h.location=(HX,.13,-.06);h.scale=(1.25,)*3
    for o in D.objects:
        if o not in n0 and o.type=='LIGHT':o.location.x+=HX-.46;o.data.color=(.55,.78,1.) if o.data.color[0]<.8 else o.data.color
    v,f=B.bx((HX+.10,.05,-.92),(.7,.7,.56));B.mesh('st',v,f,[X['dk']])
    for o in D.objects:   # 奥の照明を、この場面の背景まで動かす
        if o.name.split('.')[0]=='l' and min(v.co.y for v in o.data.vertices)>0:o.location=(5.5,-1.5,0)
    V=[];F=[];Mi=[];G=[]
    for c in CC:
        q=hx(c,RC);n=len(V);V+=[(0,*a) for a in q];F.append([n+i for i in range(6)]);Mi.append(0);G.append(.05)
        for r0,r1,g in((RC*.955,RC,.55),(RC*.55,RC*.57,.10)):
            a,b=hx(c,r0),hx(c,r1);n=len(V);V+=[(0,*z) for z in a+b]
            for i in range(6):j=(i+1)%6;F.append([n+i,n+j,n+6+j,n+6+i]);Mi.append(1);G.append(g)
    X['S']=[]
    for i in range(NS):o=B.mesh(f'd{i}',V,F,[X['gf'],X['ge']],Mi,G);o.location=(XS[i],0,0);X['S'].append(o)
    X['rg']=M.mat('rg',(.55,.85,1.),12,(.7,.92,1.),1.,12);X['dy']=[];return X
def grow(u):u=min(1,max(0,u));return 0 if u<=0 else 1+2.2*(u-1)**3+1.2*(u-1)**2
ez=lambda q:(lambda w:w*w*(3-2*w))(min(1,max(0,q)))
def tof(k):
    t=(k-HIT)/24/SL;e=TE+.012
    if SLOW and t>e:q=(t-e)*SL;t=e+q*q/(q+.25)/3.
    return t
def state(X,k):
    t=tof(k);x,v=ball(t);b=X['ball']
    for o in X['dy']:d=o.data;D.objects.remove(o);(D.meshes if isinstance(d,bpy.types.Mesh) else D.curves).remove(d)
    X['dy']=[];tf=max(0,t-TE-(.02 if SLOW else .30));b.location=(x-.10*tf,0,-4.9*tf*tf);b.rotation_euler=(.5,-min(t,TE)*(60 if SLOW else 25)-tf*6,.35)
    G=[]
    for i,o in enumerate(X['S']):   # 当たる直前に、そこだけ出る
        lead=.0062 if SLOW else .05;u=(t-TH[i]+lead)/(lead*.6);g=grow(u);o.hide_render=g<=.01 or t>=TH[i]-.00005;o.scale=(1,max(g,1e-3),max(g,1e-3))
        d=(t-TH[i])/(.010 if SLOW else .13)
        if 0<d<1:q=np.linspace(0,6.2832,90);r=.045+.035*d**.6;G.append((np.c_[np.full(90,XS[i]),r*np.cos(q),r*np.sin(q)],np.full(90,.0011*(1-d)**1.5)))
    if G:X['dy'].append(M.curves('rg',G,X['rg']))
    V,F,Mi,Gv=B.shards(t) if t>TH[0]-.00005 else([],)*4
    if V:X['dy'].append(B.mesh('sh',np.concatenate(V),F,[X['gf'],X['ge']],Mi,Gv))
    e=sum(math.exp(-(t-h)/(.0035 if SLOW else .05)) for h in TH if t>=h);X['pt'].location=(x+.01,-.06,.06);X['pt'].data.energy=.9*min(e,1.4)
    if SLOW:
        w=ez((t/TE-.62)/.5);xx=max(x,XB-.7);p0=Vector((xx-.42,-.30,.12));q0=Vector((xx+.46,.03,.02));p1=Vector((XE-.46,-.46,.10));q1=Vector((XE+.32,.02,.02));B.setcam(X,tuple(p0.lerp(p1,w)),tuple(q0.lerp(q1,w)),26,(x,0,0),6)
    else:u=k/95;B.setcam(X,(X1-1.5+.1*u,-1.75+.1*u,.34),(X1-.15,0,-.03),30,(X1-.4,0,0),11)
if __name__=='__main__':
    X=build();s=bpy.context.scene;W=int(A[4]);s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100;s.cycles.samples=int(A[5]);print('TE',TE*24*SL+HIT)
    for k in range(int(A[1]),int(A[2]),int(A[3])):
        f=B.L+f'{A[6]}{k:03d}.exr'
        if os.path.exists(f):continue
        z=time.time();state(X,k);s.render.filepath=f;bpy.ops.render.render(write_still=True);print('RENDER',k,round(time.time()-z,1),flush=True)
