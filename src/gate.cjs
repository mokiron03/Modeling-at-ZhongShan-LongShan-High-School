const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1250,height:720},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>console.log(e.stack));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:15000});



for(const [key,name] of [['gate15','gate'],['name15','name']]){
 await p.evaluate(k=>preview(k),key);await p.waitForTimeout(350);await p.screenshot({path:'views/'+name+'.png'});
}
await p.evaluate(()=>enter());
await p.selectOption('#spot',{label:'校门外 · 正面'});await p.click('#play');
await p.waitForFunction(()=>playing);
await p.waitForTimeout(480);await p.screenshot({path:'views/arrival.png'});
await p.keyboard.press('Escape');await p.waitForFunction(()=>!playing);
await p.evaluate(()=>leave());
if(!await p.evaluate(()=>objects.some(o=>o.name.endsWith('/Lattice')&&o.scale.x===1)))throw Error('gate');
console.log('gate OK')
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
