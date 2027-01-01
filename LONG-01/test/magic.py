# 冒頭の魔法: 黒い光線（自作デザイン）を六角形の防御魔法が受け止める。real は同じ構図の、ブロワの盾と野球ボール。全部演出で、計算ではない
# python magic.py <magic|real> <コマ開始> <終了> <間隔> <幅> <サンプル> <出力の頭文字>
import sys,os,math,time
A=sys.argv[1:];sys.argv=['barrier.py','M' if A[0]=='magic' else 'E'];import barrier as B,bpy,numpy as np
from mathutils import Vector
D=B.D;N=72;HIT=20;K=3.0   # HITコマ目で当たる。Kは魔法の盾の大きさ
def mat(n,rim,es,core=(0,0,0),p=2.2,ce=0.):
    m,t,M=B.nodemat(n);l=t.links;o=M('OutputMaterial');e=M('Emission',Color=(*rim,1));c=M('Emission',Color=(*core,1),Strength=ce);w=M('LayerWeight',Blend=.5);q=t.nodes.new('ShaderNodeMath');q.operation='POWER';q.inputs[1].default_value=p;x=M('MixShader')
    e.inputs['Strength'].default_value=es;l.new(w.outputs['Facing'],q.inputs[0]);l.new(q.outputs[0],x.inputs[0]);l.new(c.outputs[0],x.inputs[1]);l.new(e.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);return m
def curves(n,paths,m):
    c=D.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=1.;c.bevel_resolution=3
    for P,R in paths:
        s=c.splines.new('POLY');s.points.add(len(P)-1)
        for a,p,r in zip(s.points,P,R):a.co=(*p,1);a.radius=max(1e-5,r)
    c.materials.append(m);o=D.objects.new(n,c);bpy.context.collection.objects.link(o);return o
def sky():
    m,t,M=B.nodemat('sky');l=t.links;o=M('OutputMaterial');e=M('Emission',Strength=1.);tc=t.nodes.new('ShaderNodeTexCoord');no=M('TexNoise',Scale=3.2,Detail=7.,Roughness=.62,Distortion=.6);mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,2.6);cr=t.nodes.new('ShaderNodeValToRGB');q=cr.color_ramp.elements;q[0].position=.30;q[0].color=(.006,.008,.030,1);q[1].position=.78;q[1].color=(.34,.25,.50,1);h=q.new(.56);h.color=(.045,.045,.15,1)
    l.new(tc.outputs['Generated'],mp.inputs[0]);l.new(mp.outputs[0],no.inputs['Vector']);l.new(no.outputs['Fac'],cr.inputs[0]);l.new(cr.outputs[0],e.inputs[0]);l.new(e.outputs[0],o.inputs[0])
    return B.mesh('sky',[(-20,20,-16),(36,1,-16),(36,1,18),(-20,20,18)],[[0,1,2,3]],[m])
def cam(X,k):u=k/(N-1);B.setcam(X,(-1.02+.10*u,-1.06+.10*u,.17-.03*u),(-.06,.0,.005),27,(0,0,0),7)
def face():
    m,t,M=B.nodemat('sf');l=t.links;o=M('OutputMaterial');a=M('AddShader');tr=M('BsdfTransparent');e=M('Emission',Color=(.45,.52,1,1),Strength=.10);l.new(tr.outputs[0],a.inputs[0]);l.new(e.outputs[0],a.inputs[1]);l.new(a.outputs[0],o.inputs[0]);return m
class S_:pass
def build():
    X=B.build();
    for i,o in enumerate(X['mem']):o.hide_render=i>0
    X['ball'].hide_render=A[0]=='magic'
    for c in X['ball'].children:c.hide_render=A[0]=='magic'
    X['pt'].hide_render=True;s=bpy.context.scene;s.cycles.transparent_max_bounces=24;s.cycles.max_bounces=3
    if A[0]=='magic':
        sky();[setattr(o,'hide_render',True) for o in D.objects if o.name.split('.')[0] in('fl','a')];X['mem'][0].location=(0,0,0);X['bl']=mat('blk',(.55,.20,1.),7.,p=5.);X['bf']=mat('bf',(.42,.12,1.),3.5,p=2.);X['gl']=mat('gl',(1.,.86,.62),14,(1.,.92,.8),1.,14);X['vi']=mat('vi',(.62,.40,1.),9,(.75,.6,1.),1.,9);X['dy']=[]
        me=X['mem'][0].data;me.materials[0]=face();me.materials[1]=(mat('se',(1.,.70,.34),3.4,(1.,.70,.34),1.,3.4));X['lay']=[]
        for d,sc in((.11,.52),):
            q=D.objects.new('lay',me);bpy.context.collection.objects.link(q);q.location=(d,0,0);X['lay'].append((q,sc))
        for c,e,p in(((1.,.80,.55),14,(-.14,-.18,.10)),((.50,.30,1.),22,(-.45,-.45,.30))):
            d=D.lights.new('k','POINT');d.color=c;d.energy=e;d.shadow_soft_size=.05;o=D.objects.new('k',d);bpy.context.collection.objects.link(o);o.location=p;X['dy'].append(o)
        X['ln']=X['dy'];X['dy']=[]
    else:
        for i,o in enumerate(X['frames']):o.hide_render=i>0
        for i,o in enumerate(X['hide']):o.hide_render=i>1
        X['frames'][0].location=(0,0,0)
        for o in X['hide'][:2]:o.location.x-=B.LX(0)
        X['mem'][0].hide_render=True
    return X
def state(X,k):
    cam(X,k);t=(k-HIT)/24
    if A[0]!='magic':
        X['ball'].location=(-.60+.30*k/(N-1),0,0);X['ball'].rotation_euler=(.5,-k*.12,.35);return
    for o in X['dy']:d=o.data;D.objects.remove(o);D.curves.remove(d)
    X['dy']=[];r=np.random.default_rng(7);a=max(0,t);g=min(1,max(0,(t+.16)/.16));g=1-(1-g)**3
    X['mem'][0].scale=(K*g+1e-4,)*3;X['mem'][0].rotation_euler=(.10*t,0,0)
    for j,(q,sc) in enumerate(X['lay']):q.scale=(K*sc*g+1e-4,)*3;q.rotation_euler=((-1)**j*.5*t,0,0)
    head=-.012 if t>=0 else -.012+t*9;xs=np.linspace(-5,head,420);ph=t*26
    wob=lambda f,s:np.sin(xs*f-ph+s)
    R=.060+.0030*wob(7,0);R*=np.clip((head-xs)/.05,.0,1)**.5 if t<0 else 1+.55*np.exp(-(head-xs)/.05)
    X['dy'].append(curves('beam',[(np.c_[xs,.006*wob(9,.4),.006*wob(11,2.)],R)],X['bl']));H=[];V=[]
    for i in range(9):
        u=r.random(6);rr=(.064+.024*u[0])*(1+.12*np.sin(xs*(8+9*u[1])+6*u[2]));an=6.28*u[3]+xs*(5+9*u[4])-ph*.5;w=(.0012+.004*u[5]**2)*(.5+.5*np.sin(xs*(6+7*u[1])-ph*.8+9*u[2])).clip(0);w=w*np.clip((head-xs)/.12,0,1)
        (H if i%3 else V).append((np.c_[xs,rr*np.cos(an),rr*np.sin(an)],w if i%3 else w*.35))
    if a>0:
        gr=1-math.exp(-a/.16)
        for i in range(96):   # 盾の表面で、黒い光がまっすぐ四方へ弾ける（外へ細くなる筋）
            u=r.random(9);an=6.283*(i+.8*u[0])/96;cyc=(a*(1.6+1.2*u[1])+u[2])%1.;L=(.10+.34*u[3]**1.4)*gr;q=np.linspace(0,1,18);s0=.045+cyc*.10;rad=s0+L*q*(.55+.45*cyc);back=-.016-(.04+.20*u[4])*q**1.8
            tw=an+.16*(u[5]-.5)*q;w=(.0035+.0125*u[7]**2)*np.clip(q/.10,.35,1)*(1-q)**.85*(1-cyc)**.35;P=np.c_[back,rad*np.cos(tw),rad*np.sin(tw)];(H if i%4 else V).append((P,w if i%4 else w*.22))
        for i in range(170):
            u=r.random(7);an=6.283*u[0];c=(a*(1.5+2*u[1])+u[2])%1.;rad=.05+c*(.25+.45*u[3]);x=-.02-.45*u[4]*c**1.5;e=np.array([math.cos(an),math.sin(an)]);d=.006+.02*u[5];z=.0007+.0013*u[6]
            G=np.array([[x,*(e*rad)],[x-d*.5*u[4],*(e*(rad+d))]]);X.setdefault('sp',[]);V.append((G,[z*(1-c),z*.2]))
        ring=np.linspace(0,6.2832,90);RG=[]
        for j in range(3):
            c=(a*1.6+j/3)%1.;q=.05+c*.19;RG.append((np.c_[np.full(90,-.004),q*np.cos(ring),q*np.sin(ring)],np.full(90,.0016*(1-c))))
        cs=[]
        for i in range(34):
            u=r.random(4);an=6.283*i/34+.1*u[0];q=np.linspace(.050,.066+.05*u[1],6);cs.append((np.c_[np.full(6,-.006),q*math.cos(an),q*math.sin(an)],np.linspace(.0026,.0003,6)))
        X['dy'].append(curves('rg',RG+cs,X['gl']))
    X['dy'].append(curves('h',H,X['bf']));X['dy'].append(curves('v',V,X['vi']));X['ln'][0].data.energy=14*(1.25 if 0<=t<.1 else 1 if t>=0 else 0);X['ln'][1].data.energy=22
if __name__=='__main__':
    X=build();s=bpy.context.scene;W=int(A[4]);s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100;s.cycles.samples=int(A[5])
    for k in range(int(A[1]),int(A[2]),int(A[3])):
        f=B.L+f'{A[6]}{k:03d}.exr'
        if os.path.exists(f):continue
        z=time.time();state(X,k);s.render.filepath=f;bpy.ops.render.render(write_still=True);print('RENDER',k,round(time.time()-z,1),flush=True)
