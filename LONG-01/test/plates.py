# 背景(静止カメラ)を高画質で1枚ずつ。奥行きも保存
from shot import *
CAMS={'mid':((1.78,.46,1.50),(.35,.10,1.185),42,4.5,(.45,.06,1.22)),
      'near':((.86,.60,1.42),(.24,.035,1.222),50,4.0,(.25,.03,1.23)),
      'wide':((4.3,3.1,1.62),(-3.2,-.9,2.35),23,4,(.3,0,1.25))}
def setcam(n):cam(*CAMS[n])
def setup(w,h,spp):
    s=bpy.context.scene;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.samples=spp
    s.view_layers[0].use_pass_z=True;s.render.image_settings.file_format='OPEN_EXR_MULTILAYER';s.render.image_settings.color_depth='32'
def nosmoke():
    bpy.data.objects['smoke'].hide_render=True
if __name__=='__main__':
    load();nosmoke();bpy.data.objects['ball'].hide_render=True
    for n in sys.argv[3:]:
        setcam(n);setup(int(sys.argv[1]),int(sys.argv[1])*9//16,int(sys.argv[2]));s=bpy.context.scene;s.render.filepath=L+f'out/P_{n}.exr';t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',n,time.time()-t,flush=True)
