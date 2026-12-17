// X east, Y toward main building, h up, metres. Index the actual exported meshes.
function walkWorld(){
 const cells=new Map(), R=.218, HEIGHT=1.72, STEP=.223, eps=.001, cell=(x,y)=>x*1024+y;
 function add(x,y,r,t,lo,hi,name){
   if(hi<-.1 || hi-lo<.0015 || Math.min(r-x,t-y)<.002)return;
   const box={x,y,r,t,lo,hi,name,rail:name.includes('/Rails/')};
   for(let i=Math.floor((x-R)/2);i<=Math.floor((r+R)/2);i++)
    for(let j=Math.floor((y-R)/2);j<=Math.floor((t+R)/2);j++){
     const k=cell(i,j);if(!cells.has(k))cells.set(k,[]);cells.get(k).push(box)
    }
 }
 // Decompose horizontal rectilinear polygons from top triangles, preserving
 // stair holes on both terraces and the recessed outline of the office.
 function plate(q,m,lo,hi,name){
   const verts=Array.from({length:q.attributes.position.count},(_,i)=>new T.Vector3().fromBufferAttribute(q.attributes.position,i).applyMatrix4(m));
   const top=[],idx=q.index.array;
   for(let i=0;i<idx.length;i+=3){
     const tr=[verts[idx[i]],verts[idx[i+1]],verts[idx[i+2]]];
     if(tr.every(v=>Math.abs(v.y-hi)<.0002))top.push(new T.Triangle(...tr))
   }
   const coords=f=>[...new Set(verts.map(v=>Math.round(f(v)*10000)/10000))].sort((a,b)=>a-b);
   const X=coords(v=>v.x),Y=coords(v=>-v.z);
   for(let i=1;i<X.length;i++)for(let j=1;j<Y.length;j++){
     const center=new T.Vector3((X[i]+X[i-1])/2,hi,-(Y[j]+Y[j-1])/2);
     if(top.some(t=>t.containsPoint(center)))add(X[i-1],Y[j-1],X[i],Y[j],lo,hi,name)
   }
 }
 for(const box of g.extras.courtCollision)add(...box,'garden');
 for(const {mesh,path,trans} of batches.values()){
   if(g.meshes[mesh].extras?.decoration)continue;

   const q=geom[mesh][0],name=path+'/'+(g.materials[g.meshes[mesh].primitives[0].material].name||'');
   if(!q.boundingBox)q.computeBoundingBox();
   for(const m of trans){
     const {min:a,max:b}=q.boundingBox.clone().applyMatrix4(m);
     // Follow the actual arch soffit and pitched stair rails. A single bounding
     // box across the whole span would block a jump into the open middle.
     const width=b.x-a.x, depth=b.z-a.z, height=b.y-a.y;
     const arch=path.startsWith('/Main/F')&&width>3&&depth<.56&&Math.abs(height-.90)<.001&&q.index.count>36;
     const slope=path.endsWith('/Rails')&&height>1.7&&Math.max(width,depth)>2.9;
     if(arch||slope){
       const alongX=width>depth,origin=alongX?a.x:-b.z;
       const points=Array.from({length:q.attributes.position.count},(_,i)=>{
         const v=new T.Vector3().fromBufferAttribute(q.attributes.position,i).applyMatrix4(m);
         return [(alongX?v.x:-v.z)-origin,v.y]
       });
       const cuts=[];
       for(const [u,h] of points.sort((l,r)=>l[0]-r[0])){
         const end=cuts[cuts.length-1];
         if(!end||u-end.u>.0001)cuts.push({u,lo:h,hi:h});
         else{end.lo=Math.min(end.lo,h);end.hi=Math.max(end.hi,h)}
       }
       for(let k=1;k<cuts.length;k++){
         const s=cuts[k-1],e=cuts[k],n=Math.ceil((e.u-s.u)/.09);
         for(let j=0;j<n;j++){
           const mix=(p,q,i)=>p+(q-p)*i/n;
           const l=origin+mix(s.u,e.u,j),r=origin+mix(s.u,e.u,j+1);
           const lo=Math.min(mix(s.lo,e.lo,j),mix(s.lo,e.lo,j+1));
           const hi=Math.max(mix(s.hi,e.hi,j),mix(s.hi,e.hi,j+1));
           if(alongX)add(l,-b.z,r,-a.z,lo,hi,name);
           else add(a.x,l,b.x,r,lo,hi,name)
         }
       }
     }else if(q.index.count>36&&b.y-a.y<1&&b.x-a.x>5&&b.z-a.z>5)plate(q,m,a.y,b.y,name);
     else add(a.x,-b.z,b.x,-a.z,a.y,b.y,name)
   }
 }
 const near=(x,y)=>cells.get(cell(Math.floor(x/2),Math.floor(y/2)))||[];
 function touches(x,y,b){
   const dx=Math.max(b.x-x,0,x-b.r),dy=Math.max(b.y-y,0,y-b.t);
   return dx*dx+dy*dy<R*R
 }
 function clear(x,y,h){
   return !near(x,y).some(b=>b.hi>h+eps&&b.lo<h+HEIGHT-eps&&touches(x,y,b))
 }
 function ground(x,y,h){
   let base=-Infinity;
   for(const b of near(x,y))if(b.hi<=h+eps&&b.hi>base&&touches(x,y,b))base=b.hi;
   return base
 }
 function advance(p,dx,dy){
   const axis=dx?'x':'y',delta=dx||dy;
   if(p.brace?.axis===axis&&p.brace.sign*delta>0)return;
   let x=p.x+dx,y=p.y+dy;
   if(x<-110.8||x>64.8||y<-36.4||y>211.8||x>38+Math.max(y,0)*27/49||x<-68&&y<(x+111)*(-20.35/45))return;
   let h=p.h;
   if(!clear(x,y,h)){
     if(!p.standing)return;
     h=ground(x,y,p.h+STEP);
     if(h<=p.h+eps||!clear(x,y,h)||!clear(p.x,p.y,h))return;
   }
   // While jumping from below, brake only the velocity across a rail when
   // the feet cross its centre line. Do not pull the player through obstacles.
   if(!p.standing&&p.takeoff!=null){
     for(const b of near(x,y)){
       if(!b.rail||b.hi<p.takeoff+.48||b.hi>h+eps||!touches(x,y,b))continue;
       const crossX=b.r-b.x<b.t-b.y;
       if(crossX!==!!dx||Math.max(b.r-b.x,b.t-b.y)<.6)continue;
       const middle=crossX?(b.x+b.r)/2:(b.y+b.t)/2;
       const dist=middle-p[axis];
       if(dist*delta<0||Math.abs(dist)>Math.abs(delta)+.00001)continue;
       const tx=crossX?middle:x,ty=crossX?y:middle;
       if(!clear(tx,ty,h))continue;
       p.brace={axis,sign:Math.sign(delta)};
       x=tx;y=ty;break;
     }
   }
   p.x=x;p.y=y;p.h=h;
 }
 function step(p,dt,dx,dy){
   // Call at 120 Hz, so even a sprint cannot skip a panel or stair nosing.
   if(p.brace&&(p.brace.axis==='x'?dx:dy)*p.brace.sign<=0)p.brace=null;
   if(dx)advance(p,dx*dt,0);
   if(dy)advance(p,0,dy*dt);
   const floor=ground(p.x,p.y,p.h);
   let next=p.h+p.v*dt-9*dt*dt;
   p.v-=18*dt;
   if(p.v<=0&&(next<=floor+eps||(p.standing&&floor>=p.h-STEP))){
     p.h=floor;p.v=0;p.standing=true;p.takeoff=null;
     if(p.brace&&!near(p.x,p.y).some(b=>b.rail&&Math.abs(b.hi-floor)<eps&&touches(p.x,p.y,b)))p.brace=null;
   }else{
     if(next>p.h)for(const b of near(p.x,p.y)){
       if(b.lo>=p.h+HEIGHT-eps&&b.lo<next+HEIGHT&&touches(p.x,p.y,b)){next=b.lo-HEIGHT;p.v=0}
     }
     p.h=next;p.standing=false
   }
   // Smooth the eye, never the actual foot contact.
   p.eye+=(p.h+1.61-p.eye)*(1-Math.exp(-dt*(p.standing?17:35)));
 }
 function start([name,x,y,h,deg,pitch]){
   const z=ground(x,y,h+.08);
   if(!isFinite(z)||Math.abs(z-h)>.1||!clear(x,y,z))throw Error('Invalid start: '+name);
   return {x,y,h:z,eye:z+1.61,yaw:deg*Math.PI/180,pitch:pitch*Math.PI/180,v:0,standing:true}
 }
 function jump(p){
   if(!p.standing)return;
   p.takeoff=p.h;p.brace=null;
   p.v=Math.sqrt(2*18*1.36);p.standing=false
 }
 return {start,step,clear,ground,jump}
}
const stops=[
 ['院子 · 面向主楼',0,3.7,0,0,12],['龙山书院正门',0,-17.4,0,0,9],
 ['主楼一楼门厅',0,30.45,.96,0,-2],['主楼五楼',0,32.6,15.36,85,-3],
 ['西翼楼二楼',-23.22,8.5,4.56,0,-4],['西翼楼四楼天台',-26.7,8,11.76,0,3],
 ['东翼楼教室',27.4,18.2,.96,-90,-5],['高三办公楼三楼',-47,-1.6,8.16,94,-4],
 ['实验楼二楼',-51.23,7,4.56,0,-4],['连接段六楼',-46,32.5,18.96,90,-4],
 ['东翼楼二楼 · 走廊',23.22,5.65,4.56,2,-3],
 ['主楼四楼 · 内梯',2.54,36.5,11.78,0,9],['院子 · 西翼横幅',1,17,.01,-90,14],
 ['西侧内院 · 小径',-42.18,10.52,.025,4,1],['高三办公楼 · 看西院',-40.83,-.5,8.16,0,-27],
 ['校门外 · 正面',0,-32,-.03,0,10],['校牌 · 草坪',-10.48,-27.7,0,-22,-2],
 ['西翼二楼 · 中间教室',-28.445,14.25,4.579,0,-4],['西翼二楼 · 讲台旁',-29.78,21.69,4.579,166,-5],
 ['西翼天台 · 课间',-25.38,18.04,11.76,119,-8],
 ['操场 · 面向体育馆',2,90,.035,0,8],['教学综合楼 · 天井',-41,156,0,10,24],
 ['体育馆 · 台前',2,131,.035,0,17],['西侧饭堂',-67,102.5,.01,-90,13],
 ['聚龙亭与龍山人',42,49,0,0,9],['主楼后路',0,49,0,0,0],
 ['主楼一楼 · 操场通道',-25.26,33.15,.96,0,0],['教学综合楼 · 架空层',-39,138,0,0,3],
 ['西翼天台 · 圣诞树',-27.25,17,11.76,0,15]
];
// Camera positions use the existing Three.js bookmark coordinates.
// Flight is independent of the grounded player and of the building colliders.
const flightStops=[
 ['校园上空',[-37,2,-49],[49,107,79]],
 ...Object.entries(views).filter(([key,v])=>v[3]&&!['rooms','inside','side13','campus'].includes(key))
   .map(([,v])=>v),
 ['西翼天台 · 圣诞树',[-27.25,16,-26.67],[-21,17.5,-16]]
];
function airStart([,target,eye]){
 const [x,height,z]=eye,dx=target[0]-x,dy=z-target[2];
 return {x,y:-z,h:height,eye:height,yaw:Math.atan2(dx,dy),pitch:Math.atan2(target[1]-height,Math.hypot(dx,dy))};
}
let flying=false;
const savedModes=[null,null];
const clampWalk=(v,a,b)=>Math.max(a,Math.min(b,v));
const world=walkWorld(),walkCam=new T.PerspectiveCamera(68,1,.045,800);
const keys=new Set(),stick={x:0,y:0};
let player,walkActive=false,lastStop=0,frame=0,prevTime=0,dirty=true,look=null,thumb=null,locked=false;
let playing=false,started=false,lastMouse=null,requesting=false;
// 可靠地检测触屏设备：部分安卓浏览器对 (pointer:coarse) 支持不一致，
// 结合 ontouchstart / maxTouchPoints 判断，并给 body 加 .touch 类驱动 UI 显隐。
const isTouchDevice=matchMedia('(pointer:coarse)').matches||('ontouchstart' in window)||navigator.maxTouchPoints>0;
const touchMode={matches:isTouchDevice};
if(isTouchDevice)document.body.classList.add('touch');
const menu=$('#menu'),slider=$('#sensitivity'),spot=$('#spot');
let sensitivity=1;
function setGain(v){
 sensitivity=clampWalk(Number(v)||1,.2,3);
 slider.value=String(sensitivity);
 slider.style.setProperty('--pos',((sensitivity-.2)/2.8*100)+'%');
 $('#value').textContent=sensitivity.toFixed(1)+'×';
 slider.setAttribute('aria-valuetext',$('#value').textContent);
}
try{setGain(localStorage.getItem('longshan.mouseGain'))}catch{setGain(1)}
slider.oninput=()=>{setGain(slider.value);try{localStorage.setItem('longshan.mouseGain',slider.value)}catch{}};
const pixelScale=renderer.getPixelRatio();
const sky=new T.Mesh(new T.SphereGeometry(650,40,24),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,uniforms:{evening:{value:0}},
 vertexShader:'varying float h;void main(){h=normalize(position).y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying float h;uniform float evening;void main(){
 vec3 day=mix(vec3(.87,.91,.87),vec3(.19,.49,.83),smoothstep(-.05,.78,h));
 vec3 dusk=mix(vec3(.032,.056,.109),vec3(.0013,.003,.013),smoothstep(-.12,.37,h));
 gl_FragColor=vec4(mix(day,dusk,evening),1.);
 #include <colorspace_fragment>
 }`
}));
sky.frustumCulled=false;sky.renderOrder=-10;sky.visible=false;scene.add(sky);
let refine;
function updateView(){
 const p=player;
 walkCam.position.set(p.x,p.eye,-p.y);walkCam.rotation.set(p.pitch,-p.yaw,0,'YXZ');
 sky.position.copy(walkCam.position);
 renderer.render(scene,walkCam);dirty=false;
 clearTimeout(refine);
 refine=setTimeout(()=>{if(walkActive&&!dirty&&!keys.size&&!thumb&&!isTouchDevice)draw(walkCam)},280);
 const n=clampWalk(Math.round((p.h-.96)/3.6)+1,1,7);
 const level=n===7?'屋顶':n+'F',a=p.x,b=p.y;
 let here='校园外围';
 if(flying)here='高度 '+p.eye.toFixed(1)+' 米';
 else if(a<-66)here=b>88&&b<118?'西侧饭堂':'西侧楼群';
 else if(b>=34.48&&b<45.7&&a>-28.53&&a<-22&&p.h<2)here='主楼 · 操场通道';
 else if(b>=135&&a<-15)here=b>150&&b<174&&a>-51&&a<-27?'教学综合楼 · 天井':'教学综合楼 · 架空层';
 else if(b>=134&&a<41&&b<157)here=a>19?'图书馆':'体育馆';
 else if(b>156)here=a<19?'体育馆':'后场';
 else if(b>45&&b<63&&a>34)here=a<41?'龍山人':'聚龙亭';
 else if(b>=58)here='操场';
 else if(b>=44)here='主楼后路';
 else if(a>34&&b>=0)here='东侧园景';
 else if(n===2&&a>-32.32&&a<-24.57&&b>13.75&&b<22.65)here='西翼楼 · 2F 中间教室';
 else if(b<-19.95)here=a<-9.45&&a>-17.8?'校牌':'学校正门';
 else if(b<0&&a<=-20.5&&p.h>.74)here='高三办公楼 · '+level;
 else if(a<=-50&&b>=0&&b<32&&p.h>.74)here='实验楼 · '+level;
 else if(b>=30.55&&b<=43.7&&a<-24.55&&p.h>.74)here='连接段 · '+level;
 else if(a>=22&&a<=32.5&&b>=0&&b<=43.5&&n===4)here='东翼楼屋面';
 else if(b>=29.4&&b<=43.7&&(b>=32||Math.abs(a)<=6)&&a>=-32.5&&a<=32.5&&p.h>.74)here='主楼'+(n===5&&Math.abs(a)>6?'天台':'')+' · '+level;
 else if(b>0&&b<32&&Math.abs(a)>21.8&&Math.abs(a)<32.6&&p.h>.74)here=(a<0?'西翼楼':'东翼楼')+(n===4?'天台':'')+' · '+level;
 else if(b<.7&&Math.abs(a)<22)here='龙山书院';
 else if(b<32&&b>=0&&Math.abs(a)<22)here=b>=26&&Math.abs(a)<11?'主楼 · 门厅':'院子';
 else if(b<32&&b>=0&&a<-32.5&&a>-50)here='西侧内院';
 if($('#place').textContent!==here)$('#place').textContent=here;
 $('#bearing').setAttribute('transform','rotate('+(-p.yaw/rad)+' 20 20)');
}
function fitWalk(){
 const w=window.visualViewport?.width||innerWidth,h=window.visualViewport?.height||innerHeight;
 walkCam.aspect=w/h;walkCam.fov=walkCam.aspect<1?79:68;
 walkCam.clearViewOffset();
 if(!started&&innerWidth>600)walkCam.setViewOffset(innerWidth,innerHeight,-innerWidth*.175,0,innerWidth,innerHeight);
 walkCam.updateProjectionMatrix();renderer.setSize(w,h);dirty=true;
}
function release(){
 $('#ctrlTip').hidden=true;
 lastMouse=null;
 keys.clear();look=null;thumb=null;stick.x=stick.y=0;$('#pad div').style.transform='';prevTime=0
}
function teleport(i){
 release();lastStop=i;player=flying?airStart(flightStops[i]):world.start(stops[i]);dirty=true;spot.value=String(i);
}
// Keep the closed gate in the model and fold it against the east post for walking.
function foldGate(open){
 const [pivot,width,folded]=g.extras.gateTravel;
 for(const o of objects){
   if(o.name.endsWith('/Lattice')){
     o.scale.x=open?folded/width:1;
     o.position.x=pivot*(1-o.scale.x);
   }else if(o.name.endsWith('/Drive'))o.position.x=open?width-folded:0;
 }
}
function enter(i=lastStop){
 if(walkActive){teleport(i);return}
 if(!player)teleport(i);else release();walkActive=true;foldGate(!flying);
 document.body.classList.remove('noui');document.body.classList.add('walking');cv.tabIndex=0;cv.focus({preventScroll:true});
 for(const o of objects)o.visible=true;
 lighting();sky.visible=true;
 renderer.setPixelRatio(Math.min(pixelScale,1.5,1920/innerWidth));fitWalk();updateView();
 showMenu();
}
function leave(){
 if(!walkActive)return;
 walkActive=false;foldGate(false);playing=false;requesting=false;menu.hidden=true;document.body.classList.remove('inMenu','locked');cancelAnimationFrame(frame);release();
 if(document.pointerLockElement===cv)document.exitPointerLock();
 locked=false;sky.visible=false;renderer.setPixelRatio(pixelScale);
 document.body.classList.remove('walking');
 clearTimeout(refine);
}
function fillStops(){
 const choices=flying?flightStops:stops;
 spot.replaceChildren(new Option('保持当前位置',''));
 choices.forEach(([title],i)=>spot.add(new Option(i<10?(i+1)%10+'　'+title:title,i)));
}
function switchMode(event){
 const running=playing;
 release();
 savedModes[Number(flying)]={player,lastStop};
 flying=!flying;
 document.body.classList.toggle('flying',flying);
 document.body.classList.remove('hideHUD');
 $('#modeName').textContent=flying?'飞行探索':'第一人称';
 $('#switchMode').textContent=flying?'步行探索':'飞行探索';
 $('#jumpWalk').textContent=flying?'上升':'跳跃';
 $('#boostBtn').textContent=flying?'加速':'跑步';
 fillStops();
 const saved=savedModes[Number(flying)];
 if(saved){player=saved.player;lastStop=saved.lastStop}
 else teleport(0);
 spot.value='';
 foldGate(!flying);
 renderer.shadowMap.needsUpdate=true;
 if(!running)play(event);
 else dirty=true;
}
function jump(){if(playing&&!flying){world.jump(player);dirty=true}}
function tick(time){
 if(!playing)return;
 frame=requestAnimationFrame(tick);
 const dt=prevTime?Math.min(.105,(time-prevTime)/1000):0;prevTime=time;
 const p=player,pressed=k=>keys.has(k)?1:0;
 const forward=pressed('KeyW')+pressed('ArrowUp')-pressed('KeyS')-pressed('ArrowDown')-stick.y;
 const right=pressed('KeyD')-pressed('KeyA')+stick.x;
 const turn=pressed('ArrowRight')-pressed('ArrowLeft');
 if(turn){p.yaw+=turn*1.93*dt*sensitivity;dirty=true}
 const shift=keys.has('ShiftLeft')||keys.has('ShiftRight');
 const fast=flying?keys.has('KeyE'):shift;
 // Project WASD onto the horizontal plane, even when the camera is looking down.
 const lift=flying?pressed('Space')-Number(shift):0;
 const cruise=flying?clampWalk(5+p.eye*.21,5,23)*(fast?2.25:1):(fast?5.6:3.15);
 const speed=cruise/Math.max(1,Math.hypot(forward,right,lift));
 const dx=(Math.sin(p.yaw)*forward+Math.cos(p.yaw)*right)*speed;
 const dy=(Math.cos(p.yaw)*forward-Math.sin(p.yaw)*right)*speed;
 if(flying){
   if(dx||dy||lift){
     p.x=clampWalk(p.x+dx*dt,-300,255);
     p.y=clampWalk(p.y+dy*dt,-225,400);
     p.eye=p.h=clampWalk(p.eye+lift*speed*dt,.35,380);
     dirty=true;
   }
 }else if(dx||dy||p.brace||!p.standing||Math.abs(p.eye-p.h-1.61)>.0005){
   const steps=Math.ceil(dt*120);
   for(let j=0;j<steps;j++)world.step(p,dt/steps,dx,dy);
   if(!Number.isFinite(p.h)||p.h<-.8)teleport(lastStop);
   dirty=true;
 }
 if(dirty)updateView()
}
function rotateWalk(x,y,s){
 s*=sensitivity;player.yaw+=x*s;const limit=flying?Math.PI/2:1.46;player.pitch=clampWalk(player.pitch-y*s,-limit,limit);dirty=true;
}
function showMenu(){
 playing=false;requesting=false;release();cancelAnimationFrame(frame);
 if(document.pointerLockElement===cv)document.exitPointerLock();
 locked=false;document.body.classList.remove('locked');document.body.classList.add('inMenu');
 menu.hidden=false;
 $('#menuTitle').textContent=started?'探索暂停':'龙山中学';
 $('#kicker').textContent=started?'龙山中学 · '+$('#place').textContent:'沙溪 · 校园漫游';
 $('#play span').textContent=started?'继续探索':'开始探索';
 $('#spotLabel').textContent=flying?'飞行位置':started?'切换位置':'出发位置';
 $('#resetWalk').hidden=!started;
 $('.menuHint').textContent=touchMode.matches?'左侧摇杆移动　·　右侧滑动转向':flying?'空格上升　·　Shift 下降　·　H 隐藏界面':'移动鼠标转向　·　Esc 暂停　·　F 切换模式';
 if(started){
  spot.options[0].textContent='保持当前位置';spot.options[0].hidden=false;spot.value='';
 }else{spot.options[0].hidden=true;spot.value=String(lastStop)}
}
function fallback(){
 if(!playing||locked)return;
 requesting=false;lastMouse=null;
 $('#aim').textContent='移鼠标转向 · 点击重试锁定';
}
function lock(){
 if(!cv.requestPointerLock){fallback();return}
 requesting=true;
 try{cv.requestPointerLock()?.catch(fallback)}catch{fallback()}
 setTimeout(()=>{if(requesting)fallback()},700)
}
function play(e){
 if(playing||!walkActive)return;
 const touch=e?.pointerType==='touch'||(!e?.pointerType&&touchMode.matches);
 if(spot.value!=='')teleport(Number(spot.value));
 release();playing=true;started=true;menu.hidden=true;document.body.classList.remove('inMenu');
 cv.focus({preventScroll:true});
 $('#aim').textContent='鼠标转向 · 数字键换位置';
 if(touch)document.body.classList.add('touch');else lock();
 fitWalk();frame=requestAnimationFrame(tick);
}
document.addEventListener('pointerlockchange',()=>{
 const was=locked;locked=document.pointerLockElement===cv;
 document.body.classList.toggle('locked',locked);requesting=false;lastMouse=null;
 if(locked){
    if(!playing)document.exitPointerLock();
    else $('#aim').textContent='鼠标转向 · 数字键换位置';
 }else if(was&&playing)showMenu()
});
document.addEventListener('pointerlockerror',fallback);
document.addEventListener('mousemove',e=>{
 if(!playing||e.sourceCapabilities?.firesTouchEvents)return;
 if(locked){rotateWalk(e.movementX,e.movementY,.0021);return}
 if(requesting)return;
 // Hosts without pointer lock still get button-free look within the viewport.
 if(lastMouse)rotateWalk(e.clientX-lastMouse.x,e.clientY-lastMouse.y,.0021);
 lastMouse={x:e.clientX,y:e.clientY};
});
document.addEventListener('mouseleave',()=>lastMouse=null);
for(const type of ['pointerdown','pointermove','pointerup','pointercancel','wheel']){
 cv.addEventListener(type,e=>{
   if(!walkActive)return;
   e.stopImmediatePropagation();e.preventDefault();
   if(!playing||type==='wheel'||locked)return;
   if(e.pointerType==='mouse'){
     if(type==='pointerdown'&&e.button===0&&!requesting)lock();
     return;
   }
   if(type==='pointerdown'&&!look){cv.setPointerCapture(e.pointerId);look={id:e.pointerId,x:e.clientX,y:e.clientY}}
   if(look?.id!==e.pointerId)return;
   if(type==='pointermove'){
     rotateWalk(e.clientX-look.x,e.clientY-look.y,.005);
     look.x=e.clientX;look.y=e.clientY
   }
   if(type==='pointerup'||type==='pointercancel')look=null;
 },{capture:true,passive:false})
}
window.addEventListener('keydown',e=>{
 if(e.metaKey||e.altKey)return;
 const flightInput=flying&&playing&&['ControlLeft','ControlRight','KeyE','KeyW','KeyA','KeyS','KeyD','Space','ShiftLeft','ShiftRight','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code);
 if(e.ctrlKey&&!flightInput&&e.code!=='Escape')return;
 // Browser-reserved Ctrl+W can close a tab before JavaScript sees W.
 if(flying&&playing&&e.code.startsWith('Control'))$('#ctrlTip').hidden=false;
 if(flightInput){e.preventDefault();e.stopImmediatePropagation();keys.add(e.code);return}
 if(e.code==='KeyN'){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)setNight(!night);return}
 if(e.code==='KeyF'&&walkActive){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)switchMode(e);return}
 if(e.code==='KeyH'&&playing){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)document.body.classList.toggle('hideHUD');return}
 if(!walkActive)return;
 e.stopImmediatePropagation();
 if(!playing){
   if(e.code==='Enter'&&!e.repeat&&!menu.contains(e.target)){e.preventDefault();play(e)}
   return;
 }
 if(e.code==='Escape'){showMenu();return}
 if(e.code==='KeyR'&&!e.repeat)teleport(lastStop);
 if(e.code.startsWith('Digit')&&!e.repeat)teleport((Number(e.code.slice(-1))+9)%10);
 if(!['KeyW','KeyA','KeyS','KeyD','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Space','ShiftLeft','ShiftRight'].includes(e.code))return;
 e.preventDefault();keys.add(e.code);if(e.code==='Space'&&!e.repeat)jump();
},true);
window.addEventListener('keyup',e=>{
 keys.delete(e.code);
 if(e.code.startsWith('Control')&&!keys.has('ControlLeft')&&!keys.has('ControlRight'))$('#ctrlTip').hidden=true;
});
window.addEventListener('blur',()=>{if(playing)showMenu()});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)showMenu()});
const pad=$('#pad');
function movePad(e){
 if(e.pointerId!==thumb)return;
 const b=pad.getBoundingClientRect(),x=e.clientX-b.left-b.width/2,y=e.clientY-b.top-b.height/2,radius=b.width*.29,d=Math.max(radius,Math.hypot(x,y));
 stick.x=x/d;stick.y=y/d;$('#pad div').style.transform='translate('+radius*stick.x+'px,'+radius*stick.y+'px)'
}
pad.onpointerdown=e=>{thumb=e.pointerId;pad.setPointerCapture(thumb);movePad(e)};
pad.onpointermove=movePad;pad.onpointerup=pad.onpointercancel=pad.onlostpointercapture=e=>{if(e.pointerId!==thumb)return;thumb=null;stick.x=stick.y=0;$('#pad div').style.transform=''};
// 右侧三键：加速（飞行=E / 步行=Shift 跑）、跳跃或上升（Space）、下降（飞行专用）。
// 按住期间维持对应键位，松开/取消时清除，避免模式切换后按错键。
function bindHold(button,codeOf){
 let code=null;
 button.onpointerdown=e=>{
   e.preventDefault();button.setPointerCapture(e.pointerId);
   code=codeOf();if(code)keys.add(code);
   button.classList.add('held');
 };
 const up=()=>{if(code){keys.delete(code);code=null}button.classList.remove('held')};
 button.onlostpointercapture=button.onpointercancel=button.onpointerup=up;
}
bindHold($('#boostBtn'),()=>flying?'KeyE':'ShiftLeft');
bindHold($('#lowerFly'),()=>'ShiftLeft');
// 跳跃键：步行时是一次性动作；飞行时按住持续上升。
const jumpBtn=$('#jumpWalk');
jumpBtn.onpointerdown=e=>{
  e.preventDefault();jumpBtn.setPointerCapture(e.pointerId);jumpBtn.classList.add('held');
  if(!flying){if(playing)jump();return}
  keys.add('Space');
};
const jumpUp=()=>{keys.delete('Space');jumpBtn.classList.remove('held')};
jumpBtn.onlostpointercapture=jumpBtn.onpointercancel=jumpBtn.onpointerup=jumpUp;
fillStops();
spot.onchange=()=>{
 if(!started){teleport(Number(spot.value));updateView()}
};
$('#treeVisible').onchange=e=>{
 roofTree.visible=e.target.checked;
 renderer.shadowMap.needsUpdate=true;
 updateView();
};
$('#timeSwitch').onclick=()=>setNight(!night);
$('#play').onclick=play;$('#pauseWalk').onclick=showMenu;
$('#pauseWalk').onpointerdown=e=>{if(e.pointerType==='touch'){e.preventDefault();showMenu()}};
$('#switchMode').onclick=switchMode;$('#resetWalk').onclick=()=>{teleport(lastStop);updateView();showMenu()};

function resizeViewport(){
 const v=window.visualViewport;
 if(v){
   document.documentElement.style.setProperty('--vw',v.width+'px');
   document.documentElement.style.setProperty('--vh',v.height+'px');
 }
 if(!walkActive){resize();return}
 fitWalk();if(!playing)updateView()
};
window.onresize=resizeViewport;
window.visualViewport?.addEventListener('resize',resizeViewport);
enter();
resizeViewport();
