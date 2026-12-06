# 用法：python3 tools/bump_ver.py shanhai   → 更新 index.html 裡的 VER 和 version.txt（讓手機自動換新版）
import sys,re,time
d=sys.argv[1]; v=str(int(time.time()))
p=f'{d}/index.html'; s=open(p).read()
s=re.sub(r"const VER = '\d+';",f"const VER = '{v}';",s); s=re.sub(r'art\.js\?v=\d+',f'art.js?v={v}',s)
open(p,'w').write(s); open(f'{d}/version.txt','w').write(v); print(v)
