"""入口のページを画像に撮って確かめる。 python3 -I scripts/shot_site.py <siteフォルダ> <出力フォルダ>"""
import sys, pathlib, threading, http.server, functools
from playwright.sync_api import sync_playwright
site = pathlib.Path(sys.argv[1]).resolve(); out = pathlib.Path(sys.argv[2]).resolve()
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), h); srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for tag, w, hgt in (('sp', 390, 780), ('pc', 1200, 800)):
        pg = b.new_page(viewport={'width': w, 'height': hgt}, device_scale_factor=1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:8765/index.html'); pg.wait_for_timeout(500)
        pg.screenshot(path=str(out / ('_site_%s_gate.png' % tag)))
        pg.click('a.hairu'); pg.wait_for_timeout(500)
        pg.screenshot(path=str(out / ('_site_%s_mokuji.png' % tag)), full_page=True)
        over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        pg.click('a.yomu'); pg.wait_for_timeout(3500)
        pg.screenshot(path=str(out / ('_site_%s_issue.png' % tag)))
        fr = pg.frames[-1]
        info = fr.evaluate("({w:document.documentElement.clientWidth, zoom:document.getElementById('zoomer').style.zoom, imgs:[...document.images].filter(i=>!i.complete||!i.naturalWidth).length})")
        pg.click('a.modoru'); pg.wait_for_timeout(300)
        print(tag, 'view after back:', pg.evaluate("document.body.dataset.view"), 'sideways overflow:', over, 'frame:', info, 'errors:', errs)
        pg.close()
    b.close()
srv.shutdown()
