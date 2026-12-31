"""標準推定の簡易3Dモデル(直線/とぐろ)と寸法図。各部品のメッシュ体積を数式と照合する。"""
import json, pathlib, sys
import numpy as np, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Ellipse, Polygon, Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import calc
R = pathlib.Path(__file__).resolve().parents[1]; res = calc.main()
fm.fontManager.addfont("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"); plt.rcParams["font.family"] = "IPAGothic"
D = res["標準"]["寸法"]; BLUE, LIGHT, INK = "#1f6fd0", "#8cc4f5", "#222222"

def sweep(path, a, b, scale, seg=48):
    """中心線pathに沿って半径a(法線,上)×b(横)の楕円を掃引。scale=0の端は尖る"""
    t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    up = np.array([0, 0, 1.]); side = np.cross(up, t); side /= np.linalg.norm(side, axis=1)[:, None]; nrm = np.cross(t, side)
    th = np.linspace(0, 2*np.pi, seg, endpoint=False); s = np.maximum(scale, 1e-4)[:, None, None]
    ring = path[:, None] + s*(a*np.cos(th)[None, :, None]*nrm[:, None] + b*np.sin(th)[None, :, None]*side[:, None])
    V = np.vstack([ring.reshape(-1, 3), path[:1], path[-1:]]); n = len(path); F = []
    j = np.arange(seg); k = (j+1) % seg
    for i in range(n-1): F += [np.c_[i*seg+j, i*seg+k, (i+1)*seg+j], np.c_[i*seg+k, (i+1)*seg+k, (i+1)*seg+j]]
    F += [np.c_[np.full(seg, n*seg), k, j], np.c_[np.full(seg, n*seg+1), (n-1)*seg+j, (n-1)*seg+k]]
    m = trimesh.Trimesh(V, np.vstack(F), process=False); m.fix_normals(); return m

def head():
    L, dp, wd, J = D["頭の長さ_m"], D["頭の深さ_m"], D["頭の幅_m"], D["下あご_m"]
    sk = trimesh.creation.icosphere(5); sk.apply_scale([L/2, wd/2, dp/2]); sk.apply_translation([-L/2, 0, 0])
    p = np.linspace([0, 0, 0], [-J, 0, 0], 40); jaw = sweep(p, dp*.35/2, wd*.8/2, np.linspace(1, 0, 40))
    jaw.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-35), [0, 1, 0])); jaw.apply_translation([-L*.45, 0, -dp*.45])
    return sk, jaw
a, b, Lb, Lt = D["胴の幅_m"]/2, D["胴の厚み_m"]/2, D["胴の長さ_m"], D["尾の長さ_m"]
x = lambda s, e, n: np.c_[np.linspace(s, e, n), np.zeros((n, 2))]
sk, jaw = head(); body = sweep(x(0, Lb, 60), a, b, np.ones(60)); tail = sweep(x(Lb, Lb+Lt, 60), a, b, np.linspace(1, 0, 60))
chk = {"頭": (sk.volume+jaw.volume, D["V頭_m3"]), "胴": (body.volume, D["V胴_m3"]), "尾": (tail.volume, D["V尾_m3"])}
for k, (m, f) in chk.items(): print(f"検算 {k}: メッシュ {m:.4f} / 数式 {f:.4f} m3 (差 {100*(m/f-1):+.2f}%)"); assert abs(m/f-1) < .01
def man(pos):
    parts = [trimesh.creation.cylinder(.16, .62), trimesh.creation.icosphere(3, .125), trimesh.creation.cylinder(.075, .8), trimesh.creation.cylinder(.075, .8)]
    for q, c in zip(parts, ([0, 0, 1.10], [0, 0, 1.525], [0, .09, .4], [0, -.09, .4])): q.apply_translation(c)
    m = trimesh.util.concatenate(parts); m.apply_translation(pos); return m
straight = trimesh.util.concatenate([sk, jaw, body, tail])
r = D["輪の直径_m"]/2; tot = Lb+Lt; pitch = 1.0; c = np.hypot(r, pitch/(2*np.pi)); th = np.linspace(0, tot/c, 400)
hel = np.c_[r*np.cos(th), r*np.sin(th), 1.3-pitch*th/(2*np.pi)]
s = np.linspace(0, tot, 400); coil = sweep(hel, a, b, np.clip((tot-s)/Lt, 0, 1))
h = trimesh.util.concatenate(head()); h.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [0, 0, 1])); h.apply_translation([r, 0, 1.3])
coiled = trimesh.util.concatenate([coil, h]); coiled.apply_translation([0, 0, -coiled.bounds[0][2]])
for n, m in (("straight", straight), ("coiled", coiled)):
    m.export(R/f"model/dragon_{n}.stl"); hm = man([0, 0, 0] if n == "coiled" else [-.6, 1.2, -.8])
    sc = trimesh.Scene(); 
    for nm, q, col in (("dragon", m.copy(), [60, 140, 230, 255]), ("human_165cm", hm, [90, 90, 90, 255])):
        q.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2, [1, 0, 0]))
        q.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=col, roughnessFactor=.4, metallicFactor=0)); sc.add_geometry(q, node_name=nm)
    sc.export(R/f"model/dragon_{n}.glb")
# 図6: 3D
fig = plt.figure(figsize=(9, 7)); ax = fig.add_subplot(projection="3d", computed_zorder=False); L = np.array([.4, -.6, .7]); L /= np.linalg.norm(L)
view = np.array([np.cos(np.radians(22))*np.cos(np.radians(-50)), np.cos(np.radians(22))*np.sin(np.radians(-50)), np.sin(np.radians(22))]); T, C = [], []
for m, col in ((coiled, np.array([.2, .55, .95])), (man([0, 0, 0]), np.array([.4, .4, .4]))):
    f = m.face_normals@view > 0  # 裏面を除去
    T.append(m.triangles[f]); C.append(np.clip(col*(.45+.6*np.clip(m.face_normals[f]@L, 0, 1))[:, None], 0, 1))
ax.add_collection3d(Poly3DCollection(np.vstack(T), facecolors=np.vstack(C), edgecolors=np.vstack(C), linewidths=.3))
ax.set(xlim=(-2, 2), ylim=(-2, 2), zlim=(0, 2.4), xlabel="m", ylabel="m", zlabel="m"); ax.set_box_aspect((4, 4, 2.4)); ax.view_init(22, -50)
ax.set_title("標準推定の簡易3Dモデル(灰色=身長165cmの人型)\n輪が1周する部分と尾は仮定", fontsize=13); fig.savefig(R/"figures/06_model3d.png", dpi=150, bbox_inches="tight"); plt.close()
# 図7: 直線に伸ばした寸法図
fig, axs = plt.subplots(3, 1, figsize=(13, 8.2))
for ax, k in zip(axs, ("最小", "標準", "最大")):
    d = res[k]["寸法"]; LH, B, Tt, w = d["頭の長さ_m"], d["胴の長さ_m"], d["尾の長さ_m"], d["胴の幅_m"]; x0 = LH
    ax.add_patch(Ellipse((LH/2, 0), LH, d["頭の深さ_m"], fc=LIGHT, ec=BLUE)); jx = LH*.55; jl = d["下あご_m"]
    ax.add_patch(Polygon([(jx, -.1*LH), (jx+.12*LH, -.17*LH), (jx-jl*.8, -.17*LH-jl*.5)], fc=LIGHT, ec=BLUE))
    v = min(d["見えた胴の長さ_m"], B); ax.add_patch(Rectangle((x0, -w/2), v, w, fc=BLUE, ec="none"))
    ax.add_patch(Rectangle((x0+v, -w/2), B-v, w, fc="#cfe4fa", ec=BLUE, ls="--")); ax.add_patch(Polygon([(x0+B, w/2), (x0+B, -w/2), (x0+B+Tt, 0)], fc="#cfe4fa", ec=BLUE, ls="--"))
    ax.add_patch(Rectangle((-1.1, -.8), .35, 1.4, fc="#777777")); ax.add_patch(plt.Circle((-.925, .72), .13, fc="#777777"))
    for u, l, s in ((0, LH, f"頭{LH:.1f}m"), (x0, B, f"胴 {B:.1f}m"), (x0+B, Tt, f"尾{Tt:.1f}m")):
        yy = 1.0
        ax.annotate("", (u, yy), (u+l, yy), arrowprops=dict(arrowstyle="<->", color=INK)); ax.text(u+l/2, yy+.15, s, ha="center", fontsize=11, color=INK)
    ax.set_title(f"{k}推定  全長 {d['全長_m']:.1f}m  胴の幅{w*100:.0f}cm×厚み{d['胴の厚み_m']*100:.0f}cm  体積 {d['V合計_m3']:.2f}m³(頭 {d['V頭_m3']:.2f}/胴 {d['V胴_m3']:.2f}/尾 {d['V尾_m3']:.3f})", loc="left", fontsize=13)
    ax.set(xlim=(-1.5, 28), ylim=(-1.4, 1.9), aspect="equal", yticks=[]); [ax.spines[q].set_visible(False) for q in ("top", "left", "right")]
axs[-1].set_xlabel("m  (濃い青=映像で見えた長さ / 薄い青・破線=映像に写らず仮定した部分 / 灰色=身長165cm)", fontsize=12)
fig.tight_layout(); fig.savefig(R/"figures/07_dimensions.png", dpi=150)
