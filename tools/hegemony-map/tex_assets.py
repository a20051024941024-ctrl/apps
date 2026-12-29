# 把 Muse 的原圖（tools/hegemony-art/muse1/）做成試看版用的小圖：地面質感調色、小圖裁邊縮小
from PIL import Image, ImageEnhance
import numpy as np, glob, os
A = '/home/claude/apps/tools/hegemony-art/muse1/'; O = '/home/claude/apps/hegemony/tex/'
# 名字：(目標平均色, 對比倍數, 飽和度倍數)。顏色往武將頁那種暖色、傍晚的光靠：草更綠更暖、海更亮更藍綠、岩石不要偏藍
T = {'plain': ('b9c070', 1.9, 1.25), 'forest': ('5f9446', .8, 1.15), 'steppe': ('cdc86c', 1.5, 1.2), 'hills': ('a4875c', 1.0, 1.15), 'desert': ('ecc56a', 1.6, 1.2), 'peak': ('8f8c8a', 1.25, .45), 'sea': ('1f7391', 1.5, 1.2)}
for n, (hx, k, sat) in T.items():
    im = Image.open(A + 'terrain/ter_%s.png' % n).convert('RGB').resize((512, 512), Image.LANCZOS); im = ImageEnhance.Color(im).enhance(sat)
    a = np.asarray(im).astype(float); m = a.mean((0, 1)); want = np.array([int(hx[i:i + 2], 16) for i in (0, 2, 4)], float)
    Image.fromarray(np.clip((a - m) * k + want, 0, 255).astype('uint8')).save(O + 'ter_%s.webp' % n, quality=84, method=6)
for f in sorted(glob.glob(A + 'sprites/spr_*.png')):
    n = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGBA'); bb = im.getbbox(); w = bb[2] - bb[0]; h = bb[3] - bb[1]; s = max(w, h)
    sq = Image.new('RGBA', (s, s), (0, 0, 0, 0)); sq.paste(im.crop(bb), ((s - w) // 2, (s - h) // 2)); sq = sq.resize((256, 256), Image.LANCZOS)
    if n == 'spr_mountain':   # 原圖很藍，改成暖灰色的岩石、白雪
        al = sq.getchannel('A'); g = np.asarray(ImageEnhance.Color(sq.convert('RGB')).enhance(.18)).astype(float); lum = g.mean(2, keepdims=True) / 255
        g = g * np.where(lum > .72, [1.0, 1.0, 1.0], [1.08, .98, .86]); sq = Image.fromarray(np.clip(g, 0, 255).astype('uint8')); sq.putalpha(al)
    sq.save(O + n + '.webp', quality=86, method=6)
print('assets ok')
