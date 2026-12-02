(function(){
'use strict';
// Parts (Phase 1). A chapter may list `parts:[ids]`; every part is one level file registered as TW.parts[id]
// (format: docs/design/ch1/sections.md §6). A chapter without `parts` (the current ch1 / ch2 format) is one
// implicit part: the chapter definition itself. game.js loads parts through TW.partsys; this file only holds
// the registry and pure helpers (no engine state).
const TW=window.TW;
TW.parts=TW.parts||{};

function hash(str){let h=2166136261;for(let i=0;i<str.length;i++)h=Math.imul(h^str.charCodeAt(i),16777619);return h>>>0;}

// Difficulty-dependent value in level data: TW.D(easy, normal). Level files are evaluated before the difficulty
// is known, so this returns a marker that partsys.resolve() replaces when the part loads.
function D(easy,normal){return{__D:[easy,normal]};}
const isD=v=>!!v&&typeof v==='object'&&Array.isArray(v.__D)&&v.__D.length===2&&Object.keys(v).length===1;

// Deep-resolve D markers. Structural sharing: objects / arrays without markers are returned as the same object
// (so legacy chapter definitions are never copied). Functions and class instances are kept as they are.
function resolve(v,diff,depth){
  depth=depth|0;
  if(isD(v))return v.__D[diff==='easy'?0:1];
  if(!v||typeof v!=='object'||depth>16)return v;
  if(Array.isArray(v)){
    let out=null;
    for(let i=0;i<v.length;i++){const r=resolve(v[i],diff,depth+1);if(r!==v[i]){if(!out)out=v.slice();out[i]=r;}}
    return out||v;
  }
  const proto=Object.getPrototypeOf(v);if(proto!==Object.prototype&&proto!==null)return v;
  let out=null;
  for(const k in v){
    if(!Object.prototype.hasOwnProperty.call(v,k))continue;
    const r=resolve(v[k],diff,depth+1);
    if(r!==v[k]){if(!out)out=Object.assign({},v);out[k]=r;}
  }
  return out||v;
}

// Part ids of a chapter; [null] = legacy chapter (the chapter definition is its only part).
function list(chap){return chap&&Array.isArray(chap.parts)&&chap.parts.length?chap.parts.slice():[null];}

const warned={};
// A missing part file must not crash the game: a flat placeholder with a walk-out exit keeps indices stable.
function placeholder(id){
  if(!warned[id]){warned[id]=1;try{console.warn('[parts] missing part '+id+' (placeholder used)');}catch(e){}}
  return{id,missing:true,width:640,start:[[80,0],[110,0]],
    worlds:[{ground:[[-300,1000,0]]},{ground:[[-300,1000,0]]}],exit:{kind:'walk',x:600},objects:[],stages:[]};
}
const has=id=>typeof id==='string'&&Object.prototype.hasOwnProperty.call(TW.parts,id);
function get(id){return id==null?null:(has(id)?TW.parts[id]:placeholder(String(id)));}
function missing(chap){return list(chap).filter(id=>id!=null&&!has(id));}

// Part seed = chapter seed ^ hash(partId). The single implicit part of a legacy chapter keeps the chapter seed
// (so puzzles of ch1 / ch2 generate exactly as before).
function seedFor(chSeed,partId){return partId?((chSeed^hash(String(partId)))>>>0):chSeed;}

TW.D=D;
TW.partsys={hash,D,isD,resolve,list,get,missing,seedFor};
})();
