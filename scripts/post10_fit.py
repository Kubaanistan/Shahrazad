"""後処理その3：面の全体が、いつも画面に収まるようにする。post9_spread.py のあとに実行する（rebuild.sh が順に呼ぶ）。

紙は、幅だけでなく高さにも合わせて縮める。下の帯は紙に重ねず、その上に紙を収める。
画面が低いときは下の帯を小さくし、画面の幅が狭いときは帯の案内の一行を出さない。
見開きにするかどうかは、二面を並べても一面のときとほぼ同じ大きさ（九割以上）で見られるかで決める。
画像やPDFを作るスクリプトは <html> に data-single を付けるので、そのときはこれまでどおり一面ずつ、幅だけに合わせる。
"""
import pathlib
p = pathlib.Path('paper/index.html'); s = p.read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b, 1)

# ---- 見た目の指定 ----
rep(".zoomer{width:1296px;margin:0 auto;padding:8px 8px 84px}", """.zoomer{width:1296px;margin:0 auto;padding:8px}
html[data-single] .zoomer{padding-bottom:84px}
/* 面の全体が画面に収まっているあいだは、縦にも横にも送らない */
html.is-fit{overflow:hidden}""")
# 帯の大きさの切り替えは、帯のもとの指定より後ろに置く（前に置くと、もとの指定に上書きされて効かない）
rep(".turn:focus-visible,.reader-close:focus-visible{outline:3px solid #9fd0b8;outline-offset:2px}", """.turn:focus-visible,.reader-close:focus-visible{outline:3px solid #9fd0b8;outline-offset:2px}
@media (max-width:560px){.bar{justify-content:center}.bar>span:first-child{display:none}}
@media (max-width:360px){.bar{font-size:12px;padding:6px 8px}.nav{gap:6px}.turn{padding:.55em .8em}}
@media (max-height:560px){.bar{font-size:11px;padding:4px 8px}.turn{padding:.35em .8em}}""")

# ---- 動きの指定 ----
rep("""  function fit(){
    var w=document.documentElement.clientWidth, was=spread;
    spread=(w>=1100 && !document.documentElement.hasAttribute('data-single'));
    zoomer.classList.toggle('is-spread', spread); stage.classList.toggle('is-spread', spread);
    scale=Math.min(1, w/(spread?2576:1296));
    zoomer.style.zoom=scale;
    if(ready && was!==spread){ show(); }
  }
  fit(); window.addEventListener('resize', fit);
""", """  // 面の全体が画面に収まるように、幅と高さの両方に合わせる。下の帯の分は空けておき、余った高さは上下に分ける。
  var faceH=0;
  function fit(){
    var root=document.documentElement, w=root.clientWidth, was=spread;
    if(root.hasAttribute('data-single')){
      spread=false; zoomer.classList.remove('is-spread'); stage.classList.remove('is-spread');
      scale=Math.min(1, w/1296); zoomer.style.zoom=scale;
      if(ready && was!==spread){ show(); }
      return;
    }
    if(!faceH){ zoomer.style.zoom=1; faceH=faces[0].offsetHeight; }
    var room=Math.max(120, window.innerHeight-(bar.hidden?0:bar.offsetHeight));
    var byH=room/(faceH+16), one=Math.min(1, w/1296, byH), two=Math.min(1, w/2576, byH);
    spread=(two>=one*0.9);
    zoomer.classList.toggle('is-spread', spread); stage.classList.toggle('is-spread', spread);
    scale=spread?two:one;
    // 縮めた大きさによって字の並びがわずかに変わり、面の高さも変わるので、実際の高さを測って、収まるまで合わせ直す。
    // 高さは、縮めていない body で測る（縮めた要素の寸法の返し方が、ブラウザによって違うため）。
    document.body.style.paddingTop='0px';
    var real=0;
    for(var k=0;k<4;k++){
      zoomer.style.zoom=scale; real=document.body.offsetHeight;
      if(real<=room){ break; }
      scale=scale*room/real*0.998;
    }
    document.body.style.paddingTop=Math.max(0, Math.floor((room-real)/2))+'px';
    root.classList.add('is-fit');
    if(ready && was!==spread){ show(); }
  }
  fit(); window.addEventListener('resize', fit);
""")
rep("document.fonts.ready.then(function(){ justify(); }); }", "document.fonts.ready.then(function(){ justify(); faceH=0; fit(); }); }")
rep("  stage.classList.add('is-3d'); bar.hidden=false;", "  stage.classList.add('is-3d'); bar.hidden=false; fit();")
rep("    stage.style.perspectiveOrigin='50% '+Math.round(window.innerHeight/2/scale)+'px';", "    stage.style.perspectiveOrigin=document.documentElement.classList.contains('is-fit')?'50% 50%':('50% '+Math.round(window.innerHeight/2/scale)+'px');")
p.write_text(s, encoding='utf-8')
print('post10_fit ok')
