const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1360,height:810},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>console.log(e.stack));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:15000});




for(const [key,name] of [['lesson16','classroom'],['front16','front'],['back16','back'],['books16','books']]){
 await p.evaluate(k=>preview(k),key);await p.waitForTimeout(380);await p.screenshot({path:'views/'+name+'.png'});
}
await p.evaluate(()=>{preview('front16');const c=new T.PerspectiveCamera(66,innerWidth/innerHeight,.045,150);c.position.set(-25.12,6.47,-20.65);c.lookAt(-28.46,5.61,-21.24);draw(c)});
await p.waitForTimeout(380);await p.screenshot({path:'views/lectern.png'});
await p.evaluate(()=>enter());
await p.selectOption('#spot',{label:'西翼二楼 · 中间教室'});await p.click('#play');
await p.waitForFunction(()=>playing);
await p.waitForTimeout(480);await p.screenshot({path:'views/inside.png'});
await p.keyboard.down('w');await p.waitForFunction(()=>player.y>19.4);await p.keyboard.up('w');
await p.keyboard.press('Escape');await p.waitForFunction(()=>!playing);
console.log('PASS middle aisle');
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
