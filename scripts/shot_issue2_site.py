"""第2号の公開用ページを、入口のページから開いて確かめる。 python3 -I scripts/shot_issue2_site.py
確かめるあいだだけ、書体を手もとのファイルに差し替えた写しを out/_site_test/ に作って使う。"""
import re, shutil, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path('.').resolve(); T = ROOT / 'out/_site_test'
shutil.rmtree(T, ignore_errors=True); shutil.copytree(ROOT / 'site', T)
fd = str((ROOT / 'paperfonts/node_modules/@fontsource').resolve())
links = "".join('<link rel="stylesheet" href="file://%s/%s">\n' % (fd, c) for c in ['amiri/arabic-400.css','amiri/arabic-700.css','aref-ruqaa/arabic-400.css','aref-ruqaa/arabic-700.css','shippori-mincho/500.css','shippori-mincho/800.css','zen-kaku-gothic-new/700.css','zen-kaku-gothic-new/900.css'])
for name in ('dai2gou.html',):
    s = (T / name).read_text(encoding='utf-8'); s = re.sub(r'<link[^>]*fonts\.g[^>]*>\n?', '', s).replace('<style>', links + '<style>', 1); (T / name).write_text(s, encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
    for tag, w, h in (('sp', 390, 780), ('pc', 1440, 900)):
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2 if tag == 'sp' else 1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(T / 'index.html')); pg.wait_for_timeout(400)
        pg.click('a.hairu'); pg.wait_for_timeout(400)
        day = pg.evaluate("document.getElementById('yoru').hidden")
        pg.evaluate("Date.prototype.getHours=function(){return 23}"); pg.reload(); pg.wait_for_timeout(500)
        if pg.evaluate("document.body.dataset.view")!='mokuji': pg.click('a.hairu'); pg.wait_for_timeout(300)
        pg.evaluate("Date.prototype.getHours=function(){return 23}; document.getElementById('yoru').hidden=!(function(){var j=new Date().getHours();return j>=22||j<4})()")
        night = not pg.evaluate("document.getElementById('yoru').hidden")
        for _ in range(52): pg.click('#kazu')
        k52 = pg.evaluate("document.getElementById('kiriban').classList.contains('open')"); pg.click('#kazu'); pg.wait_for_timeout(200)
        k53 = pg.evaluate("document.getElementById('kiriban').classList.contains('open')"); pg.screenshot(path=str(ROOT / ('out/_s2_%s_kiri.png' % tag)))
        pg.click('#kiribanClose'); pg.click('#kazu'); print(tag, 'counter: at 1999 open', k52, '| at 2000 open', k53, '| after', pg.evaluate("document.getElementById('kazu').textContent"), '| yoru hidden by day', day, '| shown at night', night)
        pg.fill('#aiIn', 'ひらけごま'); pg.click('#aiForm button'); bad = pg.evaluate("document.getElementById('aiMsg').textContent"); v1 = pg.evaluate("document.body.dataset.view")
        pg.fill('#aiIn', '夜明け前'); pg.click('#aiForm button'); pg.wait_for_timeout(300); v2 = pg.evaluate("document.body.dataset.view")
        pg.fill('#shouIn', 'ダマスカスの読者'); pg.click('#shouForm button'); pg.wait_for_timeout(200)
        pg.screenshot(path=str(ROOT / ('out/_s2_%s_kaiin.png' % tag)), full_page=True)
        print(tag, 'aikotoba: wrong ->', v1, bad[:12], '| right ->', v2, '| card', pg.evaluate("document.getElementById('shouNo').textContent"), pg.evaluate("document.getElementById('shouNa').textContent"))
        pg.click('#kaiin a.yomu'); pg.wait_for_timeout(300)
        pg.screenshot(path=str(ROOT / ('out/_s2_%s_mokuji.png' % tag)), full_page=True)
        over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        pg.click('a.yomu'); pg.wait_for_timeout(3500)
        fr = pg.frames[-1]
        labels = [fr.evaluate("document.getElementById('pageNo').textContent")]
        # 裏の面を隠す機能がないブラウザのつもりで確かめる：裏向きの面も描くようにしておき、それでも重ならないことを見る
        fr.add_style_tag(content='.stage.is-3d .face{backface-visibility:visible!important;-webkit-backface-visibility:visible!important}')
        vis = [fr.evaluate("[...document.querySelectorAll('.face')].map((f,i)=>f.classList.contains('hid')?'':String(i)).join('')")]
        pg.screenshot(path=str(ROOT / ('out/_s2_%s_0.png' % tag)))
        for i in range(1, 14):
            if fr.evaluate("document.getElementById('nextBtn').disabled"): break
            fr.click('#nextBtn'); pg.wait_for_timeout(1400)
            labels.append(fr.evaluate("document.getElementById('pageNo').textContent"))
            vis.append(fr.evaluate("[...document.querySelectorAll('.face')].map((f,i)=>f.classList.contains('hid')?'':'['+i+']').join('')"))
            if i in (1, 2, 3): pg.screenshot(path=str(ROOT / ('out/_s2_%s_%d.png' % (tag, i))))
        info = fr.evaluate("({imgs:[...document.images].filter(i=>!i.complete||!i.naturalWidth).length, n:document.images.length, clipped:[...document.querySelectorAll('.seg')].filter(s=>s.scrollHeight>s.clientHeight+1).length, segs:document.querySelectorAll('.seg').length})")
        back = 0
        while not fr.evaluate("document.getElementById('prevBtn').disabled") and back < 14:
            fr.click('#prevBtn'); pg.wait_for_timeout(1300); back += 1
        fr.evaluate("document.querySelector('#face-p1 .seg').click()"); pg.wait_for_timeout(500)
        rd = fr.evaluate("({open:document.getElementById('reader').classList.contains('open'), parts:document.getElementById('readerBody').children.length, chars:document.getElementById('readerBody').textContent.length})")
        pg.screenshot(path=str(ROOT / ('out/_s2_%s_reader.png' % tag)))
        fr.click('#readerClose'); fr.click('#nextBtn'); pg.wait_for_timeout(1400)
        if tag == 'sp': fr.click('#nextBtn'); pg.wait_for_timeout(1400)
        pg.screenshot(path=str(ROOT / ('out/_s2_%s_ad.png' % tag)))
        fr.evaluate("document.querySelector('.adfull').click()"); pg.wait_for_timeout(500)
        adr = fr.evaluate("(function(){var i=document.querySelector('#readerBody img'); return i? [i.clientWidth, i.clientHeight] : null})()"); print(tag, 'ad in reader', adr)
        fr.click('#readerClose')
        if fr.evaluate("!!document.querySelector('.chirashi')"):
            for _ in range(8):
                if '9面' in fr.evaluate("document.getElementById('pageNo').textContent"): break
                fr.click('#nextBtn'); pg.wait_for_timeout(1400)
            pg.screenshot(path=str(ROOT / ('out/_s2_%s_c1.png' % tag)))
            fr.evaluate("document.querySelector('.chirashi').click()"); pg.wait_for_timeout(400)
            a1 = fr.evaluate("document.querySelector('#readerBody img').getAttribute('src')")
            fr.click('#readerBody .cbtn button'); pg.wait_for_timeout(300)
            a2 = fr.evaluate("document.querySelector('#readerBody img').getAttribute('src')")
            pg.screenshot(path=str(ROOT / ('out/_s2_%s_c2.png' % tag)))
            fr.click('#readerBody .cbtn button.sub'); pg.wait_for_timeout(200); fr.click('#readerClose'); pg.wait_for_timeout(900)
            gone = fr.evaluate("document.querySelector('.chirashi').classList.contains('yoketa')")
            pg.screenshot(path=str(ROOT / ('out/_s2_%s_c3.png' % tag)))
            fr.click('#chirashiBtn'); pg.wait_for_timeout(300); lab = fr.evaluate("document.querySelector('#readerBody .cbtn button.sub').textContent")
            fr.click('#readerBody .cbtn button.sub'); fr.click('#readerClose'); pg.wait_for_timeout(900)
            back2 = not fr.evaluate("document.querySelector('.chirashi').classList.contains('yoketa')")
            fr.evaluate("document.querySelector('.chirashi .yokeru').click()"); pg.wait_for_timeout(900)
            print(tag, 'chirashi: omote/ura', a1, a2, '| yoketa', gone, '| list label', lab, '| modoshita', back2, '| yokeru button', fr.evaluate("document.querySelector('.chirashi').classList.contains('yoketa')"))
        print(tag, 'ashi on page:', fr.evaluate("document.querySelectorAll('.ashi').length"))
        pg.click('a.modoru'); pg.wait_for_timeout(300)
        print(tag, 'visible faces', vis)
        print(tag, 'labels', labels, '| back steps', back, '| overflow', over, '| frame', info, '| reader', rd, '| view', pg.evaluate("document.body.dataset.view"), '| errors', errs)
        pg.close()
    b.close()
