"""タブロイド判・オブジェクト中心の配置の試し。創刊号の記事を使って一面を組み、画像と重なりの一覧を出す。
  python3 -I scripts/build_trial.py
出力：trial/index.html、out/shiken_tabloid.png、out/shiken_report.json
記事の文章は paper/index.html から抜き出すので、創刊号の文面と一字も変わらない。
"""
import re, json, html, pathlib
from playwright.sync_api import sync_playwright

root = pathlib.Path('.').resolve()
src = (root / 'paper/index.html').read_text(encoding='utf-8')

def block(key):
    """data-read が key の要素の中身（HTML）を返す。"""
    m = re.search(r'<(\w+)\b[^>]*data-read="%s"[^>]*>' % re.escape(key), src)
    tag, i, depth = m.group(1), m.end(), 1
    for t in re.finditer(r'<(/?)%s\b[^>]*>' % tag, src[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return src[i:i + t.start()]

def paras(key):
    """記事の本文を、段落ごとの文字列の一覧で返す。"""
    b = block(key); tx = b[b.index('class="tx'):] if 'class="body tx' not in b else b[b.index('class="body tx'):]
    return [html.unescape(re.sub(r'<[^>]+>', '', p)).strip() for p in re.findall(r'<p>(.*?)</p>', tx, flags=re.S)]

def inner(key):
    return block(key).strip()

W, H, PAD = 1032, 1534, dict(t=20, r=24, b=22, l=24)
CW, CH = W - PAD['l'] - PAD['r'], H - PAD['t'] - PAD['b']      # 984 × 1492
G, L = 76, 22                                                   # 行の格子の起点と、一行の高さ
def gy(n): return G + n * L                                     # 格子のn行目の位置

B = gy(51)   # 「モスクと市場のあいだ」の下の端。本文77行がちょうど収まる位置
objects = [
  dict(id='runhead', kind='runhead', x=0, y=0, w=CW,
       html='<div class="orn" aria-hidden="true"></div><div class="runhead"><span>第3面</span><span class="name ar" lang="ar">ليالي شهرزاد</span><span>シャハラザードの夜　配置の試し（タブロイド判）</span></div>'),

  # ---- 真夜中の勝利速報：写真の上に見出しを載せる ----
  dict(id='victory-ph', kind='photo', article='victory', c=[1, 4], y=G, bottom=gy(16) + 6, img='../paper/photos/p8.jpg', pos='68% 30%',
       caption='否決の知らせに、寝間着のまま通りへ出て万歳を叫ぶ人々。'),
  dict(id='victory-hl', kind='headline', article='victory', over='victory-ph', x=0, y=0, w=10,
       why='見出しは短い文字だけなので写真の上に載せた。写真の下のほうは暗く、人物の顔にもかからない',
       html='<h2 class="over-hl">真夜中の勝利速報、<br>思わぬ窓から顔を出した幹部</h2>'),
  dict(id='victory-tx', kind='flow', article='victory', c=[1, 4], y=gy(17), lines=5, paras=paras('victory')),

  # ---- 凱旋パレード ----
  dict(id='parade-hl', kind='headline', article='parade', c=[5, 5], y=G,
       html='<h3 class="loudhl" style="font-size:17.5px;margin:0;padding:6px 10px 7px">凱旋パレードの車列順で、議会が三時間揉める</h3>'),
  dict(id='parade-tx', kind='flow', article='parade', c=[5, 5], y=dict(below='parade-hl', gap=6), lines=15, paras=paras('parade')),

  # ---- 英国婦人：写真が左の段へはみ出し、上では勝利速報の、下では「モスクと市場」の角に食い込む ----
  dict(id='lady-ph', kind='photo', article='lady', c=[4, 5], y=gy(19) + 10, bottom=gy(30), img='../paper/photos/p10.jpg', pos='56% 40%',
       caption='南の街道を行く英国の老婦人。',
       why='写真は記事の顔なので二段ぶんの幅を保ち、隣の記事の本文に避けてもらう'),
  dict(id='lady-hl', kind='headline', article='lady', c=[5, 5], y=dict(below='lady-ph', gap=8),
       html='<h3 class="hl-m" style="font-size:19px;margin:0">砂漠バスで来た英国婦人、ついに南へ歩き出す</h3>'),
  dict(id='lady-tx', kind='flow', article='lady', c=[5, 5], y=dict(below='lady-hl', gap=4), lines=13, paras=paras('lady')),

  # ---- 菓子屋 ----
  dict(id='sugar-hl', kind='headline', article='sugar', c=[5, 5], y=dict(below='lady-tx', gap=14),
       html='<h3 class="boxhl" style="font-size:16.5px;margin:0">ミーダーン地区の菓子屋、砂糖が尽きて戸を閉める</h3>'),
  dict(id='sugar-tx', kind='flow', article='sugar', c=[5, 5], y=dict(below='sugar-hl', gap=6), bottom=CH, paras=paras('sugar')),

  # ---- モスクと市場のあいだ：四段に流れる長い本文 ----
  dict(id='mosque-hl', kind='headline', article='mosque', c=[1, 3], y=gy(23) - 2,
       html='<h2 class="hl-xl" style="font-size:40px;margin:0">モスクと市場のあいだ</h2>'),
  dict(id='koyomi', kind='box', article='calendar', c=[3, 4], y=B - 170, bottom=B,
       why='囲みは形を崩せないので優先し、本文の右下の角を譲った',
       html='<div class="kakomi"><div><div class="tagline"><span class="tag">今月の暦</span></div>' + re.search(r'<div class="tx small">(.*?)</div>', inner('calendar'), flags=re.S).group(1).replace('<p>', '<p class="small">') + '</div><div>' + inner('iftar-food') + '</div></div>'),
  dict(id='mosque-tx', kind='flow', article='mosque', c=[1, 4], y=gy(23), bottom=B, paras=paras('mosque')),

  # ---- イワシの缶詰 ----
  dict(id='sardine-ph', kind='photo', article='sardine', c=[1, 1], y=B + 14, bottom=CH, img='../paper/photos/p9.jpg', pos='34% 50%',
       caption='店先に積まれた缶詰。値段は先週の半分である。'),
  dict(id='sardine-hl', kind='headline', article='sardine', c=[2, 4], y=B + 14,
       html='<h3 class="hl-m" style="font-size:24px;margin:0">買い占め商人の誤算、市場にイワシの缶詰があふれる</h3>'),
  dict(id='sardine-tx', kind='flow', article='sardine', c=[2, 4], y=dict(below='sardine-hl', gap=6), lines=5, paras=paras('sardine')),
  dict(id='ad-photo', kind='ad', article='ad-photo', c=[2, 4], y=dict(below='sardine-tx', gap=12), bottom=CH,
       html='<div class="ad ad--dash wide"><b>記念写真</b><p>歓迎パレードの日のご予約は、お早めに。二台目の車に乗られる方は、とくにお急ぎください。</p><small>マルジェ広場　写真館</small></div>'),

  # ---- 記事の境の線 ----
  dict(id='r1', kind='rule', x=792, y=G, w=0, h=gy(19) - G),                # 勝利速報と凱旋パレードのあいだ
  dict(id='r2', kind='rule', x=0, y=gy(22) + 8, w=584, h=0),                # 勝利速報の下
  dict(id='r3', kind='rule', x=792, y=gy(30) + 8, w=0, h=CH - gy(30) - 8),  # 4段目と5段目のあいだ
  dict(id='r4', kind='rule', c=[5, 5], y=dict(below='lady-tx', gap=6), h=0),# 英国婦人と菓子屋のあいだ
  dict(id='r5', kind='rule', x=0, y=B + 6, w=784, h=0),                     # モスクと市場の下
]
page = dict(w=W, h=H, contentW=CW, contentH=CH, colW=184, gutter=16, line=L, gridTop=G, fontSize=13.5, minChars=10,
            kindName=dict(photo='写真', headline='見出し', box='囲み', mini='小さな枠', ad='広告', flow='本文', runhead='柱'),
            overrides=[], objects=objects)

# 紙面の見た目の指定は、創刊号のものをすべて引き継ぐ（指定は <head> の外にも置かれているので、全部を集める）
head = src[:src.index('<style>')] + '<style>' + '\n'.join(re.findall(r'<style>(.*?)</style>', src, flags=re.S)) + '</style>\n'
head = head.replace('<title>シャハラザードの夜 創刊号</title>', '<title>シャハラザードの夜 配置の試し</title>')
css_extra = """
<style>
/* ---- 配置の試し：タブロイド判の面と、オブジェクトの置き方 ---- */
html,body{background:var(--desk)}
.face.tface{width:%dpx;height:%dpx;padding:%dpx %dpx %dpx %dpx;display:block;margin:0 auto;box-shadow:none}
#canvas{position:relative;width:%dpx;height:%dpx}
.obj{position:absolute;margin:0}
.obj-rule{background:var(--rule)}
.obj-photo .photo{margin:0;display:flex;flex-direction:column;box-sizing:border-box}
.obj-photo .im{flex:none}
.obj-photo .im img{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover}
.obj-headline h2,.obj-headline h3{margin:0}
.over-hl{font-family:var(--jp);font-weight:800;font-size:38px;line-height:1.16;color:var(--paper);padding:34px 14px 10px;background:linear-gradient(to bottom,rgba(23,21,18,0),rgba(23,21,18,.86) 42%%);text-shadow:0 1px 2px rgba(0,0,0,.6)}
.obj-box{background:var(--paper);border:1px solid var(--rule);box-shadow:3px 3px 0 rgba(23,21,18,.35);box-sizing:border-box}
.kakomi{display:grid;grid-template-columns:1fr 1fr;gap:0 16px;padding:8px 10px;height:100%%;box-sizing:border-box}
.kakomi p{margin:0;text-align:justify}
.obj-ad .ad{height:100%%;box-sizing:border-box}
.obj-ad .ad.wide{flex-direction:row;align-items:center;gap:14px;text-align:left;padding:6px 14px}
.obj-ad .ad.wide b{flex:none;font-size:22px}
.obj-ad .ad.wide p{margin:0;flex:1;font-size:13.5px;line-height:1.6}
.obj-ad .ad.wide small{flex:none;border-top:0;border-left:1px solid currentColor;padding:0 0 0 10px;margin:0}
.seg{position:absolute;overflow:hidden;font-size:13.5px;line-height:%dpx}
.seg p{margin:0;text-indent:1em;text-align:justify;text-justify:inter-character;line-height:%dpx}
.seg p.cont{text-indent:0}
.seg p.split{text-align-last:justify}
.seg i.fl{display:block}
</style>
""" % (W, H, PAD['t'], PAD['r'], PAD['b'], PAD['l'], CW, CH, L, L)
doc = head + css_extra + '</head>\n<body>\n<section class="face tface"><div id="canvas"></div></section>\n<script>window.PAGE_DEF=' + json.dumps(page, ensure_ascii=False) + ';</script>\n<script>' + (root / 'scripts/layout_engine.js').read_text(encoding='utf-8') + '</script>\n</body>\n</html>\n'
(root / 'trial').mkdir(exist_ok=True)
(root / 'trial/index.html').write_text(doc, encoding='utf-8')

# 画像と一覧を作る（フォントは手元のものを使う）
fd = str((root / 'paperfonts/node_modules/@fontsource').resolve())
links = "".join('<link rel="stylesheet" href="file://%s/%s">\n' % (fd, c) for c in ['amiri/arabic-400.css','amiri/arabic-700.css','aref-ruqaa/arabic-400.css','aref-ruqaa/arabic-700.css','shippori-mincho/500.css','shippori-mincho/800.css','zen-kaku-gothic-new/700.css','zen-kaku-gothic-new/900.css'])
shot = re.sub(r'<link[^>]*fonts\.g[^>]*>\n?', '', doc).replace('<style>', links + '<style>', 1)
shot = shot.replace('<script>' + (root / 'scripts/layout_engine.js').read_text(encoding='utf-8') + '</script>', '<script id="eng" type="text/plain">' + (root / 'scripts/layout_engine.js').read_text(encoding='utf-8').replace('</', '<\\/') + '</script>')
tmp = root / 'trial/_shot.html'; tmp.write_text(shot, encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + str(tmp)); pg.wait_for_timeout(1200); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(600)
    # フォントが入ってから組む（組んだあとで字幅が変わると、行の切れ目がずれるため）
    pg.evaluate("(0,eval)(document.getElementById('eng').textContent.replace(/<\\\\\\//g,'</'))"); pg.wait_for_timeout(300)
    rep = pg.evaluate("window.LAYOUT_REPORT")
    pg.locator('.tface').screenshot(path=str(root / 'out/shiken_tabloid.png'))
    b.close()
tmp.unlink()
(root / 'out/shiken_report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
print('errors', errs)
print('problems'); [print('  ', x) for x in rep['problems']]
print('notes'); [print('  ', x) for x in rep['notes']]
for c in rep['collisions']: print('collision', c.get('type'), c.get('win'), '>', c.get('lose'), c['area'], c.get('reason'))
for f in rep['flows']: print('flow', f['id'], 'overflow', f['overflowChars'], 'slack', f['slackLines'], [(s['col'], s['top'], s['bottom'], s['lines'], s['used']) for s in f['segments']])
for r in rep['rects']: print('rect', r)
