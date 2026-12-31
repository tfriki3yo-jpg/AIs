import bpy;bpy.utils.expose_bundled_modules()
import openvdb as vdb,numpy as np,sys,os
from numba import njit
from scipy.ndimage import gaussian_filter
h=.002;O=np.array([-.10,-.25,-.27],np.float32);N=(450,430,250)
@njit(fastmath=True)
def splat(P,G,h,o0,o1,o2):
    for q in range(P.shape[0]):
        x=(P[q,0]-o0)/h-.5;y=(P[q,1]-o1)/h-.5;z=(P[q,2]-o2)/h-.5;i=int(x);j=int(y);k=int(z)
        if i<1 or j<1 or k<1 or i>G.shape[0]-3 or j>G.shape[1]-3 or k>G.shape[2]-3:continue
        a=x-i;b=y-j;c=z-k;fy=(P[q,1]-.42)/.17;f=1. if fy<0 else max(0.,1-fy)
        for I in(0,1):
            for J in(0,1):
                for K in(0,1):G[i+I,j+J,k+K]+=f*(a if I else 1-a)*(b if J else 1-b)*(c if K else 1-c)
def make(i):
    f=f'vdb/s{i:04d}.vdb'
    if os.path.exists(f):return f
    P=np.load(f'vdb/p{i:04d}.npy');G=np.zeros(N,np.float32);splat(P,G,h,*O);G=gaussian_filter(G,.8,truncate=2)*11.
    G[G<.05]=0
    g=vdb.FloatGrid();g.copyFromArray(G);g.name='density';g.transform=vdb.createLinearTransform(voxelSize=h);g.transform.postTranslate(tuple(float(v)+h/2 for v in O));g.saveFloatAsHalf=True
    vdb.write(f,grids=[g]);return f
if __name__=='__main__':
    for i in range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])):make(i)
