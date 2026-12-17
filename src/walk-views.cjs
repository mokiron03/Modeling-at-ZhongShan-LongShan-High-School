const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>console.log(e.stack));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,160)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:15000});
const snap=async name=>{await p.waitForTimeout(470);await p.screenshot({path:'views/'+name+'.png'})};
await snap('start');await p.click('#play');await snap('courtyard');
console.log(await p.evaluate(()=>[playing,locked,player.yaw]));
await p.mouse.move(530,390);await p.mouse.move(600,410);await p.waitForTimeout(210);
console.log(await p.evaluate(()=>[player.yaw,player.pitch]));
await p.keyboard.press('Escape');await snap('paused');
console.log(await p.evaluate(()=>[playing,locked,player.yaw]));
await p.click('#play',{timeout:2000});await p.waitForTimeout(290);console.log(await p.evaluate(()=>[playing,locked,player.yaw]));
await p.keyboard.press('Escape');await p.click('#switchMode',{timeout:5000});await snap('flight') }finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
