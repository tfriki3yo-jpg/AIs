# ショート用のたて画面の写実CG。 python vshort.py <P|X|G> <開始> <終了> <間隔> <幅x高さ> <サンプル>
# P=本番（A: 1枚目から約60分の1の速さ 0〜47 / 早送り 48〜67 / D: 最後の所を30分の1の速さ 68〜151）。X=盾1枚 G=86枚（どちらも1枚絵）
import sys,os,time
A=sys.argv[1:];sys.argv=['barrier.py',{'P':'D','Q':'D','X':'X','G':'G'}[A[0]]];import barrier as B,bpy
n1,n2,n3=48,20,84;T1=-.004+n1/24/60;T3=B.SH['D'][1];D0=B.SH['D']
def tp(k):return -.004+k/24/60 if k<n1 else T1+(k-n1)/n2*(T3-T1) if k<n1+n2 else T3+(k-n1-n2)/24/30
if __name__=='__main__':
    X=B.build();s=bpy.context.scene;W,H=map(int,A[4].split('x'));s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100;s.cycles.samples=int(A[5]);s.cycles.transparent_max_bounces=40;s.cycles.max_bounces=3
    for k in range(int(A[1]),int(A[2]),int(A[3])):
        f=B.L+f'v11/{A[0]}{k:03d}.exr'
        if os.path.exists(f):continue
        z=time.time()
        if A[0]=='Q':B.SH['D']=(2*D0[0]-1,D0[1],60);B.shot(X,'D',k)   # Pの最後のスローの、間のコマ（奇数だけ描く。偶数はPの68+k/2と同じ）
        elif A[0]!='P':B.shot(X,A[0],k)
        elif k<n1+n2:B.SH['A']=(100,tp(k),1e12);B.shot(X,'A',int(k*99/(n1+n2)))
        else:B.SH['D']=D0;B.shot(X,'D',k-n1-n2)
        s.render.filepath=f;bpy.ops.render.render(write_still=True);print('RENDER',A[0],k,round(time.time()-z,1),flush=True)
