# 実在する装置をイメージしたCG。 python props.py <laser|sono> <開始> <終了> <間隔> <幅> <サンプル> <出力の頭文字>
# laser=レーザーで空中に描いた約1cmの光（比べる硬貨は直径2cm） sono=音で浮いた直径2cmの球。装置の形は自作のイメージ。球と光の大きさは出典の数字
import sys,os,math,time
A=sys.argv[1:];sys.argv=['barrier.py','E'];import barrier as B,bpy,numpy as np
from mathutils import Vector
D=bpy.data;N=120;pbr=B.pbr
def uv(r,c,m,seg=48):bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=seg,ring_count=seg//2,location=c);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
def cyl(a,b,r,m,n=32,r2=None):
    a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=(b-a).length,location=(a+b)/2);o=bpy.context.object;o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y');o.data.materials.append(m);w=o.modifiers.new('b','BEVEL');w.width=r*.06;w.segments=2;w.limit_method='ANGLE';return o
def box(c,s,m,bv=.002):
    v,f=B.bx(c,s);o=B.mesh('b',v,f,[m]);w=o.modifiers.new('b','BEVEL');w.width=bv;w.segments=3;return o
def em(n,c,e):return pbr(n,(0,0,0),.5,0,0,c,e)
def build():
    X=B.build();s=bpy.context.scene
    for o in list(D.objects):
        if o.name!='cam':D.objects.remove(o)
    X['al']=pbr('al2',(.55,.57,.60),.28,1);X['dk']=pbr('dk2',(.018,.020,.025),.4,.4);X['bl']=pbr('tb',(.030,.034,.042),.35,.6)
    if A[0]=='laser':
        box((0,0,-.056),(1.2,.9,.02),X['bl'])
        for i in range(-14,15):
            for j in range(-7,12):cyl((i*.025,j*.025,-.0462),(i*.025,j*.025,-.0457),.0030,X['dk'],16)
        box((-.20,.035,-.005),(.16,.070,.055),pbr('bx',(.10,.12,.15),.35,.5),.004);cyl((-.122,.035,.0),(-.095,.030,.0),.019,X['al']);cyl((-.097,.031,.0),(-.093,.030,.0),.015,pbr('ln',(.02,.05,.10),.05,.2,1.))
        box((-.20,.0355,.0235),(.10,.012,.002),em('lp',(.2,1.,.45),3.))
        X['F']=F=(.012,0,.014)
        cyl((-.094,.030,0),F,.0011,em('bm',(1.,.10,.22),1.1),16,.00012)   # レーザーの道すじ（見えるように描いた）
        # 直径2cmの硬貨（無地）を立てて、大きさをくらべる
        cn=pbr('coin',(.80,.76,.68),.48,.35);cyl((.0490,.0,.010),(.0482,.0015,.010),.010,cn,96);cyl((.0486,.0008,-.046),(.0486,.0008,-.0005),.0012,X['dk'],16);B.light((.02,-.30,.10),.15,.15,.35,(1,.95,.88),(.0486,0,.010))
        cyl((.012,0,-.046),(.012,0,-.030),.0045,X['dk']);X['dot']=em('dt',(.55,.80,1.),60.);X['dy']=[]
        X['pl']=D.objects.new('pl',D.lights.new('pl','POINT'));bpy.context.collection.objects.link(X['pl']);X['pl'].location=F;X['pl'].data.color=(.55,.75,1);X['pl'].data.shadow_soft_size=.003
        B.light((.25,-.35,.35),.3,.3,1.3,(.75,.85,1),(0,0,0));B.light((-.4,.4,.3),.3,.3,1.6,(1,.62,.38),(-.1,0,0))
    else:
        # 上下のおわん形に並んだ、小さなスピーカー
        R=.085;sp=X['al'];gr=pbr('gr',(.015,.016,.02),.6);ho=pbr('ho',(.045,.050,.060),.45,.3);X['lit']=em('lt',(.25,.80,1.),2.2);me=[]
        for sg in(-1,1):
            V=[];F=[];n=64;K=14
            for i in range(K):
                th=math.radians(8+ (64-8)*i/(K-1))
                for j in range(n):V.append(((R+.016)*math.sin(th)*math.cos(j*2*math.pi/n),(R+.016)*math.sin(th)*math.sin(j*2*math.pi/n),sg*(R+.016)*math.cos(th)))
            F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(K-1) for j in range(n)];o=B.mesh('bowl',V,F,[ho],smooth=True);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.005;q.offset=1 if sg>0 else -1
            for i in range(1,6):
                th=math.radians(i*11.5);m=max(1,round(2*math.pi*math.sin(th)*R/.0118))
                for j in range(m):
                    a=j*2*math.pi/m+i*.4;d=Vector((math.sin(th)*math.cos(a),math.sin(th)*math.sin(a),sg*math.cos(th)));cyl(d*(R+.011),d*R,.0050,sp,24);cyl(d*(R+.0002),d*(R-.0003),.0037,gr,20)
            r0=(R+.016)*math.sin(math.radians(64));z0=sg*(R+.016)*math.cos(math.radians(64));bpy.ops.mesh.primitive_torus_add(major_radius=r0,minor_radius=.0016,major_segments=96,location=(0,0,z0));bpy.context.object.data.materials.append(X['lit'])
        for a in(.9,2.4,4.2,5.6):cyl((.108*math.cos(a),.108*math.sin(a),-.12),(.108*math.cos(a),.108*math.sin(a),.12),.0035,X['dk'])
        box((0,0,-.135),(1.4,1.4,.02),X['bl']);X['ba']=uv(.010,(0,0,0),pbr('ps',(.86,.87,.88),.75),64);tx=X['ba'].data.materials[0].node_tree;vo=tx.nodes.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=700;bu=tx.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.35;bu.inputs['Distance'].default_value=.0004;tc=tx.nodes.new('ShaderNodeTexCoord');tx.links.new(tc.outputs['Object'],vo.inputs['Vector']);tx.links.new(vo.outputs['Distance'],bu.inputs['Height']);tx.links.new(bu.outputs[0],tx.nodes['Principled BSDF'].inputs['Normal'])
        B.light((.25,-.45,.10),.3,.3,3.2,(.85,.92,1),(0,0,0));B.light((-.40,-.10,.05),.2,.2,2.2,(1,.62,.38),(0,0,0));B.light((.1,.5,.2),.4,.3,3.,(.3,.6,1),(0,0,0))
    for i in range(9):box((-.9+i*.24,1.1+.08*(i%3),.05+.12*(i%2)),(.012,.012,.34),em('bl%d'%i,(1,.55,.25) if i%3==0 else(.3,.65,1),3.5))
    return X
def state(X,k):
    u=k/(N-1);t=k/12;r=np.random.default_rng(k)
    if A[0]=='laser':
        for o in X['dy']:d=o.data;D.objects.remove(o);D.meshes.remove(d)
        V=[];F=[];n=0;c0=np.array(X['F']);P=[]
        for R_ in(.0050,.0025):   # 差しわたし1cmの六角形
            for a in range(6):
                for j in range(7 if R_>.004 else 4):
                    q=(a+j/(7 if R_>.004 else 4));i=int(q);f=q-i;p=(1-f)*np.array([math.sin(i*math.pi/3),math.cos(i*math.pi/3)])+f*np.array([math.sin((i+1)*math.pi/3),math.cos((i+1)*math.pi/3)]);P.append(p*R_)
        for p in P:
            z=.00016*(.55+.75*r.random());c=c0+np.array([p[0]*math.cos(.25),p[0]*math.sin(.25),p[1]])+r.normal(0,.00005,3);V+=[tuple(c+z*np.array(q)) for q in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))];F+=[[n+a,n+b,n+c_] for a in(0,1) for b in(2,3) for c_ in(4,5)];n+=6
        X['dy']=[B.mesh('dt',V,F,[X['dot']])];X['pl'].data.energy=.020*(.85+.3*r.random());e=B.ez(u);B.setcam(X,(.075-.035*e,-.185+.055*e,.060-.014*e),(.010+.008*e,.006,-.004+.003*e),46,X['F'],4)
    else:
        X['ba'].location=(.0006*math.sin(t*2.1),0,.0011*math.sin(t*3.3));X['ba'].rotation_euler=(.2,.1,t*1.6);e=B.ez(u);a=-1.45+.42*e;B.setcam(X,(.335*math.cos(a),.335*math.sin(a),.030-.02*e),(0,0,0),44-0*e,(0,-.01,0),3.2)
if __name__=='__main__':
    X=build();s=bpy.context.scene;W=int(A[4]);s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100;s.cycles.samples=int(A[5]);s.cycles.max_bounces=4
    for k in range(int(A[1]),min(N,int(A[2])),int(A[3])):
        f=B.L+f'{A[6]}{k:03d}.exr'
        if os.path.exists(f):continue
        z=time.time();state(X,k);s.render.filepath=f;bpy.ops.render.render(write_still=True);print('RENDER',k,round(time.time()-z,1),flush=True)
