import bpy,sys,time,numpy as np
from mathutils import Vector
L='/tmp/claude-0/s/109520994677/scratchpad/lab/'
def load():bpy.ops.wm.open_mainfile(filepath=L+'lab.blend')
def cam(p,t,lens,f,fo=None):
    c=bpy.data.objects['cam'];c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.dof.aperture_fstop=f
    d=Vector(t)-Vector(p);c.data.dof.focus_distance=((Vector(fo or t)-Vector(p)).dot(d.normalized()))
def go(out,spp,pct):
    s=bpy.context.scene;s.cycles.samples=spp;s.render.resolution_percentage=pct;s.render.filepath=out;t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',out,round(time.time()-t,1),flush=True)
