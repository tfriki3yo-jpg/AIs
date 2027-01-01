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
def cam(X,k):u=k/(N-1);B.setcam(X,(-.62+.08*u,-1.36+.12*u,.14-.02*u),(.10,.0,.0),27,(.15,0,0),9)
def face():
    m,t,M=B.nodemat('sf');l=t.links;o=M('OutputMaterial');a=M('AddShader');tr=M('BsdfTransparent');e=M('Emission',Color=(.45,.52,1,1),Strength=.10);l.new(tr.outputs[0],a.inputs[0]);l.new(e.outputs[0],a.inputs[1]);l.new(a.outputs[0],o.inputs[0]);return m
class S_:pass
def hero():
    # 盾の後ろで、手を前に出して守る人（自作の、ほかの場面の「俺」と同じ髪型と白衣）
    sk=B.pbr('sk',(.72,.42,.26),.55);ha=B.pbr('ha',(.022,.014,.012),.5);co=B.pbr('co',(.80,.82,.86),.7);pa=B.pbr('pa',(.05,.10,.26),.7);ey=B.pbr('ey',(.01,.01,.012),.25,0,.6);ob=[]
    def sp(c,s,m):bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=40,ring_count=24,location=c);o=bpy.context.object;o.scale=s;bpy.ops.object.shade_smooth();o.data.materials.append(m);ob.append(o);return o
    def cap(a,b,r0,r1,m):
        a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r0,radius2=r1,depth=(b-a).length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();bpy.ops.object.shade_smooth();o.data.materials.append(m);ob.append(o);return o
    sp((0,0,.13),(.115,.115,.118),sk);sp((.012,0,.155),(.119,.121,.108),ha)
    for k in range(15):
        an=k*2.399;q=.25+.75*(k/15)**.5;d=Vector((.35+math.cos(an)*q*.8,math.sin(an)*q*.9,1.15-q*.55)).normalized();c=Vector((.012,0,.155));cap(c+d*.085,c+d*.168,.034,.001,ha)
    for y in(-.045,.045):sp((-.104,y,.128),(.010,.014,.022),ey);cap((-.110,y-.020,.162+(.008 if y<0 else -.006)),(-.110,y+.020,.162+(-.006 if y<0 else .008)),.005,.005,ha)
    sp((-.110,0,.085),(.008,.020,.010),B.pbr('mo',(.16,.02,.02),.5))
    cap((.015,0,-.24),(0,0,.045),.118,.070,co);sp((0,0,.02),(.072,.088,.05),co)
    for y in(-1,1):cap((0,y*.072,.0),(-.115,y*.085,.035),.032,.029,co);cap((-.11,y*.085,.034),(-.205,y*.062,.075),.030,.026,co);sp((-.222,y*.060,.083),(.026,.026,.030),sk);cap((.02,y*.045,-.24),(.05,y*.060,-.42),.045,.040,pa)
    e=D.objects.new('hero',None);bpy.context.collection.objects.link(e)
    for o in ob:o.parent=e
    e.location=(.46,.02,-.06);e.scale=(1.02,)*3
    for c,en,p,z in(((1.,.72,.42),2.4,(.06,-.10,.06),.06),((.55,.50,1.),4.5,(.75,-.75,.55),.3),((.6,.5,1.),5.,(1.1,.5,.5),.2)):
        d=D.lights.new('hl','POINT');d.color=c;d.energy=en;d.shadow_soft_size=z;o=D.objects.new('hl',d);bpy.context.collection.objects.link(o);o.location=p
def smoke(n,col,es,al,sc,black=0.):
    # 渦をまく煙: ねじった座標のノイズで、濃い所と薄い所を作る。a=ふちの薄さ
    m,t,M=B.nodemat(n);l=t.links;o=M('OutputMaterial');at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='q';fd=t.nodes.new('ShaderNodeAttribute');fd.attribute_name='a';no=M('TexNoise',Scale=sc,Detail=6.,Roughness=.66,Distortion=.9);cr=t.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.44;e[0].color=(0,0,0,1);e[1].position=.74;e[1].color=(1,1,1,1)
    def mth(op,a,b):q=t.nodes.new('ShaderNodeMath');q.operation=op;[l.new(v,q.inputs[i]) if not isinstance(v,(int,float)) else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b))];return q.outputs[0]
    w=M('LayerWeight',Blend=.5);f=mth('POWER',mth('SUBTRACT',1.,w.outputs['Facing']),1.3);l.new(at.outputs['Vector'],no.inputs['Vector']);l.new(no.outputs['Fac'],cr.inputs[0]);k=mth('MULTIPLY',mth('MULTIPLY',cr.outputs[0] if sc>0 else 1.,fd.outputs['Fac']),al)
    if sc>0:k=mth('MULTIPLY',k,f)
    em=M('Emission',Color=(*col,1),Strength=es);tr=M('BsdfTransparent');mx=M('MixShader');l.new(k,mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0]);return m
def sheet(n,P,Q,A_,m):
    h,w=P.shape[:2];F=[[i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j] for i in range(h-1) for j in range(w-1)];o=B.mesh(n,P.reshape(-1,3),F,[m],smooth=True);a=o.data.attributes.new('q','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',Q.reshape(-1,3).astype(np.float32).ravel());a=o.data.attributes.new('a','FLOAT','POINT');a.data.foreach_set('value',A_.astype(np.float32).ravel());return o
def build():
    X=B.build();
    for i,o in enumerate(X['mem']):o.hide_render=i>0
    X['ball'].hide_render=A[0]=='magic'
    for c in X['ball'].children:c.hide_render=A[0]=='magic'
    X['pt'].hide_render=True;s=bpy.context.scene;s.cycles.transparent_max_bounces=40;s.cycles.max_bounces=3
    if A[0]=='magic':
        sky();[setattr(o,'hide_render',True) for o in D.objects if o.name.split('.')[0] in('fl','a')];X['mem'][0].location=(0,0,0);X['bl']=mat('blk',(.50,.16,1.),9.,p=7.);X['bf']=mat('bf',(.34,.08,1.),1.6,p=3.);X['gl']=mat('gl',(1.,.86,.62),14,(1.,.92,.8),1.,14);X['vi']=mat('vi',(.55,.28,1.),3.4,(.60,.36,1.),1.,3.4);X['dy']=[];X['fl']=smoke('fl',(1.,.62,.30),7.,.75,0.);X['s1']=smoke('s1',(.22,.06,.85),1.25,.34,2.6);X['s2']=smoke('s2',(.002,.001,.006),1.,2.6,2.2);X['s3']=smoke('s3',(.50,.26,1.),1.5,.55,3.4)
        me=X['mem'][0].data;me.materials[0]=face();me.materials[1]=(mat('se',(1.,.70,.34),3.4,(1.,.70,.34),1.,3.4));X['lay']=[]
        hero()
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
    for o in X['dy']:d=o.data;D.objects.remove(o);(D.meshes if isinstance(d,bpy.types.Mesh) else D.curves).remove(d)
    X['dy']=[];r=np.random.default_rng(7);a=max(0,t);g=min(1,max(0,(t+.16)/.16));g=1-(1-g)**3
    X['mem'][0].scale=(K*g+1e-4,)*3;X['mem'][0].rotation_euler=(.10*t,0,0)
    for j,(q,sc) in enumerate(X['lay']):q.scale=(K*sc*g+1e-4,)*3;q.rotation_euler=((-1)**j*.5*t,0,0)
    head=-.012 if t>=0 else max(-4.9,-.012+t*9);xs=np.linspace(-5,head,420);ph=t*26
    wob=lambda f,s:np.sin(xs*f-ph+s)
    R=.060+.0030*wob(7,0);R*=np.clip((head-xs)/.05,.0,1)**.5 if t<0 else 1+.55*np.exp(-(head-xs)/.05)
    X['dy'].append(curves('beam',[(np.c_[xs,.006*wob(9,.4),.006*wob(11,2.)],R)],X['bl']));H=[];V=[]
    for i in range(64):
        u=r.random(6);rr=(.062+.085*u[0]**1.6)*(1+.16*np.sin(xs*(8+9*u[1])+6*u[2]));an=6.28*u[3]+xs*(5+9*u[4])-ph*.5;w=(.0004+.0013*u[5]**2)*(.5+.5*np.sin(xs*(6+7*u[1])-ph*.8+9*u[2])).clip(0);w=w*np.clip((head-xs)/.12,0,1)
        H.append((np.c_[xs,rr*np.cos(an),rr*np.sin(an)],w*.8))   # 白い糸は髪の毛に見えるので使わない。暗い紫だけ
    th=np.linspace(0,6.2832,49);xx=np.linspace(-2.4,head,150)
    for j,(R0,m,tw) in enumerate(((.072,'s2',7.),(.092,'s2',5.5),(.112,'s1',4.6),(.122,'s3',4.2),(.134,'s2',4.0),(.158,'s1',3.4),(.180,'s2',3.0))):   # 光線をとりまく、渦の煙
        rr=R0*(1+.16*np.sin(xx*7-ph*.5+j))[:,None]*(1+.10*np.sin(th*3+xx[:,None]*9+j))*(1+.35*np.exp(-(head-xx)/.10))[:,None];an=th[None,:]+xx[:,None]*tw-ph*(.55-.05*j)
        P=np.stack([np.repeat(xx[:,None],49,1),rr*np.cos(an),rr*np.sin(an)],-1);Q=np.stack([np.repeat(xx[:,None]*1.1,49,1)-ph*.045+j*3.1,np.cos(th)[None,:]*.9+0*xx[:,None],np.sin(th)[None,:]*.9+0*xx[:,None]],-1)
        X['dy'].append(sheet('sm',P,Q,np.repeat(np.clip((head-xx)/.06,0,1)[:,None],49,1),X[m]))
    if a>0:
        g2=1-math.exp(-a/.13);qq=np.linspace(0,1,40);tt=np.linspace(0,6.2832,121)
        for j,(L,bk,m) in enumerate(((.34,.05,'s3'),(.38,.20,'s2'),(.40,.32,'s1'),(.43,.45,'s2'),(.46,.6,'s1'))):   # 盾に当たって、四方へ広がる煙
            s_=qq*g2;rad=(.045+(L+.06)*(1-np.exp(-3.2*s_))/.96)[:,None]*(1+.07*np.sin(tt*5+j*2+ph*.1)+.05*np.sin(tt*11-j));bx=(-.030+.006*j+(.55+1.5*bk)*np.clip(s_-.34,0,1)**1.35)[:,None]*(1+.08*np.sin(tt*4+j));an=tt[None,:]+(.5*qq-ph*.02*(1+j*.2))[:,None]
            P=np.stack([np.broadcast_to(bx,rad.shape),rad*np.cos(an),rad*np.sin(an)],-1);Q=np.stack([(qq*1.3-a*1.5)[:,None]+0*tt+j*5.3,np.cos(tt)[None,:]*2.3+0*qq[:,None],np.sin(tt)[None,:]*2.3+0*qq[:,None]],-1)
            X['dy'].append(sheet('sp',P,Q,np.repeat((np.clip(qq/.08,0,1)*(1-qq)**.8*np.where(qq>.45,.60,1.))[:,None],121,1),X[m]))
        q0=np.linspace(0,1,14);rad=(.030+.17*q0*min(1,a/.08))[:,None]+0*tt;P=np.stack([0*rad-.020-.02*q0[:,None],rad*np.cos(tt),rad*np.sin(tt)],-1);X['dy'].append(sheet('fl',P,P*3,np.repeat(((1-q0)**2.4*(1.25 if a<.1 else .85+.12*math.sin(a*60)))[:,None],121,1),X['fl']))
        gr=1-math.exp(-a/.16)
        for i in range(70):   # 盾の表面で、黒い光がまっすぐ四方へ弾ける（外へ細くなる筋）
            u=r.random(9);an=6.283*(i+.8*u[0])/70;cyc=(a*(1.6+1.2*u[1])+u[2])%1.;L=(.10+.34*u[3]**1.4)*gr;q=np.linspace(0,1,18);s0=.045+cyc*.10;rad=s0+L*q*(.55+.45*cyc);rad=np.minimum(rad,.36+.05*q);back=-.020+(.10+.55*u[4])*np.clip(q-.35,0,1)**1.3
            tw=an+.16*(u[5]-.5)*q;w=(.0012+.0042*u[7]**2)*np.clip(q/.10,.35,1)*(1-q)**.85*(1-cyc)**.35;P=np.c_[back,rad*np.cos(tw),rad*np.sin(tw)];(H if i%4 else V).append((P,w if i%4 else w*.22))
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
        z=time.time();import OpenEXR;ac=0;SB=int(os.environ.get('SB','4'))
        for j in range(SB):
            g=f[:-4]+f'_{j}.tmp.exr';state(X,k+(j+.5)/SB-.5);s.render.filepath=g;bpy.ops.render.render(write_still=True);c=OpenEXR.File(g,separate_channels=True).parts[0].channels;ac=ac+np.stack([c[q].pixels for q in 'RGB']).astype(np.float32).clip(0,60)/SB;os.remove(g)
        OpenEXR.File(dict(type=OpenEXR.scanlineimage),{q:ac[i].copy() for i,q in enumerate('RGB')}).write(f);print('RENDER',k,round(time.time()-z,1),flush=True)
