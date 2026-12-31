import bpy,math,random,numpy as np,sys,os
from mathutils import Vector
sys.path.insert(0,'/tmp/claude-0/s/109520994677/scratchpad/lab')
from traj import traj
H=1.25            # 球の高さ(床から)
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;D=bpy.data
def mat(name,col,rough=.5,metal=0,noise=None,bump=0,scale=6,dirt=None,streak=False,trans=0,ior=1.45,emit=0,coat=0,obj=True):
    m=D.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=ior;b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    if noise:
        g=n.new('ShaderNodeNewGeometry');mp=n.new('ShaderNodeMapping');l.new(g.outputs['Position'],mp.inputs[0])
        if streak:mp.inputs['Scale'].default_value=(1,1,.08)
        a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=10;a.inputs['Roughness'].default_value=.62;l.new(mp.outputs[0],a.inputs[0])
        a2=n.new('ShaderNodeTexNoise');a2.inputs['Scale'].default_value=scale*.13;a2.inputs['Detail'].default_value=6;l.new(g.outputs['Position'],a2.inputs[0])
        mx=n.new('ShaderNodeMath');mx.operation='MULTIPLY';l.new(a.outputs[0],mx.inputs[0]);l.new(a2.outputs[0],mx.inputs[1])
        r=n.new('ShaderNodeValToRGB');l.new(mx.outputs[0],r.inputs[0]);r.color_ramp.elements[0].position=.16;r.color_ramp.elements[1].position=.36
        r.color_ramp.elements[0].color=(*[c*(1-noise) for c in col],1);r.color_ramp.elements[1].color=(*[min(1,c*(1+noise*.6)) for c in col],1)
        l.new(r.outputs[0],b.inputs['Base Color'])
        rr=n.new('ShaderNodeMapRange');rr.inputs['From Min'].default_value=.15;rr.inputs['From Max'].default_value=.4;q=.35 if metal else 1;rr.inputs['To Min'].default_value=max(.03,rough-.16*q);rr.inputs['To Max'].default_value=min(1,rough+.2*q);l.new(mx.outputs[0],rr.inputs[0]);l.new(rr.outputs[0],b.inputs['Roughness'])
    if bump:
        g=n.new('ShaderNodeNewGeometry');a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=scale*9;a.inputs['Detail'].default_value=8;l.new(g.outputs['Position'],a.inputs[0])
        bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.006;l.new(a.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def scratched(name,col,rough,metal=1):
    m=mat(name,col,rough,metal,noise=.05,scale=5);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    g=n.new('ShaderNodeNewGeometry');mp=n.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(.3,.2,.5);mp.inputs['Scale'].default_value=(300,9,40);l.new(g.outputs['Position'],mp.inputs[0])
    a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=1;a.inputs['Detail'].default_value=3;l.new(mp.outputs[0],a.inputs[0])
    bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.12;bp.inputs['Distance'].default_value=.001;l.new(a.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal']);return m
conc=mat('conc',(.30,.295,.285),.82,noise=.5,bump=.5,scale=1.7,streak=True)
floor=mat('floor',(.17,.175,.18),.30,noise=.45,bump=.12,scale=1.3)
steel=scratched('steel',(.50,.51,.53),.30);dark=scratched('dark',(.05,.052,.056),.42);alu=scratched('alu',(.72,.73,.75),.24)
paint=mat('paint',(.055,.085,.11),.45,noise=.4,bump=.1,scale=3);yellow=mat('yellow',(.62,.36,.02),.5,noise=.4,scale=5)
rubber=mat('rubber',(.012,.012,.013),.6);black=mat('black',(.006,.006,.007),.35)
ballm=mat('ball',(.86,.85,.82),.38,noise=.03,scale=60,bump=.02);ballm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.25;ballm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.004,.003,.002)
eggm=mat('egg',(.62,.36,.22),.48,noise=.12,bump=.10,scale=70);eggm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.2;eggm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.004,.002,.001)
glass=mat('glass',(.9,.96,.95),.02,trans=1,ior=1.5)
def add(o,m,bev=0):
    o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2;b.limit_method='ANGLE'
    return o
def box(c,s,m,bev=.004,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False);return add(o,m,bev)
def cyl(a,b,r,m,v=32,bev=0,smooth=True):
    a=Vector(a);b=Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2,vertices=v,rotation=d.to_track_quat('Z','Y').to_euler());o=bpy.context.object
    if smooth:bpy.ops.object.shade_auto_smooth()
    return add(o,m,bev)
def cable(pts,r,m):
    c=D.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;s=c.splines.new('NURBS');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_endpoint_u=True;o=D.objects.new('c',c);sc.collection.objects.link(o);c.materials.append(m)
def inst(o,locs,rot=None):
    for p in locs:
        q=o.copy();q.location=p
        if rot:q.rotation_euler=rot
        sc.collection.objects.link(q)
# ---- 建物 (x -26..14, y -11..13, 高さ12m)
X0,X1,Y0,Y1,ZT=-26,12,-10,12,12
box(((X0+X1)/2,(Y0+Y1)/2,-.1),(X1-X0,Y1-Y0,.2),floor,0)
pw=3.0
def wall(ax,pos,a0,a1,th=.3):
    # 目地のあるコンクリートパネルと、型枠の穴
    n=int(round((a1-a0)/pw));w=(a1-a0)/n
    for i in range(n):
        for k in range(4):
            c=a0+(i+.5)*w;z=(k+.5)*3
            o=random.uniform(-.006,.006)
            if ax=='y':box((c,pos+o,z),(w-.03,th,2.97),conc,.012)
            else:box((pos+o,c,z),(th,w-.03,2.97),conc,.012)
            for u in(-.9,.9):
                for v in(-.9,.9):
                    if ax=='y':s=1 if pos<0 else -1;hole((c+u,pos+o+s*(th/2+.001),z+v),(math.pi/2,0,0))
                    else:hole((pos+o+th/2+.001,c+u,z+v),(0,math.pi/2,0))
bpy.ops.mesh.primitive_cylinder_add(radius=.035,depth=.006,vertices=20);HO=add(bpy.context.object,rubber);HO.location=(0,0,-5)
def hole(p,r):
    q=HO.copy();q.location=p;q.rotation_euler=r;sc.collection.objects.link(q)
wall('y',Y0,X0,X1);wall('y',Y1,X0,X1);wall('x',X0,Y0,Y1)
box(((X0+X1)/2,Y0-.3,6),(X1-X0,.1,12),rubber,0);box(((X0+X1)/2,Y1+.3,6),(X1-X0,.1,12),rubber,0)
box(((X0+X1)/2,(Y0+Y1)/2,ZT+.6),(X1-X0,Y1-Y0,.1),dark,0)
# 柱と屋根の骨組み
for x in np.arange(X0+2,X1,6):
    for y in(Y0+.35,Y1-.35):
        box((x,y,5.6),(.36,.03,11.2),paint,.003);[box((x+s*.18,y,5.6),(.03,.36,11.2),paint,.003) for s in(-1,1)]
        box((x,y,.02),(.6,.6,.04),steel,.004)
    for z in(10.2,11.4):box((x,(Y0+Y1)/2,z),(.16,Y1-Y0,.16),paint,.004)
    ys=np.linspace(Y0+.3,Y1-.3,17)
    for i in range(16):
        a,b=(10.2,11.4) if i%2 else (11.4,10.2);cyl((x,ys[i],a),(x,ys[i+1],b),.045,paint,8)
# 天井クレーン
for y in(Y0+.9,Y1-.9):box(((X0+X1)/2,y,8.6),(X1-X0,.3,.45),yellow,.01)
for x in(-13.2,-12.2):box((x,(Y0+Y1)/2,9.0),(.35,Y1-Y0-1.6,.6),yellow,.01)
box((-12.7,-1.5,8.95),(1.2,1.1,.6),dark,.03);cyl((-12.7,-1.5,8.6),(-12.7,-1.5,5.6),.018,steel,8);box((-12.7,-1.5,5.4),(.25,.18,.45),yellow,.03)
# 照明: 天井の長い面光源と、側面の高窓
def area(loc,size,power,col,rot):
    l=D.lights.new('a','AREA');l.shape='RECTANGLE';l.size,l.size_y=size;l.energy=power;l.color=col;o=D.objects.new('a',l);o.location=loc;o.rotation_euler=rot;sc.collection.objects.link(o);return o
for x in(-21,-15,-9,-3,3):
    for y in(-4.2,1,6.2):
        area((x+3,y,9.9),(2.6,.32),70,(.86,.94,1),(0,0,0));box((x+3,y,10.0),(2.7,.42,.12),dark,.01)
lamp=mat('lamp',(.8,.92,1),emit=6)
for x in np.arange(X0+3.5,X1-3,6):
    box((x+1.5,Y1-.16,8.1),(4.2,.04,1.7),lamp,0)
    for k in range(5):box((x-.6+k*1.05,Y1-.2,8.1),(.06,.08,1.8),dark,.003)
    area((x+1.5,Y1-.4,8.1),(4.2,1.6),330,(.80,.91,1),(math.radians(-68),0,0))
# 装置まわりの灯り(暖色の逆光と、寒色の補助)
key=area((-2.6,2.6,3.2),(1.1,1.1),120,(1,.80,.58),(0,0,0));fill=area((1.6,-2.8,2.9),(1.3,.7),26,(.72,.86,1),(0,0,0));rim=area((-1.4,-1.7,2.7),(.9,.3),55,(.85,.93,1),(0,0,0))
for o in(key,fill,rim):o.rotation_euler=(Vector((.35,.05,H))-o.location).to_track_quat('-Z','Y').to_euler()
# 奥の設備: 大型タンク、配管、制御盤、手すり
for i,(x,y) in enumerate([(-20,-6.2),(-15.5,-6.4),(-20,8.4)]):
    cyl((x,y,.6),(x,y,5.4),1.5,steel,64,.02)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5,location=(x,y,5.4),segments=64,ring_count=32);o=bpy.context.object;o.scale=(1,1,.42);bpy.ops.object.shade_smooth();add(o,steel)
    for z in(1.2,2.8,4.6):cyl((x,y,z),(x,y,z+.09),1.535,dark,64)
    for a in range(4):cyl((x+1.2*math.cos(a*1.57+.7),y+1.2*math.sin(a*1.57+.7),0),(x+1.2*math.cos(a*1.57+.7),y+1.2*math.sin(a*1.57+.7),.9),.1,dark,12)
    cyl((x,y,6),(x,y,7.4),.16,alu,24);cyl((x,y,7.4),(x,Y0+.6 if y<0 else Y1-.6,7.4),.16,alu,24)
for k,z in enumerate((3.1,3.5,6.6,7.0)):cyl((X0+.5,Y0+.5+.1*k,z),(X1,Y0+.5+.1*k,z),(.11,.07,.14,.05)[k],(alu,yellow,steel,alu)[k],24)
for x in np.arange(-9,2,1.05):
    box((x,Y0+.75,1.05),(.98,.7,2.1),paint,.012)
    for k in range(3):box((x+.12*k-.2,Y0+1.105,1.7),(.05,.02,.05),mat('led%d'%k,[(.1,1,.3),(1,.5,.05),(.1,.5,1)][k],emit=5),.004)
    box((x+.32,Y0+1.11,1.05),(.03,.03,.25),steel,.004)
for y in(-3.4,):
    for x in np.arange(-24,-6,1.8):cyl((x,y,0),(x,y,1.1),.024,yellow,12)
    for z in(.55,1.1):cyl((-24,y,z),(-7.8,y,z),.022,yellow,12)
# 床の線
for y in(-1.75,1.95):box((-6,y,.002),(28,.09,.003),yellow,0)
for x in np.arange(-24,10,4):box((x,1,.001),(.012,21,.003),rubber,0)
# ---- 実験台(定盤)
box((.25,.15,H-.44),(1.9,1.30,.10),dark,.008)
for a in(-.62,1.12):
    for b in(-.42,.72):cyl((a,b,.03),(a,b,H-.49),.055,alu,40);cyl((a,b,0),(a,b,.03),.11,dark,40)
bpy.ops.mesh.primitive_cylinder_add(radius=.0045,depth=.002,vertices=12,location=(0,0,-6));sh=add(bpy.context.object,black)
for a in np.arange(-.66,1.18,.05):
    for b in np.arange(-.46,.79,.05):
        q=sh.copy();q.location=(a,b,H-.3895);sc.collection.objects.link(q)
# ---- 送風口: 六角の整流格子(風洞で実際に使う部品)
yN=-.25;zc=H-.02
box((.25,yN-.262,zc+.196),(.622,.52,.022),alu,.003);box((.25,yN-.262,zc-.196),(.622,.52,.022),alu,.003)
for x in(-.050,.550):box((x,yN-.262,zc),(.022,.52,.41),alu,.003)
for x in np.linspace(-.045,.545,7):
    for z in(-.185,.185):cyl((x,yN-.012,zc+z*1.058),(x,yN-.012,zc+z*1.14),.005,steel,6)
for x in(-.045,.545):
    for z in np.linspace(-.17,.17,5):cyl((.25+(x-.25)*1.03,yN-.03,zc+z),(.25+(x-.25)*1.052,yN-.03,zc+z),.006,steel,6)
box((.25,yN-.62,zc),(.66,.16,.44),paint,.01);cyl((.25,yN-.7,zc),(.25,yN-1.5,zc),.19,alu,48)
for k in range(14):
    bpy.ops.mesh.primitive_torus_add(major_radius=.193,minor_radius=.007,location=(.25,yN-.72-k*.055,zc),rotation=(math.pi/2,0,0),major_segments=48,minor_segments=8);add(bpy.context.object,dark)
box((.25,yN-1.9,.8),(1.1,.9,1.6),paint,.02);box((.25,yN-.35,(zc-.2+H-.39)/2),(.30,.20,zc-.2-H+.39),dark,.004)
import bmesh
bm=bmesh.new();r=.0135;dx=r*math.sqrt(3);dz=r*1.5;wi=.93
row=0;z=-.17
while z<.18:
    x=-.03+(dx/2 if row%2 else 0)
    while x<.535:
        o=[];i=[]
        for a in range(6):
            t=math.pi/6+a*math.pi/3
            for R,L in((r,o),(r*wi,i)):L.append([bm.verts.new((x+R*math.cos(t),yy,zc+z+R*math.sin(t))) for yy in(yN-.004,yN-.06)])
        for a in range(6):
            b=(a+1)%6;bm.faces.new((o[a][0],o[b][0],i[b][0],i[a][0]));bm.faces.new((i[a][0],i[b][0],i[b][1],i[a][1]))
        x+=dx
    z+=dz;row+=1
me=D.meshes.new('hex');bm.to_mesh(me);hx=D.objects.new('hex',me);sc.collection.objects.link(hx);me.materials.append(alu)
box((.25,yN-.2,zc),(.58,.01,.36),black,0)
# 煙の細い管
for x in np.linspace(.025,.475,16):cyl((x,yN-.05,zc-.165),(x,yN-.05,zc+.165),.0016,steel,8)
# ---- 発射筒
xL=-.45
cyl((xL-.62,0,H),(xL,0,H),.031,steel,64);cyl((xL-.004,0,H),(xL+.002,0,H),.0225,black,48)
for k in(-.05,-.32,-.55):cyl((xL+k-.02,0,H),(xL+k+.02,0,H),.043,dark,48,.003)
box((xL-.32,0,(H-.39+H-.03)/2),(.10,.06,.36),alu,.006);box((xL-.32,0,H-.385),(.2,.16,.02),dark,.004)
box((xL-.05,0,(H-.39+H-.04)/2),(.03,.05,.35),alu,.004)
cable([(xL-.6,0,H),(xL-.75,0,H),(xL-.85,.05,H-.2),(xL-.7,.3,H-.6),(xL-.5,.5,.3),(xL-.9,1,.02),(xL-3,1.4,.02)],.012,rubber)
# ---- 守るもの: 卵
base=traj(0);zE=float(np.interp(1.0,base[:,1],base[:,3]));xE=1.0
bpy.ops.mesh.primitive_uv_sphere_add(radius=.0215,segments=96,ring_count=64,location=(0,0,0));egg=bpy.context.object
for v in egg.data.vertices:
    t=v.co.z/.0215;v.co.z*=1.30;f=1-.13*t;v.co.x*=f;v.co.y*=f
bpy.ops.object.shade_smooth();add(egg,eggm);egg.location=(xE,0,H+zE)
cyl((xE,0,H-.39),(xE,0,H+zE-.034),.007,steel,32);cyl((xE,0,H-.39),(xE,0,H-.375),.04,alu,48,.003)
bpy.ops.mesh.primitive_torus_add(major_radius=.0135,minor_radius=.0022,location=(xE,0,H+zE-.0225),major_segments=64,minor_segments=16);bpy.ops.object.shade_smooth();add(bpy.context.object,steel);cyl((xE,0,H+zE-.036),(xE,0,H+zE-.024),.010,steel,40)
# ---- 高速度カメラと三脚
def hscam(p,aim,s=1):
    p=Vector(p);q=(Vector(aim)-p).to_track_quat('-Z','Y');E=D.objects.new('e',None);sc.collection.objects.link(E);E.location=p;E.rotation_euler=q.to_euler()
    L=[box((0,0,.08),(.13,.13,.22),black,.008),cyl((0,0,-.03),(0,0,-.17),.042,black,48,.003),cyl((0,0,-.165),(0,0,-.171),.035,glass,48),box((0,.09,.08),(.03,.05,.16),dark,.006),cyl((0,0,-.09),(0,0,-.12),.046,rubber,48)]
    for o in L:o.parent=E
    for a in range(3):
        t=a*2.094+.4;cyl((p.x,p.y,p.z-.1),(p.x+.5*math.cos(t),p.y+.5*math.sin(t),0),.014,dark,16)
    cyl((p.x,p.y,p.z-.35),(p.x,p.y,p.z-.06),.02,alu,24)
hscam((-1.5,1.6,1.45),(.3,.1,H));hscam((-2.3,-1.5,1.6),(.3,0,H))
# 計測ラックと画面
box((-3.2,3.0,.75),(.7,.8,1.5),paint,.012);scr=mat('scr',(.08,.35,.55),emit=1.2);box((-2.84,3.0,1.15),(.012,.6,.36),scr,.002)
for k in range(5):cable([(-2.9,2.8+.05*k,.3),(-2.4,2.5,.02),(-1.6+.2*k,2.2-.1*k,.015),(-.6,1.7-.12*k,.015),(.1+.1*k,1.0,.02),(.2+.1*k,.8,.5)],.008,rubber)

# ---- 細かい部品(継ぎ目、通気口、取っ手、工具箱、木箱、消火器など)
white=mat('white',(.6,.6,.58),.5,noise=.2,scale=20);red=mat('red',(.45,.02,.015),.35,noise=.2,scale=8);wood=mat('wood',(.30,.19,.10),.75,noise=.45,bump=.3,scale=7,streak=True)
bx,by=.25,yN-1.9      # 送風機
for z in(.42,1.18):box((bx+.551,by,z),(.006,.86,.012),rubber,0);box((bx,by+.451,z),(1.06,.006,.012),rubber,0)
for k in range(11):box((bx+.553,by,.10+k*.026),(.012,.62,.010),dark,.002,(0,.5,0))
for a in(-.40,.40):
    for z in(.06,.36,.48,1.12,1.24,1.54):cyl((bx+.548,by+a,z),(bx+.557,by+a,z),.010,steel,12)
box((bx+.556,by+.18,.82),(.012,.30,.42),dark,.004);box((bx+.564,by+.18,.93),(.006,.20,.10),mat('lcd',(.03,.30,.16),emit=.6),.002)
for k in range(3):cyl((bx+.56,by+.10+.08*k,.74),(bx+.585,by+.10+.08*k,.74),.018,(red,yellow,black)[k],24,.002)
cyl((bx+.56,by-.22,.88),(bx+.575,by-.22,.88),.085,white,40,.003);cyl((bx+.575,by-.22,.88),(bx+.577,by-.22,.88),.076,mat('dial',(.75,.75,.7),.4),40);box((bx+.579,by-.20,.90),(.002,.07,.006),red,0,(.7,0,0))
box((bx,by,1.63),(1.16,.96,.05),dark,.008);box((bx,by,.04),(1.18,.98,.08),dark,.008)
rx,ry=-3.2,3.0        # 計測ラック
for z in(.32,.60,.88):box((rx+.352,ry,z),(.012,.70,.235),dark,.004)
for z in(.32,.60,.88):
    for a in(-.31,.31):box((rx+.372,ry+a,z),(.03,.014,.14),alu,.003)
    for k in range(6):cyl((rx+.355,ry-.2+.07*k,z+.04),(rx+.372,ry-.2+.07*k,z+.04),.013,(alu,black)[k%2],20,.002)
    box((rx+.36,ry+.23,z),(.004,.08,.03),mat('l%d'%int(z*100),(.05,.8,.35),emit=.9),0)
cg=mat('trace',(.75,1,.9),emit=3);tq=mat('grid',(.10,.30,.36),emit=.8);sb=mat('scrbg',(.004,.02,.03),.2,emit=.6)
for o in list(D.objects):
    if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='scr':o.data.materials[0]=sb
for k in range(7):box((rx+.3675,ry-.27+.09*k,1.15),(.001,.002,.33),tq,0)
for k in range(4):box((rx+.3675,ry,1.03+.08*k),(.001,.57,.002),tq,0)
t0=traj();ii=np.linspace(0,len(t0)-1,60).astype(int);cable([(rx+.369,ry-.26+.52*(t0[i,1]+.45)/1.75,1.05+t0[i,2]*.75) for i in ii if t0[i,1]<1.25],.0025,cg)
box((-2.1,-3.0,.42),(.75,.45,.84),red,.015)
for k in range(5):box((-1.722,-3.0,.14+.15*k),(.008,.40,.13),red,.004);box((-1.705,-3.0,.18+.15*k),(.02,.26,.016),alu,.004)
for x,y,z,r in((-6.2,6.4,.4,.1),(-6.1,7.4,.4,-.2),(-6.15,6.9,1.15,.35),(-7.4,6.6,.4,0)):
    box((x,y,z),(.8,.8,.7),wood,.008,(0,0,r))
    for a in(-.36,0,.36):box((x+.405*math.cos(r)-a*math.sin(r),y+.405*math.sin(r)+a*math.cos(r),z),(.02,.1,.72),wood,.004,(0,0,r))
for x in(-3,-9.2):cyl((x,Y0+1.35,.02),(x,Y0+1.35,.5),.085,red,32,.02);cyl((x,Y0+1.35,.5),(x,Y0+1.35,.6),.03,black,16)
for k in range(14):box((-9.0,8.9+.0*k,.4+.38*k),(.04,.45,.03),alu,.004)
for a in(-.23,.23):cyl((-9.0,8.9+a,0),(-9.0,8.9+a,6),.022,alu,12)
box((.25,.15,.35),(1.5,.9,.03),dark,.005);box((-.1,.1,.50),(.45,.35,.26),paint,.01);box((.6,.2,.46),(.35,.3,.18),alu,.008);cable([(.1,.2,.5),(.3,.5,.45),(.5,.3,.5)],.008,black)
for k in range(6):cable([(-.62+.03*k,.5,H-.38),(-.70,.75,H-.5),(-.75+.04*k,.8,.6),(-.6,.6-.05*k,.1),(-1.2,.9+.1*k,.015)],.006,(black,rubber,red)[k%3])
# ---- 球
bpy.ops.mesh.primitive_uv_sphere_add(radius=.02,segments=96,ring_count=64);ball=bpy.context.object;ball.name='ball';bpy.ops.object.shade_smooth();add(ball,ballm);ball.location=(0,0,H)
# ---- 煙
v=D.volumes.new('smoke');so=D.objects.new('smoke',v);sc.collection.objects.link(so);so.location=(0,0,H)
sm=D.materials.new('sm');sm.use_nodes=True;n=sm.node_tree.nodes;l=sm.node_tree.links;n.clear();pv=n.new('ShaderNodeVolumePrincipled');ou=n.new('ShaderNodeOutputMaterial');l.new(pv.outputs[0],ou.inputs['Volume'])
pv.inputs['Color'].default_value=(.93,.96,1,1);pv.inputs['Density'].default_value=1;pv.inputs['Anisotropy'].default_value=.35;v.materials.append(sm)
sc['zE']=zE
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.025,.03,1)
c=D.cameras.new('cam');cam=D.objects.new('cam',c);sc.collection.objects.link(cam);sc.camera=cam;c.dof.use_dof=True;c.sensor_width=36
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_prefilter='ACCURATE'
cy.max_bounces=6;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transmission_bounces=6;cy.volume_bounces=0;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.sample_clamp_indirect=4
cy.use_light_tree=True;cy.volume_step_rate=4;cy.volume_max_steps=256
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.use_persistent_data=True;sc.render.threads_mode='FIXED';sc.render.threads=4
bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/109520994677/scratchpad/lab/lab.blend')
print('objects',len(D.objects),'egg z',zE)
