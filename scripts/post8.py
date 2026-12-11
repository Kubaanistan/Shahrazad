JS = "  var zoomer=document.getElementById('zoomer'), stage=document.getElementById('stage');\n  var sheets=['sheetA','sheetB','sheetC','sheetD'].map(function(id){ return document.getElementById(id); });\n  var faces=[1,2,3,4,5,6,7,8].map(function(n){ return document.getElementById('face-p'+n); });\n  var LAST=faces.length-1;\n  var bar=document.getElementById('bar'), prevBtn=document.getElementById('prevBtn'), nextBtn=document.getElementById('nextBtn'), pageNo=document.getElementById('pageNo');\n  var reader=document.getElementById('reader'), readerBody=document.getElementById('readerBody'), readerClose=document.getElementById('readerClose');\n  var scale=1, lastFocus=null, page=0;\n\n  // 紙は幅1296の固定。画面が狭ければ紙ごと縮める。\n  function fit(){\n    scale=Math.min(1, document.documentElement.clientWidth/1296);\n    zoomer.style.zoom=scale;\n  }\n  fit(); window.addEventListener('resize', fit);\n\n  // 文字だけのブロックに余りが出たら、行間を少し広げて埋める（広げるのは一割五分まで）。\n  function justify(){\n    document.querySelectorAll('.mosaic>.blk').forEach(function(k){\n      var fin=k.querySelector(':scope>.fin'); if(!fin){ return; }\n      k.style.removeProperty('--lh');\n      var h=fin.offsetHeight; if(h<8){ return; }\n      var T=0; k.querySelectorAll('.tx, p.small, ul.cls, ul.terms, ul.price, ul.seatkey').forEach(function(t){ if(t.classList.contains('tx')||!t.closest('.tx')){ T+=t.offsetHeight; } });\n      if(T<40){ return; }\n      k.style.setProperty('--lh', (1+Math.min(0.15,(h-3)/T)).toFixed(3));\n    });\n  }\n  justify(); if(document.fonts&&document.fonts.ready){ document.fonts.ready.then(function(){ justify(); }); }\n\n  stage.classList.add('is-3d'); bar.hidden=false;\n  // 紙は四枚重ね。それぞれ表と裏が一面ずつで、読み終えた紙は裏返してから脇へよける。\n  var hideT=null, lastSheet=0;\n  function show(){\n    var cur=Math.floor(page/2), from=lastSheet;\n    sheets.forEach(function(s,i){\n      s.classList.toggle('gone', !(i===cur||i===from));\n      s.classList.toggle('turned', page>=2*i+1);\n      s.classList.toggle('away', page>=2*i+2);\n    });\n    clearTimeout(hideT);\n    hideT=setTimeout(function(){ sheets.forEach(function(s,i){ s.classList.toggle('gone', i!==cur); }); }, 1150);\n    lastSheet=cur;\n    faces.forEach(function(f,i){ var on=(i===page); f.inert=!on; f.setAttribute('aria-hidden', on?'false':'true'); });\n    pageNo.textContent=(page+1)+'面 / '+faces.length;\n    prevBtn.disabled=(page===0); nextBtn.disabled=(page===LAST);\n  }\n  function go(d){\n    var n=Math.max(0, Math.min(LAST, page+d)); if(n===page){ return; }\n    window.scrollTo(0,0);\n    stage.style.perspectiveOrigin='50% '+Math.round(window.innerHeight/2/scale)+'px';\n    page=n; requestAnimationFrame(show);\n  }\n  prevBtn.addEventListener('click', function(){ go(-1); });\n  nextBtn.addEventListener('click', function(){ go(1); });\n  show();\n\n"

import re, pathlib
p = pathlib.Path('paper/index.html'); s = p.read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)
i = s.index('.sheet{display:grid;gap:26px}'); j = s.index('/* ---- 割り付けの部品 ---- */')
old_face = re.search(r'\.face\{width:1280px;.*?\}', s[i:j]).group(0)
s = s[:i] + """.sheets{display:grid;gap:26px}
.sheet{display:grid;gap:26px}
#sheetA{order:1}#sheetB{order:2}#sheetC{order:3}#sheetD{order:4}
%s
.stage.is-3d{perspective:3200px}
.stage.is-3d .sheets{gap:0}
.stage.is-3d .sheets{transform-style:preserve-3d}
.stage.is-3d #sheetA{order:4;z-index:4;--z:.3px}.stage.is-3d #sheetB{order:3;z-index:3;--z:.2px}.stage.is-3d #sheetC{order:2;z-index:2;--z:.1px}.stage.is-3d #sheetD{order:1;z-index:1;--z:0px}
.stage.is-3d .sheet{grid-area:1/1;gap:0;transform-style:preserve-3d;transform:translateZ(var(--z,0px));transition:transform 1.05s cubic-bezier(.35,.05,.2,1)}
.stage.is-3d .sheet.gone{visibility:hidden}
.stage.is-3d .face{grid-area:1/1;backface-visibility:hidden;-webkit-backface-visibility:hidden}
.stage.is-3d .face--back{transform:rotateY(180deg)}
.stage.is-3d .sheet.turned{transform:translateZ(var(--z,0px)) rotateY(-180deg)}
.stage.is-3d .sheet.turned.away{transform:translateX(-118%%) translateZ(var(--z,0px)) rotateY(-180deg)}
""" % old_face + s[j:]
rep("/* ---- 押して拡大できる記事 ---- */", """/* ---- 4ページ版で足した部品 ---- */
.photo .ph{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;text-align:center;padding:8px;font-family:var(--go);font-size:12px;color:var(--ink-soft);background:repeating-linear-gradient(45deg,transparent 0 9px,rgba(23,21,18,.1) 9px 10px)}
.photo .ph b{font-size:14px;color:var(--ink)}
.pano .ph{aspect-ratio:auto!important;height:330px}
.banner{background:var(--ink);color:var(--paper);font-family:var(--go);font-weight:900;font-size:17px;letter-spacing:.32em;text-align:center;padding:3px 0;margin-top:8px}
.qa .q{font-family:var(--go);font-weight:700;text-indent:0!important;margin-top:.35em}
.qa .q+p{text-indent:0}
.box--two{columns:2;column-gap:22px}
.box--two h3{column-span:all}
.cls--row{display:flex;gap:0 18px;flex-wrap:wrap}
.cls--row li{flex:1 1 30%}
.tx .sub{font-family:var(--go);font-weight:900;font-size:14.5px;line-height:1.35;text-align:left;text-indent:0!important;margin:.55em 0 .15em;break-after:avoid;border-bottom:1px solid var(--rule)}
.tx .sub:first-child{margin-top:0}
.tx .sub+p{text-indent:0}
.bookhl{font-family:var(--go);font-weight:900;font-size:16px;line-height:1.3;border:2px solid var(--rule);padding:3px 7px;margin-bottom:5px}
.bookhl small{display:block;font-size:12px;font-weight:700}
.stretch{display:flex;flex-direction:column;flex:4 1 auto}
.stretch>.photo{flex:1 1 auto;display:flex;flex-direction:column}
.stretch>.photo>.im{flex:1 1 auto;aspect-ratio:var(--ar,1.5);min-height:0}
.stretch>.photo>.im>img{position:absolute;inset:0;width:100%;height:100%!important;object-fit:cover}
.stretch>.photo>.ph{flex:1 1 auto}
.pano>.im{--ar:2.1}
[data-read="cat"] img{object-position:24% 50%}
.reader-paper .photo .im{aspect-ratio:auto!important}
.reader-paper .photo img{position:static!important;height:auto!important}
/* ---- 8ページ版で足した部品 ---- */
/* ブロックを方眼に置く割り付け（2面から8面） */
.mosaic{flex:1 1 auto;display:grid;grid-template-columns:repeat(12,minmax(0,1fr));grid-auto-rows:minmax(34px,auto);gap:17px;margin-top:10px;overflow:hidden;padding-top:1px}
.blk{position:relative;min-width:0;min-height:0;display:flex;flex-direction:column}
.blk::before{content:"";position:absolute;left:-9px;top:0;bottom:0;border-left:1px solid var(--rule)}
.blk::after{content:"";position:absolute;top:-9px;left:0;right:0;border-top:1px solid var(--rule)}
.blk>.photo.fill{flex:1000 1 0;min-height:var(--minph,230px)}
.blk>.side{flex:1000 1 auto;min-height:0}
.blk>.photo.toon{flex:none}
.fin{flex:1 1 0;min-height:0;overflow:hidden;display:flex;align-items:center;justify-content:center;container-type:size}
.fin b{display:none;flex:none;width:44px;height:12px;background:var(--ink);-webkit-mask:var(--star) left/12px 12px repeat-x;mask:var(--star) left/12px 12px repeat-x;opacity:.8}
.reader-paper .fin{display:none}
.tx.mid{font-size:12.9px;line-height:1.6}
.tx .sub{break-inside:avoid}
/* 文字だけのブロックに余りが出たとき、行間を少し広げて埋めるための指定（倍率は下のスクリプトが入れる） */
.blk{line-height:calc(1.62*var(--lh,1))}
.blk .small{line-height:calc(1.55*var(--lh,1))}
.blk .tx.mid{line-height:calc(1.6*var(--lh,1))}
.blk .cls li{line-height:calc(1.5*var(--lh,1))}
.blk .price,.blk .terms,.blk .seatkey{line-height:calc(1.6*var(--lh,1))}
.blk.center{justify-content:center;align-items:center}
.blk.center .mid-box{max-width:640px;text-align:center}
.blk.center .mini-h{justify-content:center}
.face.v2 .bands{flex:1 1 auto;display:flex;flex-direction:column;justify-content:space-between}
.c4{columns:4;column-gap:13px;column-rule:1px solid rgba(23,21,18,.55)}
.side{display:flex;gap:12px;align-items:stretch}
.side>.body{flex:1 1 0;min-width:0}
.photo.fill{display:flex;flex-direction:column;align-self:stretch}
.photo.fill>.im{flex:1 1 auto;min-height:170px}
.photo.fill>.im>img{position:absolute;inset:0;width:100%;height:100%!important;object-fit:cover}
.reader-paper .side{display:block}
/* 風刺画：線画なので網点と色づけは掛けず、白地を紙の色になじませる */
.photo.toon{background:var(--paper);margin:0}
.toon .im::after{display:none}
.toon img{filter:grayscale(1) contrast(1.12);mix-blend-mode:multiply}
.toon-h{display:flex;align-items:baseline;gap:8px;font-family:var(--go);font-weight:900;font-size:14px;border-bottom:1px solid var(--rule);padding:0 2px 2px;margin-bottom:3px}
.toon-h span{background:var(--ink);color:var(--paper);font-size:11px;letter-spacing:.2em;padding:0 6px 0 8px}
.photo.toon figcaption{font-family:inherit;font-weight:800;font-size:12.6px;line-height:1.5;text-align:center;padding:4px 4px 2px}
.photo.toon figcaption i{display:block;font-style:normal;font-family:var(--go);font-weight:700;font-size:11.5px}
/* アラビア語の題字は下に点と払いが出るので、次の行とのあいだを空ける */
.face .mast .name-ar{font-size:120px;line-height:1;padding:6px 0 40px}
.face .mast .name-jp{margin-top:0}
.face .runhead{padding:5px 0 9px}
.face .runhead .name{line-height:1.2}
.seats{display:flex;height:24px;border:1px solid var(--rule);margin:5px 0 6px}
.seats span+span{border-left:2px solid var(--paper)}
.sk1{background:var(--ink)}
.sk2{background:var(--green)}
.sk3{background:repeating-linear-gradient(45deg,var(--ink) 0 1.5px,transparent 1.5px 5px)}
.sk4{background:radial-gradient(circle at 2px 2px,var(--ink) 1px,transparent 1.4px) 0 0/5px 5px}
.seatkey{list-style:none;display:flex;flex-wrap:wrap;gap:1px 14px;font-size:12.3px;line-height:1.6}
.seatkey i{display:inline-block;width:12px;height:12px;border:1px solid var(--rule);margin-right:5px;vertical-align:-1.5px}
.seatkey b{font-family:var(--go)}
.terms{list-style:none;font-size:12.6px;line-height:1.6}
.terms li{display:flex;gap:6px;text-indent:0;padding-left:0}
.terms li span{text-indent:0}
.terms li b{font-family:var(--go);flex:none}
.terms--w6 li b{width:6.1em}
.letter{background:#f4eeda;border:1px solid var(--rule);box-shadow:3px 3px 0 rgba(23,21,18,.35);padding:9px 12px 10px;margin:8px 4px 4px 1px;font-size:12.6px;line-height:1.6;display:flex;flex-direction:column;justify-content:center}
.letter h4{font-family:var(--go);font-weight:900;font-size:13px;letter-spacing:.1em;text-align:center;margin-bottom:5px}
.letter .fold{display:flex;align-items:center;gap:8px;font-family:var(--go);font-weight:700;font-size:10.5px;color:var(--ink-soft);margin:7px -12px}
.letter .fold::before,.letter .fold::after{content:"";flex:1;border-top:1px dashed var(--rule)}
.letter b{font-family:var(--go);font-weight:900;display:block;font-size:11.5px;letter-spacing:.08em}
.clocks{display:flex;justify-content:space-around;gap:6px;margin:6px 0 4px}
.clocks figure{text-align:center;font-family:var(--go);font-weight:900;font-size:12px;line-height:1.35}
.clocks svg{display:block;width:78px;height:78px;margin:0 auto 2px}
.clocks small{display:block;font-weight:700;font-size:11px}
/* ---- 押して拡大できる記事 ---- */""")
rep(".pano img{height:392px;object-fit:cover;object-position:50% 70%}", ".pano img{height:330px;object-fit:cover;object-position:50% 70%}")
i = s.index('<div class="bar" id="bar" hidden>'); j = s.index('<div class="reader" id="reader"')
s = s[:i] + """<div class="bar" id="bar" hidden>
  <span>記事や広告を押すと、拡大して読めます。</span>
  <span class="nav"><button class="turn" type="button" id="prevBtn">前の面</button><b id="pageNo">1面 / 8</b><button class="turn" type="button" id="nextBtn">次の面</button></span>
</div>
""" + s[j:]
rep(".turn:hover{background:#fff}", ".turn:hover{background:#fff}\n.turn:disabled{opacity:.35;cursor:default}\n.nav{display:flex;align-items:center;gap:10px;flex:none}")
i = s.index("  var zoomer=document.getElementById('zoomer')"); j = s.index("  // 記事を押すと、同じ記事の部分")
s = s[:i] + JS + s[j:]
rep("    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){ turn(); }", "    if(e.key==='ArrowRight'){ go(1); } else if(e.key==='ArrowLeft'){ go(-1); }")
p.write_text(s, encoding='utf-8')
