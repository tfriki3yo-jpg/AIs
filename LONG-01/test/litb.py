# 球に当たる六角ユニットの光だけを描く
from litp import *;from ballr import pos;import os
from bpy_extras.object_utils import world_to_camera_view as w2
E=prep();s=bpy.context.scene
for k in range(7):E[k].default_value=12.
for o in s.objects:
    if o.type in('MESH','CURVE') and o.name!='ball':o.is_holdout=True
s.render.film_transparent=True;B=bpy.data.objects['ball']
for n,I in(('near',range(104,176)),('mid',[*range(0,52,2),*range(52,104),*range(176,330,2)])):
    setcam(n);setup(2400,1350,20);s.render.use_border=True;c=s.camera;bpy.context.view_layer.update()
    for i in I:
        f=L+f'out/V_{n}_{i:04d}.exr'
        if os.path.exists(f):continue
        p=pos(i*5e-4);B.location=p;q=w2(s,c,Vector(p));r=.02*c.data.lens/36/q.z+.02
        b=[max(0,q.x-r),min(1,q.x+r),max(0,q.y-r*16/9),min(1,q.y+r*16/9)]
        if b[1]<=b[0] or b[3]<=b[2] or q.z<.05:continue
        s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=b
        s.render.filepath=f;t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',n,i,round(time.time()-t,1),flush=True)
