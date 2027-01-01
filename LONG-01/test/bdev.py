# 現像: 明るい所のにじみ + 色づくり
import sys,glob,os,cv2,numpy as np
from comp import exr,develop
from PIL import Image
import OpenEXR
def rd(f):
    c=OpenEXR.File(f,separate_channels=True).parts[0].channels;return np.stack([c[x].pixels for x in 'RGB'],-1).astype(np.float32)
def dev(f,o,seed=0):
    a=rd(f).clip(0,60);H,W=a.shape[:2];k=W/1280;b=np.minimum(a,14);g=np.maximum(b-.9,0);bl=sum(w*cv2.GaussianBlur(g,(0,0),s*k) for s,w in((2,.16),(7,.10),(24,.055),(70,.025)));st=cv2.GaussianBlur(np.maximum(b-3,0),(0,0),sigmaX=60*k,sigmaY=.9*k)*np.array([.25,.6,1.])*.10
    c=(a+bl+st)*1.1;y,x=np.mgrid[0:H,0:W];r=((x/W-.5)**2+(y/H-.5)**2*.6);c*=(1-.75*r)[...,None];d=develop(c.astype(np.float32));d+=np.random.default_rng(seed).normal(0,.006,(H,W,1));Image.fromarray((d.clip(0,1)*255).astype(np.uint8)).save(o,quality=95)
if __name__=='__main__':
    for i,f in enumerate(sorted(glob.glob(sys.argv[1]))):
        o=f.replace('.exr','.jpg')
        if not os.path.exists(o):dev(f,o,i)
