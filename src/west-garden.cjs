const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:820,height:1060},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>console.log(e.stack));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:15000});



await p.evaluate(()=>{preview('garden14'); const camera=new T.PerspectiveCamera(64,innerWidth/innerHeight,.1,200);camera.position.set(-40.83,10.2,-.45);camera.lookAt(-40.25,1.25,-15.5);draw(camera);});await p.waitForTimeout(500);await p.screenshot({path:'views/westgarden.png'});
await p.setViewportSize({width:1350,height:880});
for(const [key,name] of [['garden14','office'],['overhead14','overhead']]){await p.evaluate(key=>preview(key),key);await p.waitForTimeout(440);await p.screenshot({path:'views/'+name+'.png'})}
await p.evaluate(()=>enter());
for(const [i,name,where] of [[2,'path','西侧内院'],[1,'balcony','高三办公楼 · 3F']]){
 await p.selectOption('#spot',await p.evaluate(i=>String(stops.length-5-i),i));
 await p.click('#play');
 await p.waitForFunction(place=>playing&&document.querySelector('#place').textContent===place,where,{timeout:15000});
 await p.waitForTimeout(580);await p.screenshot({path:'views/'+name+'.png'});
 await p.keyboard.press('Escape');await p.waitForFunction(()=>!playing&&!menu.hidden);
 console.log('PASS',where);
}
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
