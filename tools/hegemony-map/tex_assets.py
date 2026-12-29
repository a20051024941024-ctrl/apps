# 把 Muse 的原圖（tools/hegemony-art/muse1/terrain、sprites，12-29 傍晚照武將圖畫風重做的那一版）做成試看版用的小圖
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np, glob, os
A = '/home/claude/apps/tools/hegemony-art/muse1/'; O = '/home/claude/apps/hegemony/tex/'
# 名字：(想要的平均色, 往那個顏色靠幾成, 對比倍數, 飽和度倍數, 要不要把大塊的明暗不均抹平)
T = {'plain': ('b9c070', .55, .8, .82, 1), 'forest': ('5f9446', .45, .7, .9, 1), 'steppe': ('cdc86c', .5, 1.0, .85, 1), 'hills': ('a4875c', .3, .75, .95, 1), 'desert': ('ecc56a', .4, 1.2, 1.0, 1), 'peak': ('8f8c8a', .2, .85, 1.0, 1), 'sea': ('1f7391', .5, 1.3, 1.0, 1)}
for n, (hx, mv, k, sat, flat) in T.items():
    im = Image.open(A + 'terrain/ter_%s.png' % n).convert('RGB').resize((512, 512), Image.LANCZOS); im = ImageEnhance.Color(im).enhance(sat)
    a = np.asarray(im).astype(float)
    if flat:   # 一張圖裡這邊亮那邊暗，重複鋪的時候會看到一格一格的。把很大範圍的明暗差拿掉（接成 3×3 再糊，邊緣才接得起來）
        big = Image.fromarray(np.tile(a, (3, 3, 1)).astype('uint8')).filter(ImageFilter.GaussianBlur(70)); low = np.asarray(big).astype(float)[512:1024, 512:1024]
        a = a - low + low.mean((0, 1))
    m = a.mean((0, 1)); want = np.array([int(hx[i:i + 2], 16) for i in (0, 2, 4)], float); tgt = m + (want - m) * mv
    Image.fromarray(np.clip((a - m) * k + tgt, 0, 255).astype('uint8')).save(O + 'ter_%s.webp' % n, quality=84, method=6)
for f in sorted(glob.glob(A + 'sprites/spr_*.png')):
    n = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGBA'); bb = im.getbbox(); w = bb[2] - bb[0]; h = bb[3] - bb[1]; s = max(w, h)
    sq = Image.new('RGBA', (s, s), (0, 0, 0, 0)); sq.paste(im.crop(bb), ((s - w) // 2, (s - h) // 2)); sq.resize((256, 256), Image.LANCZOS).save(O + n + '.webp', quality=88, method=6)
print('assets ok')
