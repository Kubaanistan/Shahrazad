"""後処理その2：画面の幅が広いとき（1100ピクセル以上）に、二面を左右に並べた見開きで見せる指定を足す。
post8.py のあとに実行する（rebuild.sh が順に呼ぶ）。幅の狭い画面では、これまでどおり一面ずつ表示する。

見開きの並びは実物の新聞と同じにしてある。最初は1面だけが見え、紙を一枚めくるごとに
2面と3面、4面と5面、6面と7面が左右に並び、最後は8面だけが見える。
画像やPDFを作るスクリプトは、<html> に data-single を付けて一面ずつの表示に固定する。
"""
import pathlib
p = pathlib.Path('paper/index.html'); s = p.read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b, 1)

# ---- 見た目の指定 ----
rep("/* ---- 割り付けの部品 ---- */", """/* ---- 見開き（画面の幅が広いとき）：紙を右半分に重ね、中央を軸にめくる ---- */
.zoomer.is-spread{width:2576px}
.stage.is-3d.is-spread .sheets{width:2560px;transform:translateX(var(--shift,0px));transition:transform 1.05s cubic-bezier(.35,.05,.2,1)}
.stage.is-3d.is-spread .sheet{justify-self:end;width:1280px;transform-origin:0 50%}
.stage.is-3d.is-spread #sheetA{z-index:4;--z:6px}.stage.is-3d.is-spread #sheetB{z-index:3;--z:4px}.stage.is-3d.is-spread #sheetC{z-index:2;--z:2px}.stage.is-3d.is-spread #sheetD{z-index:1;--z:0px}
.stage.is-3d.is-spread #sheetA.turned{z-index:1;--z:0px}.stage.is-3d.is-spread #sheetB.turned{z-index:2;--z:2px}.stage.is-3d.is-spread #sheetC.turned{z-index:3;--z:4px}.stage.is-3d.is-spread #sheetD.turned{z-index:4;--z:6px}
/* ---- 割り付けの部品 ---- */""")

# ---- 動きの指定 ----
rep("""  // 紙は幅1296の固定。画面が狭ければ紙ごと縮める。
  function fit(){
    scale=Math.min(1, document.documentElement.clientWidth/1296);
    zoomer.style.zoom=scale;
  }
""", """  // 紙は幅1296の固定。画面が狭ければ紙ごと縮める。画面の幅が広いときは、二面を左右に並べた見開きにする。
  var spread=false, ready=false;
  function fit(){
    var w=document.documentElement.clientWidth, was=spread;
    spread=(w>=1100 && !document.documentElement.hasAttribute('data-single'));
    zoomer.classList.toggle('is-spread', spread); stage.classList.toggle('is-spread', spread);
    scale=Math.min(1, w/(spread?2576:1296));
    zoomer.style.zoom=scale;
    if(ready && was!==spread){ show(); }
  }
""")
rep("""  function show(){
    var cur=Math.floor(page/2), from=lastSheet;
""", """  // 見開きのとき：めくった紙の枚数（0から4）で、左右に見える面が決まる。0枚なら1面だけ、4枚なら8面だけが見える。
  function turnedCount(){ return Math.ceil(page/2); }
  function showSpread(){
    var t=turnedCount(), all=sheets.length;
    clearTimeout(hideT);
    sheets.forEach(function(s,i){ s.classList.remove('gone','away'); s.classList.toggle('turned', i<t); });
    lastSheet=Math.floor(page/2);
    faces.forEach(function(f,i){ var on=(i===2*t-1||i===2*t); f.inert=!on; f.setAttribute('aria-hidden', on?'false':'true'); });
    // 1面だけ、8面だけのときは、その一面が画面の中央に来るように紙を半面ぶん寄せる。
    stage.style.setProperty('--shift', t===0?'-640px':(t===all?'640px':'0px'));
    pageNo.textContent=(t===0?'1':(t===all?String(faces.length):(2*t)+'・'+(2*t+1)))+'面 / '+faces.length;
    prevBtn.disabled=(t===0); nextBtn.disabled=(t===all);
  }
  function show(){
    if(spread){ showSpread(); return; }
    var cur=Math.floor(page/2), from=lastSheet;
""")
rep("""    var n=Math.max(0, Math.min(LAST, page+d)); if(n===page){ return; }
""", """    var n;
    if(spread){ var t=Math.max(0, Math.min(sheets.length, turnedCount()+d)); n=(t===0?0:(t===sheets.length?LAST:2*t-1)); }
    else{ n=Math.max(0, Math.min(LAST, page+d)); }
    if(n===page){ return; }
""")
rep("""  nextBtn.addEventListener('click', function(){ go(1); });
  show();
""", """  nextBtn.addEventListener('click', function(){ go(1); });
  ready=true; show();
""")
p.write_text(s, encoding='utf-8')
