"""第2号の公開用のページ（site/dai2gou.html）を作る。 python3 -I scripts/build_issue2_site.py
先に scripts/issue2_pages.py で全部の面を組んでおくこと（組み上がりは paper2/baked/ に保存される）。
紙は6枚（表と裏で12面ぶん）。2面のあとに色刷りの広告を一枚挟み、その裏は白紙にしている。
"""
import re, sys, json, pathlib
from PIL import Image

ROOT = pathlib.Path('.').resolve()
SRC1 = (ROOT / 'paper/index.html').read_text(encoding='utf-8')
P01 = (ROOT / 'paper2/p01.html').read_text(encoding='utf-8')
BAKED = ROOT / 'paper2/baked'

# 面の並び：（組んだ面の番号、めくる仕組みでの呼び名）。None は白紙。
FACES = [(1, '1面'), (2, '2面'), (11, '広告'), (12, '広告（裏）'), (3, '3面'), (4, '4面'), (5, '5面'), (6, '6面'), (7, '7面'), (8, '8面'), (9, '9面'), (10, '10面')]
SHEETS = 'ABCDEF'
# 隠し機能：猫の「監督官」の足あと。on は隠す面（FACES の何番目か）、x・y は面の中での場所、rot は向き。
PAWS = []   # 猫の足あとは、本人の判断でやめた（仕組みだけ残してある）
NISSHI = [('一日目', '朝いちばんに、通りを端から端まで歩いた。異状なし。羊肉屋の切れ端も、いつものとおり上等であった。'),
          ('二日目', '羊肉屋の新米が、筋ばかりの端肉を投げてよこした。本官はこれを受け取らず、向かいの鶏肉屋へ移った。'),
          ('三日目', '鶏肉屋に居座って三日になる。主婦たちが「向かいの羊は古いに違いない」と話しているのが聞こえた。本官は何も言っていない。'),
          ('四日目', '羊肉屋の親方が、切りたての肩肉を皿に載せて、通りの真ん中まで迎えに来た。本官は、まず肩肉を検分した。'),
          ('五日目', '編集部の入り口で、配達少年の新聞の束を検分した。寝心地は上等であった。少年は、本官が起きるのを待っていた。')]
# 折込チラシ：面とは別の紙。on は載せる面（FACES の何番目か）、x・y・w・h は面の中での場所と大きさ、rot は傾き。
# --chirashi をつけて実行したときだけ入れる（本人の了解が出るまで、公開用には入れない）。
FLYERS = [dict(id='c1', name='羅紗と服地の店　冬の売り出し', on=10, x=372, y=560, w=560, h=803, rot=-4,
               omote='photos/2gou_chirashi1_omote.jpg', ura='photos/2gou_chirashi1_ura.jpg')] if '--chirashi' in sys.argv else []
assert len(FACES) == 2 * len(SHEETS)

head = P01[:P01.index('</head>')].replace('<title>シャハラザードの夜 第2号 1面</title>', '<title>シャハラザードの夜 第2号</title>')
N = len(SHEETS)
css = ['.zoomer{width:1048px;padding:8px}', 'html[data-single] .zoomer{padding-bottom:84px}', '.zoomer.is-spread{width:2080px}',
       # 面の全体が画面に収まっているあいだは送らない。画面の幅が狭いときは帯の案内の一行を出さず、画面が低いときは帯を小さくする（創刊号の post10_fit.py と同じ）。
       'html.is-fit{overflow:hidden}', '@media (max-width:560px){.bar{justify-content:center}.bar>span:first-child{display:none}}',
       '@media (max-width:360px){.bar{font-size:12px;padding:6px 8px}.nav{gap:6px}.turn{padding:.55em .8em}}', '@media (max-height:560px){.bar{font-size:11px;padding:4px 8px}.turn{padding:.35em .8em}}',
       '.stage.is-3d.is-spread .sheets{width:2064px}', '.stage.is-3d.is-spread .sheet{width:1032px}',
       '.face.tface{margin:0;box-shadow:0 10px 30px rgba(0,0,0,.5)}', '.face.hid{visibility:hidden}',
       '.shiro{position:absolute;left:0;right:0;top:46%;text-align:center;font-family:var(--go);font-weight:700;font-size:12px;color:var(--ink-soft);opacity:.7}',
       # 拡大して読むとき：置き場所の指定を解いて、上から順に一段で読ませる
       '.reader-paper .obj,.reader-paper .seg{position:static!important;width:auto!important;height:auto!important;overflow:visible!important;margin:0 0 .5em!important;box-shadow:none}',
       '.reader-paper .seg{margin:0!important}', '.reader-paper .seg p{text-align:left!important;text-align-last:auto!important}',
       '.reader-paper .seg p.cont,.reader-paper .seg p.q,.reader-paper .seg p.lt{text-indent:0}',
       '.reader-paper .seg p.q,.reader-paper .seg p.lt{margin-top:.6em}',
       '.reader-paper .obj-photo .photo{height:auto!important}', '.reader-paper .obj-photo .im{height:auto!important;display:block}',
       '.reader-paper .obj-photo .im img{position:static!important;width:100%;height:auto!important}',
       '.reader-paper .obj-box .in{height:auto}', '.reader-paper .h1b,.reader-paper .h2s,.reader-paper .hl-xl,.reader-paper .hl-m{font-size:1.5rem!important}',
       '.reader-paper .deck,.reader-paper .deck2,.reader-paper .sub{font-size:1rem!important}', '.reader-paper .shidan,.reader-paper .teisei,.reader-paper .kaisetsu{display:block}',
       '.reader-paper .shidan>div,.reader-paper .teisei>div,.reader-paper .kaisetsu>div{margin-bottom:1em}', '.reader-paper .hitokoto.yoko p{column-count:1}',
       '.chirashi{position:absolute;z-index:200;transform:rotate(var(--rot,0deg));box-shadow:5px 7px 0 rgba(23,21,18,.22),0 12px 26px rgba(0,0,0,.4);cursor:pointer;transition:transform .7s cubic-bezier(.4,.1,.3,1),opacity .7s}',
       '.chirashi img{display:block;width:100%;height:100%}',
       '.chirashi.yoketa{transform:translate(6%,10%) rotate(12deg) scale(.8);opacity:0;pointer-events:none}',
       '.chirashi .yokeru{position:absolute;right:-14px;top:-22px;font-family:var(--go);font-weight:900;font-size:30px;line-height:1;background:var(--ink);color:var(--paper);border:3px solid var(--paper);padding:.4em .7em;cursor:pointer}',
       '.ashi{position:absolute;z-index:150;width:64px;height:64px;padding:0;border:0;background:none;cursor:pointer;transform:rotate(var(--rot,0deg));color:var(--ink);opacity:.3;-webkit-tap-highlight-color:transparent}',
       '.ashi svg{display:block;width:34px;height:34px;margin:15px}', '.ashi.mitsuketa{color:#a51628;opacity:.95}',
       '#ashiToast{position:fixed;left:50%;top:14px;transform:translateX(-50%);z-index:20;background:rgba(20,28,24,.94);color:var(--paper);font-family:var(--go);font-weight:700;font-size:14px;padding:.5em 1em;display:none;white-space:nowrap}',
       '#ashiToast.open{display:block}', '.nisshi h3{font-family:var(--jp)!important}', '.nisshi dt{font-family:var(--go);font-weight:900;margin-top:.9em}', '.nisshi dd{margin:0}', '.nisshi .ato{font-size:.85rem!important;margin-top:1.4em;opacity:.8}',
       '.cbox{margin:0 0 1.4em}', '.cbox h3{font-family:var(--go)!important;font-size:1.15rem!important;margin:.2em 0 .5em!important}', '.cbox img{display:block;width:100%;height:auto;box-shadow:0 4px 14px rgba(0,0,0,.35)}',
       '.cbox .cbtn{display:flex;gap:10px;margin-top:.7em;flex-wrap:wrap}', '.cbox button{font:inherit;font-family:var(--go);font-weight:900;font-size:.9rem;background:var(--ink);color:var(--paper);border:0;padding:.55em 1em;cursor:pointer}',
       '.cbox button.sub{background:transparent;color:var(--ink);box-shadow:inset 0 0 0 2px var(--ink)}',
       '',
       '.reader-paper .obj.adfull{margin:0!important}', '.reader-paper .adfull .waku{position:static!important;width:auto!important;height:auto!important}',
       '.reader-paper .adfull .waku img{width:100%!important}', '.reader-paper .adfull svg{display:none}']
for i, s in enumerate(SHEETS):
    css.append('#sheet%s{order:%d}' % (s, i + 1))
    css.append('.stage.is-3d #sheet%s{order:%d;z-index:%d;--z:%.1fpx}' % (s, N - i, N - i, 0.1 * (N - 1 - i)))
    css.append('.stage.is-3d.is-spread #sheet%s{z-index:%d;--z:%dpx}' % (s, N - i, 2 * (N - 1 - i)))
for i, s in enumerate(SHEETS):
    css.append('.stage.is-3d.is-spread #sheet%s.turned{z-index:%d;--z:%dpx}' % (s, i + 1, 2 * i))

def face(k):
    no, label = FACES[k]
    side = 'front' if k % 2 == 0 else 'back'
    if no is None:
        inner = '<p class="shiro">（色刷りの別刷りの裏は白紙です）</p>'
    else:
        inner = (BAKED / ('p%02d.html' % no)).read_text(encoding='utf-8').replace('data-art="', 'data-read="')
    for n, a in enumerate(PAWS):
        if a['on'] == k:
            inner += ('<button class="ashi" type="button" data-ashi="%d" aria-label="猫の足あと" style="left:%dpx;top:%dpx;--rot:%ddeg"><svg viewBox="0 0 34 34" aria-hidden="true"><g fill="currentColor"><ellipse cx="17" cy="22.5" rx="8.2" ry="6.6"/><ellipse cx="6.2" cy="13.5" rx="3.3" ry="4.3"/><ellipse cx="13" cy="7.5" rx="3.3" ry="4.4"/><ellipse cx="21" cy="7.5" rx="3.3" ry="4.4"/><ellipse cx="27.8" cy="13.5" rx="3.3" ry="4.3"/></g></svg></button>'
                      % (n, a['x'] - 15, a['y'] - 15, a['rot']))
    for f in FLYERS:
        if f['on'] == k:
            inner += ('<div class="chirashi" data-chirashi="%s" role="button" tabindex="0" aria-label="折込チラシ：%s" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;--rot:%ddeg"><img src="%s" alt=""><button class="yokeru" type="button">よける</button></div>'
                      % (f['id'], f['name'], f['x'], f['y'], f['w'], f['h'], f['rot'], f['omote']))
    return '<section class="face tface face--%s" id="face-p%d" aria-label="%s"><div class="canvas">%s</div></section>' % (side, k + 1, label, inner)

body = ['<body>', '<style>\n' + '\n'.join(css) + '\n</style>', '<div class="zoomer" id="zoomer">', '<main class="stage" id="stage">', '<div class="sheets" id="sheets">']
for i, s in enumerate(SHEETS):
    body.append('<div class="sheet" id="sheet%s">\n%s\n%s\n</div>' % (s, face(2 * i), face(2 * i + 1)))
body += ['</div>', '</main>', '</div>']
body.append('<div class="bar" id="bar" hidden>\n  <span>記事や広告を押すと、拡大して読めます。</span>\n  <span class="nav">' + ('<button class="turn" type="button" id="chirashiBtn">チラシ</button>' if FLYERS else '') + '<button class="turn" type="button" id="prevBtn">前の面</button><b id="pageNo">1面</b><button class="turn" type="button" id="nextBtn">次の面</button></span>\n</div>')
body.append(SRC1[SRC1.index('<div class="reader" id="reader"'):SRC1.index('<script>\n(function(){')])

js = SRC1[SRC1.index('<script>\n(function(){'):SRC1.rindex('</script>') + len('</script>')]
def rep(a, b):
    global js
    assert js.count(a) >= 1, a
    js = js.replace(a, b)
rep("['sheetA','sheetB','sheetC','sheetD']", '[' + ','.join("'sheet%s'" % s for s in SHEETS) + ']')
rep("[1,2,3,4,5,6,7,8].map(", '[' + ','.join(str(k + 1) for k in range(len(FACES))) + '].map(')
rep("var LAST=faces.length-1;", "var LAST=faces.length-1;\n  var LABELS=[" + ','.join("'%s'" % l for _, l in FACES) + "];")
rep("w/1296", "w/1048")
rep("w/2576", "w/2080")
rep("t===0?'-640px':(t===all?'640px':'0px')", "t===0?'-516px':(t===all?'516px':'0px')")
rep("pageNo.textContent=(t===0?'1':(t===all?String(faces.length):(2*t)+'・'+(2*t+1)))+'面 / '+faces.length;", "pageNo.textContent=(t===0?LABELS[0]:(t===all?LABELS[LAST]:LABELS[2*t-1]+'・'+LABELS[2*t]));")
rep("pageNo.textContent=(page+1)+'面 / '+faces.length;", "pageNo.textContent=LABELS[page];")
# 裏を向いた面を、ブラウザ任せにせず自分で隠す（スマホのSafariで、裏の面が鏡文字のまま透けて重なったため）
rep("  var hideT=null, lastSheet=0;", """  var hideT=null, lastSheet=0;
  // 裏を向いた面は、こちらで隠す。同じ紙の表と裏が入れ替わるときは、紙が立ったところ（めくりはじめから0.34秒）で見せる面を替える。
  var visT1=null, visT2=null, shown=null;
  function applyVis(set){ faces.forEach(function(f,i){ f.classList.toggle('hid', set.indexOf(i)<0); }); }
  function setShown(next){
    clearTimeout(visT1); clearTimeout(visT2);
    if(!shown){ shown=next; applyVis(next); return; }
    var prev=shown;
    var arrive=next.filter(function(i){ return prev.indexOf(i)<0; }), leave=prev.filter(function(i){ return next.indexOf(i)<0; });
    var all=prev.concat(arrive);
    var late=arrive.filter(function(i){ return leave.indexOf(i^1)>=0; }), early=late.map(function(i){ return i^1; });
    shown=next;
    applyVis(all.filter(function(i){ return late.indexOf(i)<0; }));
    visT1=setTimeout(function(){ applyVis(all.filter(function(i){ return early.indexOf(i)<0; })); }, 340);
    visT2=setTimeout(function(){ applyVis(next); }, 1150);
  }""")
rep("    lastSheet=Math.floor(page/2);\n    faces.forEach(function(f,i){ var on=(i===2*t-1||i===2*t);", "    lastSheet=Math.floor(page/2);\n    setShown([2*t-1,2*t].filter(function(i){ return i>=0&&i<faces.length; }));\n    faces.forEach(function(f,i){ var on=(i===2*t-1||i===2*t);")
rep("    lastSheet=cur;\n    faces.forEach(function(f,i){ var on=(i===page);", "    lastSheet=cur;\n    setShown([page]);\n    faces.forEach(function(f,i){ var on=(i===page);")
rep("    if(ready && was!==spread){ show(); }", "    if(ready && was!==spread){ shown=null; show(); }")
# 拡大表示では、段の切れ目で二つに分かれた段落を一つにつなぐ。面をまたぐ記事の「つづく」の札と、つづきの側の見出しの繰り返しは、拡大表示では出さない。
rep("      readerBody.appendChild(c);\n    });\n", """      readerBody.appendChild(c);
    });
    [].slice.call(readerBody.querySelectorAll('.tsuzuku, .kara')).forEach(function(t){ var o=t.closest('.obj'); if(o&&o.parentNode){ o.parentNode.removeChild(o); } });
    var segs=[].slice.call(readerBody.querySelectorAll('.seg'));
    for(var si=segs.length-1; si>0; si--){
      var mae=segs[si-1].lastElementChild, ato=segs[si].firstElementChild;
      if(!mae || !ato || !mae.classList.contains('split') || !ato.classList.contains('cont')){ continue; }
      while(ato.firstChild){ mae.appendChild(ato.firstChild); }
      mae.normalize();
      if(!ato.classList.contains('split')){ mae.classList.remove('split'); }
      segs[si].removeChild(ato);
      if(!segs[si].firstElementChild && segs[si].parentNode){ segs[si].parentNode.removeChild(segs[si]); }
    }
""")
CJS = r"""<script>
(function(){
  // 折込チラシ：面の上に載った紙。押すと大きく出て、表と裏を見られる。「よける」で面の上からどけられる。
  var F=__FLYERS__, reader=document.getElementById('reader'), body=document.getElementById('readerBody'), closeBtn=document.getElementById('readerClose');
  function el(id){ return document.querySelector('.chirashi[data-chirashi="'+id+'"]'); }
  function open(list){
    body.textContent='';
    list.forEach(function(f){
      var box=document.createElement('div'); box.className='cbox';
      var h=document.createElement('h3'); h.textContent='折込チラシ　'+f.name; box.appendChild(h);
      var im=document.createElement('img'); im.src=f.omote; im.alt=f.name+'（表）'; box.appendChild(im);
      var row=document.createElement('div'); row.className='cbtn';
      if(f.ura){ var t=document.createElement('button'); t.type='button'; t.textContent='裏を見る'; var back=false;
        t.addEventListener('click', function(){ back=!back; im.src=back?f.ura:f.omote; im.alt=f.name+(back?'（裏）':'（表）'); t.textContent=back?'表を見る':'裏を見る'; }); row.appendChild(t); }
      var y=document.createElement('button'); y.type='button'; y.className='sub';
      function label(){ y.textContent=el(f.id).classList.contains('yoketa')?'紙面に戻す':'紙面からよける'; } label();
      y.addEventListener('click', function(){ el(f.id).classList.toggle('yoketa'); label(); }); row.appendChild(y);
      box.appendChild(row); body.appendChild(box);
    });
    reader.classList.add('open'); reader.scrollTop=0; closeBtn.focus();
  }
  F.forEach(function(f){
    var c=el(f.id); if(!c){ return; }
    c.addEventListener('click', function(e){ if(e.target.classList.contains('yokeru')){ return; } open([f]); });
    c.addEventListener('keydown', function(e){ if((e.key==='Enter'||e.key===' ') && e.target===c){ e.preventDefault(); open([f]); } });
    c.querySelector('.yokeru').addEventListener('click', function(e){ e.stopPropagation(); c.classList.add('yoketa'); });
  });
  var btn=document.getElementById('chirashiBtn'); if(btn){ btn.addEventListener('click', function(){ open(F); }); }
})();
</script>"""
AJS = r"""<div id="ashiToast" role="status"></div>
<script>
(function(){
  // 隠し機能：猫の足あと。五つの面に一つずつ隠してあり、全部押すと「監督官の視察日誌」が開く。見つけた数はこの端末に覚えておく。
  var N=__N__, D=__NISSHI__, KEY='shahrazad_2gou_ashi', found=[], toast=document.getElementById('ashiToast'), tT=null;
  var reader=document.getElementById('reader'), body=document.getElementById('readerBody'), closeBtn=document.getElementById('readerClose');
  try{ found=JSON.parse(localStorage.getItem(KEY)||'[]').filter(function(i){ return i>=0&&i<N; }); }catch(e){ found=[]; }
  function save(){ try{ localStorage.setItem(KEY, JSON.stringify(found)); }catch(e){} }
  function mark(){ document.querySelectorAll('.ashi').forEach(function(b){ b.classList.toggle('mitsuketa', found.indexOf(+b.getAttribute('data-ashi'))>=0); }); }
  function say(t){ toast.textContent=t; toast.classList.add('open'); clearTimeout(tT); tT=setTimeout(function(){ toast.classList.remove('open'); }, 2600); }
  function nisshi(){
    clearTimeout(tT); toast.classList.remove('open');
    body.textContent='';
    var box=document.createElement('div'); box.className='nisshi';
    var h=document.createElement('h3'); h.textContent='「監督官」の視察日誌'; box.appendChild(h);
    var dl=document.createElement('dl');
    D.forEach(function(r){ var dt=document.createElement('dt'); dt.textContent=r[0]; var dd=document.createElement('dd'); dd.textContent=r[1]; dl.appendChild(dt); dl.appendChild(dd); });
    box.appendChild(dl);
    var p=document.createElement('p'); p.className='ato'; p.textContent='足あとを五つとも見つけた方にだけ、お見せしています。'; box.appendChild(p);
    body.appendChild(box); reader.classList.add('open'); reader.scrollTop=0; closeBtn.focus();
  }
  document.querySelectorAll('.ashi').forEach(function(b){
    b.addEventListener('click', function(e){
      e.stopPropagation();
      var i=+b.getAttribute('data-ashi');
      if(found.indexOf(i)<0){ found.push(i); save(); mark(); }
      if(found.length>=N){ nisshi(); } else { say('猫の足あとを見つけました（'+found.length+' / '+N+'）'); }
    });
  });
  mark();
})();
</script>"""
body += [js] + ([AJS.replace('__N__', str(len(PAWS))).replace('__NISSHI__', json.dumps(NISSHI, ensure_ascii=False))] if PAWS else []) + ([CJS.replace('__FLYERS__', json.dumps(FLYERS, ensure_ascii=False))] if FLYERS else []) + ['</body>', '</html>', '']
(ROOT / 'site/dai2gou.html').write_text(head + '</head>\n' + '\n'.join(body), encoding='utf-8')

# 写真は、画面で使う大きさに縮めて site/photos/ へ置く
used = sorted(set(re.findall(r'photos/(2gou_[a-z0-9_]+\.jpg)', (ROOT / 'site/dai2gou.html').read_text(encoding='utf-8'))))
total = 0
for name in used:
    im = Image.open(ROOT / 'paper2/photos' / name).convert('RGB')
    lim = 2064 if 'ad_' in name else 1500
    if im.width > lim: im = im.resize((lim, round(im.height * lim / im.width)), Image.LANCZOS)
    out = ROOT / 'site/photos' / name; im.save(out, quality=84, optimize=True); total += out.stat().st_size
th = Image.open(ROOT / 'out/shahrazad_2gou_1men.jpg').convert('RGB').resize((560, 832), Image.LANCZOS)
th.save(ROOT / 'site/thumbs/dai2gou_1men.jpg', quality=82, optimize=True)
print('faces', len(FACES), 'photos', len(used), 'photo bytes', total // 1024, 'KB', 'html', (ROOT / 'site/dai2gou.html').stat().st_size // 1024, 'KB')
