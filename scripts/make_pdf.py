# 紙面をPDFにする。1面を1ページとし、文字は文字のまま書き出す（選択と検索ができ、拡大しても崩れない）。
# 画面用の写真の加工（色づけ、網点）は、PDFでは重くなるので、写真そのものに焼き込んでから組む。
import re, pathlib, shutil
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
root = pathlib.Path('.').resolve(); src = root / 'paper/index.html'; out = root / 'out/shahrazad_no_yoru.pdf'
site = root / 'out/_pdfsite'; shutil.rmtree(site, ignore_errors=True); (site / 'photos').mkdir(parents=True)
PAPER = np.array([0xec, 0xe3, 0xcd], dtype=np.float32)
for f in sorted((root / 'paper/photos').glob('*.jpg')):
    g = np.asarray(Image.open(f).convert('L'), dtype=np.float32)
    if f.name.startswith('t'):       # 風刺画：白地を紙の色になじませる
        g = np.clip((g - 128) * 1.12 + 128, 0, 255)
        rgb = g[..., None] / 255.0 * PAPER
    else:                            # 写真：少し硬く、わずかに茶色く、網点を重ねる
        g = np.clip((g - 128) * 1.12 + 128, 0, 255)
        rgb = np.stack([g * 1.077, g * 1.045, g * 0.986], -1)
        h, w = g.shape; per = max(4, round(w / 240)); yy, xx = np.mgrid[0:h, 0:w]
        d = np.hypot((xx % per) - per / 3, (yy % per) - per / 3)
        a = np.clip((per * 0.37 - d) / (per * 0.17), 0, 1) * 0.3
        rgb = rgb * (1 - a[..., None]) + rgb * (np.array([23, 21, 18], dtype=np.float32) / 255.0) * a[..., None]
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(site / 'photos' / f.name, quality=84)
fd = str(pathlib.Path('paperfonts/node_modules/@fontsource').resolve())
links = "".join('<link rel="stylesheet" href="file://%s/%s">\n' % (fd, c) for c in ['amiri/arabic-400.css','amiri/arabic-700.css','aref-ruqaa/arabic-400.css','aref-ruqaa/arabic-700.css','shippori-mincho/500.css','shippori-mincho/800.css','zen-kaku-gothic-new/700.css','zen-kaku-gothic-new/900.css'])
html = re.sub(r'<link[^>]*fonts\.g[^>]*>\n?', '', src.read_text(encoding='utf-8')).replace('<style>', links + '<style>', 1).replace('<html lang="ja">', '<html lang="ja" data-single>', 1)
(site / 'index.html').write_text(html, encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width':1340,'height':1000})
    pg.goto('file://'+str(site / 'index.html')); pg.wait_for_timeout(1500); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(900)
    H = pg.evaluate("Math.round(document.getElementById('face-p1').getBoundingClientRect().height)")
    # 上下の飾り帯はSVGの繰り返し模様で、そのままだとPDFで面いっぱいの画像になる。高精細の小さな画像一こまに置き換える。
    import base64
    hp = b.new_page(viewport={'width':400,'height':200}, device_scale_factor=8)
    hp.goto('file://'+str(site / 'index.html')); hp.wait_for_timeout(600)
    hp.evaluate("(()=>{document.body.innerHTML='<div id=\"ornprobe\" style=\"position:fixed;left:0;top:0;width:28px;height:14px;background:var(--stars) 0 0/28px 14px repeat-x #ece3cd\"></div>'})()")
    tile = base64.b64encode(hp.locator('#ornprobe').screenshot(type='png')).decode(); hp.close()
    pg.evaluate("document.getElementById('stage').classList.remove('is-3d')")
    pg.add_style_tag(content="""
      @page{size:1280px %dpx;margin:0}
      html,body{margin:0!important;padding:0!important;background:#ece3cd!important}
      #bar,#reader{display:none!important}
      .zoomer{zoom:1!important;width:1280px!important;padding:0!important;margin:0!important}
      .sheets,.sheet{display:block!important}
      .face{background:#ece3cd!important;box-shadow:none!important;height:%dpx!important;min-height:0!important;box-sizing:border-box;break-after:page;page-break-after:always;overflow:hidden;transform:none!important}
      .photo img,.toon img{filter:none!important;mix-blend-mode:normal!important}
      .photo .im::after{display:none!important}
      .orn{background:url(data:image/png;base64,TILE) center/28px 14px repeat-x!important}
    """.replace('TILE', tile) % (H, H))
    pg.evaluate("document.querySelectorAll('.face').forEach(f=>{f.inert=false;f.removeAttribute('aria-hidden')})")
    pg.wait_for_timeout(500)
    pg.emulate_media(media='print')
    pg.pdf(path=str(out), width='1280px', height='%dpx' % H, print_background=True, prefer_css_page_size=True, margin={'top':'0','right':'0','bottom':'0','left':'0'})
    b.close()
shutil.rmtree(site)
print(out, round(out.stat().st_size / 1048576, 1), 'MB', 'page height', H)
