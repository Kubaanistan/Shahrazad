"""第2号（タブロイド判・オブジェクト中心の配置）を組むための共通の部品。
面ごとの定義は scripts/issue2_pages.py にあり、ここは原稿の読み出しと、面の組み立て・撮影を受け持つ。
原稿は drafts/dai2gou_handoff_pack.md（本人から受け取った一式）から読むので、文面は一字も変えない。
"""
import re, json, html, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path('.').resolve()
SRC1 = (ROOT / 'paper/index.html').read_text(encoding='utf-8')            # 創刊号（見た目の指定を引き継ぐ）
PACK = (ROOT / 'drafts/dai2gou_handoff_pack.md').read_text(encoding='utf-8')
ENGINE = (ROOT / 'scripts/layout_engine.js').read_text(encoding='utf-8')

W, H, PAD = 1032, 1534, dict(t=20, r=24, b=22, l=24)
CW, CH = W - PAD['l'] - PAD['r'], H - PAD['t'] - PAD['b']                  # 984 × 1492
L = 22                                                                     # 一行の高さ
COLW, GUT = 184, 16
def colx(c): return (c - 1) * (COLW + GUT)

def pack_lines(title_part):
    """一式の中で、見出し（#### ■ …）に title_part を含む記事の行を返す。次の見出しか連動の項目の手前まで。"""
    lines = PACK.split('\n')
    i = next(k for k, l in enumerate(lines) if l.startswith('#### ') and title_part in l)
    out = []
    for l in lines[i + 1:]:
        if l.startswith('#') or l.startswith('* **🔗'):
            break
        if l.strip():
            out.append(l.strip())
    return out

def pack_paras(title_part):
    """記事の本文の段落（副見出しや写真説明の行を除く）。"""
    return [l for l in pack_lines(title_part) if not l.startswith('**')]

def pack_field(title_part, label):
    """「**副見出し：** …」のような行の中身。"""
    for l in pack_lines(title_part):
        m = re.match(r'\*\*%s[：:]\*\*\s*(.*)' % re.escape(label), l)
        if m:
            return m.group(1)
    return None

EXTRA_CSS = """
<style>
/* ---- 第2号：タブロイド判の面と、オブジェクトの置き方 ---- */
html,body{background:var(--desk)}
.face.tface{width:%(W)dpx;height:%(H)dpx;padding:%(pt)dpx %(pr)dpx %(pb)dpx %(pl)dpx;display:block;margin:0 auto;box-shadow:none;--green:#8a1a1a}
#canvas,.canvas{position:relative;width:%(CW)dpx;height:%(CH)dpx}
.obj{position:absolute;margin:0}
.obj-rule{background:var(--rule)}
.obj-photo .photo{margin:0;display:flex;flex-direction:column;box-sizing:border-box}
.obj-photo .im{flex:none}
.obj-photo .im img{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover}
.obj-photo.toon .photo{background:var(--paper)}
.obj-photo.toon .im::after{display:none}
.obj-photo.toon .im img{filter:grayscale(1) contrast(1.15);mix-blend-mode:multiply;object-fit:contain}
.obj-photo.toon figcaption{font-family:var(--jp);font-weight:800;font-size:12.6px;line-height:1.5;text-align:center;padding:4px 4px 2px}
.obj-headline h1,.obj-headline h2,.obj-headline h3,.obj-headline p{margin:0}
.over-hl{font-family:var(--jp);font-weight:800;font-size:38px;line-height:1.16;color:var(--paper);padding:34px 14px 10px;background:linear-gradient(to bottom,rgba(23,21,18,0),rgba(23,21,18,.86) 42%%);text-shadow:0 1px 2px rgba(0,0,0,.6)}
.obj-box{background:var(--paper);border:1px solid var(--rule);box-shadow:3px 3px 0 rgba(23,21,18,.35);box-sizing:border-box}
.obj-box .in{padding:8px 10px;height:100%%;box-sizing:border-box}
.obj-box p{margin:0;text-align:justify}
.obj-mini p{margin:0;text-align:justify}
.obj-ad .ad{height:100%%;box-sizing:border-box}
.seg{position:absolute;overflow:hidden;font-size:14.1px;line-height:%(L)dpx}
.seg p{margin:0;text-indent:1em;text-align:justify;text-justify:inter-character;line-height:%(L)dpx}
.seg p.cont{text-indent:0}
.seg p.split{text-align-last:justify}
.seg i.fl{display:block}
/* 題字まわり（1面） */
.tface .mastrow{display:flex;gap:12px;margin-top:8px;position:relative}
.tface .ear{flex:0 0 176px;min-width:0}
.tface .ear .it{padding:5px 0 6px}
.tface .ear .it.first{border-top:0;padding-top:0}
.tface .mast .name-ar{font-size:96px;line-height:1;padding:2px 0 30px}
.tface .mast .name-jp{font-size:35px;letter-spacing:.14em}
.tface .mast .kind{font-size:14px}
.tface .motto{font-size:13.5px}
.tface .idx{margin:0;padding:0}
.tface .idx li{font-size:11.6px}
.tface .dateline{margin-top:6px}
.deck{font-family:var(--go);font-weight:900;font-size:20px;line-height:1.3}
.sub{font-family:var(--jp);font-weight:800;font-size:14.5px;line-height:1.5;border-top:3px solid var(--rule);border-bottom:1px solid var(--rule);padding:5px 0 6px}
.obj-mini p.kotowari{text-align:center}
.hitokoto p{font-size:14.5px;line-height:25px;text-indent:1em}
.hitokoto .hl-m{font-size:23px;margin:4px 0 8px}
.obj-mini.otoshi{border-top:3px double var(--rule);border-bottom:1px solid var(--rule);padding:5px 0 6px;box-sizing:border-box}
.h2s{font-family:var(--jp);font-weight:800;line-height:1.25;margin:0}
.deck2{font-family:var(--go);font-weight:900;font-size:14.5px;line-height:1.35;margin-top:3px}
.obj-mini.dan{border-top:3px double var(--rule);padding-top:5px;box-sizing:border-box}
.obj-mini.dan .price li{margin-bottom:3px;text-align:justify}
.obj-mini.dan .prog li{padding:2px 0;font-size:13.14px;line-height:1.55}
.obj-mini.dan .price{font-size:13.14px;line-height:1.55}
.obj-mini.dan .prog li b{flex:0 0 3.6em}
.hitokoto.yoko p{column-count:2;column-gap:16px;font-size:14.36px;line-height:24px}
.hitokoto.yoko .hl-m{margin:3px 0 6px}
.obj-mini p.tsuzuku{text-align:right}
.obj-mini.dan.yoko2 .prog li b{flex:0 0 4.4em}
.tsuzuku{font-family:var(--go);font-weight:900;font-size:11.5px;line-height:22px;text-align:right}
.kara{font-family:var(--go);font-weight:900;font-size:11.5px;letter-spacing:.08em}
.seg p.q{font-family:var(--go);font-weight:700;text-indent:0}
.obj-mini.dan p.kome{font-size:13.14px;line-height:1.55;text-align:justify}
.obj-mini.dan p.kome.k15{font-size:12.26px}
.h1b{font-family:var(--jp);font-weight:800;line-height:1.2;margin:0}
.byline{font-family:var(--go);font-weight:700;font-size:12px;margin-top:3px}
.kaisetsu h5{font-family:var(--go);font-weight:900;font-size:13px;margin:0 0 1px}
.kaisetsu p{font-size:12.6px;line-height:1.55;text-align:justify;margin:0 0 6px}
.kaisetsu.cols3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:0 16px}
.kaisetsu.cols3 p{font-size:13.3px;line-height:20px}
.fubutsu h5{font-family:var(--go);font-weight:900;font-size:14px;margin:0 0 2px}
.fubutsu p{font-size:13.9px;line-height:22px;text-align:justify;margin:0 0 9px}
.kaisetsu.one p{font-size:13px;line-height:20px;margin:0}
.kaisetsu.cols3 h5{font-size:13.5px;margin-bottom:3px}
.kaisetsu.cols2{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}
.seg p.lt{font-family:var(--go);font-weight:900;text-indent:0}
.shidan{display:grid;grid-template-columns:repeat(4,1fr);gap:0 18px}
.shidan h5{font-family:var(--go);font-weight:900;font-size:13.5px;margin:0}
.shidan .by{font-size:11.5px;line-height:1.5;margin:0 0 3px}
.shidan .ar{font-size:19px;line-height:1.7;text-align:center;margin:2px 0 4px;font-weight:700}
.shidan .yaku{font-size:12.4px;line-height:19px;text-align:justify;margin:0}
.tosho h5{font-family:var(--go);font-weight:900;font-size:13px;line-height:1.4;margin:0 0 3px}
.tosho p{font-size:13.14px;line-height:20px;text-align:justify;margin:0}
.tosho .teisei p{font-size:12.26px;line-height:19px}
.tosho p.by{text-align:right;margin:1px 0 4px}
.tosho p.rp{border-top:1px dotted var(--rule);padding-top:3px}
.tosho p b{font-family:var(--go)}
.teisei{display:grid;grid-template-columns:repeat(3,1fr);gap:0 16px}
.musubi{text-align:center}
.musubi .ar{font-size:20px;font-weight:700;line-height:1.5;text-align:center;margin:0}
.obj-mini .musubi p.small{text-align:center}
.yokoku ul{list-style:none;margin:0;padding:0;font-size:12.6px;line-height:1.6}
.yokoku li{border-bottom:1px dotted var(--rule)}
.seclabel{font-family:var(--go);font-weight:900;font-size:17px;letter-spacing:.06em;border-bottom:3px double var(--rule);padding-bottom:3px}
.obj.adfull .waku{position:absolute;left:42px;top:42px;width:948px;height:1450px;overflow:hidden}
.obj.adfull .waku img{display:block;width:948px;height:auto}
.obj.adfull svg{position:absolute;left:0;top:0;width:100%%;height:100%%}
.adcredit{font-family:var(--go);font-weight:700;font-size:11.5px;line-height:1.6;text-align:center;border-top:1px solid var(--rule);padding-top:5px}
.obj-mini.butai p{font-size:12.26px;line-height:19px;text-align:justify;text-indent:1em;margin:0}
.iwashi{position:relative;width:100%%;height:100%%;box-sizing:border-box;--ao:#1d5560;--aka:#b23a2a;--ki:#e0aa2e;color:var(--ink);overflow:hidden}
.iwashi svg.e{position:absolute;left:0;top:0;width:100%%;height:100%%}
.iwashi .t{position:absolute;left:0;right:0;text-align:center;margin:0}
.iwashi .kou{position:absolute;right:54px;top:48px;font-family:var(--go);font-weight:900;font-size:17px;margin:0}
.iwashi .arab{top:62px;font-size:92px;line-height:1;font-weight:700;color:var(--aka)}
.iwashi .dai{top:734px;font-family:var(--jp);font-weight:800;font-size:76px;line-height:1.1;white-space:nowrap}
.iwashi .obi{top:848px;left:70px;right:70px;background:var(--aka);color:var(--paper);font-family:var(--go);font-weight:900;font-size:34px;line-height:1.3;padding:14px 10px 15px}
.iwashi .bun{top:958px;left:100px;right:100px;font-family:var(--jp);font-weight:800;font-size:22px;line-height:1.72;text-align:center}
.iwashi .mise{top:1352px;font-family:var(--go);font-weight:900;font-size:22px;line-height:1.6}
.iwashi .mise small{display:block;font-family:var(--jp);font-weight:500;font-size:16px}
.iwashi .chu{top:1452px;left:70px;right:70px;font-family:var(--go);font-weight:700;font-size:11.5px;line-height:1.5}
.iwashi .maru{position:absolute;left:88px;top:470px;width:206px;height:206px;border-radius:50%%;background:var(--ao);color:var(--paper);display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-12deg);font-family:var(--go);font-weight:900;font-size:21px;line-height:1.35;text-align:center;box-shadow:0 0 0 5px var(--paper),0 0 0 8px var(--ao)}
.iwashi .maru b{font-size:52px;line-height:1.05;font-family:var(--jp)}
.kotowari{font-family:var(--go);font-weight:700;font-size:10.8px;line-height:1.5;border-top:1px solid var(--rule);padding-top:3px;text-align:center}
</style>
""" % dict(W=W, H=H, pt=PAD['t'], pr=PAD['r'], pb=PAD['b'], pl=PAD['l'], CW=CW, CH=CH, L=L)

KIND_NAME = dict(photo='写真', headline='見出し', box='囲み', mini='小さな枠', ad='広告', flow='本文', runhead='柱')

def build(page_no, objects, G, overrides=None, scale=2):
    """一面を組み、paper2/pNN.html と out/2gou_pNN.jpg を作り、重なりの一覧と本文の過不足を返す。"""
    page = dict(w=W, h=H, contentW=CW, contentH=CH, colW=COLW, gutter=GUT, line=L, gridTop=G, fontSize=13.5, minChars=10,
                kindName=KIND_NAME, overrides=overrides or [], objects=objects)
    head = SRC1[:SRC1.index('<style>')] + '<style>' + '\n'.join(re.findall(r'<style>(.*?)</style>', SRC1, flags=re.S)) + '</style>\n'
    head = head.replace('<title>シャハラザードの夜 創刊号</title>', '<title>シャハラザードの夜 第2号 %d面</title>' % page_no)
    body = '</head>\n<body>\n<section class="face tface" aria-label="%d面"><div id="canvas"></div></section>\n<script>window.PAGE_DEF=%s;</script>\n' % (page_no, json.dumps(page, ensure_ascii=False))
    doc = head + EXTRA_CSS + body + '<script>' + ENGINE + '</script>\n</body>\n</html>\n'
    outdir = ROOT / 'paper2'; outdir.mkdir(exist_ok=True)
    (outdir / ('p%02d.html' % page_no)).write_text(doc, encoding='utf-8')
    fd = str((ROOT / 'paperfonts/node_modules/@fontsource').resolve())
    links = "".join('<link rel="stylesheet" href="file://%s/%s">\n' % (fd, c) for c in ['amiri/arabic-400.css','amiri/arabic-700.css','aref-ruqaa/arabic-400.css','aref-ruqaa/arabic-700.css','shippori-mincho/500.css','shippori-mincho/800.css','zen-kaku-gothic-new/700.css','zen-kaku-gothic-new/900.css'])
    shot = re.sub(r'<link[^>]*fonts\.g[^>]*>\n?', '', head).replace('<style>', links + '<style>', 1) + EXTRA_CSS + body + '<script id="eng" type="text/plain">' + ENGINE.replace('</', '<\\/') + '</script>\n</body>\n</html>\n'
    tmp = outdir / '_shot.html'; tmp.write_text(shot, encoding='utf-8')
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=scale)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(tmp)); pg.wait_for_timeout(1500); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(700)
        pg.evaluate("(0,eval)(document.getElementById('eng').textContent.replace(/<\\\\\\//g,'</'))"); pg.wait_for_timeout(400)
        rep = pg.evaluate("window.LAYOUT_REPORT")
        (outdir / 'baked').mkdir(exist_ok=True)
        (outdir / 'baked' / ('p%02d.html' % page_no)).write_text(pg.evaluate("document.getElementById('canvas').innerHTML"), encoding='utf-8')
        png = ROOT / 'out' / ('2gou_p%02d.png' % page_no)
        pg.locator('.tface').screenshot(path=str(png))
        b.close()
    tmp.unlink()
    from PIL import Image
    Image.open(png).convert('RGB').save(ROOT / 'out' / ('shahrazad_2gou_%dmen.jpg' % page_no), quality=88, optimize=True); png.unlink()
    (ROOT / 'out' / ('2gou_p%02d_report.json' % page_no)).write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
    print('errors', errs)
    print('problems'); [print('  ', x) for x in rep['problems']]
    print('notes'); [print('  ', x) for x in rep['notes']]
    for c in rep['collisions']: print('collision', c.get('type'), c.get('win'), '>', c.get('lose'), '|', c.get('reason'))
    for f in rep['flows']: print('flow', f['id'], 'overflow', f['overflowChars'], 'slack', f['slackLines'], [(s['col'], s['top'], s['bottom'], s['lines'], s['used']) for s in f['segments']])
    for r in rep['rects']:
        if r['kind'] != 'flow': print('rect', r['id'], r['x'], r['y'], r['w'], r['h'])
    return rep
