# 第一步之二：每個頂點的顏色＝看得到它的那幾張圖，依朝向混合（有遮擋判斷，手不會印到身體側面）
import numpy as np, json, sys
from PIL import Image
D = sys.argv[1]
d = np.load(D + '/hull.npz'); V = d['v'].astype(np.float64); F = d['f']
p = json.load(open(D + '/p.json')); k = p['k']; BASE = p['base']; SCX = p['scx']; FCX = 312.5; BCX = 1271
atlas = np.array(Image.open(D + '/atlas.png').convert('RGB')).astype(np.float64)
Hh, Ww, _ = atlas.shape
# 法線（面積加權）
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
N = np.zeros_like(V)
for i in range(3): np.add.at(N, F[:, i], fn)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
# 確認法線朝外（平均上應該跟「從中心往外」同方向）
c0 = V.mean(0)
if ((V - c0) * N).sum(1).mean() < 0: N = -N
def samp(col, row):
    col = np.clip(col, 0, Ww - 1.001); row = np.clip(row, 0, Hh - 1.001)
    x0 = col.astype(int); y0 = row.astype(int); fx = (col - x0)[:, None]; fy = (row - y0)[:, None]
    a = atlas[y0, x0]; b = atlas[y0, x0 + 1]; c = atlas[y0 + 1, x0]; e = atlas[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + e * fx) * fy
row = BASE - V[:, 2] / k
cell = 2.0  # 像素
def zbuf(u, depth, mode):
    iu = np.floor(u / cell).astype(int); iv = np.floor(row / cell).astype(int)
    key = (iu - iu.min()) * 100000 + (iv - iv.min())
    buf = {}
    order = np.argsort(depth if mode == 'min' else -depth)
    best = np.full(key.max() + 1, np.nan)
    # 每個格子的最前面深度
    uk, first = np.unique(key[order], return_index=True)
    best[uk] = depth[order][first]
    # 3x3 鄰格取最前面，避免小洞
    return key, best
tol = 0.02  # 公尺
views = []
# 正面：相機在 -Y
colF = FCX + V[:, 0] / k
key, best = zbuf(colF, V[:, 1], 'min'); visF = V[:, 1] <= best[key] + tol
views.append((np.clip(-N[:, 1], 0, 1), visF, samp(colF, row)))
# 背面：相機在 +Y，左右相反
colB = BCX - V[:, 0] / k
key, best = zbuf(colB, -V[:, 1], 'min'); visB = -V[:, 1] <= best[key] + tol
views.append((np.clip(N[:, 1], 0, 1), visB, samp(colB, row)))
# 左側（+X）和右側（-X）都用側面圖
colS = SCX + V[:, 1] / k
key, best = zbuf(colS, -V[:, 0], 'min'); visL = -V[:, 0] <= best[key] + tol
views.append((np.clip(N[:, 0], 0, 1), visL, samp(colS, row)))
key, best = zbuf(colS, V[:, 0], 'min'); visR = V[:, 0] <= best[key] + tol
views.append((np.clip(-N[:, 0], 0, 1), visR, samp(colS, row)))
num = np.zeros((len(V), 3)); den = np.zeros(len(V)); num2 = np.zeros((len(V), 3)); den2 = np.zeros(len(V))
for w, vis, c in views:
    ww = w ** 5
    num += (ww * vis)[:, None] * c; den += ww * vis
    num2 += ww[:, None] * c; den2 += ww
C = np.where(den[:, None] > 1e-4, num / np.maximum(den, 1e-9)[:, None], num2 / np.maximum(den2, 1e-9)[:, None])
print('no-visible verts', (den <= 1e-4).sum(), 'of', len(V))
np.savez(D + '/hull.npz', v=V.astype(np.float32), f=F, c=(C / 255).astype(np.float32))
