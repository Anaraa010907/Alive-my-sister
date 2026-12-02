(function(){
'use strict';
// Hint ladder (Phase 1). One ladder per stage, pure functions; game.js owns the state object and draws.
//  ① environment cue — always (stage.soft)
//  ② after t2 s or f2 fails  (stage.cue)        default 60 s / 2 fails, easy 30 s
//  ③ hint ring after t3 s or f3 fails (stage.ring, or the legacy stage.hint)   default 120 s / 4 fails, easy 75 s
// talk:true stages: ①② are shown only in the teller's world, ③ only in the doer's world.
// Fails = deaths / pull-backs, puzzle fails, TW.emit('fail', …) (counted by game.js).
// Timings live in TW.CFG.hint (game.js config object): {t2:[easy,normal], t3:[easy,normal], f2, f3, legacy:{swap, ring}}.
// Legacy stages (only stage.hint, no soft / cue / ring — the ch1 / ch2 format) keep the old early help: level ② (the ⇅
// pulse towards the hint's world) after legacy.swap s and the ③ ring after legacy.ring s (5 s / 12 s), any difficulty.
const TW=window.TW;
const DEF={t2:[30,60],t3:[75,120],f2:2,f3:4,legacy:{swap:5,ring:12}};
const cfg=()=>(TW.CFG&&TW.CFG.hint)||DEF;
const di=d=>d==='easy'?0:1;

function timers(diff,legacy){
  const c=cfg(),k=di(diff);
  if(legacy){const L=c.legacy||DEF.legacy;return{t2:L.swap,t3:L.ring,f2:c.f2,f3:c.f3};}
  return{t2:c.t2[k],t3:c.t3[k],f2:c.f2,f3:c.f3};
}
function levelFor(t,fails,diff,legacy){
  const c=timers(diff,legacy);
  if(t>=c.t3||fails>=c.f3)return 3;
  if(t>=c.t2||fails>=c.f2)return 2;
  return 1;
}
function init(stage,idx){
  const s=stage||{};
  return{idx,id:s.id!=null?s.id:idx,t:0,fails:0,level:1,talk:!!s.talk,legacy:!s.soft&&!s.cue&&!s.ring&&!!s.hint,
    teller:s.teller===0||s.teller===1?s.teller:null,doer:s.doer===0||s.doer===1?s.doer:null};
}
// advance the stage clock; returns true when the level went up (levels never go down within a stage)
function step(H,dt,diff){
  if(!H)return false;
  H.t+=dt;
  const l=Math.max(H.level,levelFor(H.t,H.fails,diff,H.legacy));
  if(l!==H.level){H.level=l;return true;}
  return false;
}
function fail(H,diff){
  if(!H)return false;
  H.fails++;
  const l=Math.max(H.level,levelFor(H.t,H.fails,diff,H.legacy));
  if(l!==H.level){H.level=l;return true;}
  return false;
}
// may hint `level` be shown to `viewer` now? viewer = the world on screen (a memory part: the controlled character,
// because everyone is in world 0). The target must also be in the drawn world — see game.js hintAt().
function visible(H,level,world){
  if(!H||level>H.level)return false;
  if(H.talk){
    if(level<=2)return H.teller==null||world===H.teller;
    return H.doer==null||world===H.doer;
  }
  return true;
}
// a stage hint field (object or function of S) → {world, x, y, show, r} | null.  y may be given as h (above G).
function pos(v,S){
  if(typeof v==='function'){try{v=v(S);}catch(e){return null;}}
  if(!v||typeof v!=='object')return null;
  let x=v.x,y=v.y;
  if(x==null&&v.obj&&S&&S.obj&&S.obj[v.obj]){const o=S.obj[v.obj];x=o.x!=null?o.x:(o.x0!=null?(o.x0+o.x1)/2:null);}
  if(x==null)return null;
  if(y==null)y=TW.G-(v.h||0);
  return{world:v.world===1?1:0,x,y,show:v.show||null,r:v.r||null};
}
function targetField(stage,level){
  if(!stage)return null;
  return level===1?stage.soft:level===2?stage.cue:(stage.ring||stage.hint);
}
TW.hints={DEF,timers,levelFor,init,step,fail,visible,pos,targetField};
})();
