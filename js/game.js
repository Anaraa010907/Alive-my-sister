(function(){
'use strict';
const TW=window.TW;
const H=TW.H,G=TW.G,DEATH_Y=TW.DEATH_Y,STEP=1/60,VB=G+32;
const PROTOTYPE_UNLOCK_ALL=true;
// Engine tuning (Phase 1). One place for the magic numbers of parts, hints, no-death, net flow.
const CFG={
  fade:0.6,                          // part transition: fade out, then fade in (s); white into a memory part, black otherwise
  exitR:45,                          // default exit radius around exit.x (u)
  interactCd:0.3,                    // local interact cooldown after a lever / puzzle / clue (s)
  pull:{hold:0.35,dur:1.5,lift:46,ring:20},   // no-death pull-back: pause, travel to the checkpoint, arc height, ring radius (≤3 s total)
  net:{st:0.2,readyTimeout:5,readyResend:1,syncAfter:6,seqJump:2000},   // own state rate (s) · host waits ≤5 s for the guest's ready ·
                                     // a waiting guest resends ready every 1 s and asks for a sync every 6 s · max plausible seq gap
  hint:{t2:[30,60],t3:[75,120],f2:2,f3:4,legacy:{swap:5,ring:12}},   // hint ladder [easy, normal] s, fail counts; stages without ①② data keep the old 5 s ⇅ / 12 s ring
  diffs:['easy','normal'],defaultDiff:'normal'
};
TW.CFG=CFG;
const DEBUG_URL=(()=>{try{return /[?&]debug=1(?:[&#]|$)/.test(location.search);}catch(e){return false;}})();
const PARTSYS=TW.partsys||null,HINTS=TW.hints||null;
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const ease=t=>t*t*(3-2*t);
function rng(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
function hashStr(str){let h=2166136261;for(let i=0;i<str.length;i++)h=Math.imul(h^str.charCodeAt(i),16777619);return h>>>0;}
const overlap=(a,b)=>a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y;
const errOnce={};function logErr(k,e){if(!errOnce[k]){errOnce[k]=1;console.error('['+k+']',e);}}

// ================= chapter loading =================
// CHAP = chapter definition (id, num, title, parts). CH = the level of the current part: the chapter itself for a
// legacy chapter, else the part merged with the chapter's id/num/title (so CH.id is always the chapter id).
let CHAP=null,PARTS=[null],CH=null,LV=null,DEC=null;
// both data formats: legacy numbers (x) / {x,y,w,h} and the §6 part format [x,h] / ground [x0,x1,h] / {x,w,top,th}
const ptX=p=>Array.isArray(p)?+p[0]:+p,ptH=p=>Array.isArray(p)?(+p[1]||0):0;
function normBlock(b){
  if(b.y!=null||b.top==null)return b;
  const th=b.th!=null?b.th:b.top;
  return Object.assign({},b,{y:G-b.top,h:th});
}
function loadChapter(def){
  CH=def;
  const worlds=[0,1].map(w=>{const d=(def.worlds&&def.worlds[w])||{};
    const ground=(d.ground||[]).map(g=>[g[0],g[1],+g[2]||0]).sort((a,b)=>a[0]-b[0]);
    const gaps=[];for(let i=0;i<ground.length-1;i++)if(ground[i+1][0]>ground[i][1])gaps.push([ground[i][1],ground[i+1][0]]);
    return{ground,gaps,blocks:(d.blocks||[]).map(normBlock),water:d.water||[],grass:d.grass||[],bones:d.bones||[],ice:d.ice||[],decor:d.decor||[],dark:d.dark||[]};});
  const st=def.start||[100,100],cps=(def.checkpoints||[[],[]]);
  LV={width:def.width||3300,worlds,deathY:def.deathY||DEATH_Y,
    start:[0,1].map(i=>[ptX(st[i]!=null?st[i]:100),ptH(st[i])]),
    cps:[0,1].map(i=>(cps[i]||[]).map(p=>[ptX(p),ptH(p)]).sort((a,b)=>a[0]-b[0]))};
  // decor
  const keep=[];
  for(const o of def.objects||[]){if(o.x0!=null)keep.push([o.x0-30,o.x1+30]);else if(o.x!=null)keep.push([o.x-40,o.x+60]);}
  for(const e of def.enemies||[])if(e.type==='raven')keep.push([e.x-30,e.x+30]);
  if(def.exit)keep.push([def.exit.x-70,def.exit.x+70]);
  DEC=[0,1].map(w=>{
    const r=rng(11+w*101+(def.num||1)*977),W=worlds[w],D={trees:[],grass:[],fg:[]};
    const onGround=x=>W.ground.some(g=>x>g[0]+12&&x<g[1]-12);
    const inBlock=x=>W.blocks.some(b=>b.k!=='cliff'&&x>b.x-10&&x<b.x+b.w+10&&b.h>30);
    const nearGap=x=>W.gaps.some(g=>x>g[0]-25&&x<g[1]+25);
    let x=-40;
    while(x<LV.width-60){x+=42+r()*95;const q=r(),f=q<0.38?1:(q<0.7?0.8:0.6);
      if(f===1&&(!onGround(x)||nearGap(x)||inBlock(x)||keep.some(k=>x>k[0]&&x<k[1])))continue;
      const wd=f===1?7+r()*9:(f===0.8?5+r()*5:3+r()*3),br=[],n=(f===0.6?3:4)+Math.floor(r()*3);
      for(let i=0;i<n;i++){const y0=G-48-r()*(f===1?200:170),L=(f===1?24:16)+r()*(f===1?42:26),subs=[];
        const ns=2+Math.floor(r()*2);for(let k=0;k<ns;k++)subs.push({t:0.35+r()*0.5,da:(r()-0.35)*1.2,L:L*(0.35+r()*0.35),tw:r()<0.75});
        br.push({y0,side:r()<0.5?-1:1,a:0.3+r()*0.7,L,w0:Math.max(1,wd*(0.2+r()*0.12)),subs});}
      D.trees.push({x,f,wd,lean:(r()-0.5)*(f===1?14:10),br,hl:r()<0.5});}
    D.clumps=[];for(const g of W.ground){let cx=Math.max(g[0],-120)+20+r()*60;while(cx<Math.min(g[1],LV.width+200)-15){if(!keep.some(k=>cx>k[0]+20&&cx<k[1]-20))D.clumps.push({x:cx,n:4+Math.floor(r()*6),h:(w?8:10)+r()*(w?11:16),s:r()*100});cx+=(w?50:34)+r()*(w?120:90);}}
    for(const g of W.ground)for(let gx=Math.max(g[0],-120)+2;gx<Math.min(g[1],LV.width+200)-1;gx+=2.5+r()*4.5)D.grass.push([gx,1.5+r()*(w?4:6),(r()-0.5)*3]);
    let fx=150;while(fx<LV.width+1500){fx+=260+r()*380;D.fg.push({x:fx,h:24+r()*30,n:3+Math.floor(r()*3),s:r()*1000,leaf:true});}
    return D;});
}

// ================= state =================
let S;
function mkChar(i,x,h){h=h||0;const P=i===0?TW.PHYS.brother:TW.PHYS.sister;return{i,w:P.w,h:P.h,x,y:G-h-P.h,vx:0,vy:0,onGround:true,face:1,walk:0,stepPh:0,cp:x,cpH:h,cpi:-1,dying:0,spawn:0,coyote:0,jumpBuf:0,
  gravity:P.gravity,jumpV:P.jumpV,speed:P.speed,pushing:false,look:0,lookT:0,reach:0,callCd:0,pushSnd:0,snap:false,hidden:false,stillT:0,inGrass:false,pull:null,actCd:0};}
function makeObj(d){
  const o=Object.assign({},d,{def:d,on:false,p:0,held:false,a:0});
  if(o.type==='crate'){const P=TW.PHYS.crate;Object.assign(o,{w:P.w,h:P.h,y:G-P.h,vy:0,onGround:true,home:d.x,respawn:0,fade:1});}
  if(o.type==='lever'&&o.y==null)o.y=G-(+d.h||0);    // §6: h = height above the ground line
  if(o.type==='puzzle')o.cool=0;
  return o;
}
function makeState(){
  const st=LV.start;
  const s={t:0,time:0,mode:'title',active:0,deaths:0,paused:false,
    chars:[mkChar(0,st[0][0],st[0][1]),mkChar(1,st[1][0],st[1][1])],obj:Object.create(null),objList:[],enemies:[],
    ripples:[],parts:[],amb:[[],[]],cams:[0,0],stage:0,stageT:0,noises:[],
    ending:null,introCall:false,flash:[0,0],swf:[0,0],glow:0,white:0,musicOn:{},
    seed:1,netMode:'solo',role:null,pz:null,netAcc:0,pzData:{},
    // Phase 1: parts, difficulty, no-death, hints, transitions
    chapter:CHAP?CHAP.id:CH.id,partIndex:0,partId:CH.partId||CH.id,nParts:1,memory:!!CH.memory,noDeath:!!CH.noDeath,
    chSeed:1,difficulty:CFG.defaultDiff,easy:false,pulls:0,fails:0,hint:null,hints:Object.create(null),fade:null,trans:null,wait:null,netDup:0,
    whole:true,heldBy:Object.create(null)};
  s.D=(easy,normal)=>s.difficulty==='easy'?easy:normal;
  for(const d of CH.objects||[]){const o=makeObj(d);s.objList.push(o);if(o.id)s.obj[o.id]=o;}
  // whose phone decides a plate's held state online (the plate's world): the plate itself and every target of it
  for(const o of s.objList)if(o.type==='plate'){if(o.id)s.heldBy[o.id]=o.world;for(const id of [].concat(o.target||[]))s.heldBy[id]=o.world;}
  return s;
}
function spawnEnemy(def){
  const e=Object.assign({},def,{def,x:def.x,y:def.y!=null?def.y:G-20,w:20,h:20,vx:0,vy:0,face:1,onGround:true,state:'idle',t:0,anim:0,alive:true});
  const T=TW.enemyTypes[def.type];
  if(T&&T.init){try{T.init(e,api);}catch(err){logErr('init:'+def.type,err);}}
  if(def.y==null&&!(T&&T.init))e.y=G-e.h;
  return e;
}
function spawnEnemies(){S.enemies=(CH.enemies||[]).filter(d=>S.netMode!=='online'||d.world===S.role).map(spawnEnemy);}

// ================= physics =================
function crates(){return S.objList.filter(o=>o.type==='crate');}
const SOLIDS={
  gate:o=>{const e=ease(o.p),top=o.top!=null?o.top:40;return{x:o.x,y:top-e*150,w:14,h:150};},
  drawbridge:o=>o.p>=1?{x:o.x0,y:G,w:o.x1-o.x0,h:14}:null,
  ropebridge:o=>o.p>=1?{x:o.x0,y:G,w:o.x1-o.x0,h:14}:null,
  ghostbridge:o=>o.a>0.5?{x:o.x0,y:G,w:o.x1-o.x0,h:14}:null
};
function solidsFor(w,noCrate){
  const out=[],W=LV.worlds[w];
  for(const g of W.ground)out.push({x:g[0],y:G-g[2],w:g[1]-g[0],h:300+g[2]});
  for(const b of W.blocks)out.push({x:b.x,y:b.y,w:b.w,h:b.h});
  for(const o of S.objList){
    if(o.type==='crate'){if(o.respawn>0)continue;if(w===0&&noCrate)continue;out.push({x:o.x,y:o.y,w:o.w,h:o.h,crate:w===0?o:null});continue;}
    if(o.world!==w)continue;const f=SOLIDS[o.type];if(f){const r=f(o);if(r)out.push(r);}
  }
  return out;
}
function prefilter(b,sol){for(const s of sol)s.skip=overlap(b,s);}
function moveX(b,dx,sol){if(!dx)return;b.x+=dx;for(const s of sol){if(s.skip)continue;if(overlap(b,s))b.x=dx>0?s.x-b.w:s.x+s.w;}}
function moveY(b,dy,sol){b.y+=dy;b.onGround=false;for(const s of sol){if(s.skip)continue;if(overlap(b,s)){if(dy>0){b.y=s.y-b.h;b.onGround=true;}else b.y=s.y+s.h;b.vy=0;}}}
const inZone=(x,zs)=>zs.some(z=>x>=z.x0&&x<=z.x1);

// ================= characters =================
const IDLE={};
// the world a character stands in: its own, or the living world in a memory part (both characters in world 0)
const worldOf=c=>S.memory?0:c.i;
function charsIn(w){return S.memory?(w===0?S.chars:[]):[S.chars[w]];}
function updateChar(c,dt,inp){
  if(c.pull){updatePull(c,dt);return;}
  if(c.dying>0){c.dying-=dt;if(c.dying<=0)respawn(c);return;}
  if(c.spawn>0)c.spawn=Math.max(0,c.spawn-dt*2.2);
  if(c.lookT>0){c.lookT-=dt;if(c.lookT<=0)c.look=0;}
  if(c.callCd>0)c.callCd-=dt;
  if(c.actCd>0)c.actCd-=dt;
  const dir=(inp.right?1:0)-(inp.left?1:0),acc=c.onGround?1100:750,want=dir*c.speed;
  if(c.vx<want)c.vx=Math.min(want,c.vx+acc*dt);else if(c.vx>want)c.vx=Math.max(want,c.vx-acc*dt);
  if(dir)c.face=dir;
  c.coyote=c.onGround?0.1:Math.max(0,c.coyote-dt);
  c.jumpBuf=inp.jumpPressed?0.13:Math.max(0,c.jumpBuf-dt);
  if(c.jumpBuf>0&&c.coyote>0){c.vy=-c.jumpV;c.jumpBuf=0;c.coyote=0;sfx('jump',0.9);}
  c.vy=Math.min(c.vy+c.gravity*dt,520);
  const wasG=c.onGround,vyB=c.vy,wc=worldOf(c),sol=solidsFor(wc);prefilter(c,sol);
  let dx=c.vx*dt;c.pushing=false;
  if(c.i===0&&dx&&c.onGround){
    for(const cr of crates()){
      if(cr.respawn>0||overlap(c,cr)||!overlap({x:c.x+dx,y:c.y,w:c.w,h:c.h},cr)||c.y+c.h<=cr.y+3)continue;
      const push=TW.PHYS.crate.push,pdx=Math.sign(dx)*Math.min(Math.abs(dx),push*dt),cs=solidsFor(0,true);
      for(const o of crates())if(o!==cr&&o.respawn<=0)cs.push({x:o.x,y:o.y,w:o.w,h:o.h});
      prefilter(cr,cs);const bx=cr.x;moveX(cr,pdx,cs);const moved=cr.x-bx;
      if(Math.abs(moved)>1e-3){c.pushing=true;dx=moved;c.vx=Math.sign(c.vx)*Math.min(Math.abs(c.vx),push);
        for(const s of sol)if(s.crate===cr)s.x=cr.x;
        c.pushSnd-=dt;if(c.pushSnd<=0){c.pushSnd=0.24;sfx('push',0.8);}}
      break;
    }
  }
  moveX(c,dx,sol);moveY(c,c.vy*dt,sol);
  const cx=c.x+c.w/2,W=LV.worlds[wc];
  const onBones=c.onGround&&inZone(cx,W.bones);
  if(c.onGround&&!wasG&&vyB>260){
    sfx('land',0.8);
    if(c.i===1&&vyB>300){S.noises.push({world:wc,x:cx,y:c.y+c.h,r:onBones?200:110,src:'land'});if(onBones)sfxAt('bones',wc,cx);}
  }
  c.walk+=Math.abs(c.vx)*dt*(c.i?0.21:0.17);
  const ph=Math.floor(c.walk/Math.PI);
  if(ph!==c.stepPh){c.stepPh=ph;
    if(c.onGround&&Math.abs(c.vx)>20){
      if(onBones){S.noises.push({world:wc,x:cx,y:c.y+c.h,r:170,src:'bones'});sfxAt('bones',wc,cx);}
      else if(c.inGrass&&ph%2===0)sfxAt('grassRustle',wc,cx,0.5);
    }}
  // hiding
  c.inGrass=inZone(cx,W.grass);
  c.stillT=(c.onGround&&Math.abs(c.vx)<15)?c.stillT+dt:0;
  const hid=c.inGrass&&c.onGround&&c.stillT>=0.25;
  if(hid&&!c.hidden)sfxAt('grassRustle',wc,cx,0.4);
  c.hidden=hid;
  if(c.onGround){const L=LV.cps[c.i];for(let k=0;k<L.length;k++){const p=L[k];if(c.x>=p[0]&&p[0]>c.cp){c.cp=p[0];c.cpH=p[1];c.cpi=k;}}}
  if(inZone(cx,W.water)&&c.y+c.h>G+19){die(c,'water');return;}
  if(c.y>LV.deathY)die(c,'fall');
}
function die(c,why){
  if(c.dying>0||c.pull||S.mode!=='play')return;
  if(S.noDeath){pullBack(c,why);return;}
  const wc=worldOf(c);
  c.dying=0.95;c.vx=0;c.vy=0;c.hidden=false;S.deaths++;S.flash[wc]=1;
  const cx=c.x+c.w/2,cy=c.y+c.h/2;
  for(let k=0;k<26;k++)S.parts.push({w:wc,x:cx+(Math.random()-0.5)*c.w,y:cy+(Math.random()-0.5)*c.h,vx:(Math.random()-0.5)*90,vy:-Math.random()*90-10,life:0.8+Math.random()*0.7,max:1.5,s:1+Math.random()*2,c:c.i?'#eef0f3':'#0a0908',g:why==='water'?280:120});
  if(why==='water'){splash(cx,G+16);sfx('splash');}
  sfx('death');TW.emit('death',{who:c.i,why});
  if(S.netMode==='online'&&c.i===S.role)netEv({t:'death',who:c.i});
  if(S.pz&&S.pz.who===c.i)closePuzzle();
  addFail('death:'+why,false);
}
// No-death mode (part/chapter noDeath:true): the partner's ring pulls the character back to the last checkpoint.
// No dissolve, no death sound; counted as a fail for the hint ladder (S.pulls, not S.deaths).
function pullBack(c,why){
  const cx=c.x+c.w/2;
  c.pull={t:0,x0:c.x,y0:c.y,why};c.vx=0;c.vy=0;c.hidden=false;c.pushing=false;S.pulls++;
  if(why==='water'){splash(cx,G+16);sfx('splash',0.7);}
  sfx(c.i?'callB':'callS',0.6);
  TW.emit('pull',{who:c.i,why});
  if(S.netMode==='online'&&c.i===S.role)netEv({t:'death',who:c.i,pull:1});
  if(S.pz&&S.pz.who===c.i)closePuzzle();
  addFail('pull:'+why,false);
}
function updatePull(c,dt){
  const P=CFG.pull,p=c.pull;p.t+=dt;
  const e=ease(clamp((p.t-P.hold)/P.dur,0,1)),tx=c.cp,ty=G-(c.cpH||0)-c.h;
  c.x=p.x0+(tx-p.x0)*e;c.y=p.y0+(ty-p.y0)*e-Math.sin(Math.PI*e)*P.lift;c.onGround=false;
  if(p.t>=P.hold+P.dur){c.pull=null;respawn(c,true);}
}
function respawn(c,soft){
  c.x=c.cp;c.y=G-(c.cpH||0)-c.h;c.vx=0;c.vy=0;c.dying=0;c.spawn=soft?0:1;c.onGround=true;c.face=1;c.snap=!soft;c.stillT=0;c.hidden=false;
  const wc=worldOf(c);S.enemies=S.enemies.map(e=>e.world===wc?spawnEnemy(e.def):e);
}
function splash(x,y){for(let k=0;k<20;k++)S.parts.push({w:0,x:x+(Math.random()-0.5)*14,y,vx:(Math.random()-0.5)*110,vy:-60-Math.random()*120,life:0.5+Math.random()*0.4,max:0.9,s:1+Math.random()*1.5,c:'rgba(215,203,175,0.85)',g:420});}

// ================= objects =================
function targetsOf(o){return [].concat(o.target||[]).map(id=>S.obj[id]).filter(Boolean);}
function objCenter(o){
  if(o.type==='drawbridge')return{x:(o.x0+o.x1)/2,y:G-40};
  if(o.type==='gate')return{x:o.x+7,y:110};
  if(o.x0!=null)return{x:(o.x0+o.x1)/2,y:G-10};
  return{x:o.x||0,y:(o.y||G)-20};
}
function pullLever(l){
  l.on=true;sfx('lever');sfx('rumble');
  netObj(l);
  triggerTargets(l);
  S.ripples.push({w:l.world,x:l.x,y:l.y-10,t:0,c:'208,52,58'});
}
function updateObjects(dt){
  for(const o of S.objList){
    if((o.type==='gate'||o.type==='drawbridge'||o.type==='ropebridge')&&o.on&&o.p<1)o.p=Math.min(1,o.p+dt/1.4);
    if(o.type==='lever'&&o.on&&o.p<1)o.p=Math.min(1,o.p+dt*4);
    if(o.type==='plate'){
      if(S.netMode==='online'&&o.world!==S.role)continue;
      let pr=false;
      for(const c of charsIn(o.world)){const cc=c.x+c.w/2;if(c.dying<=0&&!c.pull&&!c.pullFx&&c.onGround&&cc>=o.x0&&cc<=o.x1&&Math.abs(c.y+c.h-G)<1.5)pr=true;}
      if(o.world===0)for(const cr of crates()){const k=cr.x+cr.w/2;if(cr.respawn<=0&&k>=o.x0&&k<=o.x1&&Math.abs(cr.y+cr.h-G)<1.5)pr=true;}
      if(pr&&!o.held){sfx('ghost');for(const t of targetsOf(o)){const cn=objCenter(t);S.ripples.push({w:t.world,x:cn.x,y:cn.y,t:0,c:'200,215,245',big:true});}}
      if(pr!==o.held&&S.netMode==='online'){
        for(const t of targetsOf(o))if(t.world!==S.role||S.memory)netEv({t:'held',id:t.id,v:pr});
        if(S.memory&&o.id)netEv({t:'held',id:o.id,v:pr});   // memory: the partner sees this plate too
      }
      o.held=pr;o.on=pr;for(const t of targetsOf(o)){t.held=pr;}
    }
    if(o.type==='ghostbridge'){o.a+=((o.held?1:0)-o.a)*Math.min(1,dt*(o.held?4:7));o.on=o.held;}
    if(o.type==='puzzle'&&o.cool>0)o.cool-=dt;
    if(o.type==='crate'){
      if(S.netMode==='online'&&S.role!==0)continue;
      if(o.respawn>0){o.respawn-=dt;o.y+=8*dt;if(o.respawn<=0){o.x=o.home;o.y=G-o.h;o.vy=0;o.fade=0;}continue;}
      o.fade=Math.min(1,o.fade+dt*2);o.vy=Math.min(o.vy+1500*dt,520);
      const sol=solidsFor(0,true);for(const k of crates())if(k!==o&&k.respawn<=0)sol.push({x:k.x,y:k.y,w:k.w,h:k.h});
      prefilter(o,sol);moveY(o,o.vy*dt,sol);
      const cx=o.x+o.w/2,wet=inZone(cx,LV.worlds[0].water)&&o.y+o.h>G+26;
      if(o.y>LV.deathY||wet){o.respawn=0.8;if(wet){splash(cx,G+16);sfx('splash');}}
    }
  }
}
function pzData(p){
  if(!p)return null;if(p.id in S.pzData)return S.pzData[p.id];
  const K=TW.puzzles&&TW.puzzles[p.kind];let d=null;
  if(K&&K.gen){const key=String((p.params&&p.params.pair)||p.id);try{d=K.gen(rng((S.seed^hashStr(key))>>>0),p.params||{});}catch(e){logErr('pz.gen:'+p.kind,e);}}
  S.pzData[p.id]=d;return d;
}
const pzRoot=document.getElementById('twpz');
function openPuzzle(o,mode,who){
  if(!pzRoot||S.pz)return;
  const p=mode==='clue'?S.obj[o.puzzle]:o;if(!p)return;
  const PZK=TW.puzzles&&TW.puzzles[p.kind],data=pzData(p),body=pzRoot.querySelector('.b');
  // Wordless header (Phase 1): no visible text while playing. Names go to aria-labels; the UI stream draws icons
  // from #twpz[data-kind][data-mode][data-split] (mode = 'clue' | 'solve').
  const title=(PZK&&PZK.title)||'Оньсого',sub=mode==='clue'?'Найздаа хэлж өг':(p.kind==='split'?'Тэмдгээ найздаа хэлээд, түүнийхийг оруул':'Найзаасаа асууж шийд');
  const ti=pzRoot.querySelector('.ti'),su=pzRoot.querySelector('.su');
  ti.textContent='';su.textContent='';ti.setAttribute('aria-label',title);su.setAttribute('aria-label',sub);
  pzRoot.setAttribute('aria-label',title+' — '+sub);
  pzRoot.dataset.kind=p.kind||'';pzRoot.dataset.mode=mode;pzRoot.dataset.split=p.kind==='split'?'1':'0';
  body.innerHTML='';
  const z={obj:o,p,mode,who,cleanup:null,done:false};S.pz=z;
  for(const k in K)K[k]=false;for(const k in T)T[k]=false;for(const k in latch)latch[k]=false;
  const api={success:()=>finishPz(z,true),fail:()=>finishPz(z,false),close:()=>{if(S&&S.pz===z)closePuzzle();}};
  try{
    let r=null;
    if(PZK&&mode==='clue'&&PZK.showClue)r=PZK.showClue(body,data,api);
    else if(PZK&&mode==='solve'&&PZK.solve)r=PZK.solve(body,data,api);
    else{body.innerHTML='<div style="padding:28px;text-align:center;opacity:.8">Энэ оньсого удахгүй нэмэгдэнэ.</div>';
      if(mode==='solve'){const b=document.createElement('button');b.textContent='Шийдсэн гэж үзэх';b.className='twpz-fallback';b.onclick=()=>api.success();body.firstChild.appendChild(document.createElement('br'));body.firstChild.appendChild(b);}}
    if(typeof r==='function')z.cleanup=r;
  }catch(e){logErr('pz.open:'+p.kind,e);body.textContent='Алдаа гарлаа';}
  pzRoot.classList.add('open');sfx('switch',0.6);
}
function finishPz(z,ok){
  if(!S||S.pz!==z||z.done||z.mode!=='solve')return;z.done=true;const o=z.p;
  if(ok){o.on=true;sfx('ghost');netObj(o);triggerTargets(o);S.ripples.push({w:o.world,x:o.x,y:G-30,t:0,c:'150,190,255',big:true});}
  else{o.cool=3;S.noises.push({world:o.world,x:o.x,y:G-10,r:320,src:'fail'});sfx('fail');S.flash[o.world]=0.6;addFail('puzzle:'+o.id,true);}
  setTimeout(()=>{if(S&&S.pz===z)closePuzzle();},ok?700:450);
}
function closePuzzle(){
  const z=S&&S.pz;if(!z)return;S.pz=null;
  for(const c of S.chars)c.actCd=0;   // the interact cooldown only guards one burst; a solo overlay froze the clock
  try{if(z.cleanup)z.cleanup();}catch(e){logErr('pz.cleanup',e);}
  if(pzRoot){pzRoot.classList.remove('open');pzRoot.querySelector('.b').innerHTML='';}
}
if(pzRoot)pzRoot.querySelector('.x').addEventListener('click',()=>closePuzzle());
function triggerTargets(src){
  const online=S.netMode==='online';
  for(const t of targetsOf(src)){
    t.on=true;const c=objCenter(t);S.ripples.push({w:t.world,x:c.x,y:c.y,t:0,c:'208,52,58',big:true});
    // online: every target is reported — an other-world target triggers there, a same-world one is recorded (sync)
    if(online&&t.id)netEv(t.world!==S.role||S.memory?{t:'trig',id:t.id}:{t:'trig',id:t.id,src:1});
  }
}
// online: a lever / puzzle in my world turned on → the partner records it (reconnect sync; visible in memory parts)
function netObj(o){if(S.netMode==='online'&&o.id)netEv({t:'trig',id:o.id,src:1});}
function updatePuppet(c,dt){
  const r=c.remote;if(!r)return;
  const k=Math.min(1,dt*8);c.x+=(r.x-c.x)*k;c.y+=(r.y-c.y)*k;c.vx=r.vx;c.face=r.face||1;c.onGround=!!r.onGround;c.dying=r.dying?0.5:0;c.pullFx=!!r.pull;
  c.walk+=Math.abs(c.vx)*dt*(c.i?0.21:0.17);
}
// ---- network (engine side; js/net.js only transports) ----
// Every message except 'st' is an event stamped {seq, ep, pi, run}: seq = per-page counter, ep = per-page id,
// pi = sender's part index, run = chapter run (bumped by start / restart, adopted from the host's start / sync).
// Receivers accept messages only from the current partner (net.js sender id), drop seq ≤ last seen per sender
// (state reset whenever a room is created / joined / left), drop in-part events sent in another part and part-flow
// messages (part / ready / exit) of another run.
const NET={ep:Math.random().toString(36).slice(2,8),seq:0,run:0,in:Object.create(null),ready:{},go:-1,syncPending:false,peer:{present:false,id:null}};
const IN_PART={st:1,trig:1,held:1,call:1,death:1,fail:1,exit:1,state:1},RUN_MSG={part:1,ready:1,exit:1};
const isHost=()=>!!(TW.net&&TW.net.isHost);
const own=(o,k)=>o!=null&&(typeof k==='string'||typeof k==='number')&&Object.prototype.hasOwnProperty.call(o,k);
const objById=id=>S&&own(S.obj,id)?S.obj[id]:null;   // network ids never reach the prototype ('__proto__', 'constructor')
const HELD_TYPES={plate:1,ghostbridge:1};
// in a room (also while net.js reconnects: it queues events in order and flushes them after the reconnect)
function netSend(m){try{if(TW.net&&(TW.net.connected||TW.net.code))TW.net.send(m);}catch(e){logErr('net.send',e);}}
function netEv(m){m.seq=++NET.seq;m.ep=NET.ep;m.pi=S?S.partIndex:0;m.run=NET.run;netSend(m);return m;}
function netReset(){NET.in=Object.create(null);}
function netDup(m,from){
  if(m.seq==null||m.ep==null)return false;
  const k=from||'?',r=NET.in[k],seq=+m.seq;
  if(!isFinite(seq))return true;
  if(!r||r.ep!==m.ep){NET.in[k]={ep:m.ep,seq};return false;}   // first message of this sender (or of a new page of it)
  if(seq<=r.seq)return true;                                     // duplicate / older
  if(seq>r.seq+CFG.net.seqJump)return true;                      // implausible jump (stray / forged): ignored, counter kept
  r.seq=seq;return false;
}
function netTick(dt){
  if(S.netMode!=='online')return;
  S.netAcc+=dt;if(S.netAcc<CFG.net.st)return;S.netAcc=0;
  const c=S.chars[S.role],m={t:'st',pi:S.partIndex,x:+c.x.toFixed(1),y:+c.y.toFixed(1),vx:Math.round(c.vx),face:c.face,onGround:c.onGround,dying:c.dying>0,cpi:c.cpi};
  if(c.pull)m.pull=1;
  if(S.role===0)m.crates=crates().map(o=>[o.id,+o.x.toFixed(1),+o.y.toFixed(1),o.respawn>0?1:0]);
  const sh=S.enemies.filter(e=>e.seenBy==='other'&&e.alive);if(sh.length)m.sh=sh.map(e=>[e.type,+e.x.toFixed(1),+e.y.toFixed(1),e.w,e.h,e.face,e.state,+e.anim.toFixed(2)]);
  netSend(m);
}
function onNet(m,from){
  if(!m||typeof m!=='object'||typeof m.t!=='string')return;
  let peer=null;try{peer=TW.net&&TW.net.peer?TW.net.peer():null;}catch(e){}
  if(peer&&peer.id&&from!==peer.id){NET.foreign=(NET.foreign|0)+1;return;}    // only the current partner
  if(netDup(m,from)){if(S)S.netDup++;return;}
  if(m.t==='start'){startOnlineGuest(m);return;}
  if(m.t==='sync'){if(!isHost())applySync(m);return;}
  if(!S||S.netMode!=='online')return;
  if(IN_PART[m.t]&&m.pi!=null&&m.pi!==S.partIndex)return;
  if(RUN_MSG[m.t]&&m.run!=null&&m.run!==NET.run)return;
  switch(m.t){
    case 'st':{const c=S.chars[1-S.role];c.remote=m;if(c.x===undefined||Math.abs(c.x-m.x)>200){c.x=m.x;c.y=m.y;}
      if(m.cpi!=null){const L=LV.cps[c.i],k=m.cpi|0;if(k>=0&&L[k]){c.cpi=k;c.cp=L[k][0];c.cpH=L[k][1];}}
      if(S.role===1&&Array.isArray(m.crates))for(const a of m.crates){const o=Array.isArray(a)?objById(a[0]):null;if(o&&o.type==='crate'){o.x=+a[1];o.y=+a[2];o.respawn=a[3]?0.5:0;o.fade=1;}}
      S.ghosts=(Array.isArray(m.sh)?m.sh:[]).map(a=>({type:a[0],x:a[1],y:a[2],w:a[3],h:a[4],face:a[5],state:a[6],anim:a[7],world:1-S.role,alive:true}));break;}
    case 'trig':{const o=objById(m.id);if(o&&!o.on){o.on=true;if(o.world===viewW()){const c=m.src?{x:o.x||0,y:(o.y||G)-10}:objCenter(o);S.ripples.push({w:o.world,x:c.x,y:c.y,t:0,c:'208,52,58',big:!m.src});if(!m.src)sfx('rumble',0.8);}}break;}
    case 'held':{const o=objById(m.id);if(o)o.held=!!m.v;break;}
    case 'call':{const vw=viewW();S.noises.push({world:vw,x:+m.x,y:+m.y,r:260,src:'echo'});S.ripples.push({w:vw,x:+m.x,y:+m.y,t:-0.1,c:S.role===0?'208,52,58':'150,190,255'});
      sfxAt(S.role===0?'callS':'callB',vw,+m.x,0.7);const me=S.chars[S.role];if(me.dying<=0){me.lookT=1.4;me.look=S.role===0?-1:1;}break;}
    case 'death':if(m.pull)S.pulls++;else S.deaths++;addFail(m.pull?'pull':'death',false);break;
    case 'fail':addFail(String(m.why||'net'),false);break;
    case 'exit':if(S.mode==='play')beginEnding();break;
    case 'part':onPartMsg(m);break;
    case 'ready':onReady(m);break;
    case 'syncReq':if(isHost())sendSync();break;
    case 'state':if(isHost())applyState(m);break;
    case 'diff':if(!isHost()){S.difficulty=normDiff(m.d);S.easy=S.difficulty==='easy';TW.emit('difficulty',S.difficulty);}break;
    case 'restart':onRestartMsg(m);break;
    case 'pause':pauseGame(!!m.v,true);break;
    case 'menu':TW.emit('peerMenu',{});break;
  }
}
// guest: host decided the exit of the current part (run-checked in onNet)
function onPartMsg(m){
  if(isHost())return;
  const i=m.i|0;if(i<0||i>=PARTS.length)return;
  if(S.mode==='trans'&&S.trans.i===i)return;
  if((S.mode==='wait'||S.mode==='play')&&S.partIndex===i)return;
  if(S.mode==='title'||S.mode==='done'||S.mode==='ending')return;
  beginTrans(i);S.trans.seed=m.seed;
}
function onReady(m){
  const i=m.i|0;
  if(isHost()){
    NET.ready[i]=true;
    if(S.mode==='play'&&S.partIndex===i)netEv({t:'ready',i});   // idempotent answer: the guest may have missed my ready
  }else NET.go=i;
}
// what a restart keeps: the chapter clock and counters (and the hint ladders when it is the same part)
function restartCarry(samePart){
  if(!S||S.mode==='title'||S.mode==='done'||S.mode==='ending')return null;
  const c={time:S.time,deaths:S.deaths,pulls:S.pulls,fails:S.fails,whole:S.whole};
  if(samePart)c.hints=S.hints;
  return c;
}
function onRestartMsg(m){
  if(m.run!=null){const r=m.run|0;if(r<=NET.run)return;NET.run=r;}   // stale, or both restarted at once (same run)
  const i=m.i|0;
  startChapterInternal(CHAP.id,{mode:'online',role:S.role,seed:S.chSeed,part:i,difficulty:S.difficulty,carry:restartCarry(i===S.partIndex)});
}
// objects: levers / puzzles / gates / bridges only ever turn on (OR, p = max); plate state comes from the plate owner
function mergeObjs(list,fromRole){
  for(const a of Array.isArray(list)?list:[]){
    if(!Array.isArray(a))continue;const o=objById(a[0]);if(!o||o.type==='crate')continue;
    if(S.heldBy[o.id]===fromRole){o.held=!!a[3];if(HELD_TYPES[o.type])o.on=o.held;}
    if(a[1]&&!HELD_TYPES[o.type]){o.on=true;o.p=Math.max(+o.p||0,clamp(+a[2]||0,0,1));}
  }
}
// a lever / puzzle that is on always has its targets on (a sync can never leave a solved puzzle with its gate shut)
function reconcileTargets(){
  for(const o of S.objList)if(o.on&&(o.type==='lever'||o.type==='puzzle'))
    for(const t of targetsOf(o))if(!t.on&&!HELD_TYPES[t.type])t.on=true;
}
const myWorldObj=o=>o.id&&o.type!=='crate'&&(S.memory||o.world===S.role);
function ownObjs(){return S.objList.filter(o=>myWorldObj(o)&&(o.on||o.held)).map(o=>[o.id,o.on?1:0,+(+o.p||0).toFixed(2),o.held?1:0]);}
// other-world targets of my levers / puzzles that are on (the partner may have missed the trig)
function ownTargetsAcross(){
  const out=[];
  for(const o of S.objList)if(o.on&&(o.type==='lever'||o.type==='puzzle')&&myWorldObj(o))
    for(const t of targetsOf(o))if(t.id&&(t.world!==S.role||S.memory)&&!HELD_TYPES[t.type])out.push(t.id);
  return out;
}
// host → guest after a rejoin / on request / after the host's own reconnect: everything to continue the current part
function sendSync(){
  if(!S||S.netMode!=='online'||!isHost())return false;
  if(myInfo.at==='lobby')return false;                         // host went back to the room (UI)
  if(S.mode==='ending'||S.mode==='done'){netEv({t:'exit'});return false;}   // the guest missed the ending
  if(S.mode==='trans'){NET.syncPending=true;return false;}      // sent once the next part is loaded
  if(!(S.mode==='play'||S.mode==='wait'))return false;
  TW.emit('sync',{sent:true,chapter:CHAP.id,part:S.partIndex});  // first: the host UI can resume before the state is taken
  if(!S||S.netMode!=='online')return false;
  const m={t:'sync',ch:CHAP.id,i:S.partIndex,seed:S.chSeed,pseed:S.seed,difficulty:S.difficulty,role:1-S.role,mode:S.mode,paused:!!S.paused,
    objs:S.objList.filter(o=>o.id&&o.type!=='crate').map(o=>[o.id,o.on?1:0,+(+o.p||0).toFixed(2),o.held?1:0]),
    crates:crates().map(o=>[o.id,+o.x.toFixed(1),+o.y.toFixed(1)]),
    pz:S.objList.filter(o=>o.type==='puzzle'&&o.on).map(o=>o.id),
    cp:S.chars.map(c=>[+(+c.cp).toFixed(1),c.cpH||0,c.cpi]),
    time:+S.time.toFixed(1),deaths:S.deaths,pulls:S.pulls,fails:S.fails,whole:!!S.whole};
  netEv(m);
  return true;
}
function applySync(m){
  if(typeof m.ch!=='string'||!own(TW.chapters,m.ch))return;
  const role=m.role===0?0:1,i=m.i|0;
  if(m.run!=null)NET.run=m.run|0;
  const same=!!(S&&S.netMode==='online'&&CHAP&&CHAP.id===m.ch&&S.partIndex===i&&S.role===role&&(S.mode==='play'||S.mode==='wait'));
  const fresh=!same;
  if(fresh){
    // a host still waiting for my ready → I wait too (released by its ready / a later sync); else play at once
    startChapterInternal(m.ch,{mode:'online',role,seed:m.seed,part:i,difficulty:m.difficulty,hold:m.mode==='wait',
      carry:{time:+m.time||0,deaths:m.deaths|0,pulls:m.pulls|0,fails:m.fails|0,whole:!!m.whole,introCall:true}});
    if(!S||S.netMode!=='online'||!CHAP||CHAP.id!==m.ch)return;
    if(m.pseed!=null)S.seed=m.pseed>>>0;
    TW.emit('onlineStart',{chapter:m.ch,role,part:i,difficulty:S.difficulty,sync:true});
  }
  mergeObjs(m.objs,1-S.role);
  for(const id of Array.isArray(m.pz)?m.pz:[]){const o=objById(id);if(o&&o.type==='puzzle')o.on=true;}
  if(fresh&&S.role===0)for(const a of Array.isArray(m.crates)?m.crates:[]){   // I own the crates: take the partner's last view
    const o=Array.isArray(a)?objById(a[0]):null;if(o&&o.type==='crate'&&isFinite(+a[1])&&isFinite(+a[2])){o.x=+a[1];o.y=+a[2];o.vy=0;o.respawn=0;o.fade=1;}}
  const me=S.chars[S.role],cp=Array.isArray(m.cp)?m.cp[S.role]:null;
  if(Array.isArray(cp)&&isFinite(+cp[0])&&(fresh||+cp[0]>me.cp)){me.cp=+cp[0];me.cpH=+cp[1]||0;me.cpi=cp[2]==null?-1:cp[2]|0;}
  if(fresh&&Array.isArray(cp)){me.x=me.cp;me.y=G-me.cpH-me.h;me.vx=me.vy=0;me.onGround=true;me.snap=true;updateCams(0,true);}
  reconcileTargets();
  if(!fresh&&S.mode==='wait'&&S.wait&&S.wait.i===i&&m.mode==='play')partBegin();   // the host already plays this part
  netEv({t:'state',objs:ownObjs(),tg:ownTargetsAcross()});   // my world is mine: the host merges it (never turns off)
  netEv({t:'ready',i:S.partIndex});
  if(m.paused!=null&&!!m.paused!==!!S.paused)pauseGame(!!m.paused,true);
  TW.emit('sync',{sent:false,chapter:m.ch,part:S.partIndex,fresh});
}
// host: the guest's own world after a sync (its levers / puzzles / plates, and other-world targets of them)
function applyState(m){
  mergeObjs(m.objs,1-S.role);
  for(const id of Array.isArray(m.tg)?m.tg:[]){const o=objById(id);if(o&&!o.on&&!HELD_TYPES[o.type]){o.on=true;
    if(o.world===viewW()){const c=objCenter(o);S.ripples.push({w:o.world,x:c.x,y:c.y,t:0,c:'208,52,58',big:true});sfx('rumble',0.8);}}}
  reconcileTargets();
}
function doAction(c){
  if(c.dying>0||c.pull||c.actCd>0)return;
  const cx=c.x+c.w/2,wc=worldOf(c),cd=CFG.interactCd;
  for(const l of S.objList)if(l.type==='lever'&&l.world===wc&&!l.on&&Math.abs(cx-l.x)<16&&Math.abs(c.y+c.h-l.y)<6){pullLever(l);c.actCd=cd;return;}
  if(c.onGround)for(const o of S.objList){
    if(o.type==='puzzle'&&o.world===wc&&!o.on&&Math.abs(cx-o.x)<24){if(o.cool<=0){openPuzzle(o,'solve',c.i);c.actCd=cd;}return;}
    if(o.type==='clue'&&o.world===wc&&Math.abs(cx-o.x)<26&&S.obj[o.puzzle]){openPuzzle(o,'clue',c.i);c.actCd=cd;return;}
  }
  if(c.callCd>0)return;c.callCd=0.7;callFrom(c);
}
function callFrom(c){
  const wc=worldOf(c),cx=c.x+c.w/2,cy=c.y+c.h*0.45;
  S.ripples.push({w:wc,x:cx,y:cy,t:0,c:c.i?'232,236,244':'30,27,22'});
  if(!S.memory)S.ripples.push({w:1-c.i,x:cx,y:cy,t:-0.15,c:c.i?'208,52,58':'150,190,255'});
  S.noises.push({world:wc,x:cx,y:cy,r:220,src:'call'});
  if(S.netMode==='online'){netEv({t:'call',x:cx,y:cy});}else if(!S.memory)S.noises.push({world:1-c.i,x:cx,y:cy,r:260,src:'echo'});
  sfx(c.i?'callS':'callB');
  const o=S.chars[1-c.i];
  if(o.dying<=0){o.lookT=1.4;o.look=c.i===0?1:-1;if(Math.abs(o.vx)<5)o.face=cx>=o.x+o.w/2?1:-1;}
}

// ================= enemies =================
const api={
  get S(){return S;},G,H,dt:STEP,
  get chars(){return S.chars;},
  solidsFor:w=>solidsFor(w),
  moveBody(e,dx,dy,w){const sol=solidsFor(w);prefilter(e,sol);const bx=e.x;moveX(e,dx,sol);const hitX=Math.abs((e.x-bx)-dx)>1e-6;moveY(e,dy,sol);return{hitX};},
  groundAhead(e,w,dx){const px=e.x+e.w/2+dx,py=G+2;return solidsFor(w).some(s=>px>=s.x&&px<=s.x+s.w&&py>=s.y&&py<=s.y+s.h);},
  overlap,
  isHidden:c=>!!c.hidden,
  get noises(){return S.noises;},
  kill:(c,why)=>die(c,why||'enemy'),
  sfx:(name,world,x)=>sfxAt(name,world==null?S.active:world,x==null?S.cams[S.active]+panels[S.active].vw/2:x),
  music:(name,on)=>setMusic(name,on),
  get enemies(){return S.enemies;},
  rand:()=>Math.random()
};
function updateEnemies(dt){
  for(const e of S.enemies){const T=TW.enemyTypes[e.type];if(!T||!T.update||!e.alive)continue;
    try{T.update(e,dt,api);}catch(err){logErr('update:'+e.type,err);}}
}

// ================= flow helpers =================
function computeStage(){const st=CH.stages||[];for(let i=0;i<st.length;i++){let d=false;try{d=!!st[i].done(S);}catch(e){logErr('stage'+i,e);}if(!d)return i;}return st.length;}
const curStage=()=>(CH.stages||[])[S.stage]||null;
function hintTarget(){const s=curStage();if(!s||!s.hint)return null;try{return s.hint(S);}catch(e){logErr('hint',e);return null;}}
// ③ target (stage.ring, else the legacy stage.hint), regardless of the ladder level / visibility
function ringTarget(){const s=curStage();if(!s)return null;if(HINTS)return HINTS.pos(s.ring||s.hint,S);return hintTarget();}
function hintEv(){return{chapter:S.chapter,part:S.partIndex,stage:S.stage,id:S.hint?S.hint.id:null,level:S.hint?S.hint.level:0};}
function setStage(st){
  const L=CH.stages||[];
  S.stage=st;S.stageT=0;S.hintFor=st;
  // one ladder per stage index: a stage that comes back (done() went false again) keeps its time and fails;
  // a restart of the same part carries S.hints over (game.restart / {t:'restart'})
  S.hint=HINTS&&st<L.length?(S.hints[st]||(S.hints[st]=HINTS.init(L[st],st))):null;
  if(S.hint)TW.emit('hint',hintEv());
}
function updateStage(dt){
  const st=computeStage();
  if(st!==S.stage||S.hintFor!==st)setStage(st);else S.stageT+=dt;
  if(S.hint&&HINTS.step(S.hint,dt,S.difficulty))TW.emit('hint',hintEv());
}
// a fail for the hint ladder: death / pull-back, puzzle fail, TW.emit('fail', …), or the partner's fail (net)
function addFail(why,send){
  if(!S)return;S.fails++;
  if(S.hint&&HINTS&&HINTS.fail(S.hint,S.difficulty))TW.emit('hint',hintEv());
  if(send&&S.netMode==='online')netEv({t:'fail',why});
  TW.emit('fail',{why,engine:true,stage:S.hint?S.hint.id:null});
}
// hint `level` target if it may be drawn in world w right now
function hintAt(level,w){
  // talk stages: teller / doer are worlds; in a memory part (everyone in world 0) they are the controlled character
  const st=curStage();if(!st||!S.hint||!HINTS||!HINTS.visible(S.hint,level,S.memory?viewChar():w))return null;
  const t=HINTS.pos(HINTS.targetField(st,level),S);
  return t&&t.world===w?t:null;
}
function exitOk(c,X){
  if(c.dying>0||c.pull||c.pullFx)return false;
  const cx=c.x+c.w/2;
  if(X.kind==='walk')return cx>=X.x-(X.r||0);
  return c.onGround&&Math.abs(cx-X.x)<(X.r!=null?X.r:CFG.exitR);
}
function checkExit(){
  const X=CH.exit;if(!X)return;
  if(S.netMode==='online'&&!isHost())return;
  if(!(exitOk(S.chars[0],X)&&exitOk(S.chars[1],X)))return;
  if(S.partIndex<S.nParts-1){partExit();return;}
  if(S.netMode==='online')netEv({t:'exit'});
  beginEnding();
}
// ---- parts ----
const partSeed=i=>PARTSYS?PARTSYS.seedFor(S.chSeed,PARTS[i]):S.chSeed;
function partDefRaw(i){const id=PARTS[i];return id==null?CHAP:(PARTSYS?PARTSYS.get(id):null);}
function carryOf(s){return{netMode:s.netMode,role:s.role,active:s.active,chSeed:s.chSeed,difficulty:s.difficulty,time:s.time,deaths:s.deaths,
  pulls:s.pulls,fails:s.fails,whole:s.whole,introCall:s.introCall,musicOn:s.musicOn};}
// build the level of part i and a fresh state carrying the chapter-level values
function loadPart(i,carry){
  const raw=partDefRaw(i)||CHAP;
  let def=PARTSYS?PARTSYS.resolve(raw,carry.difficulty):raw;
  if(PARTS[i]!=null)def=Object.assign({},def,{id:CHAP.id,num:CHAP.num,title:CHAP.title,endText:CHAP.endText,partId:PARTS[i],partIndex:i,
    noDeath:def.noDeath!=null?!!def.noDeath:!!CHAP.noDeath,ambience:def.ambience||CHAP.ambience});
  loadChapter(def);
  S=makeState();
  Object.assign(S,carry);
  S.partIndex=i;S.nParts=PARTS.length;S.partId=PARTS[i]||CHAP.id;S.chapter=CHAP.id;
  S.memory=!!CH.memory;S.noDeath=!!CH.noDeath;S.easy=S.difficulty==='easy';S.seed=partSeed(i);
  if(S.netMode==='online')S.active=S.role;
  spawnEnemies();
  setStage(computeStage());
  const want=CH.ambience;for(const k in S.musicOn)if(S.musicOn[k]&&k!==want)setMusic(k,false);if(want)setMusic(want,true);
  updSwapBtn();updateCams(0,true);ambience();   // no layout(): a part change must not reallocate the canvas
}
// the part is playable: fire 'part', save the resume point
function partBegin(){
  S.mode='play';S.wait=null;S.trans=null;
  saveResume();
  TW.emit('part',{chapter:CHAP.id,index:S.partIndex,id:S.partId,memory:S.memory});
}
function partExit(){
  const i=S.partIndex+1;
  if(S.netMode==='online')netEv({t:'part',i,seed:partSeed(i)});
  beginTrans(i);
}
function beginTrans(i){
  if(S.pz)closePuzzle();
  const nd=partDefRaw(i)||{};
  S.mode='trans';S.trans={i,t:0,seed:null};
  S.fade={a:S.fade?S.fade.a:0,dir:1,col:nd.memory?'244,242,238':'0,0,0'};
  setHint(false);
}
function updateTrans(dt){
  const T=S.trans;T.t+=dt;S.fade.a=Math.max(S.fade.a,clamp(T.t/CFG.fade,0,1));
  for(const c of S.chars){if(S.netMode==='online'&&c.i!==S.role)updatePuppet(c,dt);else updateChar(c,dt,IDLE);}
  updateObjects(dt);
  if(T.t>=CFG.fade)finishTrans();
}
function finishTrans(){
  const T=S.trans,col=S.fade.col;
  loadPart(T.i,carryOf(S));
  if(T.seed!=null&&S.netMode==='online')S.seed=T.seed>>>0;   // guest: the host's part seed wins
  S.fade={a:1,dir:-1,col};
  for(const k in K)K[k]=false;for(const k in latch)latch[k]=false;
  if(S.netMode==='online'){
    S.mode='wait';S.wait={i:T.i,t:0};
    if(!isHost())netEv({t:'ready',i:T.i});
    else if(NET.syncPending){NET.syncPending=false;sendSync();}   // a rejoin happened during the fade
  }else partBegin();
}
// online: host starts when the guest is ready (≤ readyTimeout); guest starts on the host's ready.
// No waiting forever: the guest resends its ready every readyResend s (the host answers any ready for the part it
// plays) and asks for a sync every syncAfter s (a sync for this part in 'play' releases it).
function updateWait(dt){
  const W=S.wait;W.t+=dt;
  if(isHost()){
    if(NET.ready[W.i]||W.t>=CFG.net.readyTimeout){netEv({t:'ready',i:W.i});partBegin();}
    return;
  }
  if(NET.go===W.i){partBegin();return;}
  W.rs=(W.rs||0)+dt;if(W.rs>=CFG.net.readyResend){W.rs=0;netEv({t:'ready',i:W.i});}
  W.sr=(W.sr||0)+dt;if(W.sr>=CFG.net.syncAfter){W.sr=0;netEv({t:'syncReq'});}
}
function beginEnding(){if(S.pz)closePuzzle();S.mode='ending';S.ending={t:0,kind:CH.exit.kind||'pass'};setHint(false);stopAllMusic();ambience();}
function updateEnding(dt){
  const E=S.ending,X=CH.exit.x;E.t+=dt;
  const meet=E.kind==='meet';
  for(const c of S.chars){const cx=c.x+c.w/2;if(S.netMode==='online'&&c.i!==S.role){c.x+=(X-c.w/2-c.x)*Math.min(1,dt*2);continue;}c.speed=55;updateChar(c,dt,{left:E.t<2.6&&cx>X+1.5,right:E.t<2.6&&cx<X-1.5});}
  if(meet){
    if(E.t>1.6){const r=Math.min(1,(E.t-1.6)/0.8);for(const c of S.chars){c.reach=r;c.lookT=9;}S.chars[0].look=-1;S.chars[1].look=1;}
    S.glow=clamp((E.t-0.8)/1.5,0,1);S.white=clamp((E.t-3.8)/1.6,0,1);
    if(E.t>1.8&&!E.chord){E.chord=true;sfx('end');}
    if(E.t>5.6&&!E.done)finishChapter();
  }else{
    S.glow=clamp((E.t-0.2)/1.0,0,0.6);S.white=clamp((E.t-0.8)/1.2,0,1);
    if(E.t>0.3&&!E.chord){E.chord=true;sfx('ghost');}
    if(E.t>2.2&&!E.done)finishChapter();
  }
  updateObjects(dt);
}
function finishChapter(){
  S.ending.done=true;S.mode='done';
  const order=chapterOrder(),i=order.indexOf(CHAP.id),next=i>=0&&i<order.length-1?order[i+1]:null;
  const prog=loadProgress();
  if(next&&prog.unlocked.indexOf(next)<0)prog.unlocked.push(next);
  // «Шилдэг» only for a whole run: started at part 0 (resumes and restarts keep the clock running, see S.whole)
  if(S.whole){const b=prog.best[CHAP.id];if(!b||S.time<b.time)prog.best[CHAP.id]={time:Math.round(S.time),deaths:S.deaths,pulls:S.pulls};}
  const rk=resumeKey();if(prog[rk])delete prog[rk][CHAP.id];
  saveProgress(prog);
  const noDeath=!!(CHAP.noDeath||S.noDeath);
  TW.emit('chapterEnd',{id:CHAP.id,num:CHAP.num,title:CHAP.title,endText:CHAP.endText||'',next,time:S.time,deaths:S.deaths,pulls:S.pulls,whole:!!S.whole,noDeath});
  if(!TW.ui)fallbackEnd(next);
}
function switchChar(){S.active^=1;S.swf[viewW()]=1;sfx('switch');ambience();}

// ================= input =================
const K={},T={},TST={},latch={};
function readInput(){
  const r={};for(const k of ['left','right','jump','action','switch'])r[k]=!!(K[k]||T[k]||TST[k]);
  r.jumpPressed=!!latch.jump;r.actionPressed=!!latch.action;r.switchPressed=!!latch.switch;
  latch.jump=latch.action=latch.switch=false;return r;
}
function update(dt){
  if(S.paused)return;
  S.t+=dt;
  const inp=readInput();
  if(S.mode==='play'){
    const solo=S.netMode!=='online';
    if(!(solo&&S.pz)){
      S.time+=dt;
      if(solo&&inp.switchPressed&&CH.swap!==false)switchChar();
      for(const c of S.chars){
        if(!solo&&c.i!==S.role){updatePuppet(c,dt);continue;}
        updateChar(c,dt,c.i===S.active&&!S.pz?inp:IDLE);
      }
      if(inp.actionPressed&&!S.pz)doAction(S.chars[S.active]);
      updateObjects(dt);updateEnemies(dt);updateStage(dt);checkExit();netTick(dt);
      if(!S.introCall&&S.time>1.3&&(solo||S.role===1)){S.introCall=true;callFrom(S.chars[1]);}
    }
  }else if(S.mode==='trans')updateTrans(dt);
  else if(S.mode==='wait')updateWait(dt);
  else if(S.mode==='ending')updateEnding(dt);
  else if(S.mode==='title')for(const c of S.chars)updateChar(c,dt,IDLE);
  if(S.fade&&S.fade.dir<0&&S.mode!=='wait'){S.fade.a-=dt/CFG.fade;if(S.fade.a<=0)S.fade=null;}
  if(!(S.mode==='play'&&S.netMode!=='online'&&S.pz))S.noises.length=0;
  updateFx(dt);updateCams(dt);
}
function newAmb(w,p,cam){
  const r=Math.random;
  return w?{x:cam+r()*p.vw,y:p.top+r()*(H-p.top),vx:(r()-0.5)*5,vy:-(5+r()*12),life:4+r()*5,max:9,s:0.6+r()*1.1,f:0.5+r(),ph:r()*6}
          :{x:cam+r()*p.vw,y:p.top+20+r()*(G-p.top-20),vx:3+r()*6,vy:(r()-0.5)*2,life:4+r()*4,max:8,s:0.5+r()*0.8,f:0.5+r(),ph:r()*6};
}
function updateFx(dt){
  for(const r of S.ripples)r.t+=dt;S.ripples=S.ripples.filter(r=>r.t<1.7);
  for(const q of S.parts){q.vy+=q.g*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;q.life-=dt;}S.parts=S.parts.filter(q=>q.life>0);
  for(let w=0;w<2;w++){
    const p=panels[w],cam=S.cams[w],A=S.amb[w],max=w?18:22;
    while(A.length<max)A.push(newAmb(w,p,cam));
    for(let i=A.length-1;i>=0;i--){const a=A[i];a.x+=a.vx*dt;a.y+=a.vy*dt+Math.sin(S.t*a.f+a.ph)*dt*3;a.life-=dt;
      if(a.life<=0||a.x<cam-30||a.x>cam+p.vw+30||a.y<p.top-20)A.splice(i,1);}
    S.flash[w]=Math.max(0,S.flash[w]-dt*1.6);S.swf[w]=Math.max(0,S.swf[w]-dt*3);
  }
}
function camTarget(i){
  const p=panels[i],lim=x=>clamp(x,-60,Math.max(-60,LV.width-p.vw));
  if(S.memory){   // memory part: one shared camera framing both (the controlled one if they are too far apart)
    const a=S.chars[0],b=S.chars[1],ax=a.x+a.w/2,bx=b.x+b.w/2,me=S.chars[viewChar()];
    return lim((Math.abs(ax-bx)<p.vw-120?(ax+bx)/2:me.x+me.w/2)-p.vw/2);
  }
  const c=S.chars[i];return lim(c.x+c.w/2-p.vw/2+c.face*Math.min(70,p.vw*0.15));
}
function updateCams(dt,snap){
  const k=Math.min(1,dt*3.2);
  if(S.memory){const t=camTarget(0),sn=snap||S.chars[0].snap||S.chars[1].snap;S.chars[0].snap=S.chars[1].snap=false;
    S.cams[0]=sn?t:S.cams[0]+(t-S.cams[0])*k;S.cams[1]=S.cams[0];return;}
  for(let i=0;i<2;i++){const t=camTarget(i),c=S.chars[i];if(snap||c.snap){S.cams[i]=t;c.snap=false;}else S.cams[i]+=(t-S.cams[i])*k;}
}

// ================= audio =================
let AC=null,master,windG,droneG,echoIn,noiseBuf,muted=false,A=null;
function initAudio(){
  try{
    AC=new (window.AudioContext||window.webkitAudioContext)();
    master=AC.createGain();master.gain.value=muted?0:0.9;master.connect(AC.destination);
    const len=AC.sampleRate*4,buf=AC.createBuffer(1,len,AC.sampleRate),d=buf.getChannelData(0);let last=0;
    for(let i=0;i<len;i++){last=(last+0.02*(Math.random()*2-1))/1.02;d[i]=last*3.5;}
    const src=AC.createBufferSource();src.buffer=buf;src.loop=true;
    const lp=AC.createBiquadFilter();lp.type='lowpass';lp.frequency.value=520;
    windG=AC.createGain();windG.gain.value=0;src.connect(lp);lp.connect(windG);windG.connect(master);src.start();
    const lfo=AC.createOscillator(),lfoG=AC.createGain();lfo.frequency.value=0.07;lfoG.gain.value=260;lfo.connect(lfoG);lfoG.connect(lp.frequency);lfo.start();
    droneG=AC.createGain();droneG.gain.value=0;droneG.connect(master);
    [[55,'sine',0.35],[82.41,'sine',0.3],[110.6,'triangle',0.12]].forEach(([f,t,g])=>{const o=AC.createOscillator(),gg=AC.createGain();o.type=t;o.frequency.value=f;gg.gain.value=g;o.connect(gg);gg.connect(droneG);o.start();});
    echoIn=AC.createGain();const dl=AC.createDelay(1);dl.delayTime.value=0.3;const fb=AC.createGain();fb.gain.value=0.38;const ef=AC.createBiquadFilter();ef.type='lowpass';ef.frequency.value=1800;const wet=AC.createGain();wet.gain.value=0.5;
    echoIn.connect(dl);dl.connect(ef);ef.connect(fb);fb.connect(dl);ef.connect(wet);wet.connect(master);
    noiseBuf=AC.createBuffer(1,AC.sampleRate,AC.sampleRate);const nd=noiseBuf.getChannelData(0);for(let i=0;i<nd.length;i++)nd[i]=Math.random()*2-1;
    A={AC,master,echoIn,noiseBuf,tone,noise};
  }catch(e){AC=null;A=null;}
}
function env(g,t,a,d,pk){g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(Math.max(0.0002,pk),t+a);g.gain.exponentialRampToValueAtTime(0.0001,t+a+d);}
function tone(f0,f1,dur,type,pk,echo){const t=AC.currentTime,o=AC.createOscillator(),g=AC.createGain();o.type=type;o.frequency.setValueAtTime(f0,t);if(f1!==f0)o.frequency.exponentialRampToValueAtTime(f1,t+dur);env(g,t,0.012,dur,pk);o.connect(g);g.connect(master);if(echo)g.connect(echoIn);o.start(t);o.stop(t+dur+0.05);}
function noise(dur,ft,fq,pk){const t=AC.currentTime,s=AC.createBufferSource(),f=AC.createBiquadFilter(),g=AC.createGain();s.buffer=noiseBuf;f.type=ft;f.frequency.value=fq;env(g,t,0.008,dur,pk);s.connect(f);f.connect(g);g.connect(master);s.start(t);s.stop(t+dur+0.05);}
function sfx(n,vol){
  if(!AC||muted||AC.state!=='running')return;
  vol=vol==null?1:vol;
  try{
    if(TW.sfxExt[n]){TW.sfxExt[n](A,vol);return;}
    switch(n){
      case 'jump':noise(0.09,'bandpass',700,0.12*vol);break;
      case 'land':noise(0.07,'lowpass',260,0.16*vol);break;
      case 'push':noise(0.14,'bandpass',300,0.05*vol);break;
      case 'lever':tone(220,110,0.12,'square',0.045*vol);noise(0.05,'highpass',2200,0.07*vol);break;
      case 'rumble':noise(1.4,'lowpass',140,0.32*vol);tone(48,40,1.4,'sine',0.12*vol);break;
      case 'death':tone(260,50,0.7,'sawtooth',0.05*vol);noise(0.4,'lowpass',500,0.18*vol);break;
      case 'splash':noise(0.5,'highpass',900,0.16*vol);break;
      case 'callB':tone(392,390,0.5,'sine',0.08*vol,true);break;
      case 'callS':tone(784,780,0.6,'sine',0.06*vol,true);tone(1175,1170,0.5,'sine',0.025*vol,true);break;
      case 'switch':tone(180,520,0.22,'sine',0.045*vol);break;
      case 'ghost':tone(523,523,1.0,'sine',0.05*vol,true);tone(784,784,1.2,'sine',0.035*vol,true);break;
      case 'end':[261.6,329.6,392,523.3].forEach(f=>tone(f,f,3.5,'sine',0.045*vol,true));break;
      case 'bones':noise(0.06,'highpass',1800,0.09*vol);break;
      case 'grassRustle':noise(0.18,'highpass',2500,0.04*vol);break;
      case 'fail':tone(196,92,0.55,'sawtooth',0.07*vol,true);tone(207,98,0.55,'sawtooth',0.05*vol);noise(0.5,'lowpass',400,0.2*vol);break;
    }
  }catch(e){logErr('sfx:'+n,e);}
}
function sfxAt(n,world,x,base){
  if(!S||!panels[world])return;
  const p=panels[world],d=Math.abs(x-(S.cams[world]+p.vw/2));
  const v=clamp(1-d/650,0,1)*(world===viewW()?1:0.6)*(base==null?1:base);
  if(v>0.03)sfx(n,v);
}
function setMusic(name,on){
  if(!S)return;on=!!on;if(!!S.musicOn[name]===on)return;S.musicOn[name]=on;
  if(!A||!TW.music[name])return;
  try{on?TW.music[name].start(A):TW.music[name].stop(A);}catch(e){logErr('music:'+name,e);}
}
function stopAllMusic(){if(!S)return;for(const k in S.musicOn)if(S.musicOn[k])setMusic(k,false);}
function ambience(){
  if(!AC)return;const t=AC.currentTime,dead=viewW()===1,end=S.mode==='ending'||S.mode==='done';
  windG.gain.setTargetAtTime(end?0.03:dead?0.07:0.16,t,0.6);
  droneG.gain.setTargetAtTime(end?0.02:dead?0.07:0.03,t,0.6);
}

// ================= layout & controls =================
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const ctl=document.getElementById('controls'),pad=document.getElementById('pad'),bJ=document.getElementById('bJump'),bA=document.getElementById('bAction'),bS=document.getElementById('bSwitch');
let VW=0,VH=0,GH=0,DPR=1,panels=[],ctrlH=0,touchSeen=false;
let touchUI=(window.matchMedia&&matchMedia('(pointer:coarse)').matches)||('ontouchstart' in window&&navigator.maxTouchPoints>0);
const safeB=()=>parseFloat(getComputedStyle(document.getElementById('probe')).paddingBottom)||0;
function place(el,o){el.style.width=o.w+'px';el.style.height=o.h+'px';el.style.bottom=o.b+'px';
  if(o.l!=null){el.style.left=o.l+'px';el.style.right='auto';}else{el.style.right=o.r+'px';el.style.left='auto';}}
function updSwapBtn(){bS.style.display=S&&(S.netMode==='online'||(CH&&CH.swap===false))?'none':'';}
function layout(){
  VW=window.innerWidth;VH=window.innerHeight;DPR=Math.min(window.devicePixelRatio||1,2);
  const sb=safeB();
  ctrlH=0;GH=VH;
  cv.width=Math.round(VW*DPR);cv.height=Math.round(GH*DPR);cv.style.width=VW+'px';cv.style.height=GH+'px';
  panels=[0,1].map(()=>{const p={x:0,y:0,w:VW,h:GH};p.scale=Math.min(p.h/200,p.w/440);p.vw=p.w/p.scale;p.vh=p.h/p.scale;p.top=VB-p.vh;return p;});
  updSwapBtn();
  ctl.style.display=touchUI?'block':'none';ctl.classList.toggle('bar',ctrlH>0);ctl.style.height=(ctrlH||VH)+'px';
  if(ctrlH){
    const inner=ctrlH-sb;
    place(pad,{l:14,b:sb+(inner-76)/2,w:Math.min(176,VW*0.44),h:76});
    place(bJ,{r:16,b:sb+(inner-84)/2,w:84,h:84});
    place(bA,{r:110,b:sb+12,w:60,h:60});
    place(bS,{r:114,b:sb+84,w:52,h:52});
  }else{
    place(pad,{l:18,b:sb+16,w:176,h:70});
    place(bJ,{r:18,b:sb+16,w:78,h:78});
    place(bA,{r:106,b:sb+12,w:58,h:58});
    place(bS,{r:24,b:sb+106,w:50,h:50});
  }
  if(S)updateCams(0,true);
  TW.emit('layout',{touchUI});
}
const KEYMAP={ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right',ArrowUp:'jump',KeyW:'jump',Space:'jump',KeyE:'action',KeyF:'action',Enter:'action',KeyQ:'switch',Tab:'switch',ShiftLeft:'switch',ShiftRight:'switch'};
addEventListener('keydown',e=>{
  if(S&&S.pz){if(e.code==='Escape'){e.preventDefault();e.stopImmediatePropagation();closePuzzle();}return;}
  const k=KEYMAP[e.code];
  if(touchUI&&!touchSeen&&k){touchUI=false;layout();}
  if(!k||!S||S.mode!=='play'||S.paused)return;
  if(e.target&&e.target.closest&&e.target.closest('button')&&(k==='jump'||k==='action'))return;
  e.preventDefault();
  if(!e.repeat){K[k]=true;latch[k]=true;}
},true);
addEventListener('keyup',e=>{const k=KEYMAP[e.code];if(k){K[k]=false;}});
addEventListener('blur',()=>{for(const k in K)K[k]=false;});
addEventListener('touchstart',()=>{touchSeen=true;if(!touchUI){touchUI=true;layout();}},{passive:true});
addEventListener('contextmenu',e=>e.preventDefault());
addEventListener('dblclick',e=>e.preventDefault());
const padPtr=new Map();
function updPad(){const r=pad.getBoundingClientRect(),mid=r.left+r.width/2;T.left=false;T.right=false;
  for(const x of padPtr.values()){if(x<mid)T.left=true;else T.right=true;}
  document.getElementById('pl').classList.toggle('on',!!T.left);document.getElementById('pr').classList.toggle('on',!!T.right);}
pad.addEventListener('pointerdown',e=>{e.preventDefault();try{pad.setPointerCapture(e.pointerId);}catch(_){}padPtr.set(e.pointerId,e.clientX);updPad();});
pad.addEventListener('pointermove',e=>{if(padPtr.has(e.pointerId)){padPtr.set(e.pointerId,e.clientX);updPad();}});
['pointerup','pointercancel','lostpointercapture'].forEach(ev=>pad.addEventListener(ev,e=>{padPtr.delete(e.pointerId);updPad();}));
for(const b of [bJ,bA,bS]){
  const k=b.dataset.k,ptr=new Set();
  b.addEventListener('pointerdown',e=>{e.preventDefault();try{b.setPointerCapture(e.pointerId);}catch(_){}ptr.add(e.pointerId);T[k]=true;latch[k]=true;b.classList.add('on');});
  const up=e=>{ptr.delete(e.pointerId);if(!ptr.size){T[k]=false;b.classList.remove('on');}};
  b.addEventListener('pointerup',up);b.addEventListener('pointercancel',up);b.addEventListener('lostpointercapture',up);
}
let hintOn=false;
function setHint(v){if(v!==hintOn){hintOn=v;bS.classList.toggle('pulse',v);}}

// ================= drawing =================
const COL=[
  {sil:'#16110c',grass:'#1a140e',tree:'#1b150f',tree2:'#4a3f31',tree3:'#8a7b62',fog:'214,196,160',hill:['#a8977a','#7c6e57','#4e4434'],fg:'#120d09',hl:'255,226,170',label:'rgba(240,214,160,0.85)'},
  {sil:'#25272b',grass:'#2e3136',tree:'#1f2125',tree2:'#4b4f56',tree3:'#6f747c',fog:'150,156,166',hill:['#6c717a','#4c5058','#33363c'],fg:'#121316',hl:'220,226,236',label:'rgba(226,229,235,0.8)'}];
const PAL=[{world:0,sil:'#0b0a09',rim:'rgba(160,145,120,0.25)',eye:'#f3efe4',pale:'#c2c7cf',red:'#c8262d',blue:'#467dcd'},
           {world:1,sil:'#05060a',rim:'rgba(210,218,232,0.4)',eye:'#eef0f3',pale:'#c2c7cf',red:'#c8262d',blue:'#467dcd'}];
// ---- painted assets: character sprites + living-world layers (vector art stays as the fallback) ----
const ART={img:{},off:/[?&]art=vector/.test(location.search)};
(function(){
  const L={sky:'assets/bg0-sky.jpg',far:'assets/bg0-far.jpg',near:'assets/bg0-near.jpg',ground:'assets/bg0-ground.jpg',fgL:'assets/bg0-fgL.jpg',fgR:'assets/bg0-fgR.jpg'};
  if(TW.sprites&&TW.sprites.src)L.chars=TW.sprites.src;
  if(ART.off)return;
  // asset paths are relative to the game root (one level above js/game.js), not to the page: pages in tests/ work too
  let root='';try{const s=document.currentScript&&document.currentScript.src;if(s)root=new URL('../',s).href;}catch(e){}
  const url=p=>{try{return root?new URL(p,root).href:p;}catch(e){return p;}};
  for(const k in L){const im=new Image();im.decoding='async';im.onload=()=>{ART.img[k]=im;};im.onerror=()=>logErr('asset:'+k,L[k]);im.src=url(L[k]);}
})();
const sprOK=()=>!!(ART.img.chars&&TW.sprites);
const paintOK=()=>!!(ART.img.sky&&ART.img.far&&ART.img.near&&ART.img.ground);
// repeat an image strip horizontally at parallax f (called after translate(-cam)); y0 = top edge, sc = units per image px
const PAT={};
function strip(im,cam,p,f,y0,sc){
  let pt=PAT[im.src];if(!pt){pt=PAT[im.src]=ctx.createPattern(im,'repeat-x');}
  if(!pt||!pt.setTransform||typeof DOMMatrix==='undefined'){const tw=im.width*sc,L0=cam*f,k0=Math.floor(L0/tw),k1=Math.floor((L0+p.vw)/tw);for(let k=k0;k<=k1;k++)ctx.drawImage(im,k*tw+cam*(1-f),y0,tw,im.height*sc);return;}
  pt.setTransform(new DOMMatrix([sc,0,0,sc,cam*(1-f),y0]));ctx.fillStyle=pt;ctx.fillRect(cam-2,y0,p.vw+4,im.height*sc);
}
const SPR_H={brother:42,sister:33};
function sprRef(F,a){if(a==='idle')return F.idle[0][3];if(!F._ref)F._ref=Math.max.apply(null,F.walk.map(f=>f[3]));return F._ref;}
function drawSpriteChar(c,who,alpha,echo){
  const F=TW.sprites.frames[who];let a='idle';
  if(c.hidden)a='hide';else if(!c.onGround)a='jump';else if(c.pushing)a='push';else if(c.reach>0.05)a='reach';
  else if(c.callCd>0.35)a='call';else if(Math.abs(c.vx)>8)a='walk';else if(c.lookT>0)a='look';
  const L=F[a]||F.idle,fr=a==='walk'?L[Math.floor(c.walk/(Math.PI*2)*L.length*0.6)%L.length]:L[0];
  const s=SPR_H[who]/sprRef(F,a),cx=c.x+c.w/2,fy=c.y+c.h;
  ctx.save();ctx.globalAlpha=alpha*(c.hidden?0.82:1);
  if(!echo&&c.onGround){ctx.fillStyle=who==='sister'?'rgba(10,12,18,0.3)':'rgba(8,5,2,0.4)';ctx.beginPath();ctx.ellipse(cx,fy+0.4,c.w*0.8,1.7,0,0,7);ctx.fill();}
  ctx.translate(cx,fy+1);ctx.scale(c.face*s,s);
  if(who==='sister'&&!echo){ctx.shadowColor='rgba(235,242,255,0.55)';ctx.shadowBlur=14;}
  if(c.pushing)ctx.rotate(0.12);
  ctx.drawImage(ART.img.chars,fr[0],fr[1],fr[2],fr[3],-fr[2]/2,-fr[3],fr[2],fr[3]);
  ctx.restore();
}
const STARS=(()=>{const r=rng(4242),a=[];for(let i=0;i<80;i++)a.push({x:r(),y:r(),s:0.5+r()*1.1,f:0.6+r()*2,ph:r()*6});return a;})();
function hn(x,s){return Math.sin(x*0.0042+s)*0.5+Math.sin(x*0.0113+s*2.1)*0.3+Math.sin(x*0.029+s*3.7)*0.2;}
function hills(p,cam,f,base,amp,col,seed){ctx.fillStyle=col;ctx.beginPath();ctx.moveTo(-10,H+80);
  for(let sx=-10;sx<=p.vw+12;sx+=10)ctx.lineTo(sx,base-amp*(0.5+0.5*hn(sx+cam*f,seed)));
  ctx.lineTo(p.vw+12,H+80);ctx.closePath();ctx.fill();}
function fog(x,w,col,y0,y1,a){const g=ctx.createLinearGradient(0,y0,0,y1);g.addColorStop(0,`rgba(${col},0)`);g.addColorStop(1,`rgba(${col},${a})`);ctx.fillStyle=g;ctx.fillRect(x,y0,w,y1-y0);}
function drawBackdrop(w,p,cam){
  if(w===0&&paintOK()){const im=ART.img.sky,sc=Math.max(p.vw*1.12/im.width,(p.vh+8)/im.height),tw=im.width*sc,th=im.height*sc;
    const k=clamp(cam/Math.max(1,LV.width-p.vw),0,1);ctx.drawImage(im,-(tw-p.vw)*k,VB+4-th,tw,th);
    fog(-2,p.vw+4,COL[0].fog,G-70,VB,0.22);return;}
  const g=ctx.createLinearGradient(0,-140,0,200);
  if(w===0){g.addColorStop(0,'#2e271d');g.addColorStop(0.45,'#6e604a');g.addColorStop(0.8,'#c9b68e');g.addColorStop(0.9,'#dccb9f');g.addColorStop(1,'#bfac85');}
  else{g.addColorStop(0,'#0e1013');g.addColorStop(0.45,'#33363c');g.addColorStop(0.8,'#7c8189');g.addColorStop(0.9,'#8e939b');g.addColorStop(1,'#6c7179');}
  ctx.fillStyle=g;ctx.fillRect(-2,p.top-2,p.vw+4,p.vh+4);
  if(w===0){
    const sx=p.vw*0.68,sy=136,r=ctx.createRadialGradient(sx,sy,0,sx,sy,190);
    r.addColorStop(0,'rgba(255,242,205,0.75)');r.addColorStop(0.18,'rgba(250,232,190,0.45)');r.addColorStop(0.5,'rgba(235,212,165,0.15)');r.addColorStop(1,'rgba(235,212,165,0)');
    ctx.fillStyle=r;ctx.fillRect(sx-190,sy-190,380,380);
    ctx.fillStyle='rgba(250,238,200,0.95)';ctx.beginPath();ctx.arc(sx,sy,24,0,7);ctx.fill();
  }else{
    for(const st of STARS){const y=p.top+st.y*(125-p.top);if(y>128)continue;const x=((st.x*p.vw-cam*0.01)%p.vw+p.vw)%p.vw;
      ctx.globalAlpha=0.25+0.6*Math.abs(Math.sin(S.t*st.f*0.5+st.ph));ctx.fillStyle='#eef1f6';ctx.fillRect(x,y,st.s,st.s);}
    ctx.globalAlpha=1;
    const mx=p.vw*0.7,my=50,r=ctx.createRadialGradient(mx,my,0,mx,my,120);
    r.addColorStop(0,'rgba(232,235,241,0.38)');r.addColorStop(0.3,'rgba(220,224,232,0.14)');r.addColorStop(1,'rgba(220,224,232,0)');ctx.fillStyle=r;ctx.fillRect(mx-120,my-120,240,240);
    {const mg=ctx.createRadialGradient(mx-5,my-5,4,mx,my,26);mg.addColorStop(0,'#eef0f3');mg.addColorStop(0.85,'#d9dce2');mg.addColorStop(1,'rgba(217,220,226,0.6)');ctx.fillStyle=mg;ctx.beginPath();ctx.arc(mx,my,26,0,7);ctx.fill();}
    ctx.fillStyle='rgba(150,156,166,0.1)';for(const [dx,dy,rr] of [[-8,-6,5],[6,4,7],[-3,10,3.5],[10,-9,3]]){ctx.beginPath();ctx.arc(mx+dx,my+dy,rr,0,7);ctx.fill();}
  }
  const hc=COL[w].hill,fc=COL[w].fog,sd=(CH.num||1)*1.7;
  hills(p,cam,0.12,150,52,hc[0],(w?4.2:1.3)+sd);fog(-2,p.vw+4,fc,105,180,w?0.3:0.32);
  hills(p,cam,0.3,168,34,hc[1],(w?7.7:2.9)+sd);fog(-2,p.vw+4,fc,140,194,w?0.26:0.28);
  hills(p,cam,0.55,184,22,hc[2],(w?1.9:5.1)+sd);
}
function mist(w,p,cam,f,y,a){
  const col=COL[w].fog,span=p.vw+520;
  for(let i=0;i<5;i++){const sx=((i*397+S.t*(4+i*1.5)-cam*f*0.4)%span+span)%span-260;
    ctx.save();ctx.translate(cam+sx,y+Math.sin(S.t*0.3+i)*3);ctx.scale(1,0.2);
    const g=ctx.createRadialGradient(0,0,0,0,0,210);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);ctx.fillStyle=g;ctx.fillRect(-210,-210,420,420);ctx.restore();}
}
function drawTree(w,t,x,p){
  const near=t.f===1,base=near?G+4:(t.f===0.8?G-4:G-12),top=p.top-30,hw=t.wd/2;
  const col=near?COL[w].tree:(t.f===0.8?COL[w].tree2:COL[w].tree3);
  const lx=y=>x+t.lean*clamp((base-y)/(base+100),0,3);
  ctx.fillStyle=col;ctx.strokeStyle=col;ctx.lineCap='round';ctx.lineJoin='round';
  ctx.beginPath();ctx.moveTo(x-hw-5,base+2);ctx.quadraticCurveTo(x-hw,base-6,lx(base-24)-hw*0.92,base-24);ctx.lineTo(lx(top)-hw*0.5,top);ctx.lineTo(lx(top)+hw*0.5,top);ctx.lineTo(lx(base-24)+hw*0.92,base-24);ctx.quadraticCurveTo(x+hw,base-6,x+hw+5,base+2);ctx.closePath();ctx.fill();
  for(const b of t.br){if(b.y0<p.top-30)continue;
    const sx=lx(b.y0)+b.side*hw*0.35,ex=sx+b.side*b.L*Math.cos(b.a),ey=b.y0-b.L*Math.sin(b.a);
    ctx.lineWidth=b.w0;ctx.beginPath();ctx.moveTo(sx,b.y0);ctx.quadraticCurveTo((sx+ex)/2+b.side*2,(b.y0+ey)/2+3,ex,ey);ctx.stroke();
    for(const c of b.subs){const px=sx+(ex-sx)*c.t,py=b.y0+(ey-b.y0)*c.t,a=b.a+c.da,qx=px+b.side*c.L*Math.cos(a),qy=py-c.L*Math.sin(a);
      ctx.lineWidth=Math.max(0.7,b.w0*0.5);ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(qx,qy);ctx.stroke();
      if(c.tw){ctx.lineWidth=0.7;ctx.beginPath();ctx.moveTo(qx,qy);ctx.lineTo(qx+b.side*c.L*0.35*Math.cos(a+0.35),qy-c.L*0.35*Math.sin(a+0.35));ctx.stroke();}}}
  if(near&&t.hl){ctx.strokeStyle=`rgba(${COL[w].hl},0.07)`;ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(x+hw*0.45,base-4);ctx.lineTo(lx(top)+hw*0.2,top);ctx.stroke();}
}
function drawTrees(w,p,cam,f){for(const t of DEC[w].trees){if(t.f!==f)continue;const x=t.x+cam*(1-t.f);if(x<cam-90||x>cam+p.vw+90)continue;drawTree(w,t,x,p);}}
function rr(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.lineTo(x+w,y+h);ctx.lineTo(x,y+h);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();}
function drawBlock(w,b){
  const C=COL[w];ctx.fillStyle=C.sil;
  if(b.k==='cliff'){ctx.fillRect(b.x,b.y,b.w,b.h);const L=b.x<0,ex=L?b.x+b.w:b.x;ctx.beginPath();ctx.moveTo(ex,b.y);
    for(let y=b.y;y<=G+60;y+=9)ctx.lineTo(ex+(L?1:-1)*(4+Math.abs(Math.sin(y*0.37))*9),y);ctx.lineTo(ex,G+60);ctx.closePath();ctx.fill();}
  else if(b.k==='rock'){if(w===1)ctx.fillStyle='#3a3d42';rr(b.x,b.y,b.w,b.h+4,Math.min(10,b.h*0.6,b.w/2));ctx.fill();}
  else if(b.k==='log'){if(w===1)ctx.fillStyle='#3a3d42';rr(b.x,b.y,b.w,b.h+2,Math.min(b.h/2,6));ctx.fill();ctx.strokeStyle=w?'rgba(190,198,210,0.2)':'rgba(160,145,118,0.22)';ctx.lineWidth=0.8;ctx.beginPath();for(let x=b.x+8;x<b.x+b.w-4;x+=14){ctx.moveTo(x,b.y+2);ctx.lineTo(x+3,b.y+b.h-1);}ctx.stroke();}
  else if(b.k==='stone'){ctx.fillStyle=w?'#4b4f56':C.sil;rr(b.x,b.y,b.w,b.h+2,b.w/2-1);ctx.fill();if(w){ctx.strokeStyle='rgba(200,206,216,0.35)';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(b.x+b.w/2,b.y+6);ctx.lineTo(b.x+b.w/2,b.y+16);ctx.moveTo(b.x+b.w/2-4,b.y+10);ctx.lineTo(b.x+b.w/2+4,b.y+10);ctx.stroke();}}
  else{ // ledge
    ctx.fillStyle=w?'#30333a':C.sil;ctx.fillRect(b.x,b.y,b.w,b.h);
    if(w){ctx.fillStyle='#5a5e66';ctx.fillRect(b.x,b.y,b.w,1.2);
      ctx.strokeStyle='rgba(190,198,210,0.18)';ctx.lineWidth=0.9;ctx.beginPath();
      for(let x=b.x+20;x<b.x+b.w-15;x+=67){const y=b.y+18+((x*7)%40);ctx.moveTo(x,y);ctx.lineTo(x+7,y+9);ctx.lineTo(x+3,y+18);ctx.lineTo(x+10,y+27);}ctx.stroke();}
    ctx.strokeStyle=C.grass;ctx.lineWidth=0.7;ctx.beginPath();for(let x=b.x+3;x<b.x+b.w-2;x+=5){ctx.moveTo(x,b.y);ctx.lineTo(x+1,b.y-2-Math.abs(Math.sin(x))*3);}ctx.stroke();}
}
function drawTerrain(w,p,cam){
  const C=COL[w],W=LV.worlds[w],x0=cam-30,x1=cam+p.vw+30;
  for(const [a,b] of W.gaps){if(b<x0||a>x1)continue;if(W.water.some(z=>z.x0<=a+1&&z.x1>=b-1))continue;const g=ctx.createLinearGradient(0,G-12,0,H);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,0.9)');ctx.fillStyle=g;ctx.fillRect(a,G-12,b-a,H+80-G);}
  for(const z of W.water){if(z.x1<x0||z.x0>x1)continue;const surf=G+16;
    ctx.fillStyle='#12110e';ctx.fillRect(z.x0,surf,z.x1-z.x0,H+80-surf);
    ctx.strokeStyle='rgba(215,200,165,0.35)';ctx.lineWidth=0.8;ctx.beginPath();
    for(let x=z.x0;x<=z.x1;x+=4){const y=surf+Math.sin(x*0.09+S.t*2.2)*0.7;x===z.x0?ctx.moveTo(x,y):ctx.lineTo(x,y);}ctx.stroke();
    ctx.strokeStyle='rgba(215,200,165,0.12)';ctx.beginPath();for(let x=z.x0+10;x<z.x1;x+=23){const y=surf+8+Math.sin(x+S.t)*1.5;ctx.moveTo(x,y);ctx.lineTo(x+9,y);}ctx.stroke();
    ctx.strokeStyle=C.sil;ctx.lineWidth=0.9;ctx.beginPath();
    for(const [x,h] of [[z.x0-14,13],[z.x0-8,18],[z.x0-3,10],[z.x1+3,15],[z.x1+9,11],[z.x1+15,17],[z.x0+10,8],[z.x1-10,9]]){const s=Math.sin(S.t*1.3+x)*1.2;ctx.moveTo(x,x>z.x0&&x<z.x1?surf:G);ctx.quadraticCurveTo(x+s*0.5,G-h*0.5,x+s,G-h);}ctx.stroke();}
  const painted=w===0&&paintOK();
  if(painted){
    for(const [a,b] of W.gaps){if(b<x0||a>x1||W.water.some(z=>z.x0<=a+1&&z.x1>=b-1))continue;const pg=ctx.createLinearGradient(0,G-4,0,G+22);pg.addColorStop(0,'rgba(12,9,6,0)');pg.addColorStop(1,'rgba(12,9,6,1)');ctx.fillStyle=pg;ctx.fillRect(a,G-4,b-a,H+90-G);}
    ctx.save();ctx.beginPath();for(const g of W.ground){if(g[1]<x0||g[0]>x1)continue;ctx.rect(g[0],G-40,g[1]-g[0],H+120-G);}ctx.clip();
    ctx.fillStyle='#8f7a5a';ctx.fillRect(x0,G+2,x1-x0,H+80-G);
    ctx.globalCompositeOperation='multiply';strip(ART.img.ground,cam,p,1,G-130*0.26,0.26);ctx.restore();
    ctx.fillStyle=C.sil;for(const g of W.ground){if(g[1]<x0||g[0]>x1)continue;
      for(const [ex,d] of [[g[0],1],[g[1],-1]]){if(W.gaps.some(q=>Math.abs(q[0]-ex)<2||Math.abs(q[1]-ex)<2)){ctx.beginPath();ctx.moveTo(ex,G-1);ctx.lineTo(ex+d*5,G+2);for(let y=G+6;y<=H+60;y+=8)ctx.lineTo(ex+d*(3+Math.abs(Math.sin(y*0.41))*6),y);ctx.lineTo(ex,H+60);ctx.closePath();ctx.fill();}}}
  }else{ctx.fillStyle=C.sil;for(const g of W.ground){if(g[1]<x0||g[0]>x1)continue;ctx.fillRect(g[0],G-g[2],g[1]-g[0],H+80-G+g[2]);}}
  // §6 raised ground (h > 0): physics is exact; until the Phase 2 art it is drawn as a plain silhouette
  if(painted){ctx.fillStyle=C.sil;for(const g of W.ground)if(g[2]>0&&g[1]>=x0&&g[0]<=x1)ctx.fillRect(g[0],G-g[2],g[1]-g[0],g[2]+2);}
  {const g=ctx.createLinearGradient(0,G,0,H+20);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,0.45)');ctx.fillStyle=g;for(const s of W.ground)ctx.fillRect(s[0],G,s[1]-s[0],H+80-G);}
  if(w===1){ctx.fillStyle='#3a3d43';for(const s of W.ground)ctx.fillRect(s[0],G,s[1]-s[0],1);
    for(const z of W.ice){ctx.fillStyle='#4a5462';ctx.fillRect(z.x0,G,z.x1-z.x0,9);ctx.strokeStyle='rgba(205,215,230,0.35)';ctx.lineWidth=0.7;ctx.beginPath();
      for(let x=z.x0+12;x<z.x1-30;x+=60){ctx.moveTo(x,G+2);ctx.lineTo(x+18,G+6);ctx.lineTo(x+33,G+3);ctx.moveTo(x+18,G+6);ctx.lineTo(x+24,G+11);}ctx.stroke();}}
  ctx.strokeStyle=C.grass;ctx.lineWidth=w?0.7:0.9;ctx.beginPath();
  if(!painted)for(const b of DEC[w].grass){if(b[0]<x0||b[0]>x1)continue;if(w===1&&inZone(b[0],W.ice))continue;ctx.moveTo(b[0],G+0.5);ctx.lineTo(b[0]+b[2],G-b[1]);}ctx.stroke();
  for(const z of W.bones){if(z.x1<x0||z.x0>x1)continue;
    if(TW.envArt.bones){try{TW.envArt.bones(ctx,z,S.t,PAL[w]);}catch(e){logErr('art:bones',e);}}
    else{ctx.strokeStyle='rgba(30,34,42,0.65)';ctx.lineWidth=1.2;ctx.beginPath();for(let x=z.x0+4;x<z.x1-4;x+=9){const a=Math.sin(x*1.7)*0.6;ctx.moveTo(x,G-1);ctx.lineTo(x+6*Math.cos(a),G-1-3*Math.abs(Math.sin(a)));}ctx.stroke();}}
  for(const b of W.blocks)if(b.x+b.w>=x0&&b.x<=x1)drawBlock(w,b);
}
function drawGrass(w,p,cam,front){
  for(const z of LV.worlds[w].grass){if(z.x1<cam-60||z.x0>cam+p.vw+60)continue;
    if(TW.envArt.grass){try{TW.envArt.grass(ctx,z,S.t,front,PAL[w]);}catch(e){logErr('art:grass',e);}continue;}
    ctx.fillStyle=w?'#d3d7de':'#0b0a09';
    for(let x=z.x0+(front?3:0);x<z.x1;x+=front?7:5){const h=(front?22:34)+Math.sin(x*3.1)*8,sw=Math.sin(S.t*1.4+x*0.3)*2.5;
      ctx.beginPath();ctx.moveTo(x-1.6,G+1);ctx.quadraticCurveTo(x+sw*0.4,G-h*0.5,x+sw,G-h);ctx.quadraticCurveTo(x+1+sw*0.4,G-h*0.5,x+1.6,G+1);ctx.fill();}}
}
function drawDecor(w){
  const sil=COL[w].sil;ctx.fillStyle=sil;ctx.strokeStyle=sil;
  for(const d of LV.worlds[w].decor){
    if(d.k==='horse'){const x=d.x;ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(x-17,G-2);ctx.quadraticCurveTo(x+1,G+3,x+19,G-2);ctx.stroke();
      ctx.beginPath();ctx.ellipse(x+1,G-12,9,4,0,0,7);ctx.fill();ctx.beginPath();ctx.moveTo(x+8,G-14);ctx.lineTo(x+13,G-24);ctx.lineTo(x+17,G-22);ctx.lineTo(x+12,G-12);ctx.fill();
      ctx.beginPath();ctx.moveTo(x-5,G-10);ctx.lineTo(x-7,G-1);ctx.moveTo(x+7,G-10);ctx.lineTo(x+9,G-1);ctx.moveTo(x-8,G-13);ctx.lineTo(x-13,G-8);ctx.stroke();}
    else if(d.k==='yurt'){const x=d.x;ctx.beginPath();ctx.moveTo(x-26,G);ctx.lineTo(x-26,G-14);ctx.quadraticCurveTo(x,G-34,x+26,G-14);ctx.lineTo(x+26,G);ctx.fill();ctx.fillRect(x-2,G-34,4,6);}
    else if(d.k==='boot'){const x=d.x;ctx.beginPath();ctx.moveTo(x-6,G);ctx.lineTo(x-5,G-11);ctx.lineTo(x+1,G-12);ctx.lineTo(x+1,G-5);ctx.quadraticCurveTo(x+8,G-5,x+10,G-1);ctx.lineTo(x+10,G);ctx.fill();
      ctx.fillStyle=w?'#e6e9ee':'rgba(235,228,210,0.55)';ctx.fillRect(x-7,G-1.2,18,1.6);}
    else if(d.k==='ribbon'){const x=d.x,y=d.y!=null?d.y:G-1;ctx.strokeStyle='#c8262d';ctx.lineWidth=1.4;ctx.beginPath();ctx.moveTo(x,y);ctx.quadraticCurveTo(x+4,y-3+Math.sin(S.t*3)*1.5,x+9,y-1);ctx.moveTo(x,y);ctx.quadraticCurveTo(x-3,y-4,x-7,y-2+Math.sin(S.t*3+1)*1.5);ctx.stroke();}
    else if(d.k==='skull'){const x=d.x;ctx.fillStyle=w?'#e6e9ee':sil;ctx.beginPath();ctx.ellipse(x,G-3,4,3.2,0,0,7);ctx.fill();ctx.fillStyle=w?'#2a2e36':'#3a352d';ctx.fillRect(x-2,G-4,1.2,1.2);ctx.fillRect(x+0.8,G-4,1.2,1.2);}
  }
}
function drawOvoo(w,x){
  const col=w?'#8f959e':'#16110c';
  if(S.stage>=(CH.stages||[]).length&&S.mode!=='title'){const k=0.6+0.4*Math.sin(S.t*2),r=ctx.createRadialGradient(x,G-40,0,x,G-40,70);r.addColorStop(0,`rgba(${w?'220,228,245':'250,238,210'},${0.3*k})`);r.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=r;ctx.fillRect(x-70,G-110,140,140);}
  ctx.fillStyle=col;let y=G;
  for(const [rw,rh] of [[28,7],[23,7],[18,6.5],[13,6],[8,5.5]]){ctx.beginPath();ctx.ellipse(x,y-rh/2,rw,rh/2+1,0,0,7);ctx.fill();y-=rh-0.6;}
  ctx.fillRect(x-1,y-70,2.2,72);
  ctx.strokeStyle=col;ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(x,y-6);ctx.lineTo(x-12,y-32);ctx.moveTo(x,y-6);ctx.lineTo(x+11,y-29);ctx.stroke();
  if(w===0){ctx.lineWidth=2.2;for(const [dy,al] of [[0,0.95],[7,0.7]]){ctx.strokeStyle=`rgba(70,125,205,${al})`;ctx.beginPath();const px=x+1,py=y-64+dy;ctx.moveTo(px,py);
    for(let i=1;i<=10;i++){const t=i/10;ctx.lineTo(px+t*28,py+t*9+Math.sin(S.t*4-t*5+dy)*3*t);}ctx.stroke();}}
}
function drawLever(o,w,near){
  const a=-0.65+ease(o.p)*1.3,ex=o.x+Math.sin(a)*15,ey=o.y-3-Math.cos(a)*15;
  const base=w?'#cfd4dc':'#0b0a09',stick=w?'#dde1e8':'#0b0a09';
  ctx.fillStyle=base;ctx.beginPath();ctx.ellipse(o.x,o.y-1.5,7,3.2,0,Math.PI,0);ctx.fill();
  ctx.strokeStyle=stick;ctx.lineWidth=2;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(o.x,o.y-3);ctx.lineTo(ex,ey);ctx.stroke();
  ctx.fillStyle=o.on?'#c8262d':(w?'#eef0f3':'#3a352d');ctx.beginPath();ctx.arc(ex,ey,2.6,0,7);ctx.fill();
  if(near&&!o.on){const k=0.5+0.5*Math.sin(S.t*5);ctx.strokeStyle=w?`rgba(238,240,245,${0.25+0.35*k})`:`rgba(208,52,58,${0.3+0.35*k})`;ctx.lineWidth=1;ctx.beginPath();ctx.arc(o.x,o.y-12,15+k*2,0,7);ctx.stroke();}
}
const DRAW={
  lever(o,w){drawLever(o,w,charsIn(w).some(c=>c.dying<=0&&!c.pull&&Math.abs(c.x+c.w/2-o.x)<16&&Math.abs(c.y+c.h-o.y)<6));},
  drawbridge(o,w){
    const L=o.x1-o.x0,e=ease(o.p),a=-Math.PI/2-e*Math.PI/2;ctx.fillStyle=COL[w].sil;
    ctx.fillRect(o.x1+3,G-122,5,122);
    ctx.save();ctx.translate(o.x1,G);ctx.rotate(a);ctx.fillRect(0,-7,L,7);ctx.fillStyle='rgba(160,145,120,0.2)';for(let i=20;i<L;i+=20)ctx.fillRect(i,-7,0.8,7);ctx.restore();
    const tx=o.x1+Math.cos(a)*(L-4),ty=G+Math.sin(a)*(L-4);ctx.strokeStyle=COL[w].sil;ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(o.x1+5,G-120);ctx.quadraticCurveTo((o.x1+5+tx)/2,(G-120+ty)/2+12*e,tx,ty-3);ctx.stroke();},
  gate(o,w){
    const r=SOLIDS.gate(o),x=o.x,top=r.y+150*ease(o.p)-10;ctx.fillStyle=COL[w].sil;
    ctx.fillRect(x-6,top,4,G-top);ctx.fillRect(x+16,top,4,G-top);ctx.fillRect(x-11,top-5,36,6);
    ctx.save();ctx.beginPath();ctx.rect(x-3,top+1,22,G-top+5);ctx.clip();
    for(const bx of [x+1,x+6,x+11]){ctx.fillRect(bx,r.y,2.4,r.h);ctx.beginPath();ctx.moveTo(bx-0.6,r.y+r.h);ctx.lineTo(bx+1.2,r.y+r.h+4);ctx.lineTo(bx+3,r.y+r.h);ctx.fill();}
    ctx.fillRect(x-2,r.y+20,20,2.5);ctx.fillRect(x-2,r.y+r.h-30,20,2.5);ctx.restore();},
  ropebridge(o,w){
    const e=ease(o.p),x0=o.x0,x1=o.x1,L=x1-x0,mid=(x0+x1)/2;ctx.fillStyle=COL[w].sil;ctx.strokeStyle=COL[w].sil;ctx.lineWidth=1;
    ctx.fillRect(x0-7,G-26,4,26);ctx.fillRect(x1+3,G-26,4,26);
    if(e<=0){ctx.beginPath();ctx.moveTo(x0-3,G-24);ctx.quadraticCurveTo(x0+3,G+10,x0-1+Math.sin(S.t*0.9)*2,G+48);ctx.moveTo(x1+3,G-24);ctx.quadraticCurveTo(x1-3,G+8,x1+1+Math.sin(S.t*0.8+1)*2,G+40);ctx.stroke();}
    else{ctx.globalAlpha=Math.min(1,e*2);ctx.beginPath();ctx.moveTo(x0-3,G-24);ctx.quadraticCurveTo(mid,G-8,x1+3,G-24);ctx.moveTo(x0-3,G-1);ctx.quadraticCurveTo(mid,G+7,x1+3,G-1);ctx.stroke();
      const n=Math.max(4,Math.round(L/10)),vis=Math.floor(e*n+1e-3);ctx.beginPath();
      for(let i=0;i<vis;i++){const t=(i+0.5)/n,x=x0+t*L,y=G+Math.sin(Math.PI*t)*3.2-1;ctx.fillRect(x-4,y,8,3);ctx.moveTo(x,y);ctx.lineTo(x,G-24+Math.sin(Math.PI*t)*8);}ctx.stroke();ctx.globalAlpha=1;}},
  plate(o,w){
    const py=o.held?G-1.2:G-3.2;ctx.fillStyle=w?'#9aa1ad':'#14120f';ctx.beginPath();ctx.moveTo(o.x0-3,G);ctx.lineTo(o.x0+1,py);ctx.lineTo(o.x1-1,py);ctx.lineTo(o.x1+3,G);ctx.fill();
    const ga=o.held?1:0;ctx.strokeStyle=`rgba(150,190,255,${0.22+0.6*ga})`;ctx.lineWidth=0.9;ctx.beginPath();for(let x=o.x0+6;x<o.x1-6;x+=9.5){ctx.moveTo(x,py-0.6);ctx.lineTo(x+4,py-0.6);}ctx.stroke();
    if(o.held){const c=(o.x0+o.x1)/2,rg=ctx.createRadialGradient(c,G-4,0,c,G-4,40);rg.addColorStop(0,'rgba(150,190,255,0.35)');rg.addColorStop(1,'rgba(150,190,255,0)');ctx.fillStyle=rg;ctx.fillRect(c-40,G-44,80,48);}},
  ghostbridge(o,w){
    const L=o.x1-o.x0;ctx.strokeStyle=`rgba(220,228,242,${0.08+0.05*Math.sin(S.t*1.5)})`;ctx.setLineDash([3,5]);ctx.lineWidth=0.8;ctx.beginPath();ctx.moveTo(o.x0,G+1);ctx.lineTo(o.x1,G+1);ctx.stroke();ctx.setLineDash([]);
    const ga=o.a;if(ga>0.02){const n=Math.round(L/10);for(let i=0;i<n;i++){ctx.fillStyle=`rgba(232,238,250,${ga*(0.55+0.35*Math.sin(S.t*3+i*0.9))})`;ctx.fillRect(o.x0+1+i*10,G,8,3);}
      const g=ctx.createLinearGradient(0,G-22,0,G+6);g.addColorStop(0,'rgba(200,215,245,0)');g.addColorStop(1,`rgba(200,215,245,${0.2*ga})`);ctx.fillStyle=g;ctx.fillRect(o.x0,G-22,L,28);}},
  puzzle(o,w){
    const K=TW.puzzles&&TW.puzzles[o.kind];
    if(K&&K.drawDevice){try{K.drawDevice(ctx,o,S.t,PAL[w],!!o.on);}catch(e){logErr('pz.draw:'+o.kind,e);}}
    else{ctx.fillStyle=w?'#b4bac4':'#0b0a09';rr(o.x-11,G-30,22,31,5);ctx.fill();ctx.strokeStyle=o.on?'rgba(150,190,255,0.9)':(w?'rgba(20,24,30,0.5)':'rgba(160,145,118,0.5)');ctx.lineWidth=1;ctx.strokeRect(o.x-6,G-24,12,12);}
    nearRing(o,w,!o.on&&o.cool<=0,24);},
  clue(o,w){
    const p=S.obj[o.puzzle],K=p&&TW.puzzles&&TW.puzzles[p.kind];
    if(K&&K.drawClue){try{K.drawClue(ctx,o,pzData(p),S.t,PAL[w]);}catch(e){logErr('pz.clue:'+p.kind,e);}}
    else{ctx.fillStyle=w?'#c9ced6':'#0b0a09';ctx.beginPath();ctx.moveTo(o.x-9,G);ctx.lineTo(o.x-7,G-26);ctx.quadraticCurveTo(o.x,G-33,o.x+7,G-26);ctx.lineTo(o.x+9,G);ctx.fill();}
    nearRing(o,w,true,26);},
  crate(o,w){
    const ca=o.respawn>0?o.respawn/0.8:o.fade;if(ca<=0)return;ctx.globalAlpha=ca;
    if(w===0){ctx.fillStyle='#100e0c';ctx.fillRect(o.x,o.y,o.w,o.h);ctx.strokeStyle='rgba(160,145,118,0.24)';ctx.lineWidth=1;ctx.strokeRect(o.x+2.5,o.y+2.5,o.w-5,o.h-5);
      ctx.beginPath();ctx.moveTo(o.x+3,o.y+3);ctx.lineTo(o.x+o.w-3,o.y+o.h-3);ctx.moveTo(o.x+o.w-3,o.y+3);ctx.lineTo(o.x+3,o.y+o.h-3);ctx.stroke();}
    else{ctx.fillStyle='rgba(4,5,8,0.94)';ctx.fillRect(o.x,o.y,o.w,o.h);ctx.strokeStyle='rgba(200,208,222,0.3)';ctx.lineWidth=0.8;ctx.strokeRect(o.x+0.5,o.y+0.5,o.w-1,o.h-1);
      ctx.fillStyle='rgba(4,5,8,0.8)';for(let i=0;i<5;i++){const ph=(S.t*0.6+i*0.2)%1,x=o.x+4+((i*37)%32)+Math.sin(S.t*2+i)*2;ctx.globalAlpha=ca*(1-ph)*0.8;ctx.beginPath();ctx.arc(x,o.y-ph*16,2.4*(1-ph*0.5),0,7);ctx.fill();}}
    ctx.globalAlpha=1;}
};
function nearRing(o,w,show,r){
  if(!show||S.mode!=='play')return;if(!charsIn(w).some(c=>c.dying<=0&&!c.pull&&Math.abs(c.x+c.w/2-o.x)<=r))return;
  const k=0.5+0.5*Math.sin(S.t*5);ctx.strokeStyle=w?`rgba(238,240,245,${0.25+0.35*k})`:`rgba(208,52,58,${0.3+0.35*k})`;ctx.lineWidth=1;ctx.beginPath();ctx.arc(o.x,G-40,9+k*2,0,7);ctx.stroke();
}
function drawObjects(w){
  for(const o of S.objList){
    if(o.type==='crate'){DRAW.crate(o,w);continue;}
    if(o.world===w&&DRAW[o.type])DRAW[o.type](o,w);
    if(o.type==='plate'&&o.held)for(const t of targetsOf(o))if(t.world===w&&w!==o.world){ctx.strokeStyle='rgba(150,190,255,0.6)';ctx.lineWidth=0.8;ctx.beginPath();ctx.ellipse((o.x0+o.x1)/2,G+3,22,2.5,0,0,7);ctx.stroke();}
  }
  // the ovoo marks legacy exits and the meet / pass exit of a last part; other part exits are level art (Phase 2+)
  if(CH.exit&&(!CH.partId||CH.exit.kind==='meet'||CH.exit.kind==='pass'))drawOvoo(w,CH.exit.x);
  else if(CH.exit&&TW.debug&&TW.debug.on){ctx.strokeStyle='rgba(120,255,160,0.5)';ctx.setLineDash([3,4]);ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(CH.exit.x,G-90);ctx.lineTo(CH.exit.x,G);ctx.stroke();ctx.setLineDash([]);}
}
function drawEnemies(w,p,cam){
  const list=[];
  for(const e of S.enemies){if(!e.alive)continue;if(e.seenBy==='other'){if(e.world!==w)list.push(e);}else if(e.world===w)list.push(e);}
  if(S.netMode==='online'&&S.ghosts)for(const g of S.ghosts)list.push(g);
  for(const e of list){if(e.x+e.w<cam-120||e.x>cam+p.vw+120)continue;
    if(e.seenBy==='other'||(S.ghosts&&S.ghosts.indexOf(e)>=0)){ctx.save();ctx.globalAlpha=0.85;const art=TW.enemyArt[e.type];
      if(art){try{art(ctx,e,S.t,PAL[1]);}catch(er){logErr('art:'+e.type,er);}}else{ctx.fillStyle='#05060a';ctx.fillRect(e.x,e.y,e.w,e.h);}ctx.restore();continue;}
    if(e.type==='raven'){if(TW.envArt.perch){try{TW.envArt.perch(ctx,e.def.x,e.def.y,PAL[w]);}catch(er){logErr('art:perch',er);}}
      else{ctx.strokeStyle=COL[w].sil;ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(e.def.x,G+2);ctx.lineTo(e.def.x+2,e.def.y);ctx.lineTo(e.def.x+12,e.def.y-4);ctx.stroke();}}
    const art=TW.enemyArt[e.type];
    if(art){try{art(ctx,e,S.t,PAL[w]);}catch(er){logErr('art:'+e.type,er);}}
    else{ctx.fillStyle=PAL[w].sil;ctx.fillRect(e.x,e.y,e.w,e.h);ctx.fillStyle=PAL[w].eye;ctx.fillRect(e.face>0?e.x+e.w-5:e.x+3,e.y+3,2,2);}
  }
}
function drawBrother(c,alpha,col,eyes){
  if(sprOK()){drawSpriteChar(c,'brother',alpha,col!=='#0a0908');return;}
  ctx.save();ctx.globalAlpha=alpha;ctx.translate(c.x+c.w/2,c.y+c.h);ctx.scale(c.face,1);
  if(col==='#0a0908')col='#17120d';
  ctx.fillStyle=col;ctx.strokeStyle=col;ctx.lineCap='round';ctx.lineJoin='round';
  const mv=c.onGround&&Math.abs(c.vx)>8,air=!c.onGround,s=mv?Math.sin(c.walk):0;
  if(c.pushing)ctx.rotate(0.22);else if(mv)ctx.rotate(0.05);
  if(c.hidden){ctx.translate(0,3);ctx.scale(1,0.9);}
  ctx.lineWidth=3.3;ctx.beginPath();
  if(air){ctx.moveTo(-1.2,-8);ctx.lineTo(-4,-4.5);ctx.lineTo(-2.6,-0.8);ctx.moveTo(1.4,-8);ctx.lineTo(4.2,-5.5);ctx.lineTo(5.2,-1.8);}
  else{const a=s*5;ctx.moveTo(-1.2,-8);ctx.lineTo(-1.2+a*0.45,-4-Math.max(0,s)*1.2);ctx.lineTo(-1.2+a,-Math.max(0,s));ctx.moveTo(1.2,-8);ctx.lineTo(1.2-a*0.45,-4-Math.max(0,-s)*1.2);ctx.lineTo(1.2-a,-Math.max(0,-s));}
  ctx.stroke();
  if(!air){ctx.beginPath();ctx.ellipse(-1.2+s*5+1,-0.6,2.1,1,0,0,7);ctx.ellipse(1.2-s*5+1,-0.6,2.1,1,0,0,7);ctx.fill();}
  ctx.beginPath();ctx.moveTo(-4.7,-7.5);ctx.lineTo(-4.5,-14.6);ctx.quadraticCurveTo(0,-17.4,4.5,-14.6);ctx.lineTo(4.7,-7.5);ctx.quadraticCurveTo(0,-6.6,-4.7,-7.5);ctx.fill();
  ctx.lineWidth=2.6;ctx.beginPath();ctx.moveTo(0.5,-14.2);
  if(c.pushing){ctx.lineTo(5,-13);ctx.lineTo(8.8,-12);}
  else if(c.reach>0){const r=c.reach;ctx.lineTo(3+r*2,-11+r*2);ctx.lineTo(4+r*5,-8+r*4);}
  else if(air){ctx.lineTo(3.2,-17);ctx.lineTo(5.6,-19.5);}
  else{ctx.lineTo(-s*2.6,-10.5);ctx.lineTo(-s*4,-7.6);}
  ctx.stroke();
  ctx.beginPath();ctx.arc(0.8,-22,7.2,0,7);ctx.fill();
  ctx.beginPath();ctx.moveTo(-6.2,-19.6);ctx.lineTo(-8.2,-18.4);ctx.lineTo(-6.6,-17.6);ctx.lineTo(-7.6,-16.2);ctx.lineTo(-5.4,-16.8);ctx.fill();
  ctx.beginPath();ctx.arc(0.5,-23.4,7.7,Math.PI+0.12,-0.04);ctx.closePath();ctx.fill();
  ctx.beginPath();ctx.ellipse(6.6,-24.2,5.6,1.5,-0.1,0,7);ctx.fill();
  if(eyes){const ey=-21.2-c.look*1.2,a=c.hidden?0.55:1;
    const g=ctx.createRadialGradient(5.5,ey,0,5.5,ey,5.5);g.addColorStop(0,`rgba(255,248,230,${0.3*a})`);g.addColorStop(1,'rgba(255,248,230,0)');ctx.fillStyle=g;ctx.fillRect(0,ey-5.5,11,11);
    ctx.fillStyle=`rgba(250,246,236,${a})`;ctx.beginPath();ctx.arc(4.1,ey,1.5,0,7);ctx.arc(7.0,ey+0.15,1.3,0,7);ctx.fill();}
  ctx.restore();
}
function drawSister(c,alpha,echo){
  if(sprOK()){drawSpriteChar(c,'sister',alpha,echo);return;}
  ctx.save();ctx.globalAlpha=alpha;ctx.translate(c.x+c.w/2,c.y+c.h);ctx.scale(c.face,1);
  ctx.lineCap='round';ctx.lineJoin='round';
  if(!echo){ctx.shadowColor='rgba(240,244,255,0.55)';ctx.shadowBlur=8;}
  const mv=c.onGround&&Math.abs(c.vx)>8,air=!c.onGround,s=mv?Math.sin(c.walk):0;
  if(mv)ctx.rotate(0.04);
  ctx.strokeStyle='#e4e7ec';ctx.lineWidth=2.2;ctx.beginPath();
  if(air){ctx.moveTo(-1.3,-4.5);ctx.lineTo(-3,-1.2);ctx.moveTo(1.3,-4.5);ctx.lineTo(3.4,-2.4);}
  else{ctx.moveTo(-1.3,-4.5);ctx.lineTo(-1.3+s*3.6,-Math.max(0,s)*0.7);ctx.moveTo(1.3,-4.5);ctx.lineTo(1.3-s*3.6,-Math.max(0,-s)*0.7);}
  ctx.stroke();
  const dg=ctx.createLinearGradient(-7,0,7,0);dg.addColorStop(0,'#c9ced6');dg.addColorStop(0.45,'#f7f8fa');dg.addColorStop(1,'#ffffff');
  ctx.fillStyle=dg;ctx.beginPath();ctx.moveTo(-2.5,-11.6);ctx.quadraticCurveTo(-6.6,-6.4,air?-7.6:-7,-3.6);ctx.quadraticCurveTo(0,-2.4,air?7.6:7,-3.6);ctx.quadraticCurveTo(6.6,-6.4,2.5,-11.6);ctx.closePath();ctx.fill();
  ctx.strokeStyle='#eef0f3';ctx.lineWidth=1.8;ctx.beginPath();ctx.moveTo(0.2,-10.4);
  if(c.reach>0){const r=c.reach;ctx.lineTo(2+r,-13-r*3.5);ctx.lineTo(3+r*1.5,-15.5-r*4.5);}
  else if(air){ctx.lineTo(3.2,-13);ctx.lineTo(5,-15);}
  else{ctx.lineTo(-s*2,-7.4);ctx.lineTo(-s*3,-5.4);}
  ctx.stroke();
  ctx.fillStyle='#fbfcfd';ctx.beginPath();ctx.arc(0.4,-16.8,7,0,7);ctx.fill();ctx.beginPath();ctx.moveTo(-6.6,-15.5);ctx.quadraticCurveTo(-7.8,-11.6,-6.9,-10.2);ctx.quadraticCurveTo(-4,-9.6,-1.2,-10.6);ctx.lineTo(-1,-15);ctx.closePath();ctx.fill();
  ctx.shadowBlur=0;
  ctx.fillStyle='#eef0f3';ctx.beginPath();ctx.ellipse(2.8,-15.1,4.2,4.4,0,0,7);ctx.fill();
  ctx.strokeStyle='rgba(140,146,158,0.42)';ctx.lineWidth=0.5;ctx.beginPath();ctx.moveTo(-0.9,-11.2);ctx.quadraticCurveTo(-0.6,-18.4,6.9,-18.4);ctx.moveTo(-6.9,-10.3);ctx.quadraticCurveTo(-4,-9.7,-1.1,-10.7);ctx.stroke();
  if(!echo){ctx.fillStyle='#16181c';const ey=-15.4-c.look*1.0;ctx.beginPath();ctx.ellipse(3.3,ey,0.95,1.15,0,0,7);ctx.ellipse(5.6,ey+0.1,0.88,1.08,0,0,7);ctx.fill();}
  ctx.globalAlpha=Math.min(1,alpha*(echo?2.4:1));
  const fl=S.t*6,sp=Math.min(1,Math.abs(c.vx)/100);
  ctx.strokeStyle='#b81f27';ctx.lineWidth=1.3;ctx.beginPath();
  ctx.moveTo(-2.4,-22.8);ctx.bezierCurveTo(-4.5,-21.5+Math.sin(fl)*0.8,-5.5-sp*2,-19.5,-7-sp*3,-19.8+Math.sin(fl+1.3)*1.2);
  ctx.moveTo(-2.4,-22.8);ctx.bezierCurveTo(-3.6,-20.8,-4.6-sp*2,-19+Math.sin(fl+0.7)*0.8,-5.6-sp*2.5,-17.6+Math.sin(fl+2)*1.1);ctx.stroke();
  ctx.fillStyle='#d1262f';ctx.beginPath();ctx.ellipse(-5.6,-24.4,3.4,2.2,-0.55,0,7);ctx.fill();ctx.beginPath();ctx.ellipse(0.8,-25.2,3.2,2.1,0.5,0,7);ctx.fill();
  ctx.fillStyle='#9c1a21';ctx.beginPath();ctx.ellipse(-5.2,-24.3,1.3,0.8,-0.55,0,7);ctx.fill();ctx.beginPath();ctx.ellipse(0.4,-25.1,1.2,0.75,0.5,0,7);ctx.fill();
  ctx.fillStyle='#e0303a';ctx.beginPath();ctx.arc(-2.4,-23.4,1.4,0,7);ctx.fill();
  ctx.restore();
}
function drawChars(w){
  const [b,s]=S.chars,va=c=>c.dying>0?0:1-c.spawn;
  if(S.memory){   // memory part: both characters, fully, in the living world (the partner may be the net puppet)
    if(w===0){if(va(s)>0){drawSister(s,va(s),false);FI.chars.push('s');}if(va(b)>0){drawBrother(b,va(b),'#0a0908',true);FI.chars.push('b');}}
    drawPullRings(w);return;
  }
  const meet=S.ending&&S.ending.kind==='meet'?clamp((S.ending.t-1.6)/1.2,0,1):0;
  if(w===0){if(meet>0)drawSister(s,0.5*meet,true);if(va(b)>0){drawBrother(b,va(b),'#0a0908',true);FI.chars.push('b');}}
  else{if(meet>0)drawBrother(b,0.55*meet,'#8fb2ec',false);if(va(s)>0){drawSister(s,va(s),false);FI.chars.push('s');}}
  drawPullRings(w);
}
// no-death pull-back: the partner's ring (red ribbon for the brother, blue khadag for the sister) around the character
function drawPullRings(w){
  for(const c of charsIn(w)){if(!(c.pull||c.pullFx))continue;
    const cx=c.x+c.w/2,cy=c.y+c.h/2,k=0.5+0.5*Math.sin(S.t*9),col=c.i?'150,190,255':'208,52,58',R=CFG.pull.ring;
    const g=ctx.createRadialGradient(cx,cy,R*0.3,cx,cy,R*1.3);g.addColorStop(0,`rgba(${col},0.18)`);g.addColorStop(1,`rgba(${col},0)`);ctx.fillStyle=g;ctx.fillRect(cx-R*1.3,cy-R*1.3,R*2.6,R*2.6);
    ctx.strokeStyle=`rgba(${col},${0.55+0.35*k})`;ctx.lineWidth=1.6;ctx.beginPath();ctx.arc(cx,cy,R+k*2,0,7);ctx.stroke();
    ctx.lineWidth=0.8;ctx.beginPath();ctx.arc(cx,cy,R*0.62,0,7);ctx.stroke();FI.pull.push(c.i);}
}
function drawDark(w,p,cam){
  const Z=LV.worlds[w].dark;if(!Z.length)return;const c=S.chars[w],cx=c.x+c.w/2,cy=c.y+c.h*0.5,R=34;
  const top=p.top-20,hh=p.vh+120;
  for(const z of Z){if(z.x1<cam-60||z.x0>cam+p.vw+60)continue;
    ctx.save();
    for(const [ex,dir] of [[z.x0,-1],[z.x1,1]]){const g=ctx.createLinearGradient(ex,0,ex+dir*36,0);g.addColorStop(0,'rgba(0,0,0,1)');g.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=g;ctx.fillRect(Math.min(ex,ex+dir*36),top,36,hh);}
    const inside=c.dying<=0&&cx>z.x0-R&&cx<z.x1+R;
    ctx.beginPath();ctx.rect(z.x0,top,z.x1-z.x0,hh);if(inside)ctx.arc(cx,cy,R,0,Math.PI*2,true);
    ctx.fillStyle='#000';ctx.fill('evenodd');
    if(inside){ctx.beginPath();ctx.rect(z.x0,top,z.x1-z.x0,hh);ctx.clip();
      const g=ctx.createRadialGradient(cx,cy,R*0.4,cx,cy,R);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,1)');ctx.fillStyle=g;ctx.fillRect(cx-R,cy-R,R*2,R*2);}
    ctx.restore();}
}
function drawGhostMap(w,p,cam){
  const o=1-w,W=LV.worlds[o],Z=W.dark;if(!Z.length)return;
  const col='150,190,255',pul=0.75+0.2*Math.sin(S.t*2);
  for(const z of Z){if(z.x1<cam-60||z.x0>cam+p.vw+60)continue;
    ctx.save();ctx.beginPath();ctx.rect(z.x0-2,p.top-20,z.x1-z.x0+4,p.vh+120);ctx.clip();
    ctx.fillStyle=`rgba(${col},0.07)`;ctx.fillRect(z.x0,G-110,z.x1-z.x0,130);
    ctx.fillStyle=`rgba(${col},0.35)`;for(const [ga,gb] of W.gaps){const a=Math.max(ga,z.x0),b=Math.min(gb,z.x1);if(b>a)ctx.fillRect(a,G,b-a,28);}
    ctx.strokeStyle=`rgba(${col},${pul})`;ctx.lineWidth=1.8;ctx.setLineDash([]);ctx.beginPath();
    for(const g of W.ground){const a=Math.max(g[0],z.x0),b=Math.min(g[1],z.x1);if(b<=a)continue;ctx.moveTo(a,G-0.5);ctx.lineTo(b,G-0.5);
      if(g[0]>=z.x0&&g[0]<=z.x1){ctx.moveTo(g[0],G-0.5);ctx.lineTo(g[0],G+28);}if(g[1]>=z.x0&&g[1]<=z.x1){ctx.moveTo(g[1],G-0.5);ctx.lineTo(g[1],G+28);}}
    for(const bl of W.blocks){if(bl.k==='cliff'||bl.x+bl.w<z.x0||bl.x>z.x1)continue;ctx.rect(bl.x,bl.y,bl.w,Math.min(bl.h,G-bl.y));}
    for(const wa of W.water){const a=Math.max(wa.x0,z.x0),b=Math.min(wa.x1,z.x1);if(b<=a)continue;for(let x=a+4;x<b-4;x+=10){ctx.moveTo(x,G+16);ctx.quadraticCurveTo(x+2.5,G+14,x+5,G+16);}}
    ctx.stroke();
    ctx.strokeStyle=`rgba(${col},0.25)`;ctx.setLineDash([2,4]);ctx.strokeRect(z.x0,G-110,z.x1-z.x0,140);ctx.setLineDash([]);
    const pc=S.chars[o];if(pc&&pc.dying<=0){const px=pc.x+pc.w/2;if(px>z.x0-80&&px<z.x1+80){const py=pc.y+pc.h*0.5;
      const g=ctx.createRadialGradient(px,py,0,px,py,14);g.addColorStop(0,`rgba(255,250,235,${0.9})`);g.addColorStop(1,'rgba(255,250,235,0)');ctx.fillStyle=g;ctx.fillRect(px-14,py-14,28,28);
      ctx.fillStyle='rgba(255,250,235,0.95)';ctx.beginPath();ctx.arc(px,py,2.2,0,7);ctx.fill();}}
    ctx.restore();}
}
function drawFx(w){
  for(const a of S.amb[w]){const al=Math.min(1,(a.max-a.life)*0.8,a.life*0.8)*(w?0.55:0.4);ctx.fillStyle=w?`rgba(230,236,246,${al})`:`rgba(245,232,200,${al})`;ctx.fillRect(a.x,a.y,a.s,a.s);}
  for(const r of S.ripples){if(r.w!==w||r.t<=0)continue;const rad=6+r.t*(r.big?90:60),al=(1-r.t/1.7)*0.6;ctx.strokeStyle=`rgba(${r.c},${al})`;ctx.lineWidth=1.2;ctx.beginPath();ctx.arc(r.x,r.y,rad,0,7);ctx.stroke();ctx.lineWidth=0.8;ctx.beginPath();ctx.arc(r.x,r.y,rad*0.6,0,7);ctx.stroke();}
  for(const q of S.parts){if(q.w!==w)continue;ctx.globalAlpha=clamp(q.life/q.max*1.6,0,1);ctx.fillStyle=q.c;ctx.fillRect(q.x-q.s/2,q.y-q.s/2,q.s,q.s);}
  ctx.globalAlpha=1;
  if(S.mode!=='play')return;
  for(let lv=1;lv<=2;lv++){const t=hintAt(lv,w);if(t)drawCue(t,lv,w);}
  const ht=hintAt(3,w);   // ③ hint ring (stage.ring or the legacy stage.hint)
  if(ht){const k=0.5+0.5*Math.sin(S.t*3.2);ctx.strokeStyle=`rgba(${w?'235,240,250':'208,52,58'},${0.25+0.3*k})`;ctx.lineWidth=1.3;ctx.beginPath();ctx.arc(ht.x,ht.y,13+k*4,0,7);ctx.stroke();FI.ring.push(w);}
}
// ① / ② cues: level art may provide TW.envArt.hintCue(ctx, target, level, t, PAL); else a soft placeholder glow
function drawCue(t,lv,w){
  FI.cue.push(lv*10+w);
  if(TW.envArt.hintCue){try{TW.envArt.hintCue(ctx,t,lv,S.t,PAL[w]);}catch(e){logErr('art:hintCue',e);}return;}
  const k=0.6+0.4*Math.sin(S.t*2+lv),R=t.r||(lv===1?12:20),a=(lv===1?0.1:0.22)*k,col=w?'226,232,244':'255,236,190';
  const g=ctx.createRadialGradient(t.x,t.y,0,t.x,t.y,R);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);ctx.fillStyle=g;ctx.fillRect(t.x-R,t.y-R,R*2,R*2);
}
function drawFG(w,p,cam){
  if(w===0&&paintOK()&&ART.img.fgL&&ART.img.fgR){
    ctx.save();ctx.globalCompositeOperation='multiply';
    for(let i=0;i<DEC[w].fg.length;i++){const f=DEC[w].fg[i],x=f.x-cam*0.35;if(x<cam-160||x>cam+p.vw+160)continue;
      const im=i%2===0?ART.img.fgL:ART.img.fgR,hh=40+f.h*0.8,sc=hh/im.height,sway=Math.sin(S.t*0.8+f.s)*0.015;
      ctx.save();ctx.translate(x,VB+8);ctx.transform(1,0,sway,1,0,0);if(f.s%2<1)ctx.scale(-1,1);ctx.drawImage(im,-im.width*sc/2,-hh,im.width*sc,hh);ctx.restore();}
    ctx.restore();return;}
  const col=COL[w].fg;ctx.fillStyle=col;ctx.strokeStyle=`rgba(${COL[w].hl},0.08)`;ctx.lineWidth=0.8;
  for(const f of DEC[w].fg){const x=f.x-cam*0.35;if(x<cam-140||x>cam+p.vw+140)continue;
    for(let i=0;i<f.n;i++){const k=Math.sin(f.s*1.7+i*2.3),bx=x+(i-f.n/2)*9+Math.sin(f.s+i)*4,h=f.h*(0.6+0.4*Math.abs(k)),sw=Math.sin(S.t*0.9+f.s+i)*2.5;
      if(f.leaf){const a=(i-(f.n-1)/2)*0.38+k*0.15+sw*0.02,tx=bx+Math.sin(a)*h,ty=VB+12-Math.cos(a)*h,wd=6+Math.abs(k)*5,nx=Math.cos(a)*wd,ny=Math.sin(a)*wd;
        ctx.beginPath();ctx.moveTo(bx,VB+14);ctx.quadraticCurveTo((bx+tx)/2-nx,(VB+14+ty)/2-ny,tx,ty);ctx.quadraticCurveTo((bx+tx)/2+nx,(VB+14+ty)/2+ny,bx,VB+14);ctx.fill();
        ctx.beginPath();ctx.moveTo(bx,VB+12);ctx.quadraticCurveTo((bx+tx)/2,(VB+12+ty)/2,tx,ty);ctx.stroke();}
      else{ctx.beginPath();ctx.moveTo(bx-2.2,VB+12);ctx.quadraticCurveTo(bx-1+sw*0.4,VB-h*0.5,bx+sw,VB-h);ctx.quadraticCurveTo(bx+1.2+sw*0.4,VB-h*0.5,bx+2.2,VB+12);ctx.fill();}}}
}
function drawClumps(w,p,cam){
  ctx.fillStyle=COL[w].grass;
  for(const c of DEC[w].clumps||[]){if(c.x<cam-40||c.x>cam+p.vw+40)continue;
    for(let i=0;i<c.n;i++){const bx=c.x+(i-c.n/2)*2.6,h=c.h*(0.55+0.45*Math.abs(Math.sin(c.s+i*1.9))),lean=(i-c.n/2)*0.9+Math.sin(S.t*1.1+c.s+i*0.5)*1.4;
      ctx.beginPath();ctx.moveTo(bx-1.1,G+1);ctx.quadraticCurveTo(bx+lean*0.4,G-h*0.55,bx+lean,G-h);ctx.quadraticCurveTo(bx+0.6+lean*0.4,G-h*0.55,bx+1.1,G+1);ctx.fill();}}
}
function drawPanel(w){
  const p=panels[w],cam=S.cams[w];
  ctx.save();ctx.beginPath();ctx.rect(p.x,p.y,p.w,p.h);ctx.clip();
  ctx.translate(p.x,p.y);ctx.scale(p.scale,p.scale);ctx.translate(0,-p.top);
  drawBackdrop(w,p,cam);
  ctx.translate(-cam,0);
  if(w===0&&paintOK()){
    ctx.globalCompositeOperation='multiply';strip(ART.img.far,cam,p,0.22,G-10-640*0.4,0.4);ctx.globalCompositeOperation='source-over';
    mist(w,p,cam,0.6,170,0.26);fog(cam-2,p.vw+4,COL[w].fog,132,196,0.14);
    ctx.save();ctx.beginPath();ctx.rect(cam-2,p.top-40,p.vw+4,G+6-(p.top-40));ctx.clip();
    ctx.globalCompositeOperation='multiply';strip(ART.img.near,cam,p,0.5,G+2-598*0.43,0.43);ctx.restore();
    mist(w,p,cam,0.8,182,0.16);
  }else{
  drawTrees(w,p,cam,0.6);mist(w,p,cam,0.6,168,w?0.28:0.3);fog(cam-2,p.vw+4,COL[w].fog,130,196,w?0.16:0.18);
  drawTrees(w,p,cam,0.8);mist(w,p,cam,0.8,180,w?0.22:0.24);fog(cam-2,p.vw+4,COL[w].fog,160,196,w?0.12:0.14);
  drawTrees(w,p,cam,1);}
  drawTerrain(w,p,cam);drawClumps(w,p,cam);mist(w,p,cam,1.1,192,w?0.12:0.1);drawDecor(w);drawObjects(w);drawGhostMap(w,p,cam);
  drawGrass(w,p,cam,false);drawEnemies(w,p,cam);
  drawChars(w);drawGrass(w,p,cam,true);drawFx(w);drawDark(w,p,cam);drawFG(w,p,cam);
  ctx.restore();
  const cx=p.x+p.w/2,cy=p.y+p.h/2,R=Math.max(p.w,p.h),vg=ctx.createRadialGradient(cx,cy,R*0.25,cx,cy,R*0.78);
  vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,w?'rgba(0,0,0,0.75)':'rgba(0,0,0,0.6)');ctx.fillStyle=vg;ctx.fillRect(p.x,p.y,p.w,p.h);
  if(S.flash[w]>0){ctx.fillStyle=`rgba(0,0,0,${S.flash[w]*0.45})`;ctx.fillRect(p.x,p.y,p.w,p.h);}
  if(S.swf[w]>0){ctx.fillStyle=`rgba(255,250,240,${S.swf[w]*0.07})`;ctx.fillRect(p.x,p.y,p.w,p.h);}
  if(S.mode==='play')drawHud(S.memory?viewChar():w,p);
}
// Wordless HUD (Phase 1): a small drawn icon instead of the world label. Brother: brown cap + warm dot;
// sister: red ribbon. In a memory part (both in world 0) it shows the character you control.
let HUDG=null;   // the warm dot's gradient, made once (local coordinates: the icon is drawn after translate)
function drawHud(who,p){
  FI.hud=who;
  ctx.save();ctx.translate(p.x+24,p.y+24);ctx.globalAlpha=0.9;ctx.lineCap='round';ctx.lineJoin='round';
  if(who===0){
    ctx.fillStyle='#7a5434';ctx.beginPath();ctx.ellipse(0,1,8.5,8,0,Math.PI,0);ctx.closePath();ctx.fill();       // cap crown
    ctx.beginPath();ctx.ellipse(7,1.4,7.5,2,-0.06,0,7);ctx.fill();                                                 // brim
    ctx.fillStyle='#5a3c24';ctx.fillRect(-8.5,-0.6,17,1.6);                                                        // band
    ctx.fillStyle='rgba(255,236,200,0.25)';ctx.beginPath();ctx.ellipse(-2.5,-4,3,1.6,-0.5,0,7);ctx.fill();         // sheen
    if(!HUDG){HUDG=ctx.createRadialGradient(22,-1,0,22,-1,7);HUDG.addColorStop(0,'rgba(255,214,140,0.95)');HUDG.addColorStop(0.45,'rgba(255,168,76,0.5)');HUDG.addColorStop(1,'rgba(255,168,76,0)');}
    ctx.fillStyle=HUDG;ctx.fillRect(15,-8,14,14);ctx.fillStyle='#ffe2aa';ctx.beginPath();ctx.arc(22,-1,2.2,0,7);ctx.fill();   // warm dot
  }else{
    ctx.fillStyle='#d1262f';ctx.beginPath();ctx.ellipse(-6,-2,5.6,3.4,-0.5,0,7);ctx.fill();ctx.beginPath();ctx.ellipse(6,-2,5.6,3.4,0.5,0,7);ctx.fill();
    ctx.fillStyle='#9c1a21';ctx.beginPath();ctx.ellipse(-5.4,-2,2.2,1.3,-0.5,0,7);ctx.fill();ctx.beginPath();ctx.ellipse(5.4,-2,2.2,1.3,0.5,0,7);ctx.fill();
    const fl=Math.sin(S.t*3)*1.2;ctx.strokeStyle='#b81f27';ctx.lineWidth=1.7;ctx.beginPath();
    ctx.moveTo(-0.6,-0.8);ctx.quadraticCurveTo(-3,4,-5.5+fl,9);ctx.moveTo(0.6,-0.8);ctx.quadraticCurveTo(2.8,4,6-fl,8.5);ctx.stroke();
    ctx.fillStyle='#e0303a';ctx.beginPath();ctx.arc(0,-1.8,2.2,0,7);ctx.fill();
  }
  ctx.restore();
}
// solo, desktop: drawn ⇅ (two arrows) instead of the old «⇅ Q» text
function drawSwapHint(k){
  const x=VW/2,y=24;FI.swapHint=true;
  ctx.save();ctx.strokeStyle=`rgba(255,255,255,${0.35+0.4*k})`;ctx.lineWidth=2;ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();
  ctx.moveTo(x-6,y+9);ctx.lineTo(x-6,y-9);ctx.moveTo(x-11,y-4);ctx.lineTo(x-6,y-9);ctx.lineTo(x-1,y-4);
  ctx.moveTo(x+6,y-9);ctx.lineTo(x+6,y+9);ctx.moveTo(x+1,y+4);ctx.lineTo(x+6,y+9);ctx.lineTo(x+11,y+4);ctx.stroke();ctx.restore();
}
const grain=document.createElement('canvas');grain.width=grain.height=128;
{const g=grain.getContext('2d'),id=g.createImageData(128,128);for(let i=0;i<id.data.length;i+=4){const v=Math.random()*255|0;id.data[i]=id.data[i+1]=id.data[i+2]=v;id.data[i+3]=255;}g.putImageData(id,0,0);}
(function(){try{const pc=document.createElement('canvas');pc.width=pc.height=256;const g=pc.getContext('2d'),r=rng(777);g.fillStyle='#808080';g.fillRect(0,0,256,256);
  for(let i=0;i<160;i++){const x=r()*256,y=r()*256,rad=8+r()*40,v=r()<0.5?0:255,gr=g.createRadialGradient(x,y,0,x,y,rad);gr.addColorStop(0,`rgba(${v},${v},${v},${0.05+r()*0.06})`);gr.addColorStop(1,`rgba(${v},${v},${v},0)`);g.fillStyle=gr;
    for(const ox of [-256,0,256])for(const oy of [-256,0,256])g.fillRect(x-rad+ox,y-rad+oy,rad*2,rad*2);}
  for(let i=0;i<900;i++){const v=r()<0.5?60:200;g.fillStyle=`rgba(${v},${v},${v},0.08)`;g.fillRect(r()*256,r()*256,1+r()*2,1);}
  const d=document.createElement('div');d.id='paper';d.style.backgroundImage='url('+pc.toDataURL()+')';document.body.appendChild(d);}catch(e){}})();
(function(){try{const d=document.createElement('div');d.id='grain';d.style.backgroundImage='url('+grain.toDataURL()+')';document.body.appendChild(d);}catch(e){}})();
// which world is on screen (memory part: always the living world) / which character this screen controls
function viewW(){return S.memory?0:(S.netMode==='online'?S.role:S.active);}
function viewChar(){return S.netMode==='online'?S.role:S.active;}
// what the last render drew (tests / QA): view world, HUD icon, characters, hint rings / cues, pull rings, fade
const FI={view:0,hud:null,chars:[],ring:[],cue:[],pull:[],fade:0,swapHint:false,debug:false};
let FPS=60;
// solo ⇅ pulse target: the world of the highest visible hint from level ② on (legacy stages: the ③ target's world)
function swapWorld(){
  const H=S.hint;if(!H||H.level<2)return null;
  if(H.legacy){const t=ringTarget();return t?t.world:null;}
  for(let lv=H.level;lv>=1;lv--)for(let w=0;w<2;w++)if(hintAt(lv,w))return w;
  return null;
}
function render(){
  FI.hud=null;FI.chars.length=0;FI.ring.length=0;FI.cue.length=0;FI.pull.length=0;FI.fade=0;FI.swapHint=false;FI.debug=false;
  ctx.setTransform(DPR,0,0,DPR,0,0);ctx.clearRect(0,0,VW,GH);
  const w=viewW();FI.view=w;drawPanel(w);
  if(S.mode==='play'&&S.netMode!=='online'&&!S.memory&&CH.swap!==false){
    const sw=swapWorld(),need=sw!=null&&sw!==S.active&&!S.paused&&!S.pz;
    setHint(need&&touchUI);
    if(need&&!touchUI)drawSwapHint(0.5+0.5*Math.sin(S.t*4));
  }else setHint(false);
  if(S.glow>0){const g=ctx.createRadialGradient(VW/2,GH*0.6,0,VW/2,GH*0.6,Math.max(VW,GH)*0.7);g.addColorStop(0,`rgba(255,248,235,${S.glow*0.35})`);g.addColorStop(1,'rgba(255,248,235,0)');ctx.fillStyle=g;ctx.fillRect(0,0,VW,GH);}
  if(S.white>0){ctx.fillStyle=`rgba(244,242,238,${S.white})`;ctx.fillRect(0,0,VW,GH);}
  if(S.fade&&S.fade.a>0){const a=clamp(S.fade.a,0,1);ctx.fillStyle=`rgba(${S.fade.col},${a})`;ctx.fillRect(0,0,VW,GH);FI.fade=a;}
  if(S.paused){ctx.fillStyle='rgba(0,0,0,0.45)';ctx.fillRect(0,0,VW,GH);}
  if(TW.debug&&TW.debug.on){try{TW.debug.draw(ctx,debugInfo(),VW,GH);FI.debug=true;}catch(e){logErr('debug',e);}}
}
function debugInfo(){
  const st=curStage(),h=S.hint,tm=HINTS?HINTS.timers(S.difficulty,h&&h.legacy):{},n=TW.net||{};
  return{chapter:CHAP?CHAP.id:'-',part:S.partIndex,parts:S.nParts,partId:S.partId,memory:S.memory,noDeath:S.noDeath,mode:S.mode,paused:S.paused,
    difficulty:S.difficulty,fps:FPS,stage:S.stage,stageId:st&&st.id!=null?st.id:S.stage,stages:(CH.stages||[]).length,
    hint:h?{level:h.level,t:h.t,fails:h.fails,talk:h.talk,teller:h.teller,doer:h.doer,legacy:h.legacy,t2:tm.t2,t3:tm.t3,f2:tm.f2,f3:tm.f3}:null,
    chars:S.chars.map(c=>({i:c.i,x:c.x,y:c.y,cp:c.cp,cpi:c.cpi,pull:!!(c.pull||c.pullFx),dying:c.dying>0,active:c.i===viewChar(),puppet:S.netMode==='online'&&c.i!==S.role})),
    net:{mode:S.netMode,role:S.role,seed:S.seed,chSeed:S.chSeed,run:NET.run,host:isHost(),connected:!!n.connected,code:n.code||null},
    deaths:S.deaths,pulls:S.pulls,fails:S.fails,time:S.time};
}

// ================= progress & game API =================
// progress v2 lives in js/save.js (v1 → v2 migration); this fallback keeps the engine working without it
let memProg={v:2,unlocked:['ch1'],best:{},resume:{},difficulty:CFG.defaultDiff};
const clone=o=>JSON.parse(JSON.stringify(o));
function loadProgress(){
  if(TW.save)return TW.save.load();
  try{const v=JSON.parse(localStorage.getItem('tw.progress')||'null');if(v&&v.unlocked&&v.best)return Object.assign({resume:{},difficulty:CFG.defaultDiff},v,{v:2});}catch(e){}
  return clone(memProg);
}
function saveProgress(p){
  let out=p;
  if(TW.save)out=TW.save.save(p);else{memProg=clone(p);try{localStorage.setItem('tw.progress',JSON.stringify(p));}catch(e){}}
  TW.emit('progress',clone(out));return out;
}
// Resume rule: progress.resume (the solo «Үргэлжлүүлэх» target) is written only by solo play; online play writes
// progress.resumeOnline (kept for the later "online resume" feature, never used by resumeTarget). Each entry keeps
// the chapter clock so a resumed run continues it: {part, partId, t, time, deaths, pulls, whole}.
const resumeKey=()=>S&&S.netMode==='online'?'resumeOnline':'resume';
function saveResume(){
  if(!CHAP)return;const p=loadProgress(),k=resumeKey();
  const R=p[k]&&typeof p[k]==='object'&&!Array.isArray(p[k])?p[k]:(p[k]={});
  R[CHAP.id]={part:S.partIndex,partId:S.partId,t:Date.now(),seed:S.chSeed,time:+S.time.toFixed(1),deaths:S.deaths,pulls:S.pulls,whole:!!S.whole};
  saveProgress(p);
}
const normDiff=d=>CFG.diffs.indexOf(d)>=0?d:CFG.defaultDiff;
const prefDifficulty=()=>normDiff(loadProgress().difficulty);
// saved preference; also applies to the running session (solo, or online host → {t:'diff'} to the guest)
function setDifficulty(d){
  d=normDiff(d);const p=loadProgress();p.difficulty=d;saveProgress(p);
  if(S&&S.mode!=='title'&&(S.netMode!=='online'||isHost())){S.difficulty=d;S.easy=d==='easy';if(S.netMode==='online')netEv({t:'diff',d});}
  TW.emit('difficulty',d);return d;
}
// the running session's value (online: the host's), else the saved preference
function difficulty(){return S&&S.mode!=='title'?S.difficulty:prefDifficulty();}
// visible chapter order (hidden test chapters such as chT are never in it: no unlock / next / resume)
function chapterOrder(){const seen={},out=[];for(const id of TW.chapterOrder){const c=TW.chapters[id];if(c&&!c.hidden&&!seen[id]){seen[id]=1;out.push(id);}}
  return out.sort((a,b)=>(TW.chapters[a].num||0)-(TW.chapters[b].num||0));}
const partCount=c=>(PARTSYS?PARTSYS.list(c):[null]).length;
// saved resume entry → part index (follows the partId if the part list was reordered)
function resumeIndex(c,r){
  if(!r)return null;const L=PARTSYS?PARTSYS.list(c):[null];
  if(r.partId&&L.indexOf(r.partId)>=0)return L.indexOf(r.partId);
  return r.part>=0&&r.part<L.length?r.part|0:null;
}
// what «Үргэлжлүүлэх» should start (solo resume only): 1) the newest saved part of a chapter not yet finished,
// 2) the first unlocked chapter without a best record (part 0), 3) the newest saved part of a replayed chapter, 4) null.
// So replaying a finished chapter from the list never takes over the main story's continue point.
function resumeTarget(){
  const p=loadProgress(),R=p.resume||{},best=p.best||{};let a=null,b=null;
  for(const id in R){if(!own(R,id)||!own(TW.chapters,id))continue;const c=TW.chapters[id];if(c.hidden&&!DEBUG_URL)continue;
    const i=resumeIndex(c,R[id]),t=+R[id].t||0;if(i==null)continue;const e={id,part:i,t};
    if(!own(best,id)){if(!a||t>a.t)a=e;}else if(!b||t>b.t)b=e;}
  if(a)return{id:a.id,part:a.part};
  for(const id of chapterOrder())if(p.unlocked.indexOf(id)>=0&&!own(best,id))return{id,part:0};
  if(b)return{id:b.id,part:b.part};
  return null;
}
// opts: {mode, role, seed, part, difficulty, carry:{time,deaths,pulls,fails,whole,hints,introCall}, hold}
// carry = a restart / sync keeps the chapter clock; without it a solo start at the saved resume part continues the saved
// clock. whole = the run began at part 0 (only whole runs set «Шилдэг»). hold = start in 'wait' (guest synced while
// the host waits for its ready).
function startChapterInternal(id,opts){
  opts=opts||{};
  const def=own(TW.chapters,id)?TW.chapters[id]:TW.chapters[chapterOrder()[0]];if(!def)return;
  if(!AC)initAudio();if(AC&&AC.state!=='running')AC.resume().catch(()=>{});
  if(S){stopAllMusic();if(S.pz)closePuzzle();}
  for(const k in K)K[k]=false;for(const k in latch)latch[k]=false;
  CHAP=def;PARTS=PARTSYS?PARTSYS.list(def):[null];
  let i=opts.part|0;if(i<0||i>=PARTS.length)i=0;
  const online=opts.mode==='online',role=online?(opts.role===1?1:0):null;
  let c=opts.carry||null,seed=opts.seed||0;
  if(!online){   // solo start at the saved part: same chapter seed (clues already read stay valid); i > 0: the saved clock too
    const R=loadProgress().resume,r=R&&own(R,def.id)?R[def.id]:null;
    if(r&&resumeIndex(def,r)===i){if(!seed&&r.seed>0)seed=r.seed>>>0;if(!c&&i>0)c={time:+r.time||0,deaths:r.deaths|0,pulls:r.pulls|0,whole:!!r.whole};}
  }
  c=c||{};
  NET.ready={};NET.go=-1;NET.syncPending=false;
  const carry={netMode:online?'online':'solo',role,active:online?role:0,chSeed:seed||((Math.random()*1e9)|0),
    difficulty:normDiff(opts.difficulty||prefDifficulty()),time:+c.time||0,deaths:c.deaths|0,pulls:c.pulls|0,fails:c.fails|0,
    whole:c.whole!=null?!!c.whole:i===0,introCall:!!c.introCall,musicOn:{}};
  if(c.hints)carry.hints=c.hints;
  loadPart(i,carry);
  layout();updateCams(0,true);
  const ev={id:def.id,num:def.num,title:def.title,mode:S.netMode,role:S.role,part:i,parts:PARTS.length,difficulty:S.difficulty};
  if(opts.hold){S.mode='wait';S.wait={i,t:0};S.fade={a:1,dir:-1,col:S.memory?'244,242,238':'0,0,0'};TW.emit('chapterStart',ev);return;}
  S.mode='play';
  TW.emit('chapterStart',ev);
  partBegin();
}
// startChapter(id, {mode, role, seed, part, difficulty}); mode 'online' = startOnline (host)
function startChapter(id,opts){
  opts=opts||{};
  if(opts.mode==='online')return startOnline(id,opts);
  startChapterInternal(id,{mode:'solo',part:opts.part,seed:opts.seed,difficulty:opts.difficulty});
  return true;
}
TW.on('intro',e=>{if(!AC)return;if(e&&e.on)AC.suspend().catch(()=>{});else if(!(S&&S.paused))AC.resume().catch(()=>{});});
let myInfo={};
function myRole(){if(myInfo.role===0||myInfo.role===1)return myInfo.role;return TW.net&&TW.net.isHost?0:1;}
function notePeer(){try{const p=TW.net&&TW.net.peer();NET.peer.present=!!p;if(p&&p.id)NET.peer.id=p.id;}catch(e){}}
function startOnline(id,opts){
  opts=opts||{};
  if(!TW.net||!TW.net.connected)return false;
  const seed=(Math.random()*1e9)|0,role=myRole(),difficulty=normDiff(opts.difficulty||prefDifficulty());
  if(!own(TW.chapters,id))return false;
  let part=opts.part|0;if(part<0||part>=partCount(TW.chapters[id]))part=0;
  NET.run++;                                     // a new chapter run: part / ready / exit of older runs are ignored
  netEv({t:'start',chapter:id,seed,part,difficulty});
  startChapterInternal(id,{mode:'online',role,seed,part,difficulty});
  notePeer();
  TW.emit('onlineStart',{chapter:id,role,part,difficulty:S.difficulty});return true;
}
function startOnlineGuest(m){
  if(typeof m.chapter!=='string'||!own(TW.chapters,m.chapter))return;
  if(m.run!=null)NET.run=m.run|0;
  const role=myRole();
  startChapterInternal(m.chapter,{mode:'online',role,seed:m.seed,part:m.part|0,difficulty:m.difficulty});
  notePeer();
  TW.emit('onlineStart',{chapter:m.chapter,role,part:S.partIndex,difficulty:S.difficulty});
  if(m.difficulty)TW.emit('difficulty',S.difficulty);
}
function pauseGame(v,fromNet){
  if(!S||!(S.mode==='play'||S.mode==='ending'||S.mode==='trans'||S.mode==='wait'))v=false;
  v=!!v;if(S.paused===v)return;S.paused=v;
  if(!fromNet&&S.netMode==='online')netEv({t:'pause',v});
  if(v&&S.pz)closePuzzle();
  for(const k in K)K[k]=false;for(const k in T)T[k]=false;
  if(AC){if(v)AC.suspend().catch(()=>{});else AC.resume().catch(()=>{});}
  TW.emit('pause',{paused:v});
}
// title-screen background: part 0 of the first visible chapter
function titleState(){
  const d=TW.chapters[chapterOrder()[0]]||TW.chapters[Object.keys(TW.chapters)[0]];if(!d)return;
  CHAP=d;PARTS=PARTSYS?PARTSYS.list(d):[null];
  const raw=partDefRaw(0)||d;loadChapter(PARTSYS?PARTSYS.resolve(raw,prefDifficulty()):raw);
  S=makeState();layout();updateCams(0,true);
}
TW.game={
  startChapter,startSolo:(id,opts)=>startChapter(id,Object.assign({},opts,{mode:'solo'})),startOnline,
  unlockAudio(){if(!AC)initAudio();if(AC&&AC.state!=='running')AC.resume().catch(()=>{});},
  playIntro(cb){if(TW.intro)TW.intro.play(cb);else if(cb)cb();},
  // restart the current part (a legacy chapter = its only part), keeping the chapter clock and the part's hint ladders;
  // from the end screen (done) it replays the chapter from part 0 with a fresh clock
  restart(){if(!CHAP||!S)return;const end=S.mode==='title'||S.mode==='done'||S.mode==='ending',i=end?0:S.partIndex,carry=end?null:restartCarry(true);
    if(S.netMode==='online'){NET.run++;netEv({t:'restart',i});startChapterInternal(CHAP.id,{mode:'online',role:S.role,seed:S.chSeed,part:i,difficulty:S.difficulty,carry});}
    else startChapterInternal(CHAP.id,{mode:'solo',part:i,difficulty:S.difficulty,carry});},
  mode:()=>S&&S.netMode==='online'?'online':'solo',
  role:()=>S&&S.netMode==='online'?S.role:null,
  leaveOnline(){try{if(TW.net)TW.net.leave();}catch(e){}netReset();if(S){stopAllMusic();if(S.pz)closePuzzle();}titleState();ambience();},
  pause:pauseGame,
  isPaused:()=>!!(S&&S.paused),
  setMuted(v){muted=!!v;if(AC)master.gain.value=muted?0:0.9;},
  isMuted:()=>muted,
  chapters(){const pr=loadProgress(),order=chapterOrder(),ids=order.slice();
    if(DEBUG_URL)for(const id in TW.chapters)if(TW.chapters[id].hidden&&ids.indexOf(id)<0)ids.push(id);
    return ids.map(id=>{const c=TW.chapters[id],r=pr.resume&&own(pr.resume,id)?pr.resume[id]:null;
      return{id,num:c.num,title:c.title,unlocked:PROTOTYPE_UNLOCK_ALL||id===order[0]||pr.unlocked.indexOf(id)>=0||!!c.hidden,best:own(pr.best,id)?pr.best[id]:null,
        parts:partCount(c),resumePart:resumeIndex(c,r),hidden:!!c.hidden,noDeath:!!c.noDeath};});},
  current:()=>CHAP&&S&&S.mode!=='title'?{id:CHAP.id,num:CHAP.num,title:CHAP.title,part:S.partIndex,partId:S.partId,parts:S.nParts,memory:S.memory}:null,
  progress:()=>clone(loadProgress()),
  resumeTarget,
  setDifficulty,
  difficulty,
  hint:()=>S&&S.hint?{stage:S.stage,id:S.hint.id,level:S.hint.level,t:S.hint.t,fails:S.hint.fails,talk:S.hint.talk,teller:S.hint.teller,doer:S.hint.doer,legacy:S.hint.legacy}:null,
  touchUI:()=>touchUI
};

// ================= fallback UI (only if ui.js is missing) =================
function fallbackStart(){
  const d=document.createElement('div');d.id='fbStart';d.style.cssText='position:fixed;inset:0;z-index:10;display:flex;flex-direction:column;align-items:center;justify-content:center;background:rgba(0,0,0,.7);color:#eee;font-family:Georgia,serif';
  d.innerHTML='<div style="font-size:40px;letter-spacing:.3em;margin-bottom:24px">ХОЁР ЕРТӨНЦ</div>';
  for(const c of TW.game.chapters()){const b=document.createElement('button');b.textContent=c.num+'. '+c.title;b.style.cssText='margin:6px;padding:12px 30px;font-size:16px;border-radius:99px;border:1px solid #888;background:transparent;color:#fff';b.onclick=()=>{d.remove();startChapter(c.id);};d.appendChild(b);}
  document.body.appendChild(d);
}
function fallbackEnd(next){
  const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:10;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#f4f2ee;color:#222;font-family:Georgia,serif';
  d.innerHTML='<div style="font-size:36px;margin-bottom:12px">'+(CH.title||'')+'</div>';
  const b=document.createElement('button');b.textContent=next?'Дараагийн бүлэг':'Дахин тоглох';b.style.cssText='padding:12px 30px;font-size:16px;border-radius:99px';
  b.onclick=()=>{d.remove();startChapter(next||CH.id);};d.appendChild(b);document.body.appendChild(d);
}

// ================= boot =================
addEventListener('resize',layout);
document.addEventListener('visibilitychange',()=>{if(!AC)return;if(document.hidden)AC.suspend();else if(S&&S.mode!=='title'&&!S.paused)AC.resume().catch(()=>{});});
if(TW.net){
  try{const orig=TW.net.setInfo;if(orig)TW.net.setInfo=function(o){myInfo=Object.assign({},myInfo,o||{});return orig.apply(TW.net,arguments);};
    TW.net.on('message',onNet);
    TW.net.on('peer',p=>{
      const present=!!(p&&p.present),id=present&&p.info?p.info.id:null;
      // the partner came back (after a leave, or as a new client): host sends {t:'sync'} so the guest continues
      const back=present&&(!NET.peer.present||(!!NET.peer.id&&!!id&&id!==NET.peer.id));
      NET.peer.present=present;if(present&&id)NET.peer.id=id;
      if(!present&&S&&S.pz)closePuzzle();
      if(back&&S&&S.netMode==='online'&&isHost())sendSync();
      TW.emit('peer',{present,info:p&&p.info});
    });
    TW.net.on('status',st=>{
      if(!st||st.state!=='connected')return;
      // a new room (created / joined): inbound dedupe state belongs to the old room's senders → start clean
      if(st.detail==='host'||st.detail==='guest'){netReset();return;}
      // my own channel came back (events sent meanwhile were queued by net.js and are flushed now):
      // the guest asks for a sync, the host pushes one (the guest answers with its own state → both sides reconcile)
      if(st.detail==='reconnected'&&S&&S.netMode==='online'){if(isHost())sendSync();else netEv({t:'syncReq'});}
    });
  }catch(e){logErr('net.hook',e);}
}
// level scripts / art report fails for the hint ladder with TW.emit('fail', {why}); the engine's own have engine:true
TW.on('fail',d=>{if(d&&d.engine)return;if(S&&S.mode==='play')addFail(String((d&&d.why)||'level'),true);});
const firstId=chapterOrder()[0];
titleState();
if(TW.ui&&TW.ui.init){try{TW.ui.init(TW.game);}catch(e){console.error(e);fallbackStart();}}else fallbackStart();
let last=performance.now(),acc=0,loopPaused=false;
function frame(now){
  const raw=(now-last)/1000,dt=Math.min(0.1,raw);last=now;
  if(raw>0)FPS+=(1/raw-FPS)*0.08;
  if(!loopPaused){acc+=dt;let n=0;while(acc>=STEP&&n<8){update(STEP);acc-=STEP;n++;}if(n===8)acc=0;}
  if(!(TW.intro&&TW.intro.active))render();requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
window.__game={ART,panel:w=>panels[w],S:()=>S,update:n=>{for(let i=0;i<(n||1);i++)update(STEP);},T:TST,latch,start:id=>startChapter(id||firstId),pause:v=>{loopPaused=v;},render,api,CH:()=>CH,
  // Phase 1 test hooks
  CHAP:()=>CHAP,frame:()=>FI,onNet,CFG,NET,debugInfo:()=>debugInfo()};
})();
