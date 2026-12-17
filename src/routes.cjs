const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>console.log(e.stack));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,160)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:15000});
const checks=await p.evaluate(()=>{
 const issues=[];let count=0;
 function path(name,x,y,h,points){
   try{
    const u=world.start([name,x,y,h,0,0]);
    for(const [a,b,z] of points){
      const dx=a-u.x,dy=b-u.y,N=Math.ceil(Math.hypot(dx,dy)*36);
      for(let k=0;k<N;k++)world.step(u,1/120,dx*120/N,dy*120/N);
      for(let k=0;k<20;k++)world.step(u,1/120,0,0);
      if(Math.hypot(u.x-a,u.y-b)>.02||z!=null&&Math.abs(u.h-z)>.045)throw Error('expected '+[a,b,z]+' at '+[u.x,u.y,u.h].map(v=>v.toFixed(2)));
    }count++
   }catch(e){issues.push(name+' '+e.message)}
 }
 const z=n=>.96+(n-1)*3.6;
 const roomFloor=4.579;
 for(const x of [-31.969,-30.225,-28.445,-26.665,-24.933]){
    const endY=x===-28.445?20.40:21.98;
    path('rear door via aisle '+x,-23.2,14.61,z(2),[[-24.933,14.61,roomFloor],[-24.933,14.35,roomFloor],[x,14.35,roomFloor],[x,endY,roomFloor]]);
 }
 if(world.clear(-28.445,21.12,roomFloor))issues.push('missing lectern');
 path('front door to teacher',-23.2,21.79,z(2),[[-27.16,21.79,roomFloor],[-27.16,21.99,roomFloor],[-28.445,21.99,roomFloor],[-29.68,21.99,roomFloor],[-29.68,21.9,roomFloor]]);
 for(const x of [-2.95,-2.35,-1.21,-.61,.61,1.21,2.35,2.95])for(let row=0;row<6;row++){
    const y=15.52+row*.99;
    if(world.clear(x-28.445,y,roomFloor)||world.clear(x-28.445,y-.43,roomFloor))issues.push('desk contact '+x+' '+row);
 }
 path('street to academy',0,-32,-.03,[[0,-24,0],[0,-17.4,0],[0,-5,.63]]);
 path('sign to gate',-10.48,-27.7,0,[[-1,-28,0],[-1,-19,0]]);
 for(const [x,y] of [[-12.53,-22.69],[-7.2,-22],[4,-23.52],[7.2,-22],[16,-20.35],[11.4,-21.81]])
    if(world.clear(x,y,.1))issues.push('gate contact '+x);
 path('academy to classroom',0,-17.4,0,[[0,-5,.63],[0,4,0],[-4,6,0],[-4,14,0],[0,20,0],[0,31,.96],[-4.99,33.5,.96],[-4.99,40,.96]]);
 path('office via west',-23.2,-1.5,.96,[[-23.2,33,.96],[-51.2,33,.96],[-51.2,-2,.96],[-23.2,-2,.96]]);
 path('west roof',-23.2,-1.5,z(4),[[-23.2,4.9,z(4)],[-25.3,4.9,z(4)],[-25.3,31.3,z(4)],[-23.2,31.3,z(4)],[-23.2,33,z(4)],[-40,33,z(4)]]);
 // The three arches and the openings on both sides must be walkable without jumping.
 for(const x of [-10,-7.5,-4,-.7,.7,4,7.5,10]){
   path('main platform '+x,x,33.2,z(2),[[x,27.25,z(2)],[x,33.2,z(2)]]);
 }
 path('platform across',-10,27.1,z(2),[[10,27.1,z(2)]]);
 if(world.clear(0,27.8,z(2)))issues.push('flagpole');
 for(const [x,y] of [[0,26.15],[-10.68,28],[10.68,28],[-11.6,32],[11.6,32],[-2,29.45],[2,29.45]]){
   if(world.clear(x,y,z(2)))issues.push('missing platform edge or post '+x+','+y);
 }
 path('main roof',-16,33.1,z(5),[[16,33.1,z(5)]]);
 path('link roof',-30,33.23,z(7),[[-51,33.23,z(7)],[-51,-2,z(7)]]);
 for(let s of [-1,1]){
 path('academy side '+s,0,-5.3,.63,[[7.32*s,-5.3,.63],[7.32*s,-2.415,.63],[19.45*s,-2.415,.63],[19.45*s,1.8,.96],[23.3*s,1.8,.96]]);
 for(let n=1;n<=3;n++)for(let y of [4.4,13.6,22.8]){
    if(s===-1&&n===2&&y===13.6){
      path('furnished room door to door',-23,y+1.01,z(n),[[-24.933,14.61],[-24.933,14.35],[-26.665,14.35],[-26.665,21.99],[-28.445,21.99],[-26.665,21.99],[-26.665,21.79],[-23,21.79,z(n)]]);
      continue;
    }
    path('wing room '+[s,n,y],s*23,y+1.01,z(n),[[s*28,y+1.01,z(n)],[s*28,y+8.19,z(n)],[s*23,y+8.19,z(n)]]);
 }
 }
 for(let n=1;n<=6;n++)for(let k=0;k<3;k++)for(let d of [1.01,8.19]){
   const x=-48.1+9.2*k+d;
   path('office '+[n,k,d],x,-2,z(n),[[x,-9,z(n)],[x,-2,z(n)]]);
 }
 for(const [num,mid,width,top] of [[1,-30.5125,3.975,7],[2,2.2,4.4,4],[3,24.25,4.5,3],[4,2.2,4.4,3],[5,-8.2,4.4,4],[6,8.2,4.4,4],[7,3.55,4.1,5]]){
   const xy=(q,d,h)=>{const a=mid+q*(.06+(width-.32)/4)*(num===6?-1:1);return num===2?[-24.48-d,a,h]:num===4?[24.48+d,4.4-a,h]:[a,(num===7?38.75:34.48)+d,h]};
   for(let n=num===7?4:1;n<top;n++){
    let pts=[xy(-1,-.66,z(n)),xy(-1,3.46,z(n)+1.8),xy(1,3.46,z(n)+1.8),xy(1,-.66,z(n+1))];
    path('up '+[num,n],...pts[0],pts.slice(1));
    pts.reverse();path('down '+[num,n],...pts[0],pts.slice(1));
   }
 }
 // Both corridors still reach the third stair on F1-F3. F4 ends at its own wall.
 for(let n=1;n<=3;n++){
   path('East elbow '+n,23.2,26,z(n),[[23.2,33.2,z(n)],[25.3,33.2,z(n)],[18,33.2,z(n)]]);
 }
 for(let n of [4,5]){
   const u=world.start(['east end',19,33.25,z(n),0,0]);
   for(let i=0;i<150;i++)world.step(u,1/120,5.6,0);
   if(u.x<21.4||u.x>=22)issues.push('east boundary '+n+' '+u.x);
 }
 for(let x of [23.2,25.3,29,31.6]){
   path('east roof '+x,x,3,z(4),[[x,42.5,z(4)],[x,30,z(4)]]);
 }
 path('4F classroom to 5F',4.99,33.1,z(4),[[4.99,37,z(4)],[2.545,37,z(4)],[2.545,42.37,z(4)+1.8],[4.555,42.37,z(4)+1.8],[4.555,37,z(5)],[4.99,35,z(5)],[4.99,33,z(5)],[15,33,z(5)]]);
 for(const stop of stops)world.start(stop);
 path('east around statue',0,4,0,[[4.25,6,0],[4.25,14,0],[0,18,0]]);
 for(const [x,y] of [[0,10],[-8.45,9.75],[8.8,12.3],[-22.64,5.9]]){
   if(world.clear(x,y,x<-22?z(4):0))issues.push('missing garden contact '+x);
 }
 const courtWalk=[[-48.75,-1.35,z(1)],[-48.75,2.7,.025],[-48.75,3.4,.025],[-48.75,27,.025],[-48.75,31.7,z(1)]];
 path('office to garden to link',...courtWalk[0],courtWalk.slice(1));
 path('link to garden to office',...courtWalk.at(-1),courtWalk.slice(0,-1).reverse());
 path('garden fork',-48.75,8.4,.025,[[-45.66,9.84,.025],[-42.18,10.52,.025],[-38.7,10,.025],[-33.4,7.8,.025]]);
 const loop=Array.from({length:25},(_,i)=>[-41.55+2.06*Math.sin(i*Math.PI/12),18.25-2.06*Math.cos(i*Math.PI/12),.025]);
 path('east walk',-33.39,1,.02,[[-33.39,29,.02]]);
 path('garden to east',-39.49,18.25,.02,[[-37.2,18,.02],[-33.39,17.6,.02]]);
 path('garden to lab',-41.55,20.31,.02,[[-42.1,22,.02],[-46.95,25,.02],[-48.75,27.8,.02]]);
 path('garden loop',-42.18,10.52,.025,[[-42.25,14.15,.025],...loop]);
 for(const [x,y] of [[-41.55,18.25],[-40.23,6.55],[-43.95,9.24]])
   if(world.clear(x,y,.025))issues.push('west garden contact '+x);
 path('recess',-23.75,14,z(4),[[-23.75,19,z(4)],[-23.75,14,z(4)]]);
 for(const y of [14.96,16.32,17.65]){
    if(world.clear(-22.45,y,z(4)))issues.push('missing student at '+y);
 }
 const free=world.start(stops[0]);
 const initial=free.h;world.jump(free);let peak=0;
 for(let i=0;i<120;i++){
   if(i===35)world.jump(free); // A second press in mid-air must be ignored.
   world.step(free,1/120,0,0);peak=Math.max(peak,free.h-initial);
 }
 if(Math.abs(peak-1.36)>.002||!free.standing)issues.push('jump peak '+peak);
 const wall=world.start(stops[6]);for(let i=0;i<150;i++)world.step(wall,1/120,5.6,0);
 if(wall.x>=32.4||wall.x<31.5)issues.push('East wall '+wall.x);
 const walk=(p,dx,dy,N=150)=>{for(let i=0;i<N;i++)world.step(p,1/120,dx,dy)};
 for (const [tag,x,y,h,dx,dy] of [
  ['west',-23.2,8.5,z(2),1,0],['east',23.2,8.5,z(2),-1,0],
  ['west deck',-23.2,7.24,z(4),1,0],['main deck',-13,33.2,z(5),0,-1],
  ['main arch',0,30.65,z(3),0,-1],['office',-38,-1.2,z(3),0,1],
  ['lab',-51.2,12,z(3),1,0],['link',-42,31.75,z(3),0,-1],
  ['link top',-42,31.75,z(7),0,-1],['office top',-38,-1.2,z(7),0,1]
 ]){
  for(const speed of [3.15,5.6]){
   const u=world.start([tag,x,y,h,0,0]);
   const distance=()=>Math.hypot(u.x-x,u.y-y);
   const log=(what)=>issues.push(tag+' '+what+' '+speed+' '+[u.x,u.y,u.h-h].map(q=>q.toFixed(2)));
   walk(u,dx*speed,dy*speed);
   // Roof eave base rises 0.05 m above the deck.
   if(!u.standing||distance()<.7||distance()>1.02||Math.abs(u.h-h-(h===z(7) ? .05:0))>.03)log('no collision');
   world.jump(u);
   walk(u,dx*speed,dy*speed);
   const target=h===z(7) ? .723:tag==='west deck'?1.17:tag==='main deck'?1.10:1.121;
   if(!u.standing||Math.abs(u.h-h-target)>.01||Math.abs(distance()-1.2)>.03||!world.clear(u.x,u.y,u.h))log('no landing');
   const top=u.h;
   walk(u,0,0);
   if(Math.abs(u.h-top)>.005)log('not stable');
   world.jump(u);walk(u,dx*speed,dy*speed,260);
   if(distance()<2.5||u.h>=top)log('no dismount');
  }
 }
 if(world.clear(-8.2,35.5,z(1)+.90))issues.push('stair rail');
 const col=world.start(['column',-23.2,9,z(2),0,0]);
 for(let i=0;i<150;i++)world.step(col,1/120,5.6,0);
 if(col.x>=-22)issues.push('West column');

 return {count,peak,issues}
});
console.log(checks);if(checks.issues.length)process.exitCode=1;
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
