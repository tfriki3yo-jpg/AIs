"""発声3種の合成音から、画面に出す波形(中央の40ミリ秒)を書き出す"""
import sys,json,numpy as np
from scipy.io import wavfile
ep=sys.argv[1];o={}
for i in('3w','3u','3g'):
    r,w=wavfile.read(f'{ep}/out/voice/{i}.wav');w=w.astype(float);a=len(w)//2;x=w[a:a+int(.04*r)];x=x[::8];o[i]=[round(float(v),3) for v in x/np.abs(x).max()]
json.dump(o,open(f'{ep}/out/waves.json','w'))
