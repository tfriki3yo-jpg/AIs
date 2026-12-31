"""data/measurements.json だけから体積・換算・料金を再計算する。 python3 calc.py"""
import json, math, pathlib
import numpy as np
R = pathlib.Path(__file__).resolve().parents[1]
M = json.load(open(R/"data/measurements.json")); PI = math.pi
H = 165.0                                     # 公式設定: 選別時の身長 cm
T, w = M["tanjiro_751"], M["body_width_px_median"]
tl = [t["L_over_D"] for t in M["tail_taper"]]
# 縮尺 px/cm (大きいほど龍は小さくなる)
S = dict(A=T["crown_to_toe"]/H, B=T["crown_to_belt"]/(0.40*H), C=T["crown_to_chin"]/(H/6.5))
P = {  # scale, 胴の幅px, 扁平率(厚み/幅), 胴の巻き数, 尾L/D, 頭の深さ/長さ, 頭の幅/深さ, たてがみ係数
 "最小": dict(s=S["C"], wpx=min(w.values()), tau=.4, loops=None, tail=min(tl), hd=.35, hw=.8, mane=1.0),
 "標準": dict(s=S["B"], wpx=float(np.mean(list(w.values()))), tau=.7, loops=1.0, tail=float(np.mean(tl)), hd=.40, hw=.9, mane=1.0),
 "最大": dict(s=S["A"], wpx=max(w.values()), tau=1.0, loops=2.0, tail=max(tl), hd=.45, hw=1.0, mane=1.3)}

def dragon(s, wpx, tau, loops, tail, hd, hw, mane):
    m = lambda px: px/s/100
    D = m(wpx); area = PI/4*D*D*tau
    vis = m(M["visible_centerline_px"]); loopD = m(M["visible_loop_span_px"])
    Lb = vis if loops is None else max(vis, loops*PI*loopD)
    Lt = tail*D
    jaw = m(M["lower_jaw_px"]); Lh = jaw*M["game"]["skull_over_jaw"]
    hdp, hwd = hd*Lh, hw*hd*Lh
    Vsk = PI/6*Lh*hdp*hwd*mane                      # 頭骨=楕円体
    Vj = PI/12*jaw*(hwd*.8)*(hdp*.35)               # 下あご=楕円錐
    Vb, Vt = area*Lb, area*Lt/3                     # 胴=楕円柱, 尾=楕円錐
    return dict(胴の幅_m=D, 胴の厚み_m=D*tau, 見えた胴の長さ_m=vis, 輪の直径_m=loopD, 胴の長さ_m=Lb, 尾の長さ_m=Lt, 頭の長さ_m=Lh, 頭の深さ_m=hdp,
                頭の幅_m=hwd, 下あご_m=jaw, 全長_m=Lh+Lb+Lt, V頭_m3=Vsk+Vj, V胴_m3=Vb, V尾_m3=Vt, V合計_m3=Vsk+Vj+Vb+Vt)

WT = [(5,0),(10,22),(20,128),(30,163),(50,202),(100,213),(200,298),(1000,372),(1e9,404)]     # 23区 25mm以下
ST = [(8,0),(20,110),(30,140),(50,170),(100,200),(200,230),(500,270),(1000,310),(1e9,345)]   # 8m3以下は定額560円
def tier(v, t):
    c = lo = 0
    for hi, u in t:
        c += max(0, min(v, hi)-lo)*u; lo = hi
    return c
def bill(v, base=1170): return math.floor((base+tier(v, WT))*1.1+1e-9), math.floor((560+tier(v, ST))*1.1+1e-9)
USE = 18.5                                    # 3人世帯 m3/月
def conv(V):
    i = math.ceil(round(V, 1)); n = 18                    # メーターは整数m3と仮定。Vは有効桁を考え0.1m3に丸めてから切上げ
    a, b = bill(n), bill(n+i); alone = bill(i)
    return {"L": V*1000, "t": V, "ペットボトル2L_本": V*500, "風呂200L_杯": V*5, "25mプール_杯": V/(2200/6), "3人世帯_日": V/(USE/(365/12)),
            "蛇口12L毎分_時間": V*1000/12/60, "水道_増分円": (tier(USE+V, WT)-tier(USE, WT))*1.1, "下水道_増分円": (tier(USE+V, ST)-tier(USE, ST))*1.1,
            "請求書方式_検針m3": i, "請求書方式_水道増円": b[0]-a[0], "請求書方式_下水増円": b[1]-a[1], "龍だけ契約_水道円": alone[0], "龍だけ契約_下水円": alone[1]}
def main():
    # 公式計算例による料金関数の検算(30m3+29m3, 20mm): 水道9,038円 下水7,062円
    assert math.floor((1170*2+tier(30, WT)+tier(29, WT))*1.1) == 9038
    assert math.floor((1120+tier(30, ST)+tier(29, ST))*1.1+1e-9) == 7062
    out = {"縮尺_px毎cm": S}
    for k, p in P.items(): v = dragon(**p); out[k] = {"入力": p, "寸法": v, "換算": conv(v["V合計_m3"])}
    # 感度: 標準から1項目だけ最小/最大へ
    out["感度_m3"] = {}
    for q in P["標準"]:
        out["感度_m3"][q] = [dragon(**(P["標準"] | {q: P[k][q]}))["V合計_m3"] for k in ("最小", "最大")]
    # モンテカルロ: 各入力を三角分布(最小,標準,最大)・独立と仮定
    g = np.random.default_rng(4); N = 100000; X = {}
    for q in P["標準"]:
        lo, mo, hi = [P[k][q] for k in ("最小", "標準", "最大")]
        if q == "loops": lo = M["visible_centerline_px"]/(PI*M["visible_loop_span_px"])
        X[q] = np.full(N, mo) if lo == hi else g.triangular(min(lo, hi), mo, max(lo, hi), N)
    V = np.array([dragon(**{q: X[q][i] for q in X})["V合計_m3"] for i in range(N)])
    out["モンテカルロ_m3"] = {f"P{p}": float(np.percentile(V, p)) for p in (5, 10, 50, 90, 95)}
    json.dump(out, open(R/"data/results.json", "w"), ensure_ascii=False, indent=1)
    return out
if __name__ == "__main__":
    f = lambda o: {k: f(v) for k, v in o.items()} if isinstance(o, dict) else [f(x) for x in o] if isinstance(o, list) else round(o, 4) if isinstance(o, float) else o
    print(json.dumps(f(main()), ensure_ascii=False, indent=1))
