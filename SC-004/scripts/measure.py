"""映像からのピクセル計測。使い方: python3 measure.py <アニメ動画.mp4> <ゲーム動画.mp4>
出力: data/measurements.json, figures/01..05.png  (座標は復号後フレームの原寸px, 原点=左上)"""
import sys, json, pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[1]
FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"

def grab(path, want):
    c = cv2.VideoCapture(path); out = {}; n = 0
    while n <= max(want):
        ok, im = c.read()
        if not ok: break
        if n in want: out[n] = (im, c.get(cv2.CAP_PROP_POS_MSEC) / 1000)
        n += 1
    return out

def mask(im):  # 水の色(青)または白い縁
    b, g, r = [c.astype(int) for c in cv2.split(im)]
    return ((b > 95) & (b - r > 45)) | ((b > 170) & (g > 170) & (r > 150))

def width(im, p, q, gap=17):
    """計測線p→q上で水と判定された最長区間(途中gap px以下の途切れは同じ胴体とみなす)"""
    n = int(np.hypot(q[0]-p[0], q[1]-p[1])); t = np.linspace(0, 1, n + 1)
    x = np.clip((p[0]+t*(q[0]-p[0])).round().astype(int), 0, im.shape[1]-1)
    y = np.clip((p[1]+t*(q[1]-p[1])).round().astype(int), 0, im.shape[0]-1)
    idx = np.flatnonzero(mask(im)[y, x])
    if not len(idx): return None
    s = max(np.split(idx, np.flatnonzero(np.diff(idx) > gap) + 1), key=lambda a: a[-1]-a[0])
    a, b = s[0], s[-1]
    return dict(px=int(b-a+1), a=[int(x[a]), int(y[a])], b=[int(x[b]), int(y[b])])

# ---- 計測線(胴体にほぼ直交するよう手動で設定) ----
STATIONS = {"W1 首・上": ((150, 72), (265, 200)), "W2 首・下": ((102, 110), (225, 235)),
            "W3 左足の右": ((628, 470), (618, 591)), "W4 右足の右": ((762, 440), (757, 591)),
            "W5 右側": ((852, 440), (850, 591))}
FRAMES = [742, 746, 751]            # 胴体が静止に近く、圧縮ノイズの少ない3枚
# ---- 751フレームの手動読み取り点 ----
P = dict(crown=(650, 58), chin=(655, 165), belt=(645, 290), toe_mid=(610, 547),
         eye=(330, 15), jaw_corner=(330, 90), jaw_tip=(385, 290))
CENTER = [(206,135),(164,172),(120,235),(98,300),(102,370),(135,435),(222,503),(350,528),(500,533),
          (622,520),(759,513),(851,517),(1000,535),(1177,565)]  # 98〜135付近は外側が画面外、222〜500は字幕下=補間
# ---- ゲーム版(動画領域を y=140 から切り出した座標) ----
GP = dict(crown=(500, 168), toe=(410, 402), helix_left=(208, 555), helix_right=(686, 410))
GH = dict(skull_back=(250, 180), snout=(475, 420), jaw_corner=(310, 345), jaw_tip=(225, 480)) # 668: x=300から
TAIL = [((880, 50), (505, 130), (492, 104), (512, 158)), ((950, 520), (672, 285), (700, 258), (655, 308))]  # 664: x=100から切り出し
d = lambda a, b: float(np.hypot(a[0]-b[0], a[1]-b[1]))

def canvas(im, gamma=.6):
    g = (np.power(im/255., gamma)*255).astype("uint8")
    return Image.fromarray(cv2.cvtColor(g, cv2.COLOR_BGR2RGB))
def label(dr, xy, s, col, size=19):
    dr.text(xy, s, font=ImageFont.truetype(FONT, size), fill=col, stroke_width=3, stroke_fill="black")
def seg(dr, a, b, col, w=4):
    dr.line([tuple(a), tuple(b)], fill=col, width=w)
    for p in (a, b): dr.ellipse([p[0]-5, p[1]-5, p[0]+5, p[1]+5], fill=col, outline="black")

def main(anime, game):
    A = grab(anime, set(FRAMES + [664])); G = grab(game, {393, 668})
    M = {"frames": {f"anime_{k}": round(v[1], 3) for k, v in A.items()} | {f"game_{k}": round(v[1], 3) for k, v in G.items()}}
    W = {k: {f: width(A[f][0], *l) for f in FRAMES} for k, l in STATIONS.items()}
    M["body_width_px"] = {k: {str(f): v[f]["px"] for f in FRAMES} for k, v in W.items()}
    M["body_width_px_median"] = {k: float(np.median(list(v.values()))) for k, v in M["body_width_px"].items()}
    M["tanjiro_751"] = dict(crown_to_toe=d(P["crown"], P["toe_mid"]), crown_to_belt=abs(P["belt"][1]-P["crown"][1]),
                            crown_to_chin=abs(P["chin"][1]-P["crown"][1]))
    M["visible_centerline_px"] = sum(d(a, b) for a, b in zip(CENTER, CENTER[1:]))
    xs = [c[0] for c in CENTER]; M["visible_loop_span_px"] = max(xs)-min(xs)
    M["lower_jaw_px"] = d(P["jaw_corner"], P["jaw_tip"])
    gh = d(GP["crown"], GP["toe"])
    M["game"] = dict(tanjiro_px=gh, helix_diameter_px=GP["helix_right"][0]-GP["helix_left"][0],
                     skull_over_jaw=d(GH["skull_back"], GH["snout"])/d(GH["jaw_corner"], GH["jaw_tip"]))
    crop = G[393][0][140:800]; gw = width(crop, (590, 425), (612, 530), 12); M["game"]["band_width_px"] = gw["px"]
    # 図1: 元フレーム / 図2: 計測線
    A751 = A[751][0]; canvas(A751, 1).save(R/"figures/01_frame751_original.png")
    im = canvas(A751); dr = ImageDraw.Draw(im); Y, C, O, K = "#ffe600", "#ff4fd8", "#ff8a1f", "#7dff5a"
    dr.line(CENTER, fill=K, width=3)
    for k in STATIONS:
        w = W[k][751]; seg(dr, w["a"], w["b"], C); label(dr, (w["b"][0]+8, w["b"][1]-32), f"{k[:2]} {w['px']}px", C)
    for x, a, b, s in ((840, "crown", "toe_mid", "A 頭頂–つま先"), (815, "crown", "belt", "B 頭頂–ベルト"), (790, "crown", "chin", "C 頭頂–あご")):
        seg(dr, (x, P[a][1]), (x, P[b][1]), Y, 3)
    label(dr, (850, 330), f"A 頭頂–つま先 {547-58}px", Y); label(dr, (850, 262), f"B 頭頂–ベルト {290-58}px", Y); label(dr, (850, 100), f"C 頭頂–あご {165-58}px", Y)
    seg(dr, P["jaw_corner"], P["jaw_tip"], O); label(dr, (395, 290), f"下あご {M['lower_jaw_px']:.0f}px", O)
    label(dr, (300, 340), f"緑=中心線(見えている範囲) {M['visible_centerline_px']:.0f}px", K, 17)
    im.save(R/"figures/02_frame751_measured.png")
    # 図3: ゲーム版
    im = canvas(crop, .8); dr = ImageDraw.Draw(im); seg(dr, GP["crown"], GP["toe"], Y); label(dr, (300, 270), f"炭治郎 {gh:.0f}px", Y)
    y = 590; seg(dr, (GP["helix_left"][0], y), (GP["helix_right"][0], y), K); label(dr, (560, y+8), f"らせんの直径 {M['game']['helix_diameter_px']}px", K)
    seg(dr, gw["a"], gw["b"], C); label(dr, (640, 500), f"帯の幅 {gw['px']}px", C); im.save(R/"figures/03_game393_measured.png")
    im = canvas(G[668][0][140:800, 300:900], .8); dr = ImageDraw.Draw(im)
    seg(dr, GH["skull_back"], GH["snout"], Y); label(dr, (380, 290), "頭骨の長さ(後端は推定)", Y); seg(dr, GH["jaw_corner"], GH["jaw_tip"], O); label(dr, (60, 400), "下あご", O)
    im.save(R/"figures/04_game668_head_ratio.png")
    # 図5: 先細りの参考
    im = canvas(A[664][0][:, 100:1200], .9); dr = ImageDraw.Draw(im); M["tail_taper"] = []
    for tip, base, a, b in TAIL:  # 頭部の白と重なり自動判定が効かないため、幅も手動読み取り
        L, D = d(tip, base), d(a, b); M["tail_taper"].append(dict(length_px=L, base_width_px=D, L_over_D=L/D))
        seg(dr, a, b, C); seg(dr, tip, base, K, 2); label(dr, (tip[0]-190, tip[1]+10), f"L/D={L/D:.1f}", K)
    im.save(R/"figures/05_anime664_taper.png")
    json.dump(M, open(R/"data/measurements.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(M, ensure_ascii=False, indent=1))
main(*sys.argv[1:3])
