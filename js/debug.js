(function(){
'use strict';
// Debug overlay (Phase 1): ?debug=1 or F3 toggles a small canvas panel. Off by default. Developer text only —
// the wordless rule applies to the game, not to this tool. game.js calls TW.debug.draw(ctx, info, VW, GH) after
// each frame while TW.debug.on; this file has no engine state of its own.
const TW=window.TW;
const url=(()=>{try{return /[?&]debug=1(?:[&#]|$)/.test(location.search);}catch(e){return false;}})();
const f1=v=>v==null?'-':(typeof v==='number'?(Math.abs(v)>=100?Math.round(v):+v.toFixed(1)):String(v));

function lines(I){
  const L=[];
  L.push(`ch ${I.chapter} · part ${I.part}/${I.parts} ${I.partId}${I.memory?' · memory':''}${I.noDeath?' · noDeath':''}`);
  L.push(`mode ${I.mode}${I.paused?' (paused)':''} · diff ${I.difficulty} · fps ${f1(I.fps)}`);
  const h=I.hint;
  L.push(`stage ${I.stage}${I.stageId!=null&&I.stageId!==I.stage?' ['+I.stageId+']':''}/${I.stages}`+
    (h?` · hint ③${h.level===3?'●':'○'} L${h.level} t ${f1(h.t)}s fails ${h.fails} (② ${h.t2}s/${h.f2} ③ ${h.t3}s/${h.f3})${h.talk?' talk '+h.teller+'→'+h.doer:''}`:' · no stage'));
  for(const c of I.chars)L.push(`${c.i?'Д':'А'} x ${f1(c.x)} y ${f1(c.y)} cp ${c.cpi}@${f1(c.cp)}${c.pull?' PULL':''}${c.dying?' DYING':''}${c.active?' *':''}${c.puppet?' (net)':''}`);
  const n=I.net;
  L.push(`net ${n.mode}${n.mode==='online'?` role ${n.role} ${n.host?'host':'guest'} ${n.connected?'on':'OFF'} ${n.code||''}`:''} · seed ${n.seed} ch ${n.chSeed}`);
  L.push(`deaths ${I.deaths} pulls ${I.pulls} fails ${I.fails} · t ${f1(I.time)}s`);
  return L;
}
function draw(ctx,I,VW,GH){
  const L=lines(I),lh=13,pad=6,w=Math.min(VW-16,430),h=L.length*lh+pad*2,x=8,y=Math.max(8,Math.min(48,GH-h-8));
  ctx.save();
  ctx.fillStyle='rgba(0,0,0,0.62)';ctx.fillRect(x,y,w,h);
  ctx.strokeStyle='rgba(255,255,255,0.2)';ctx.lineWidth=1;ctx.strokeRect(x+0.5,y+0.5,w-1,h-1);
  ctx.font='11px ui-monospace,Menlo,Consolas,monospace';ctx.textAlign='left';ctx.textBaseline='top';ctx.fillStyle='#d8f0c8';
  for(let i=0;i<L.length;i++)ctx.fillText(L[i],x+pad,y+pad+i*lh,w-pad*2);
  ctx.restore();
  api.drawn++;
}
const api={url,on:url,drawn:0,lines,draw,
  toggle(v){api.on=v==null?!api.on:!!v;try{TW.emit('debug',{on:api.on});}catch(e){}return api.on;}};
addEventListener('keydown',e=>{if(e.code==='F3'||e.key==='F3'){e.preventDefault();api.toggle();}});
TW.debug=api;
})();
