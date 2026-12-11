# ブロックごとに、中身のあふれと余りを調べる
import sys, pathlib, re
from playwright.sync_api import sync_playwright
fd = str(pathlib.Path('paperfonts/node_modules/@fontsource').resolve())
src = pathlib.Path('paper/index.html').resolve()
links = "".join('<link rel="stylesheet" href="file://%s/%s">\n' % (fd, c) for c in ['amiri/arabic-400.css','amiri/arabic-700.css','aref-ruqaa/arabic-400.css','aref-ruqaa/arabic-700.css','shippori-mincho/500.css','shippori-mincho/800.css','zen-kaku-gothic-new/700.css','zen-kaku-gothic-new/900.css'])
html = re.sub(r'<link[^>]*fonts\.g[^>]*>\n?', '', src.read_text(encoding='utf-8')).replace('<style>', links + '<style>', 1).replace('<html lang="ja">', '<html lang="ja" data-single>', 1)
tmp = src.parent / '_m.html'; tmp.write_text(html, encoding='utf-8')
pages = [int(x) for x in sys.argv[1:]] or [2,3,4,5,6,7,8]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width':1340,'height':1000})
    pg.goto('file://'+str(tmp)); pg.wait_for_timeout(1500); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(600)
    for n in pages:
        r = pg.evaluate("""(n)=>{const f=document.getElementById('face-p'+n);const out=[];
          f.querySelectorAll('.mosaic>.blk').forEach(k=>{const r=k.getBoundingClientRect();const fin=k.querySelector(':scope>.fin');const ph=k.querySelector('.photo.fill .im');
            let extra='';const body=k.querySelector('.side>.body');if(body){const rg=document.createRange();rg.selectNodeContents(body);extra=' bodyblank='+Math.round(body.getBoundingClientRect().bottom-rg.getBoundingClientRect().bottom)}
            const name=k.dataset.read||([...k.querySelectorAll('[data-read]')].map(e=>e.dataset.read).join('+'))||'ad';
            out.push(name+' '+Math.round(r.width)+'x'+Math.round(r.height)+' over='+(k.scrollHeight-k.clientHeight)+(fin?' fin='+Math.round(fin.getBoundingClientRect().height):'')+(ph?' photo='+Math.round(ph.getBoundingClientRect().width)+'x'+Math.round(ph.getBoundingClientRect().height):'')+extra)});
          return [Math.round(f.getBoundingClientRect().height)].concat(out)}""", n)
        print('p%d' % n, r[0]); [print('   ', x) for x in r[1:]]
    b.close()
tmp.unlink()
