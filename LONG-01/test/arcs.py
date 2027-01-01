# 割れた盾の画面上の位置を、CGと同じカメラで計算して arc.json に書く（稲妻の絵を盾に重ねるため）
# python arcs.py <出力先 arc.json>
import sys,json,numpy as np,barrier as B
C={};A={}
B.setcam=lambda X,p,q,lens,fo,fs=4:C.update(p=np.array(p,float),q=np.array(q,float),f=lens/36*1920)
B.state=lambda *a,**k:None
class O:pass
for s in 'ABCD':
    N,t0,sl=B.SH[s];L=[]
    for k in range(N):
        b=O();b.location=O();B.shot({'ball':b},s,k);t=max(0,t0+k/24/sl);p,f=C['p'],C['f']
        z=C['q']-p;z/=np.linalg.norm(z);r=np.cross(z,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,z)
        # 盾の面の座標(y,z)→画面 [x,y,奥行き] の3x3
        F=[]
        for i in range(B.NL):
            age=(t-B.TC[i])*sl
            if not 0<=age<(6 if s=='C' else 1.6) or i==B.NL-1:continue
            K=np.array([[f*r[a]+960*z[a] for a in range(3)],[-f*u[a]+540*z[a] for a in range(3)],[z[a] for a in range(3)]])
            H=np.c_[K[:,1],K[:,2],K@(np.array([B.LX(i),0,0])-p)]
            if min((H@[h[0],h[1],1])[2] for h in B.HEX)<.03:continue   # カメラの後ろ
            F.append([i,round(age,3)]+[round(float(v),5) for v in H.ravel()])
        L.append(F)
    A[s]=L;print(s,len(L),sum(map(len,L))/len(L))
json.dump(A,open(sys.argv[1],'w'))
