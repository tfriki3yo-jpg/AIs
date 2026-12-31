# 球だけを描く(ほかの物は影と映り込みだけ残して抜く)
from plates import *;from traj import traj
tr=traj()
def pos(t):p=[np.interp(t,tr[:,0],tr[:,k]) for k in(1,2,3)];return(p[0],p[1],1.25+p[2])
if __name__=='__main__':
    from bpy_extras.object_utils import world_to_camera_view as w2
    n,w,spp,a,b,st=sys.argv[1],*map(int,sys.argv[2:7]);load();nosmoke();s=bpy.context.scene
    for o in s.objects:
        if o.type in('MESH','CURVE') and o.name!='ball':o.is_holdout=True
    s.render.film_transparent=True;setcam(n);setup(w,w*9//16,spp);s.render.use_border=True;s.render.use_crop_to_border=False;c=s.camera;B=bpy.data.objects['ball'];bpy.context.view_layer.update()
    for i in range(a,b,st):
        f=L+f'out/B_{n}_{i:04d}.exr'
        import os
        if os.path.exists(f):continue
        p=pos(i*5e-4);B.location=p;B.rotation_euler=(0,i*.02,0);q=w2(s,c,Vector(p));r=.02*c.data.lens/36/q.z*1.0+.02
        s.render.border_min_x=max(0,q.x-r);s.render.border_max_x=min(1,q.x+r);s.render.border_min_y=max(0,q.y-r*16/9);s.render.border_max_y=min(1,q.y+r*16/9)
        if s.render.border_max_x<=s.render.border_min_x or s.render.border_max_y<=s.render.border_min_y or q.z<.05:continue
        s.render.filepath=f;t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',i,round(time.time()-t,1),flush=True)
