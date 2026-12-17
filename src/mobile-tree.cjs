const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:360,height:740},hasTouch:true,isMobile:true,deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>{console.log(e.stack);process.exitCode=1});p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:60000});


const assert=require('node:assert/strict');
const verify=async fly=>{
 for(const [width,height] of [[360,740],[390,844],[844,390],[740,360]]){
 await p.setViewportSize({width,height});await p.waitForTimeout(320);
 const result=await p.evaluate(()=>['pad','boostBtn','jumpWalk','lowerFly','pauseWalk'].map(id=>{
 const el=document.getElementById(id),b=el.getBoundingClientRect();
 return el.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))&&b.right<=innerWidth&&b.bottom<=innerHeight&&b.left>=0&&b.top>=0
 }));
 console.log(width,result);assert.deepEqual(result,[true,true,true,fly,true])
 }
};
await p.tap('#play');await verify(false);
await p.tap('#pauseWalk');await p.tap('#switchMode');await verify(true);
const bounds=await p.evaluate(()=>new T.Box3().setFromObject(roofTree));console.log(bounds);
assert(Math.abs(bounds.max.y-bounds.min.y-9)<.02);
await p.tap('#pauseWalk');await p.uncheck('#treeVisible');assert(await p.evaluate(()=>!roofTree.visible));
await p.check('#treeVisible');await p.selectOption('#spot',await p.evaluate(()=>String(flightStops.length-1)));await p.tap('#play');
await p.waitForTimeout(500);await p.screenshot({path:'views/tree.png'});
await p.keyboard.press('n');await p.waitForTimeout(600);await p.screenshot({path:'views/tree-night.png'});
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
