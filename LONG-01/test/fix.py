from plates import *
from bpy_extras.object_utils import world_to_camera_view as w2
load();nosmoke();s=bpy.context.scene;bpy.data.objects['ball'].hide_render=True
for o in s.objects:
    if o.type=='CURVE' and len(o.data.splines[0].points)==5 and abs(o.data.splines[0].points[0].co[2]-.87)<.001:o.hide_render=True;print('隠す',o.name)
setcam('mid');setup(2400,1350,110);bpy.context.view_layer.update();P=[w2(s,s.camera,Vector((x,.5,.89))) for x in(-.64,-.45)]+[w2(s,s.camera,Vector((-.64,.52,.86)))]
x0=min(p.x for p in P)-.02;x1=max(p.x for p in P)+.03;y0=min(p.y for p in P)-.03;y1=max(p.y for p in P)+.03;print(x0,x1,y0,y1)
s.render.use_border=True;s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,y0,y1
s.render.filepath=L+'out/fix_mid.exr';bpy.ops.render.render(write_still=True)
