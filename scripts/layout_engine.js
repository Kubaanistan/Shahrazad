/* オブジェクト中心の配置の仕組み（第2号から使う）。
   面の上に置くものを一つずつオブジェクトとして扱い、重なりを見つけて、どちらを優先するかを決める。
   本文（flow）は必ず譲る側で、上の層のオブジェクトが占めた部分を避けて、段ごとに流れる。
   window.PAGE_DEF を読み、#canvas の中に組み、結果を window.LAYOUT_REPORT に入れる。 */
(function(){
'use strict';
var PAGE = window.PAGE_DEF, canvas = document.getElementById('canvas');
var L = PAGE.line, COLW = PAGE.colW, GUT = PAGE.gutter, G = PAGE.gridTop;
var MINW = PAGE.minChars * PAGE.fontSize;   // 本文を流してよい最小の幅（既定は10文字ぶん）
var GAPY = 8, GAPX = 10;                    // 本文と、避ける相手とのあいだの空き
var LAYER = {runhead:60, ad:50, headline:40, photo:40, box:30, mini:30, flow:10, rule:5};
var NO_START = '、。，．・：；？！）〕］｝〉》」』】ゝゞーァィゥェォッャュョヮヵヶぁぃぅぇぉっゃゅょゎ々…‥”’';
var NO_END = '（〔［｛〈《「『【“‘';
var report = {collisions:[], flows:[], problems:[], notes:[]};
var byId = {};

function colX(c){ return (c-1)*(COLW+GUT); }
function snapUp(y){ return G + Math.ceil((y-G)/L - 1e-6)*L; }
function snapDown(y){ return G + Math.floor((y-G)/L + 1e-6)*L; }
function inter(a,b){
  var x1=Math.max(a.x,b.x), y1=Math.max(a.y,b.y), x2=Math.min(a.x+a.w,b.x+b.w), y2=Math.min(a.y+a.h,b.y+b.h);
  return (x2-x1>0.5 && y2-y1>0.5) ? {x:x1,y:y1,w:x2-x1,h:y2-y1} : null;
}
function resolveY(o){
  if(typeof o.y==='object'){ var r=byId[o.y.below]; o.y = r.y + r.h + (o.y.gap||0); }
  if(o.kind==='flow'){ o.y = snapUp(o.y); }
}

/* ---- 1. 本文以外のオブジェクトを置く ---- */
PAGE.objects.forEach(function(o){
  byId[o.id]=o;
  if(o.c){ o.x = colX(o.c[0]); o.w = colX(o.c[1]) + COLW - o.x; }
  if(o.layer==null){ o.layer = LAYER[o.kind]; }
  resolveY(o);
  if(o.kind==='flow'){ if(o.lines!=null){ o.h=o.lines*L; } else { o.h=snapDown(o.bottom)-o.y; } return; }
  var el=document.createElement('div');
  el.className='obj obj-'+o.kind+(o.cls?' '+o.cls:''); el.id='o-'+o.id; if(o.article){ el.setAttribute('data-art', o.article); } if(o.noread){ el.setAttribute('data-noread',''); }
  el.style.zIndex = o.over ? 70 : o.layer;
  if(o.kind==='rule'){
    el.style.left=o.x+'px'; el.style.top=o.y+'px'; el.style.width=Math.max(o.w||0,1)+'px'; el.style.height=Math.max(o.h||0,1)+'px';
    o.w=Math.max(o.w||0,1); o.h=Math.max(o.h||0,1); canvas.appendChild(el); o.el=el; return;
  }
  if(o.kind==='photo'){
    if(o.bottom!=null){ o.h = o.bottom - o.y; }
    el.innerHTML='<figure class="photo"><span class="im"><img src="'+o.img+'" alt="" style="object-position:'+(o.pos||'50% 50%')+'"></span><figcaption>'+o.caption+'</figcaption></figure>';
  } else { el.innerHTML=o.html; }
  el.style.left=o.x+'px'; el.style.width=o.w+'px'; el.style.top=(typeof o.y==='number'?o.y:0)+'px';
  canvas.appendChild(el); o.el=el;
  if(o.kind==='photo'){
    var fig=el.firstChild, im=fig.querySelector('.im'), cap=fig.querySelector('figcaption');
    fig.style.height=o.h+'px';
    o.imgH = o.h - cap.offsetHeight - 8;         // 枠線と内側の余白が上下で8
    im.style.height=o.imgH+'px';
  } else if(o.bottom!=null){ o.h=o.bottom-o.y; el.style.height=o.h+'px'; }
  else if(o.h!=null){ el.style.height=o.h+'px'; }
  else { o.h=Math.ceil(el.getBoundingClientRect().height); }
  if(o.over){                                   // 写真の上に載るもの：写真の画像の下の端に合わせる
    var p=byId[o.over]; o.x=p.x+4; o.w=p.w-8; el.style.left=o.x+'px'; el.style.width=o.w+'px';
    o.h=Math.ceil(el.getBoundingClientRect().height); o.y=p.y+4+p.imgH-o.h; el.style.top=o.y+'px';
  }
});

/* ---- 2. 重なりを見つけて、どちらを優先するかを決める ---- */
function overrideFor(a,b){
  var r=null; (PAGE.overrides||[]).forEach(function(v){ if((v.win===a.id&&v.lose===b.id)||(v.win===b.id&&v.lose===a.id)){ r=v; } }); return r;
}
var solid = PAGE.objects.filter(function(o){ return o.kind!=='rule' && o.kind!=='runhead'; });
for(var i=0;i<solid.length;i++){ for(var j=i+1;j<solid.length;j++){
  var a=solid[i], b=solid[j], r=inter(a,b); if(!r){ continue; }
  var c={a:a.id, b:b.id, area:r};
  if(a.over===b.id || b.over===a.id){
    var top=(a.over===b.id)?a:b, under=(top===a)?b:a;
    c.type='over'; c.win=top.id; c.lose=under.id; c.reason=top.why||'短い文字だけなので、写真の上に載せる';
  } else if(a.over||b.over){ continue;           // 上に載るものは、載せた相手の中に収まっているので、ほかとは比べない
  } else if(a.kind==='flow' && b.kind==='flow'){
    c.type='error'; report.problems.push('本文どうしが重なっています：'+a.id+' と '+b.id);
  } else if(a.kind==='flow' || b.kind==='flow'){
    var f=(a.kind==='flow')?a:b, o=(f===a)?b:a;
    c.type='wrap'; c.win=o.id; c.lose=f.id; c.own=(o.article===f.article);
    (f.obstacles=f.obstacles||[]).push(o);
    c.reason=o.why||(c.own?'同じ記事の'+PAGE.kindName[o.kind]+'なので、本文が避ける':'既定の順位どおり、'+PAGE.kindName[o.kind]+'を優先し、本文が避ける');
  } else {
    var ov=overrideFor(a,b), win, lose;
    if(ov){ win=byId[ov.win]; lose=byId[ov.lose]; c.reason=ov.why; }
    else if(a.layer!==b.layer){ win=(a.layer>b.layer)?a:b; lose=(win===a)?b:a; c.reason='既定の順位どおり'; }
    else { report.problems.push('優先が決まっていません：'+a.id+' と '+b.id); c.type='error'; report.collisions.push(c); continue; }
    c.type='cover'; c.win=win.id; c.lose=lose.id; win.el.style.zIndex=Math.max(+win.el.style.zIndex, +lose.el.style.zIndex+1);
    if(lose.kind!=='photo'){ report.problems.push('文字のあるものが隠れています：'+lose.id+'（上にあるのは '+win.id+'）'); }
  }
  report.collisions.push(c);
} }

/* ---- 3. 本文を、避ける相手を除いた残りの形に、段ごとに流す ---- */
function fits(el){ return el.scrollHeight <= el.clientHeight + 1; }
function layoutFlow(f){
  var segs=[], info={id:f.id, article:f.article, segments:[], overflowChars:0, slackLines:0};
  for(var c=f.c[0]; c<=f.c[1]; c++){
    var cx=colX(c), col={x:cx, y:f.y, w:COLW, h:f.h}, blocks=[], floats=[];
    (f.obstacles||[]).forEach(function(o){
      var gp=(o.gapY!=null?o.gapY:GAPY); var r=inter(col, {x:o.x, y:o.y-gp, w:o.w, h:o.h+2*gp}); if(!r){ return; }
      var leftFree=r.x-cx, rightFree=(cx+COLW)-(r.x+r.w);
      if(leftFree>=MINW && leftFree>=rightFree){ floats.push({side:'right', top:r.y, bottom:r.y+r.h, w:COLW-leftFree+GAPX, o:o}); }
      else if(rightFree>=MINW){ floats.push({side:'left', top:r.y, bottom:r.y+r.h, w:COLW-rightFree+GAPX, o:o}); }
      else {
        blocks.push({top:r.y, bottom:r.y+r.h, o:o});
        if(leftFree>0.5||rightFree>0.5){ report.notes.push(f.id+' の'+c+'段目：'+o.id+' の横に残る幅が'+PAGE.minChars+'文字に足りないので、そこには本文を流していません。'); }
      }
    });
    blocks.sort(function(p,q){ return p.top-q.top; });
    var y=f.y, ivs=[], prev=null;
    blocks.forEach(function(b){ if(b.top>y){ ivs.push({top:y, bottom:b.top, above:prev, below:b.o}); } if(b.bottom>y){ y=b.bottom; prev=b.o; } });
    if(y<f.y+f.h){ ivs.push({top:y, bottom:f.y+f.h, above:prev, below:null}); }
    ivs.forEach(function(iv){
      var top=snapUp(iv.top), bottom=snapDown(iv.bottom), lines=Math.round((bottom-top)/L);
      if(lines<2){ if(lines>0){ report.notes.push(f.id+' の'+c+'段目：'+lines+'行ぶんの隙間は短すぎるので、本文を流していません。'); } return; }
      var el=document.createElement('div'); el.className='seg'; el.setAttribute('data-art', f.article); el.style.left=cx+'px'; el.style.top=top+'px'; el.style.width=COLW+'px'; el.style.height=(bottom-top)+'px';
      ['left','right'].forEach(function(side){
        var cur=top; floats.filter(function(fl){ return fl.side===side && fl.bottom>top && fl.top<bottom; }).sort(function(p,q){ return p.top-q.top; }).forEach(function(fl){
          var t=Math.max(fl.top,top), b=Math.min(fl.bottom,bottom), gap=Math.max(0,t-cur);
          el.insertAdjacentHTML('beforeend','<i class="fl" style="float:'+side+';clear:'+side+';width:0;height:'+gap+'px"></i><i class="fl" style="float:'+side+';clear:'+side+';width:'+fl.w+'px;height:'+(b-t)+'px"></i>');
          cur=b;
        });
      });
      canvas.appendChild(el);
      segs.push({el:el, col:c, top:top, bottom:bottom, lines:lines, above:iv.above, below:iv.below, used:0});
    });
  }
  // 流し込み：段の左から右へ、段の中では上から下へ
  var pcls=[]; if(f.marks){ f.paras=f.paras.map(function(t,i){ for(var m=0;m<f.marks.length;m++){ var mk=f.marks[m]; if(t.indexOf(mk[0])===0){ pcls[i]=mk[1]; return mk[2]?t.slice(mk[0].length):t; } } return t; }); }
  var pi=0, off=0, paras=f.paras;
  segs.forEach(function(s){
    while(pi<paras.length){
      var rest=paras[pi].slice(off), p=document.createElement('p'); if(off>0 || (pi===0 && f.contFirst)){ p.className='cont'; } if(f.qa && /^――/.test(paras[pi])){ p.classList.add('q'); } if(pcls[pi]){ p.classList.add(pcls[pi]); }
      p.textContent=rest; s.el.appendChild(p);
      if(fits(s.el)){ pi++; off=0; continue; }
      var lo=0, hi=rest.length;
      while(hi-lo>1){ var mid=(lo+hi)>>1; p.textContent=rest.slice(0,mid); if(fits(s.el)){ lo=mid; } else { hi=mid; } }
      var n=lo;
      while(n>0 && NO_START.indexOf(rest.charAt(n))>=0){ n--; }
      while(n>0 && NO_END.indexOf(rest.charAt(n-1))>=0){ n--; }
      if(n<=0){ s.el.removeChild(p); } else { p.textContent=rest.slice(0,n); p.classList.add('split'); off+=n; }
      break;
    }
    var last=s.el.querySelector('p:last-of-type');
    s.used = last ? Math.round((last.offsetTop+last.offsetHeight)/L) : 0;
  });
  for(var k=pi;k<paras.length;k++){ info.overflowChars += paras[k].length - (k===pi?off:0); }
  segs.forEach(function(s){ info.slackLines += s.lines - s.used; info.segments.push({col:s.col, top:s.top, bottom:s.bottom, lines:s.lines, used:s.used}); });
  // 決まりの確かめ：別の記事のものが、本文の途中を横切っていないか
  segs.forEach(function(s){
    if(s.used>0 && s.above && s.above.article!==f.article){
      var upper=segs.filter(function(t){ return t.col===s.col && t.bottom<=s.top && t.used>0; });
      if(upper.length){ report.problems.push(f.id+' の'+s.col+'段目：別の記事の '+s.above.id+' が本文の途中を横切っています。'); }
    }
  });
  info.rest=[]; for(var k2=pi;k2<paras.length;k2++){ info.rest.push(k2===pi?paras[k2].slice(off):paras[k2]); }
  info.restCont = off>0;   // 次の面へ送る残りと、その頭が段落の途中かどうか
  if(info.overflowChars>0){ if(f.carry){ report.notes.push(f.id+'：残りの'+info.overflowChars+'文字は、'+f.carry+'へ送ります。'); } else { report.problems.push(f.id+'：本文が'+info.overflowChars+'文字、入りきっていません。'); } }
  report.flows.push(info);
}
PAGE.objects.forEach(function(o){ if(o.kind==='flow'){ layoutFlow(o); } });

// 面からのはみ出しを確かめる
PAGE.objects.forEach(function(o){ if(o.kind!=='rule' && !o.bleed && (o.y+o.h>PAGE.contentH+0.5 || o.x+o.w>PAGE.contentW+0.5)){ report.problems.push(o.id+' が面からはみ出しています（下の端 '+Math.round(o.y+o.h)+'、面の高さ '+PAGE.contentH+'）。'); } });
report.rects = PAGE.objects.filter(function(o){ return o.kind!=='rule'; }).map(function(o){ return {id:o.id, kind:o.kind, x:Math.round(o.x), y:Math.round(o.y), w:Math.round(o.w), h:Math.round(o.h)}; });
window.LAYOUT_REPORT = report;
})();
