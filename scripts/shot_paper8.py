import sys, re, pathlib
from playwright.sync_api import sync_playwright
src = pathlib.Path(sys.argv[1]).resolve(); outdir = pathlib.Path(sys.argv[2]).resolve(); scale = float(sys.argv[3]); tag = sys.argv[4]
fd = str(pathlib.Path('paperfonts/node_modules/@fontsource').resolve())
links = "".join('<link rel="stylesheet" href="file://%s/%s">\n' % (fd, c) for c in ['amiri/arabic-400.css','amiri/arabic-700.css','aref-ruqaa/arabic-400.css','aref-ruqaa/arabic-700.css','shippori-mincho/500.css','shippori-mincho/800.css','zen-kaku-gothic-new/700.css','zen-kaku-gothic-new/900.css'])
html = re.sub(r'<link[^>]*fonts\.g[^>]*>\n?', '', src.read_text(encoding='utf-8')).replace('<style>', links + '<style>', 1).replace('<html lang="ja">', '<html lang="ja" data-single>', 1)
tmp = src.parent / '_shot.html'; tmp.write_text(html, encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width':1340,'height':1000}, device_scale_factor=scale)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://'+str(tmp)); pg.wait_for_timeout(1500); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(800)
    pg.add_style_tag(content="#bar{display:none!important}")
    hs = pg.evaluate("[1,2,3,4,5,6,7,8].map(n=>Math.round(document.getElementById('face-p'+n).getBoundingClientRect().height))")
    nat = pg.evaluate("""()=>{const st=document.getElementById('stage');st.classList.remove('is-3d');const r=[1,2,3,4,5,6,7,8].map(n=>Math.round(document.getElementById('face-p'+n).getBoundingClientRect().height));st.classList.add('is-3d');return r}""")
    print('equalized', hs, 'natural', nat, 'errors', errs)
    H = max(hs)
    pg.evaluate("document.getElementById('stage').classList.remove('is-3d')")
    for n in (1,2,3,4,5,6,7,8):
        pg.evaluate("(a)=>{document.querySelectorAll('.face').forEach(f=>{f.style.display=(f.id==='face-p'+a[0])?'flex':'none';f.style.minHeight=a[1]+'px';});}", [n, H])
        pg.wait_for_timeout(200)
        pg.locator('#face-p%d' % n).screenshot(path=str(outdir / ('shahrazad_%s_p%d.png' % (tag, n))))
    b.close()
tmp.unlink()
