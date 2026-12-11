"""折込チラシの絵を作る。 python3 -I scripts/build_chirashi.py
チラシは面とは別の紙なので、紙の色も大きさも面とは変える。文字と図形で組み、画像にして paper2/photos/ に置く。"""
import pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path('.').resolve()
fd = str((ROOT / 'paperfonts/node_modules/@fontsource').resolve())
links = "".join('<link rel="stylesheet" href="file://%s/%s">\n' % (fd, c) for c in ['amiri/arabic-700.css','aref-ruqaa/arabic-700.css','shippori-mincho/500.css','shippori-mincho/800.css','zen-kaku-gothic-new/700.css','zen-kaku-gothic-new/900.css'])
W, H = 600, 860
skirt = ('<g transform="translate(300,250)">'
         '<path d="M-34,-150 L34,-150 L48,-20 L-48,-20 Z" fill="#2f5d50"/><rect x="-10" y="-186" width="20" height="38" rx="6" fill="#2f5d50"/><rect x="-52" y="-24" width="104" height="14" fill="#171512"/>'
         '<path d="M-48,-10 L48,-10 C70,90 150,220 196,330 L-196,330 C-150,220 -70,90 -48,-10 Z" fill="#c2475a" stroke="#171512" stroke-width="4"/>'
         '<path d="M-20,-6 C-34,110 -78,230 -104,328 M0,-6 L0,328 M20,-6 C34,110 78,230 104,328 M-36,-6 C-62,110 -128,230 -160,328 M36,-6 C62,110 128,230 160,328" fill="none" stroke="#171512" stroke-width="2" opacity=".55"/>'
         '</g>')
CSS = """
*{box-sizing:border-box}body{margin:0;background:#888}
.c{position:relative;width:%dpx;height:%dpx;background:#f1dccb;color:#171512;overflow:hidden;font-family:'Shippori Mincho',serif}
.c svg{position:absolute;left:0;top:0;width:100%%;height:100%%}
.c p{position:absolute;left:0;right:0;margin:0;text-align:center}
.go{font-family:'Zen Kaku Gothic New',sans-serif;font-weight:900}
.ar{font-family:'Aref Ruqaa',serif;font-weight:700}
.list{position:absolute;left:56px;right:56px;top:262px;margin:0;padding:0;list-style:none;font-weight:800;font-size:21px;line-height:1.5}
.list li{border-bottom:2px dotted #171512;padding:12px 0;display:flex;justify-content:space-between;gap:12px}
.list li span{font-family:'Zen Kaku Gothic New',sans-serif;font-weight:700;font-size:14px;align-self:center;white-space:nowrap}
.list li{white-space:nowrap}
""" % (W, H)
frame = '<rect x="14" y="14" width="%d" height="%d" fill="none" stroke="#2f5d50" stroke-width="6"/><rect x="26" y="26" width="%d" height="%d" fill="none" stroke="#171512" stroke-width="1.5"/>' % (W - 28, H - 28, W - 52, H - 52)
omote = ('<div class="c" id="omote"><svg viewBox="0 0 %d %d">' % (W, H) + frame + skirt + '</svg>'
         '<p class="go" style="top:40px;font-size:15px;letter-spacing:.3em">折込広告</p>'
         '<p class="ar" lang="ar" dir="rtl" style="top:52px;left:auto;right:44px;width:auto;font-size:34px;color:#c2475a">تنزيلات الشتاء</p>'
         '<p class="go" style="top:596px;left:40px;right:40px;background:#2f5d50;color:#f1dccb;font-size:30px;line-height:1.3;padding:10px 6px 11px">冬のウール地　大売り出し</p>'
         '<p style="top:668px;font-weight:800;font-size:34px;line-height:1.3">長いスカートには、<br>布が三倍要ります。</p>'
         '<p class="go" style="top:776px;font-size:17px;font-weight:700;line-height:1.5">ハミディーエ市場　羅紗と服地の店<br><span style="font-size:13px">くわしくは裏をご覧ください。</span></p></div>')
ura = ('<div class="c" id="ura"><svg viewBox="0 0 %d %d">' % (W, H) + frame + '</svg>'
       '<p class="go" style="top:52px;font-size:30px;color:#2f5d50">冬のウール地　大売り出し</p>'
       '<p style="top:112px;left:50px;right:50px;font-weight:800;font-size:19px;line-height:1.7">パリふうの長いスカートは、一着に、<br>これまでの三倍近い布地を使います。<br>当店は、三倍ぶんの用意をしてお待ちしております。</p>'
       '<ul class="list"><li>一着ぶんをまとめてお切りします<span>端切れはおまけします</span></li><li>お支払いは月賦でも承ります<span>三月までに三回</span></li><li>腕のよい仕立屋をご紹介します<span>仮縫いは店の二階で</span></li><li>請求書は月末まで店でお預かりします<span>ご主人さまあて</span></li></ul>'
       '<p style="top:596px;left:60px;right:60px;font-weight:800;font-size:22px;line-height:1.7">足首は隠れます。<br>財布の底が見えるかどうかは、<br>ご家庭でお話し合いください。</p>'
       '<p class="go" style="top:770px;font-size:19px;line-height:1.5">ハミディーエ市場　羅紗と服地の店<br><span style="font-size:13px;font-weight:700">金曜は休みます。</span></p></div>')
html = '<!doctype html><html lang="ja"><head><meta charset="utf-8">' + links + '<style>' + CSS + '</style></head><body>' + omote + ura + '</body></html>'
tmp = ROOT / 'paper2/_chirashi.html'; tmp.write_text(html, encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': W, 'height': H * 2 + 20}, device_scale_factor=2)
    pg.goto('file://' + str(tmp)); pg.wait_for_timeout(800); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(500)
    for side in ('omote', 'ura'):
        png = ROOT / ('paper2/photos/_c_%s.png' % side); pg.locator('#' + side).screenshot(path=str(png))
        from PIL import Image
        Image.open(png).convert('RGB').save(ROOT / ('paper2/photos/2gou_chirashi1_%s.jpg' % side), quality=88, optimize=True); png.unlink()
    b.close()
tmp.unlink(); print('ok', W, H)
