# 把正式版 index.html 改成「地圖往南畫」的版本（座標不變，世界高度從 60 個緯度變 100 個）
import json,re,sys
src=open('/home/claude/apps/hegemony/index.html',encoding='utf-8').read(); s=src
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
E=json.load(open('ext.json')); LAND=json.load(open('LAND3.json'))
# 海岸線
i=s.index('const LAND = '); j=s.index('];',i)+2; s=s[:i]+'const LAND = '+json.dumps(LAND,separators=(',',':'))+';'+s[j:]
# 國家和城市
m=re.search(r"const NATSRC = (\{.*?\});\n",s,re.S); N=json.loads(m.group(1))
BON={'srivijaya':{'gold':.2},'som':{'gold':.15},'bun':{'food':.1},'kil':{'gold':.2},'zim':{'gold':.15},'kon':{},'mala':{'def':.05},'jav':{'food':.15,'gold':.1},'sun':{'def':.1,'gold':.05},'bru':{'gold':.1,'def':.05}}
for id in E['add']:
    f=E['F'][id]; sp=E['SP'][id]
    N['N'].append([id,f['name'],f['full'],E['NC'][id],E['CAP'][id],E['DM'][id],sp[0],sp[1],f['aggr'],f['diff'],f['blurb'],BON[id],E['CC'].get(id,'')])
have={c[0] for c in N['C']}
for c in E['newC']:
    if c[0] not in have: N['C'].append(c)
N['R']+= [r for r in E['REALMS'] if r[0] in E['add']]
s=s[:m.start(1)]+json.dumps(N,ensure_ascii=False,separators=(',',':'))+s[m.end(1):]
# 世界高度
sub("WH = 60 * K * LATK,","WH = 100 * K * LATK, WH0 = 60 * K * LATK, NP0 = 3153,")
sub("if (NP === 3153) { HIGH.clear();","if (NP >= NP0) { HIGH.clear();")
sub("if (z >= 1.5 && NP === 3153) for","if (z >= 1.5 && NP >= NP0) for")
# 地形、密度、地區名（只影響新切的地）
sub("function terrOf(lon, lat) { const inb = (a, b, c, d) => lon >= a && lon <= b && lat >= c && lat <= d;","function terrOf(lon, lat) { const inb = (a, b, c, d) => lon >= a && lon <= b && lat >= c && lat <= d;\n  if (lat < 4 || (lon > 116 && lat < 20)) { if (inb(27, 31, -32, -28)) return 3; if (inb(12, 26, -28, -18)) return 4; if (inb(9, 30, -5, 4) || inb(43, 51, -26, -11.5) || inb(94, 128, -11, 4) || inb(116, 127, 4, 20)) return 1; if (inb(-14, 52, -36, 4)) return 2; }")
sub("function gapOf(lon, lat) { const inb = (a, b, c, d) => lon >= a && lon <= b && lat >= c && lat <= d;","function gapOf(lon, lat) { const inb = (a, b, c, d) => lon >= a && lon <= b && lat >= c && lat <= d;\n  if (inb(94, 128, -11, 4) || inb(116, 127, 4, 20)) return 11.5; if (lat < 4) return inb(36, 46, -12, 4) ? 13.5 : inb(43, 51, -26, -11.5) ? 16 : 19;")
sub("const REG = [","const REG = [['馬來半島', 101.2, 104.8, 1.2, 4], ['蘇門答臘', 94, 106.6, -6.2, 6], ['爪哇', 105, 116, -9.2, -5.6], ['婆羅洲', 108.5, 119.5, -4.6, 7.6], ['蘇拉威西', 118.6, 125.6, -6, 2], ['菲律賓', 116.5, 127, 4.5, 19.8], ['索馬利亞', 41, 52, -2, 4], ['大湖', 28, 36, -5, 4], ['東非海岸', 36, 42, -12, 4], ['剛果', 8, 30, -6, 4], ['辛巴威高原', 25, 34, -23, -16], ['馬達加斯加', 43, 51, -26, -11.5], ['莫三比克', 30, 41, -27, -10], ['安哥拉', 10, 24, -18, -6], ['喀拉哈里', 16, 27, -28, -17], ['納米比', 10, 18, -29, -17], ['贊比西', 20, 41, -20, -5], ['南非', 14, 34, -36, -22], ")
# 渡口
sub("FERRY.push(['卡特加特海峽', 10.6, 57.5, 11.9, 57.7]);","FERRY.push(['卡特加特海峽', 10.6, 57.5, 11.9, 57.7]);\nconst FERRY2 = [['麻六甲海峽', 102.2, 2.2, 101.6, 1.8], ['巽他海峽', 105.7, -5.8, 105.9, -6.2], ['爪哇海航路', 111.5, -6.6, 111.7, -3.0], ['望加錫海峽', 117.6, -0.8, 119.4, -0.8], ['蘇祿海航路', 119.2, 5.3, 122.0, 6.9], ['米沙鄢航路', 124.6, 8.6, 124.0, 12.9], ['巴士海峽', 120.9, 21.9, 121.2, 18.7], ['莫三比克海峽', 40.6, -15.9, 44.3, -16.2]]; /* 12-28 往南畫的時候加的 */")
open('wide_base.html','w',encoding='utf-8').write(s)
js=s.split('<script>')[-1].split('</script>')[0]; open('wide_base.js','w').write(js); print(len(s), len(N['N']), len(N['C']))
