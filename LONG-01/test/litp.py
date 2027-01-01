# 六角ユニット7枚の光だけを別に描く(光は足し算できるので、あとで強さを自由に動かせる)
from plates import *;import math
R=.066;CX,CZ=.25,1.25-.02;CEN=[(CX,CZ)]+[(CX+math.sqrt(3)*R*math.cos(a*math.pi/3),CZ+math.sqrt(3)*R*math.sin(a*math.pi/3)) for a in(2,1,0,5,4,3)]
def inhex(x,z,c,s=.90):
    X=abs(x-c[0]);Z=abs(z-c[1]);r=R*s;return X<=r*math.sqrt(3)/2 and Z<=r-X/math.sqrt(3)
def prep():
    load();nosmoke();s=bpy.context.scene
    for o in s.objects:
        if o.type=='LIGHT':o.hide_render=True
        if o.type=='CURVE' and len(o.data.splines[0].points)==5 and abs(o.data.splines[0].points[0].co[2]-.87)<.001:o.hide_render=True
    for m in bpy.data.materials:
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
    s.world.node_tree.nodes['Background'].inputs[1].default_value=0
    me=bpy.data.objects['hex'].data;E=[]
    for k in range(7):
        m=bpy.data.materials.new(f'u{k}');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.5,.5,.5,1);b.inputs['Emission Color'].default_value=(.10,.62,1,1);b.inputs['Emission Strength'].default_value=0;me.materials.append(m);E.append(b.inputs['Emission Strength'])
    # 小さい穴ひとつずつ(12面)を、中心の位置で組分け
    P=me.polygons;V=me.vertices
    for q in range(0,len(P),12):
        vs={v for p in P[q:q+12] for v in p.vertices};x=sum(V[v].co.x for v in vs)/len(vs);z=sum(V[v].co.z for v in vs)/len(vs)
        for k,c in enumerate(CEN):
            if inhex(x,z,c):
                for p in P[q:q+12]:p.material_index=k+1
    return E
if __name__=='__main__':
    E=prep();bpy.data.objects['ball'].hide_render=True;s=bpy.context.scene
    for n,ks in (('near',[(k,) for k in range(7)]),('mid',[range(7)]),('wide',[range(7)])):
        setcam(n);setup(1920,1080,18)
        for j,g in enumerate(ks):
            for k in range(7):E[k].default_value=12. if k in g else 0
            s.render.filepath=L+f'out/U_{n}_{j}.exr';t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',n,j,round(time.time()-t,1),flush=True)
