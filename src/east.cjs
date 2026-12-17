const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1040,height:1000},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>console.log(e.stack));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve(process.argv[2]||'Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:15000});


await p.evaluate(()=>{
 preview('all');
 const camera=new T.PerspectiveCamera(26,innerWidth/innerHeight,.1,200);
 camera.position.set(16,54,56);
 camera.lookAt(19.7,9,-22);
 
 draw(camera);
});
await p.waitForTimeout(550);
await p.screenshot({path:process.argv[3]||'views/east.png'});
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
