(function(){
'use strict';
// Hidden test fixture «chT» (Phase 1): 3 tiny parts, normal → memory → normal, in the new part format
// (docs/design/ch1/sections.md §6: [x,h] points, ground [x0,x1,h], blocks with top/th, exit {kind,x,r}).
// Listed in the chapter list only with ?debug=1; tests start it directly (TW.game.startChapter('chT')).
// Never part of the chapter order (no unlock / "next chapter" / resume target without ?debug=1).
const G=TW.G,D=TW.D;
TW.chapters.chT={id:'chT',num:99,title:'Туршилт',hidden:true,noDeath:false,
  parts:['chT_a','chT_m','chT_c']};

// A — two worlds, no deaths (red-ring pull-back). Sister's lever LA opens the brother's gate GA.
// Gap 420–470 in the brother's world (fall → pull-back to the last checkpoint).
TW.parts.chT_a={id:'chT_a',env:'e1',memory:false,swap:true,noDeath:true,
  width:900,start:[[60,0],[60,0]],deathY:330,
  checkpoints:[[[60,0],[300,0],[500,0]],[[60,0],[300,0]]],
  exit:{kind:'touch',x:760,r:30,next:'chT_m'},
  tune:{hold:D(1,2),tiles:D(3,4)},                       // difficulty plumbing probe (tests read CH().tune)
  worlds:[
    {ground:[[-300,420,0],[470,1200,0]],
     blocks:[{x:-80,w:60,top:500,th:620,k:'cliff'},{x:860,w:60,top:500,th:620,k:'cliff'}],decor:[]},
    {ground:[[-300,1200,0]],
     blocks:[{x:-80,w:60,top:500,th:620,k:'cliff'},{x:860,w:60,top:500,th:620,k:'cliff'}],decor:[]}],
  objects:[
    {id:'LA',type:'lever',world:1,x:200,target:'GA'},
    {id:'GA',type:'gate',world:0,x:600}],
  enemies:[],
  stages:[
    // talk stage: the brother (teller, world 0) sees the sign, the sister (doer, world 1) pulls the lever
    {id:'T1',talk:true,teller:0,doer:1,done:S=>S.obj.GA.on,
     soft:{world:0,x:150,h:12},cue:{world:0,x:150,h:24,show:'sign'},ring:{world:1,x:200,h:12}},
    // platform stage with a legacy hint function (= level ③)
    {id:'T2',done:S=>S.chars[0].x>=480,hint:()=>({world:0,x:445,y:G-8})}]};

// M — memory: both characters in world 0, one shared camera; either may pull LM (opens GM).
TW.parts.chT_m={id:'chT_m',env:'e0',memory:true,swap:true,noDeath:true,
  width:520,start:[[80,0],[130,0]],
  checkpoints:[[[80,0]],[[130,0]]],
  exit:{kind:'touch',x:440,r:30,next:'chT_c'},
  worlds:[
    {ground:[[-300,900,0]],
     blocks:[{x:-80,w:60,top:500,th:620,k:'cliff'},{x:200,w:30,top:22,k:'rock'},{x:500,w:60,top:500,th:620,k:'cliff'}]},
    {}],
  objects:[
    {id:'LM',type:'lever',world:0,x:262,target:'GM'},
    {id:'GM',type:'gate',world:0,x:340}],
  stages:[{id:'M1',done:S=>S.obj.GM.on,hint:()=>({world:0,x:262,y:G-12})}]};

// C — two worlds, deaths allowed (chapter noDeath:false): water 300–360, sister's lever LC lowers drawbridge DB.
TW.parts.chT_c={id:'chT_c',env:'e1',
  width:760,start:[[60,0],[60,0]],
  checkpoints:[[[60,0],[400,0]],[[60,0],[400,0]]],
  exit:{kind:'meet',x:640},
  worlds:[
    {ground:[[-300,300,0],[360,1200,0]],water:[{x0:300,x1:360}],
     blocks:[{x:-80,w:60,top:500,th:620,k:'cliff'},{x:720,w:60,top:500,th:620,k:'cliff'}]},
    {ground:[[-300,1200,0]],
     blocks:[{x:-80,w:60,top:500,th:620,k:'cliff'},{x:720,w:60,top:500,th:620,k:'cliff'}]}],
  objects:[
    {id:'LC',type:'lever',world:1,x:200,target:'DB'},
    {id:'DB',type:'drawbridge',world:0,x0:300,x1:360}],
  stages:[
    {id:'C1',done:S=>S.obj.DB.on,hint:()=>({world:1,x:200,y:G-12})},
    {id:'C2',done:S=>S.chars[0].x>=400,hint:()=>({world:0,x:330,y:G-10})}]};
TW.chapterOrder.push('chT');
})();
