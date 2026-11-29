(function(){
'use strict';
// Opening film: plays once before chapter 1 in solo, can be rewatched from the title screen.
const SRC='assets/intro.mp4',KEY='tw.introSeen';
let box=null,vid=null,skip=null,done=null,active=false,hideT=0;
function seen(){try{return localStorage.getItem(KEY)==='1';}catch(e){return false;}}
function mark(){try{localStorage.setItem(KEY,'1');}catch(e){}}
function build(){
  box=document.createElement('div');box.id='twintro';box.setAttribute('role','dialog');box.setAttribute('aria-label','Эхлэлийн бичлэг');
  vid=document.createElement('video');
  vid.setAttribute('playsinline','');vid.setAttribute('webkit-playsinline','');vid.playsInline=true;vid.preload='auto';vid.src=SRC;
  skip=document.createElement('button');skip.type='button';skip.className='skip';skip.textContent='Алгасах';
  box.appendChild(vid);box.appendChild(skip);document.body.appendChild(box);
  vid.addEventListener('ended',finish);
  vid.addEventListener('error',()=>{if(active)finish();});
  skip.addEventListener('click',e=>{e.stopPropagation();finish();});
  box.addEventListener('pointerdown',e=>{if(e.target!==skip)wake();});
}
function wake(){if(!skip)return;skip.classList.add('on');clearTimeout(hideT);hideT=setTimeout(()=>skip&&skip.classList.remove('on'),3500);}
function play(cb){
  if(active)return;if(!box)build();
  done=typeof cb==='function'?cb:null;active=true;box.classList.add('on');
  try{vid.currentTime=0;}catch(e){}
  vid.muted=false;
  const p=vid.play();
  if(p&&p.catch)p.catch(()=>{vid.muted=true;const q=vid.play();if(q&&q.catch)q.catch(finish);});
  wake();TW.emit('intro',{on:true});
}
function finish(){
  if(!active)return;active=false;mark();clearTimeout(hideT);
  try{vid.pause();}catch(e){}
  box.classList.remove('on');skip.classList.remove('on');
  TW.emit('intro',{on:false});
  const cb=done;done=null;if(cb)cb();
}
addEventListener('keydown',e=>{
  if(!active)return;e.preventDefault();e.stopImmediatePropagation();
  if(e.code==='Escape'||e.code==='Enter'||e.code==='Space'||e.code==='NumpadEnter')finish();else wake();
},true);
TW.intro={play,skip:finish,seen,reset(){try{localStorage.removeItem(KEY);}catch(e){}},get active(){return active;}};
})();
