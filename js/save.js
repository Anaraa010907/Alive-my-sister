(function(){
'use strict';
// Progress v2 (Phase 1): {v:2, unlocked:[ids], best:{id:{time,deaths,pulls}}, resume:{id:{part, partId, t, seed, time, deaths,
// pulls, whole}}, resumeOnline:{…same, written by online play only}, difficulty}. resume = the solo «Үргэлжлүүлэх» target.
// Stored under the same localStorage key as v1 ('tw.progress' = {unlocked, best}); v1 (and any unknown extra
// field) is migrated in place without losing anything. Works without storage (private mode): kept in memory.
const TW=window.TW;
const KEY='tw.progress',V=2,DIFF={easy:1,normal:1};
const clone=o=>JSON.parse(JSON.stringify(o));
const isObj=o=>!!o&&typeof o==='object'&&!Array.isArray(o);

function defaults(){return{v:V,unlocked:['ch1'],best:{},resume:{},difficulty:'normal'};}

function normResume(r){
  const out={};
  if(!isObj(r))return out;
  for(const id in r){
    if(!Object.prototype.hasOwnProperty.call(r,id)||id==='__proto__'||id==='constructor')continue;
    const e=r[id];
    if(typeof e==='number'&&isFinite(e)&&e>=0)out[id]={part:Math.floor(e)};          // §6 shorthand resume:{ch1:4}
    else if(isObj(e)&&isFinite(+e.part)&&+e.part>=0){
      const o=Object.assign({},e);o.part=Math.floor(+e.part);out[id]=o;
    }
  }
  return out;
}

// Any input (v1, v2, null, garbage) → a valid v2 object. Unknown fields are kept.
function migrate(raw){
  const d=defaults();
  if(!isObj(raw))return d;
  const out=Object.assign({},raw);
  out.v=V;
  out.unlocked=Array.isArray(raw.unlocked)?raw.unlocked.filter(x=>typeof x==='string'):[];
  for(const id of d.unlocked)if(out.unlocked.indexOf(id)<0)out.unlocked.unshift(id);
  out.best=isObj(raw.best)?raw.best:{};
  out.resume=normResume(raw.resume);
  if(raw.resumeOnline!==undefined)out.resumeOnline=normResume(raw.resumeOnline);
  out.difficulty=DIFF[raw.difficulty]?raw.difficulty:d.difficulty;
  return out;
}

let mem=null,writeOk=true;
function read(){try{const s=localStorage.getItem(KEY);return s?JSON.parse(s):null;}catch(e){return undefined;}}
function write(p){try{localStorage.setItem(KEY,JSON.stringify(p));writeOk=true;}catch(e){writeOk=false;}return writeOk;}

function load(){
  if(mem&&!writeOk)return clone(mem);                       // the last write failed (quota): storage holds an older value
  const raw=read();
  if(raw==null)return mem?clone(mem):defaults();            // nothing stored / storage unavailable / unreadable
  const p=migrate(raw);
  if(!isObj(raw)||raw.v!==V)write(p);                         // v1 → v2 once, in place
  return p;
}
function save(p){
  p=migrate(p);
  mem=clone(p);
  write(p);
  return clone(p);
}

TW.save={KEY,V,defaults,migrate,load,save};
})();
