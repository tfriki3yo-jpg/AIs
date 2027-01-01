# ピンポン球が卵に当たって割れる写実CG(100分の1の速さ)。python egghit.py <開始> <終了> [間隔] [幅] [サンプル] [出力名の頭文字]
# 球の速さ(秒速9.5m)は計算値。割れ方・飛び散り方は演出(手で作った動き)。lab.blend は scene.py が作る
import bpy,bmesh,sys,os,time,math,numpy as np
from mathutils import Vector
import shot as Q
D=bpy.data;H=1.25;SL=100;N=84;K0=22   # K0コマ目で接触
def mat(n,col,ro,tr=0,sss=0,ior=1.35,coat=0):
    m=D.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=ro;b.inputs['Transmission Weight'].default_value=tr;b.inputs['IOR'].default_value=ior;b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.006,.003,.001);b.inputs['Coat Weight'].default_value=coat;return m
def rotv(ax,a,P):
    c,s=np.cos(a)[:,None],np.sin(a)[:,None];return P*c+np.cross(ax,P)*s+ax*(ax*P).sum(1)[:,None]*(1-c)
class S_:pass
def build():
    Q.load();X=S_();sc=bpy.context.scene;ba=D.objects['ball'];X.ball=ba
    if 'smoke' in D.objects:D.objects['smoke'].hide_render=True
    eg=[o for o in D.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='egg'][0];X.c=np.array(eg.location);em=eg.data.materials[0];eg.hide_render=True
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1);bm.verts.ensure_lookup_table();V=np.array([v.co[:] for v in bm.verts]);F=np.array([[v.index for v in f.verts] for f in bm.faces]);bm.free()
    E=V*.0215;t=V[:,2];E[:,2]*=1.30;E[:,:2]*=(1-.13*t)[:,None]
    r=np.random.default_rng(5);im=np.array([-1,-.05,.06]);im/=np.linalg.norm(im);X.im=im*[.0215,.0215,.028]
    # 大きめの殻に、すっきり割る（当たった所の近くだけ少し細かい）
    S=[]
    while len(S)<30:
        d=r.normal(0,1,3);d/=np.linalg.norm(d);a=math.acos(np.clip(d@im,-1,1))
        if r.random()<math.exp(-a/.75)+.03 and all(d@z<.93 for z in S):S.append(d)
    S=np.array(S);nz=V+.016*np.sin(V[:,[1,2,0]]*9)+.008*np.sin(V[:,[2,0,1]]*23);ctr=nz[F].mean(1);lab=np.argmax(ctr@S.T,1);sc_=S*.0215;sc_[:,2]*=1.3;far=np.linalg.norm(sc_-X.im,axis=1)>.030;lab[far[lab]]=int(np.argmax(far))
    key=(F.astype(np.int64)*200+lab[:,None]).ravel();u,inv=np.unique(key,return_inverse=True);vi=(u//200).astype(int);X.L=(u%200).astype(int);X.P=E[vi];F2=inv.reshape(-1,3)
    me=D.meshes.new('shell');me.from_pydata(X.P.tolist(),[],F2.tolist());me.polygons.foreach_set('use_smooth',[True]*len(F2));me.materials.append(em);me.materials.append(mat('inner',(.82,.74,.66),.6));o=D.objects.new('shell',me);sc.collection.objects.link(o);o.location=X.c;so=o.modifiers.new('s','SOLIDIFY');so.thickness=.00042;so.offset=-1;so.material_offset=1;X.sh=o
    X.EG=eg;em.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.25,.082,.036,1);[em.node_tree.links.remove(l) for l in list(em.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links)];X.C=np.array([X.P[X.L==k].mean(0) if (X.L==k).any() else S[k]*.0215 for k in range(len(S))]);n=X.C/np.linalg.norm(X.C,axis=1)[:,None];q=np.linalg.norm(X.C-X.im,axis=1);X.q=q
    tg=X.C-X.im;tg-=np.outer(tg@im,im);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-6;u=r.random((len(S),6));w=np.exp(-(q/.011)**2)
    X.v=np.outer(w,[.9,0,0])+tg*(1.9*np.exp(-q/.022)*(.75+.5*u[:,0]))[:,None]+n*(.9*np.exp(-q/.022)*(.7+.5*u[:,1]))[:,None]-np.outer(np.exp(-((q-.014)/.007)**2)*(.5+1.8*u[:,2]),[1,0,0])
    X.free=(np.arange(len(S))!=int(np.argmax(far)));X.v[~X.free]*=.0;X.v+=np.array([.10,0,0]);X.ax=r.normal(0,1,(len(S),3));X.ax/=np.linalg.norm(X.ax,axis=1)[:,None];X.sp=(40+110*np.exp(-q/.02))*(u[:,3]-.3);X.jit=r.normal(0,1,(len(S),3))*.00005*X.free[:,None];X.ja=r.normal(0,.02,len(S))*X.free
    # 白身と黄身
    def mb(n,m,res):
        b=D.metaballs.new(n);b.resolution=b.render_resolution=res*50;b.threshold=.12;b.materials.append(m);o=D.objects.new(n,b);sc.collection.objects.link(o);o.location=X.c;o.scale=(.02,)*3;return b   # 細かさの下限があるので50倍で作って縮める
    # 黄身はつやのある球、白身は透明なひとまとまり（小さな粒は数個だけ）
    X.w=mb('white',mat('white_',(.99,.985,.95),.03,.96,.0,ior=1.34,coat=.3),.0006);X.hw=D.objects['white']
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.0118,segments=64,ring_count=48);X.hy=bpy.context.object;bpy.ops.object.shade_smooth();X.hy.data.materials.append(mat('yolk_',(1.,.30,.006),.12,0,.35,coat=1.))
    X.wp=[]
    for i in range(0):   # 白身のしずく。黄身の前で黒い目のように見えるので、0個にした（元は16個）
        g=r.random(8);a=(i+g[0]*.6)/16*6.283;X.wp.append(dict(p=X.im*.55,v=np.array([-(.5+.6*g[1]),math.cos(a)*(1.0+.9*g[2]),math.sin(a)*(1.0+.9*g[3])+.2]),d=.0012+.0015*g[4],r=.0012+.0016*g[5]))
    L_=D.lights.new('warm','AREA');L_.size=.25;L_.energy=2.2;L_.color=(1,.86,.68);lo=D.objects.new('warm',L_);sc.collection.objects.link(lo);lo.location=X.c+np.array([-.32,-.35,.30]);lo.rotation_euler=(Vector(X.c)-lo.location).to_track_quat('-Z','Y').to_euler();return X
def state(X,k):
    t=(k-K0)/24/SL;v0=9.5;xc=X.c[0]-.0415;tau=.0009
    bx=xc+v0*t if t<0 else xc+v0*tau*(1-math.exp(-t/tau))-1.9*max(0,t-.0012);X.ball.location=(bx,-.0012,X.c[2]+.0012+(.10*t if t>0 else 0));X.ball.rotation_euler=(0,t*60,0)
    P=X.P.copy();X.EG.hide_render=t>0;X.sh.hide_render=X.hw.hide_render=X.hy.hide_render=t<=0
    if t>0:
        ag=np.maximum(0,t-X.q/70);td=.013;d=X.v*(td*(1-np.exp(-ag/td)))[:,None];d[:,2]-=4.9*ag**2*X.free;on=(ag>0)*1.
        jit=X.jit*on[:,None]*(1+.6*np.minimum(ag/.004,1))[:,None];an=np.where(X.free,X.sp*.010*(1-np.exp(-ag/.010)),X.ja*on)
        c=X.C[X.L];P=rotv(X.ax[X.L],an[X.L],P-c)*np.where((on>0)&X.free,.985,1.)[X.L][:,None]+c+d[X.L]+jit[X.L]
    X.sh.data.vertices.foreach_set('co',P.ravel());X.sh.data.update()
    def el(b,p,r,st=2.):
        e=b.elements.new();e.co=[float(z)*50 for z in p];e.radius=r*1.45*50;e.stiffness=st
    b=X.w
    while len(b.elements):b.elements.remove(b.elements[0])
    a=max(0,t);out=1-math.exp(-max(0,a-.0015)/.016);fz=-4.9*max(0,a-.003)**2
    for p,r,g in(((.003,0,-.002),.0140,.25),((-.002,.004,.006),.0105,.6),((-.003,-.004,-.007),.0110,.7),((-.007,0,-.002),.0095,1.)):el(X.w,(p[0]-.020*g*out,p[1]*(1+.8*out),p[2]*(1+.5*out)+fz*g-.004*g*out),r)
    s=1+.05*math.sin(a*420)*math.exp(-a/.02);X.hy.location=(X.c[0]-.001-.016*out,-.002-.003*out,X.c[2]+.0005+fz*.8);X.hy.scale=(1/s,s,s)
    if t>0:
        for q in X.wp:
            g=t-q['d']
            if g<=0:continue
            td=.016;d=q['v']*td*(1-math.exp(-g/td));p=q['p']+d;p[2]-=4.9*g*g;el(X.w,p,q['r']*min(1,g/.0008+.2))
            for m in(.55,.78):
                z=q['p']+d*m;z[2]-=4.9*g*g*m;el(X.w,z,q['r']*(.75 if m>.6 else .9)*max(.35,1-g*18))
    u=k/(N-1);c=X.c;Q.cam((c[0]-.095+.02*u,-.255+.03*u,c[2]+.042-.008*u),(c[0]-.030+.008*u,0,c[2]+.002),42,5.6,(c[0]-.015,-.008,c[2]))
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);st=int(sys.argv[3]) if len(sys.argv)>3 else 1;W=int(sys.argv[4]) if len(sys.argv)>4 else 960;sp=int(sys.argv[5]) if len(sys.argv)>5 else 10;out=sys.argv[6] if len(sys.argv)>6 else 'bar2/H'
    X=build();s=bpy.context.scene;s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100;s.cycles.samples=sp;s.cycles.adaptive_threshold=.06;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=8
    s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16'
    for k in range(a,min(b,N),st):
        f=Q.L+f'{out}{k:03d}.exr'
        if os.path.exists(f):continue
        z=time.time();state(X,k);s.render.filepath=f;bpy.ops.render.render(write_still=True);print('RENDER',k,round(time.time()-z,1),flush=True)
