# 第一步：用正面＋側面的輪廓切出身體形狀（visual hull），存成網格；另外做一張「顏色往外擴」的貼圖
import numpy as np, json, sys
from PIL import Image
from scipy import ndimage as nd
from skimage import measure
D = sys.argv[1]
im = np.array(Image.open(D + '/src.png').convert('RGB'))
r, g, b = [im[..., i].astype(int) for i in range(3)]
fg = ~((np.minimum(r, b) - g) > 90)
fg = nd.binary_opening(fg, iterations=2)
fg = nd.binary_fill_holes(fg)
H, W = fg.shape
FX = (36, 563); SX = (583, 1017); BX = (1035, 1490)
BASE = 958            # 腳底
TOP = 45
fcx = 312.5; scx = sum(SX) / 2; bcx = sum(BX) / 2
front = fg[:, FX[0]:FX[1]]; side = fg[:, SX[0]:SX[1]]
st = 3                 # 幾個像素一格
xs = np.arange(FX[0] - 4, FX[1] + 4, st); ys = np.arange(SX[0] - 4, SX[1] + 4, st); zs = np.arange(TOP - 6, BASE + 6, st)
F = fg[np.ix_(zs, xs)]          # (z, x)
S = fg[np.ix_(zs, ys)]          # (z, y)
vox = F[:, :, None] & S[:, None, :]   # (z, x, y)
# 把每一層的「長方形」切成圓角（超橢圓），不然斜著看會方方的
def runs(a):
    d = np.diff(np.r_[0, a.astype(int), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))
XX = np.arange(len(xs))[:, None]; YY = np.arange(len(ys))[None, :]
for zi in range(vox.shape[0]):
    fr = runs(F[zi]); sr = runs(S[zi])
    if not fr or not sr: continue
    keep = np.zeros((len(xs), len(ys)), bool)
    for x0, x1 in fr:
        for y0, y1 in sr:
            a = max((x1 - x0) / 2, 0.5); b = max((y1 - y0) / 2, 0.5); cx = (x0 + x1 - 1) / 2; cy = (y0 + y1 - 1) / 2
            row = zs[zi]; mid = (fcx - xs[0]) / st
            if 470 < row < 735 and not (x0 <= mid <= x1) and len(fr) > 1: b = min(b, a * 1.15)   # 手臂：圓柱，不要跟身體一樣厚
            keep |= (np.abs((XX - cx) / a) ** 2.6 + np.abs((YY - cy) / b) ** 2.6) <= 1.05
    vox[zi] &= keep
vox = nd.binary_closing(vox, iterations=1)
vox = np.pad(vox, 2)
vf = nd.gaussian_filter(vox.astype(np.float32), 1.6)
v, f, n, _ = measure.marching_cubes(vf, 0.5, step_size=1)
v = v - 2
# 換成像素座標
pz = zs[0] + v[:, 0] * st; px = xs[0] + v[:, 1] * st; py = ys[0] + v[:, 2] * st
# Taubin 平滑，去掉一格一格的階梯
P = np.stack([px, py, pz], 1)
nb = [[] for _ in range(len(P))]
for a, b2, c in f: nb[a] += [b2, c]; nb[b2] += [a, c]; nb[c] += [a, b2]
idx = np.concatenate([np.array(x) for x in nb]); cnt = np.array([len(x) for x in nb]); own = np.repeat(np.arange(len(P)), cnt)
def lap(P):
    s = np.zeros_like(P); np.add.at(s, own, P[idx]); return s / cnt[:, None] - P
for _ in range(12): P = P + 0.5 * lap(P); P = P - 0.53 * lap(P)
# 公尺：身高 1.1
k = 1.1 / (BASE - TOP)
M = np.stack([(P[:, 0] - fcx) * k, (P[:, 1] - scx) * k, (BASE - P[:, 2]) * k], 1)
np.savez(D + '/hull.npz', v=M.astype(np.float32), f=f.astype(np.int32))
# 貼圖：把洋紅背景用最近的前景顏色補滿，避免邊緣出現粉紅色
fgc = nd.binary_erosion(fg, iterations=3)
dist, (iy, ix) = nd.distance_transform_edt(~fgc, return_indices=True)
atlas = im[iy, ix]
Image.fromarray(atlas).save(D + '/atlas.png')
json.dump(dict(k=k, fcx=fcx, scx=scx, bcx=bcx, base=BASE, W=W, H=H), open(D + '/p.json', 'w'))
print('verts', len(M), 'faces', len(f), 'size', M.min(0), M.max(0))
