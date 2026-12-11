"""見開きの表示を確かめる。 python3 -I scripts/shot_spread.py <siteフォルダ> <出力フォルダ>"""
import sys, pathlib, threading, http.server, functools
from playwright.sync_api import sync_playwright
site = pathlib.Path(sys.argv[1]).resolve(); out = pathlib.Path(sys.argv[2]).resolve()
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8766), functools.partial(H, directory=str(site)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
STATE = "({no:document.getElementById('pageNo').textContent, spread:document.getElementById('stage').classList.contains('is-spread'), zoom:document.getElementById('zoomer').style.zoom, live:[...document.querySelectorAll('.face')].filter(f=>!f.inert).map(f=>f.id), turned:[...document.querySelectorAll('.sheet.turned')].map(s=>s.id), prev:document.getElementById('prevBtn').disabled, next:document.getElementById('nextBtn').disabled})"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8766/dai1gou.html'); pg.wait_for_timeout(2500)
    for k in range(5):
        print('pc', k, pg.evaluate(STATE))
        pg.screenshot(path=str(out / ('_spread_%d.png' % k)))
        if k < 4: pg.click('#nextBtn'); pg.wait_for_timeout(1500)
    pg.click('#prevBtn'); pg.wait_for_timeout(1500); print('pc back', pg.evaluate(STATE))
    # 見えている面の記事を押して拡大できるか
    pg.click('#face-p6 [data-read]'); pg.wait_for_timeout(400); print('reader open:', pg.evaluate("document.getElementById('reader').classList.contains('open')"))
    pg.keyboard.press('Escape')
    # 幅を狭めると一面ずつに戻るか
    pg.set_viewport_size({'width': 900, 'height': 900}); pg.wait_for_timeout(1500); print('narrow', pg.evaluate(STATE))
    pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(1500); print('wide again', pg.evaluate(STATE))
    pg.close()
    sp = b.new_page(viewport={'width': 390, 'height': 780}); sp.goto('http://127.0.0.1:8766/dai1gou.html'); sp.wait_for_timeout(2000)
    print('sp', sp.evaluate(STATE)); sp.click('#nextBtn'); sp.wait_for_timeout(1400); print('sp next', sp.evaluate(STATE))
    print('errors', errs)
    b.close()
srv.shutdown()
