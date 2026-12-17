const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1440,height:960},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>console.log(e.stack));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:15000});

for (const [name,x,y,yaw,pitch] of [
 ['corridor',23.22,5.65,2,-3],
 ['windows',22.43,10,-0+118,2],
 ['interior',28.6,8.6,-90,0]
]){
 await p.evaluate(({x,y,yaw,pitch})=>{
   document.querySelector('#menu').hidden=true;
   document.querySelector('#walkUI').style.display='none';
   started=true;fitWalk();player=world.start(['snap',x,y,4.56,yaw,pitch]);updateView();
 },{x,y,yaw,pitch});
 await p.waitForTimeout(680);
 await p.screenshot({path:'views/'+name+'.png'});
}
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
