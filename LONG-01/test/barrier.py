# 六角の盾86枚（1枚にブロワ6台）を野球ボールが割っていく写実CG。 python barrier.py <場面> <開始> <終了> [間隔] [幅] [サンプル]
# 球の位置と速さは計算(timeline.jsonのstack)。光はふちのLED。割れて飛び散る破片は演出。M・Nは冒頭の「魔法」の見た目（枠なし・全部演出）
import bpy,sys,json,math,os,time,numpy as np
from mathutils import Vector
L='/tmp/claude-0/s/109520994677/scratchpad/lab/';SK=np.array(json.load(open(L+'../d7/stack.json')))
R=.1155;SP=.1;NL=86;rb=.037;FPS=24;ts=np.arange(len(SK))*5e-4;TS=len(SK)*5e-4-5e-4
def ball(t):
    if t<=TS:return np.interp(t,ts,SK[:,0]),np.interp(t,ts,SK[:,1])
    return SK[-1,0],0.   # 止まったら風も切る(あとは重力で落ちる)
LX=lambda i:(i+.5)*SP
# 球の先が膜にふれる時刻
TC=[np.interp(LX(i)-rb,SK[:,0],ts) if LX(i)-rb<SK[-1,0] else 9 for i in range(NL)];TC[NL-1]=np.interp(SK[-1,0]-.016,SK[:,0],ts)
HEX=np.array([(R*math.sin(k*math.pi/3),R*math.cos(k*math.pi/3)) for k in range(6)])
def clip(P,p,n):
    o=[];m=len(P);d=[(q-p)@n for q in P]
    for i in range(m):
        a,b=P[i],P[(i+1)%m];da,db=d[i],d[(i+1)%m]
        if da<=0:o.append(a)
        if da*db<0:o.append(a+(b-a)*da/(da-db))
    return o
def crack(seed,n=95):
    r=np.random.default_rng(seed);im=r.normal(0,.008,2);S=[]
    # 当たった所ほど細かく、放射状に割れる
    while len(S)<n:
        q=.004+.13*r.random()**1.7;a=r.random()*2*math.pi;p=im+q*np.array([math.cos(a),math.sin(a)])
        if abs(p[0])<R*.866 and abs(p[1])<R-abs(p[0])/1.732:S.append(p)
    S=np.array(S);out=[]
    for i,s in enumerate(S):
        P=list(HEX)
        for j in np.argsort(((S-s)**2).sum(1))[1:26]:
            P=clip(P,(s+S[j])/2,S[j]-s)
            if len(P)<3:break
        if len(P)>=3:P=np.array(P);c=P.mean(0);out.append((P,c,np.linalg.norm(c-im)))
    return im,out
CR=[crack(k+3) for k in range(9)]
def rot(ax,a):
    x,y,z=ax/np.linalg.norm(ax);c,s=math.cos(a),math.sin(a);C=1-c;return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def shards(t):
    V=[];F=[];M=[];G=[];n=0;last=None
    for i in range(NL):
        d=t-TC[i]
        if d<-.00005 or (d>.05 and i!=NL-1):continue
        im,C=CR[i%9];vb=ball(TC[i])[1];r=np.random.default_rng(100+i);hold=i==NL-1
        for P,c,q in C:
            u=r.random(9);age=d-q/170-.0001*u[0]
            th=.0011;sh=.992 if age>0 else 1.;g=.0
            if age<=0 or hold:
                off=np.zeros(3);A=np.eye(3);k=1.
                g=(.10+.9*math.exp(-max(age,0)/.010)) if age>0 and q<.075 else .015
            else:
                g=.05+1.1*math.exp(-age/.0035);nr=math.exp(-q/.035);e=(c-im)/max(q,1e-4)
                vr=(1.2+4.5*nr)*(.35+1.1*u[1])*(.55+.45*vb/40);vx=(vb*.30*nr+1.0+1.5*u[2]);td=.018
                rr=vr*td*(1-math.exp(-age/td));xx=vx*.012*(1-math.exp(-age/.012))-(2.2+4*u[3])*max(0,age-.004)
                off=np.array([xx,e[0]*rr,e[1]*rr+.0-4.9*age*age]);sp=(25+170*nr)*(.3+u[4])*(.5+.5*vb/40);A=rot(np.array([.35*(u[5]-.5),u[6]-.5,u[7]-.5])+1e-3,sp*age);k=max(0,1-max(0,age-.020-.022*u[8])/.010)
                if k<=.02:continue
            m=len(P);p2=(P-c)*sh*k;pts=np.concatenate([np.c_[np.full(m,-th/2),p2],np.c_[np.full(m,th/2),p2]])@A.T+off+np.array([LX(i),c[0],c[1]])
            V.append(pts);F.append([n+j for j in range(m)][::-1]);M.append(0);G.append(g);F.append([n+m+j for j in range(m)]);M.append(0);G.append(g)
            for j in range(m):F.append([n+j,n+(j+1)%m,n+m+(j+1)%m,n+m+j]);M.append(1);G.append(g)
            n+=2*m
        # 光の粉
        if d>0 and not hold:
            for j in range(150):
                u=r.random(8);a=u[0]*6.283;v=(1.5+13*u[1]**2)*(.45+.55*vb/40);tt=.014;q=v*tt*(1-math.exp(-d/tt));life=.008+.03*u[2]
                if d>life:continue
                x=(vb*.35*u[3]-2)*.010*(1-math.exp(-d/.010))-3*u[4]*max(0,d-.004);z=.0005+.0011*u[5]**3;z*=1-d/life
                c=np.array([LX(i)+x,im[0]+math.cos(a)*(q+.012),im[1]+math.sin(a)*(q+.012)-4.9*d*d])
                V.append(c+z*np.array([[1,0,0],[-.5,.87,0],[-.5,-.87,0],[0,0,1.3]]));F+= [[n,n+1,n+2],[n,n+1,n+3],[n+1,n+2,n+3],[n,n+2,n+3]];M+=[1]*4;G+=[.35+1.2*math.exp(-d/.006)]*4;n+=4
    return V,F,M,G
# ---------- 材質
D=bpy.data
def nodemat(n):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();return m,t,lambda k,**a:_mk(t,k,a)
def _mk(t,k,a):
    q=t.nodes.new('ShaderNode'+k)
    for i,v in a.items():q.inputs[i.replace('_',' ')].default_value=v
    return q
def pbr(n,col,ro,me=0,coat=0,em=None,es=0):
    m=D.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=me;b.inputs['Coat Weight'].default_value=coat
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    return m
def glass():
    # 面: ほとんど透けて、斜めから見ると光る薄いガラス
    m,t,N=nodemat('face');o=N('OutputMaterial');tr=N('BsdfTransparent');gl=N('BsdfGlossy',Roughness=.06,Color=(.25,.62,1,1));em=N('Emission',Color=(.14,.16,1,1) if MAG else (.02,.28,1,1));at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='g'
    fr=N('LayerWeight',Blend=.28);mx=N('MixShader');ad=N('AddShader');mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY_ADD';mu.inputs[1].default_value=.16;mu.inputs[2].default_value=.002
    ml=t.nodes.new('ShaderNodeMath');ml.operation='MULTIPLY_ADD';ml.inputs[1].default_value=.30;ml.inputs[2].default_value=.006;l=t.links
    l.new(fr.outputs['Fresnel'],ml.inputs[0]);l.new(ml.outputs[0],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(gl.outputs[0],mx.inputs[2]);l.new(at.outputs['Fac'],mu.inputs[0]);l.new(mu.outputs[0],em.inputs['Strength']);l.new(mx.outputs[0],ad.inputs[0]);l.new(em.outputs[0],ad.inputs[1]);l.new(ad.outputs[0],o.inputs[0]);return m
def edge():
    m,t,N=nodemat('edge');o=N('OutputMaterial');em=N('Emission');at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='g';cr=t.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=0;e[0].color=(.02,.20,.8,1);e[1].position=1;e[1].color=(.62,.93,1,1);q=e.new(.35);q.color=(.07,.58,1,1)
    mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY_ADD';mu.inputs[1].default_value=7.;mu.inputs[2].default_value=.12;l=t.links;l.new(at.outputs['Fac'],cr.inputs[0])
    if MAG:e[0].color=(.20,.16,1,1);q.color=(.42,.34,1,1);e[-1].color=(1,.90,.72,1)
    l.new(at.outputs['Fac'],mu.inputs[0]);l.new(cr.outputs[0],em.inputs['Color']);l.new(mu.outputs[0],em.inputs['Strength']);l.new(em.outputs[0],o.inputs[0]);return m
def mesh(n,V,F,mats,M=None,G=None,smooth=False):
    me=D.meshes.new(n);me.from_pydata([tuple(v) for v in V],[],F)
    for m in mats:me.materials.append(m)
    if M is not None:me.polygons.foreach_set('material_index',M)
    if G is not None:a=me.attributes.new('g','FLOAT','FACE');a.data.foreach_set('value',G)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(F))
    me.update();o=D.objects.new(n,me);bpy.context.collection.objects.link(o);return o
def ring(r0,r1,x0,x1,sl=0):
    # 六角の枠
    V=[];F=[]
    for k in range(6):
        s,c=math.sin(k*math.pi/3),math.cos(k*math.pi/3)
        for r,x in((r0,x0),(r0+sl,x1),(r1,x1),(r1,x0)):V.append((x,r*s,r*c))
    for k in range(6):
        a,b=k*4,((k+1)%6)*4
        for j in range(4):F.append([a+j,a+(j+1)%4,b+(j+1)%4,b+j])
    return V,F
def join(*p):
    V=[];F=[];M=[]
    for v,f,m in p:n=len(V);V+=list(v);F+=[[n+i for i in q] for q in f];M+=[m]*len(f)
    return V,F,M
def bx(c,s):
    V=[(c[0]+x*s[0]/2,c[1]+y*s[1]/2,c[2]+z*s[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];return V,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
def leds(n=7):
    # LED: 1辺に7個、1枚で42個。枠の内側に並べる
    o=[]
    for k in range(6):
        a,b=HEX[k],HEX[(k+1)%6];e=(b-a)/np.linalg.norm(b-a);m=(a+b)/2;m=m/np.linalg.norm(m)
        for j in range(n):
            c=a+(b-a)*(j+.5)/n+m*.0012;V=[(x,*(c+e*.0030*p+m*.0012*q)) for x in(-.0068,-.0022) for p in(-1,1) for q in(-1,1)];o.append((V,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],2))
    return o
def blowers():
    # 角に1台ずつ。斜め後ろから、球の来る側の中心へ向けて吹く。ロゴなしの自作の形
    o=[];ax=np.array([.10,0]);
    if len(sys.argv)>1 and sys.argv[1]=='Z':return o   # ブロワが消えたあとの絵
    for k in range(6):
        if k in(4,5) and len(sys.argv)>1 and sys.argv[1]=='W':continue   # 引きの絵は、中が見えるように手前側を外す
        h=np.array([0,math.sin(k*math.pi/3),math.cos(k*math.pi/3)]);d=np.array([.75,0,0])+h*.66;d/=np.linalg.norm(d);s=np.cross(h,[1,0,0]);u=np.cross(d,s);p0=h*(R+.006)+np.array([.004,0,0])
        def tube(a,b,r0,r1,m,n=28):
            V=[];F=[]
            for c,rr in((a,r0),(b,r1)):V+=[tuple(p0+d*c+rr*(math.cos(j*2*math.pi/n)*s+math.sin(j*2*math.pi/n)*u)) for j in range(n)]
            F=[[j,(j+1)%n,n+(j+1)%n,n+j] for j in range(n)]+[list(range(n,2*n))];return V,F,m
        def box(a,b,w,z0,z1,m):
            V=[tuple(p0+d*c+s*y+u*z) for c in(a,b) for y in(-w,w) for z in(z0,z1)];return V,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],m
        o+=[tube(-.004,.30,.0125,.0175,1),tube(.30,.36,.0175,.030,1),tube(.36,.47,.036,.036,5),tube(.47,.485,.030,.030,1),box(.385,.435,.011,-.13,-.03,5),box(.365,.455,.026,-.175,-.13,1)]
    return o
def light(loc,size,sy,pw,col,to):
    d=D.lights.new('a','AREA');d.shape='RECTANGLE';d.size=size;d.size_y=sy;d.energy=pw;d.color=col;o=D.objects.new('a',d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
EGX=LX(NL-1)+.10+.0215   # 卵の中心。最後の盾の10cm後ろに、卵の手前の面がくる
def egg(X):
    # 最後の盾の後ろに置いた生卵（濃い茶色）と、それをのせる台。色と形は egghit.py と同じ
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=64,ring_count=40);o=bpy.context.object;o.name='egg'
    for v in o.data.vertices:z=v.co.z;k=.0215*(1-.13*z);v.co=(v.co.x*k,v.co.y*k,z*.0215*1.3)
    bpy.ops.object.shade_smooth();m=pbr('egg',(.25,.082,.036),.42,0,.12);o.data.materials.append(m);o.location=(EGX,0,0)
    def tb(r0,z0,r1,z1,m,n=40):V=[(EGX+r*math.cos(j*2*math.pi/n),r*math.sin(j*2*math.pi/n),z) for r,z in((r0,z0),(r1,z1)) for j in range(n)];q=mesh('cup',V,[[j,(j+1)%n,n+(j+1)%n,n+j] for j in range(n)],[m],smooth=True);q.modifiers.new('s','SOLIDIFY').thickness=.0015
    tb(.0185,-.014,.0125,-.030,X['al']);tb(.006,-.030,.006,-.60,X['al'])
    light((EGX+.35,-.45,.40),.25,.25,2.6,(1,.84,.66),(EGX,0,0))
MAG=len(sys.argv)>1 and sys.argv[1] in('M','N')
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;w=D.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.020,.035,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
    X={};X['gf'],X['ge']=glass(),edge()
    al=pbr('al',(.10,.11,.125),.30,1);dk=pbr('dk',(.02,.022,.026),.45,.3);led=pbr('led',(0,0,0),.5,0,0,(.30,.74,1),9.);X['dif']=pbr('dif',(0,0,0),.5,0,0,(.06,.45,1),1.1);X['al'],X['dk'],X['led']=al,dk,led;X['slot']=pbr('slot',(.005,.005,.006),.6);X['tank']=pbr('tank',(.55,.10,.05),.28,0,.6);X['teal']=pbr('teal',(.005,.23,.27),.35,0,.3);X['sen']=pbr('sen',(0,0,0),.4,0,0,(1,.06,.03),9.)
    fr=join((*ring(R+.002,R+.022,-.006,.006,0),0),(*ring(R+.0015,R+.0032,-.0078,-.0066),4),(*ring(R+.0008,R+.0026,.0010,.0040),3),*leds(),*blowers())
    fm=D.meshes.new('frame');fm.from_pydata(fr[0],[],fr[1]);[fm.materials.append(m) for m in(al,dk,led,X['slot'],X['dif'],X['teal'])];fm.polygons.foreach_set('material_index',fr[2]);X['frames']=[];X['hide']=[]
    for i in range(NL):
        o=D.objects.new(f'f{i}',fm);bpy.context.collection.objects.link(o);o.location=(LX(i),0,0);m=o.modifiers.new('b','BEVEL');m.width=.0012;m.segments=2;m.limit_method='ANGLE';X['frames'].append(o)
        
        for y in(-.062,.062):v,f=bx((LX(i),y,-.345),(.008,.010,.50));X['hide'].append(mesh('p',v,f,[al]))
    for y in(-.06,.06):v,f=bx((4.3,y,-.60),(9.2,.03,.03));X['hide'].append(mesh('rail',v,f,[al]))
    for i in range(10):v,f=bx((i*.96+.02,0,-.91),(.06,.16,.60));X['hide'].append(mesh('leg',v,f,[dk]))
    v,f=bx((3,0,-1.25),(60,60,.1));fl=pbr('floor',(.030,.034,.040),.22);mesh('fl',v,f,[fl])
    # 膜: うすい面 + 光るふち + 細い模様
    def mem():
        p=[([(0,*h) for h in HEX],[[0,1,2,3,4,5]],0),(*ring(R-.0016,R,-.0005,.0005),1)]
        for k in(.33,.66):p.append((*ring(R*k-.0003,R*k+.0003,-.0003,.0003),2))
        for k in range(6):
            a=HEX[k];n=np.array([-a[1],a[0]])/R*.0003;p.append(([(0,*(a*.33+n)),(0,*(a*.33-n)),(0,*(a-n)),(0,*(a+n))],[[0,1,2,3]],2))
        return join(*p)
    V,F,M=mem();G=[{0:.0,1:.03,2:.004}[m] for m in M];X['mem']=[]
    for i in range(NL):
        o=mesh(f'm{i}',V,F,[X['gf'],X['ge']],[0 if m==0 else 1 for m in M],G);o.location=(LX(i),0,0);X['mem'].append(o)
    # 魔法の見た目（自作の模様）: 二重の六角、円、六角の小部屋、刻み
    if MAG:
        def seg(a,b,w):
            a,b=np.array(a),np.array(b);n=np.array([-(b-a)[1],(b-a)[0]]);n=n/np.linalg.norm(n)*w;return [(0,*(a+n)),(0,*(a-n)),(0,*(b-n)),(0,*(b+n))],[[0,1,2,3]],1
        def hexa(c,r,w):q=[np.array(c)+r*np.array([math.sin(k*math.pi/3),math.cos(k*math.pi/3)]) for k in range(6)];return [seg(q[k],q[(k+1)%6],w) for k in range(6)]
        def circ(r,w,n=72):return [seg(r*np.array([math.cos(k*2*math.pi/n),math.sin(k*2*math.pi/n)]),r*np.array([math.cos((k+1)*2*math.pi/n),math.sin((k+1)*2*math.pi/n)]),w) for k in range(n)]
        p=[([(0,*h) for h in HEX],[[0,1,2,3,4,5]],0)]+hexa((0,0),R,.0011)+hexa((0,0),R*.93,.0004)+circ(R*.78,.0006)+circ(R*.70,.0003)+hexa((0,0),R*.235,.0006)
        for k in range(6):a=math.pi/6+k*math.pi/3;p+=hexa((R*.43*math.cos(a),R*.43*math.sin(a)),R*.235,.0005)
        rr=np.random.default_rng(4)
        for k in range(36):
            a=k*math.pi/18;e=np.array([math.cos(a),math.sin(a)]);m=rr.random();p.append(seg(e*R*.715,e*R*(.735+.03*m),.0004))
            if m>.45:g=np.array([-e[1],e[0]])*R*.022;p.append(seg(e*R*.74-g,e*R*.74+g,.0004))
        V,F,M=join(*p);G=[.02 if m==0 else .30 for m in M];me0=None
        for i,o in enumerate(X['mem']):
            q=mesh(f'g{i}',V,F,[X['gf'],X['ge']],M,G) if me0 is None else D.objects.new(f'g{i}',me0)
            if me0 is None:me0=q.data
            else:bpy.context.collection.objects.link(q)
            q.location=(LX(i),0,0);o.hide_render=True;D.objects.remove(o);X['mem'][i]=q
        for o in X['frames']+X['hide']+[o for o in D.objects if o.name.split('.')[0]=='l']:o.hide_render=True
    # 野球ボール
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rb,segments=96,ring_count=48);b=bpy.context.object;bpy.ops.object.shade_smooth();lm=pbr('leather',(.80,.77,.70),.48,0,.08);b.data.materials.append(lm);t=lm.node_tree;no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=420;bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.10;bu.inputs['Distance'].default_value=.0006;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],no.inputs['Vector']);t.links.new(no.outputs['Fac'],bu.inputs['Height']);t.links.new(bu.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    red=pbr('red',(.55,.015,.02),.5);A=.44;T=np.linspace(0,4*math.pi,1441);ph=math.pi/2-(math.pi/2-A)*np.cos(T);th=T/2+A*np.sin(2*T);P=np.c_[np.sin(ph)*np.cos(th),np.sin(ph)*np.sin(th),np.cos(ph)]
    def tube(pts,r,m,cy=False):
        c=D.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2
        for q in pts:
            sp=c.splines.new('POLY');sp.points.add(len(q)-1)
            for a,z in zip(sp.points,q):a.co=(*z,1)
            sp.use_cyclic_u=cy
        c.materials.append(m);o=D.objects.new('c',c);bpy.context.collection.objects.link(o);o.parent=b;return o
    tube([P[:-1]*rb*1.000],.00035,pbr('groove',(.35,.30,.25),.7),True);st=[]
    for k in range(0,1440,13):
        p=P[k];tg=P[(k+1)%1440]-P[k-1];tg/=np.linalg.norm(tg);sd=np.cross(p,tg)
        for q in(-1,1):
            z=[p+sd*q*a+tg*(a*.55) for a in(.008,.05,.10)];st.append([w/np.linalg.norm(w)*rb*h for w,h in zip(z,(1.002,1.014,1.000))])
    tube(st,.00055,red);b.name='ball';b.rotation_mode='XYZ';X['ball']=b
    light((3.9,0,1.9),9.5,.25,120,(.80,.90,1),(3.9,0,0));light((3.9,-2.6,.9),9.5,.5,89,(.35,.6,1),(3.9,0,0));light((1.5,2.4,.35),4,.35,26,(1,.62,.35),(2.5,0,0))
    if not MAG and len(sys.argv)>1 and sys.argv[1] in 'QRDY':egg(X)
    if len(sys.argv)>1 and sys.argv[1] in 'EGWXZU':light((-1.2,-2.2,1.6),1.6,1.0,95,(.9,.95,1),(.6,0,0))
    wm=pbr('lamp',(0,0,0),.5,0,0,(1,.55,.25),7);cm=pbr('lamp2',(0,0,0),.5,0,0,(.3,.65,1),5)
    for i in range(18):v,f=bx((i*1.1-3,-5.5-.3*(i%3),.1+.5*(i%2)),(.05,.05,1.2));mesh('l',v,f,[cm if i%3 else wm])
    for i in range(10):v,f=bx((i*1.3-3,5.5,.3),(.05,.05,1.3));mesh('l',v,f,[cm if i%3 else wm])
    if MAG:
        for o in D.objects:
            if o.name.split('.')[0]=='l':o.hide_render=True
    X['pt']=D.objects.new('pt',D.lights.new('pt','POINT'));bpy.context.collection.objects.link(X['pt']);X['pt'].data.color=(.25,.72,1);X['pt'].data.shadow_soft_size=.02
    c=D.cameras.new('cam');co=D.objects.new('cam',c);bpy.context.collection.objects.link(co);s.camera=co;c.dof.use_dof=True;c.clip_start=.005;X['cam']=co;X['sh']=None
    s.render.engine='CYCLES';cy=s.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=4;cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.transmission_bounces=2;cy.transparent_max_bounces=40;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=3;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.06;cy.adaptive_min_samples=6
    s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';s.render.use_persistent_data=True;return X
def setcam(X,p,q,lens,fo,fs=4):
    c=X['cam'];c.location=p;c.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.dof.focus_distance=max(.03,(Vector(fo)-Vector(p)).length);c.data.dof.aperture_fstop=fs
def state(X,t,showball=True,lit=None):
    x,v=ball(t);b=X['ball'];b.hide_render=not showball
    for c in b.children:c.hide_render=not showball
    b.location=(x,0,0 if t<=TS else -4.9*(t-TS)**2);b.rotation_euler=(.5,-min(t,TS)*95,.35)
    for i,o in enumerate(X['mem']):
        o.hide_render=(showball and t>=TC[i]-.00005) or (lit is not None and lit(i)<=0) or (showball and LX(i)>x+1.6)
    if X['sh']:me=X['sh'].data;D.objects.remove(X['sh']);D.meshes.remove(me);X['sh']=None
    k=[i for i in range(NL) if 0<=t-TC[i]<.03] if showball else [];e=sum(math.exp(-(t-TC[i])/.0022) for i in k);X['pt'].location=(x-.055,0.02,.045);X['pt'].data.energy=.55*min(e,1.4)
    if showball:
        V,F,M,G=shards(t)
        if V:X['sh']=mesh('sh',np.concatenate(V),F,[X['gf'],X['ge']],M,G)
ez=lambda u:u*u*(3-2*u)
# 場面: (コマ数, 開始の時刻, 何分の1の速さ)
SH=dict(A=(100,-.004,60),B=(84,.130,60),C=(84,0.21593,600),D=(110,.356,30),E=(96,0,1),F=(130,.020,160),G=(84,0,1))
SH.update(B=(84,float(TC[36])-.02,60),C=(84,float(TC[66])-.0009,600),D=(110,TS-.070,30));# 第8稿: 86枚を最初から最後まで続けて見せる（I・K・Q・R=スロー、J・O=早送り）。W=引きの絵で本当の速さ
SH.update(I=(58,.0654,60),J=(14,.1057,15.5),K=(63,.1433,60),O=(14,.18705,11.3),Q=(82,.2449,50),R=(92,.3132,40),W=(60,-16/24,1),Y=(72,TS+.004,9))
SH['X']=SH['Z']=SH['U']=(820,0,1)   # X=盾1枚の中身（1コマずつ全部描く。0〜）と、ブロワが消える前（700〜）。Z=消えたあと（700〜）
LEDK=428   # X でLEDがつくコマ（4の倍数。X・Zは4コマおきに描いて、間は scenes.js で混ぜる）
SH['M']=(50,SH['A'][1]+50/24/60,60);SH['N']=(50,SH['C'][1],600)
def shot(X,n,k):
    N,t0,sl=SH[n];u=k/(N-1);t=t0+k/FPS/sl
    if n in 'XZU':   # U=枠も台も全部消えたあと
        for i,o in enumerate(X['frames']):o.hide_render=i>0 or n=='U'
        for i,o in enumerate(X['hide']):o.hide_render=i>1 or n=='U'
        state(X,0,False,lambda i:False);on=1. if k>=LEDK else 0.
        X['led'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9*on;X['dif'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.1*on
        u=k/674 if k<700 else .25+.5*(k-700)/119;setcam(X,(-.82+.16*u,-1.08+.16*u,.28),(.12,-.02,-.01),32,(.05,-.02,0),8);return 0
    if n=='D' and t>TS:pass
    if n in'EG':
        for i,o in enumerate(X['frames']):o.hide_render=n=='E' and i>0
        for i,o in enumerate(X['hide']):o.hide_render=n=='E' and i>1
        state(X,0,False,(lambda i:False) if n=='E' else (lambda i:i<(u*1.25-.05)*NL))
        if n=='E':
            on=1. if u>.52 else 0.;X['led'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9*on;X['dif'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.1*on
        if n=='E':setcam(X,(-.82+.10*u,-1.08+.12*u,.28),(.12,-.02,-.01),32,(.05,-.02,0),8)
        else:e=ez(u);setcam(X,(-1.05+.35*e,-1.45+.45*e,.75-.2*e),(1.5,0,-.08),28,(.9,0,0),8)
        return 0
    x,_=ball(max(t,0))
    if n=='W':   # 引き: 86枚を横から。1枚の絵は1/24秒の間の平均（動きのぶれ）なので、kは小数でもよい
        for o in X['hide']:o.hide_render=False
        for o in D.objects:
            if o.name.split('.')[0]=='l' and min(v.co.y for v in o.data.vertices)<-3:o.hide_render=True   # 手前の照明はカメラのじゃま
        state(X,max(t,0));X['pt'].data.energy*=40;X['pt'].location.y=-.10
        bxx=40*t if t<0 else X['ball'].location.x;X['ball'].location.x=bxx
        if 'off' not in X:   # 割れた盾は光が消える。球には光の尾（どちらも演出）
            X['on']=X['frames'][0].data;X['off']=X['on'].copy()
            for i,m in enumerate(X['off'].materials):
                if m in(X['led'],X['dif']):X['off'].materials[i]=X['slot']
            h=pbr('hot',(0,0,0),.5,0,0,(1,.42,.10),22.);V=[];F=[]
            for j in range(13):V+=[(-1.3*j/12,.020*(1-j/12)*math.cos(q*math.pi/4),.020*(1-j/12)*math.sin(q*math.pi/4)) for q in range(8)]
            for j in range(12):F+=[[j*8+q,j*8+(q+1)%8,j*8+8+(q+1)%8,j*8+8+q] for q in range(8)]
            X['tail']=mesh('tail',V,F,[h])
        v_=ball(max(t,0))[1];X['tail'].location=(bxx,0,0);X['tail'].scale=(max(.001,v_/40) if t<TS else .001,1,1);X['tail'].hide_render=t>=TS
        for i,o in enumerate(X['frames']):o.data=X['off'] if t>=TC[i]+.004 and i<NL-1 else X['on']
        if os.environ.get('CAMW')=='1':setcam(X,(3.0,-4.3,.42),(3.75,0,-.02),21,(4.35,0,0),16)
        else:setcam(X,(-.95,-2.15,.42),(2.55,0,-.06),25,(1.5,0,0),16)
        return t
    state(X,t) if t>=0 else state(X,0)
    if t<0:x=40*t;X['ball'].location.x=x
    j=.0018*math.exp(-((t*1000)%2.6)/1.2) if n in'ABM' else 0;r=np.random.default_rng(k);q=r.normal(0,1,3)*j;z=n;n={'M':'A','N':'C','I':'A','J':'A','O':'A','K':'B'}.get(n,n);u=(k+50)/99 if z=='M' else k/83 if z=='N' else u
    if n=='A':setcam(X,(x-.36+.07*u+q[0],-.050+.03*u+q[1],.052-.01*u+q[2]),(x+.30,.004,-.004),24,(x,0,0),5)
    if n=='Q':setcam(X,(x-.34+.04*u,.085-.03*u,.058),(x+.30,-.004,-.004),24,(x,0,0),5)
    if n=='R':setcam(X,(x-.33-.05*u,-.060+.004*u,.055),(x+.25,0,-.004),26,(x,0,0),5)
    if n=='B':setcam(X,(x+.62-.12*u+q[0],.030+q[1],.035+q[2]),(x-.1,0,0),26,(x,0,0),4)
    if n=='C':c=LX(66);setcam(X,(c-.083+.012*u,-.205,.045),(c-.004,0,.0),25,(c-.012,-.02,0),6)
    if n=='Y':e=ez(u);setcam(X,(EGX+.33-.05*e,-.115+.02*e,.055),(EGX-.06,.012,-.004),34,(EGX,0,0),4)   # 卵の後ろから
    if n=='D':c=LX(NL-1);w=ez(min(1,u*1.3));setcam(X,(c-.46+.17*w,-.058+.01*w,.050-.008*w),(c-.03,0,-.004),30,(x,0,0),5)
    return t
TB_=int(os.environ.get('TBM','40'))
if __name__=='__main__':
    n,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);st=int(sys.argv[4]) if len(sys.argv)>4 else 1;W=int(sys.argv[5]) if len(sys.argv)>5 else 1280;sp=int(sys.argv[6]) if len(sys.argv)>6 else 40
    X=build();s=bpy.context.scene;s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100;s.cycles.samples=sp;s.cycles.transparent_max_bounces=TB_;s.cycles.max_bounces=3
    for k in range(a,min(b,SH[n][0]),st):
        f=L+os.environ.get('OUT','bar5')+f'/{n}{k:03d}.exr'
        if os.path.exists(f):continue
        z=time.time()
        if n=='W' and 13<=k<=29:
            import OpenEXR;ac=0;SB=int(os.environ.get('SB','5'))
            for j in range(SB):
                g=f[:-4]+f'_{j}.tmp.exr';shot(X,n,k+(j+.5)/SB-.5);s.render.filepath=g;bpy.ops.render.render(write_still=True);c=OpenEXR.File(g,separate_channels=True).parts[0].channels;ac=ac+np.stack([c[q].pixels for q in 'RGB']).astype(np.float32).clip(0,60)/SB;os.remove(g)
            OpenEXR.File(dict(type=OpenEXR.scanlineimage),{q:ac[i].copy() for i,q in enumerate('RGB')}).write(f);print('RENDER',n,k,round(time.time()-z,1),flush=True);continue
        shot(X,n,k);s.render.filepath=f;bpy.ops.render.render(write_still=True);print(round(z0:=time.time()-z,1),'RENDER',n,k,round(time.time()-z,1),flush=True)
