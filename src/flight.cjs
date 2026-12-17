const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1024,height:640},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>{console.log(e.stack);process.exitCode=1});p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:60000});

const assert=require('node:assert/strict');
p.setDefaultTimeout(16000);
const state=()=>p.evaluate(()=>({...player,flying,playing,locked}));
async function snap(key){await p.waitForTimeout(490);await p.screenshot({path:'views/'+key+'.png'})}
await snap('menu');
assert.equal(await p.getByText('建筑总览').count(),0);
await p.click('#switchMode');await p.waitForFunction(()=>flying&&playing&&locked);
await snap('flight');
assert.match(await p.locator('.guide').innerText(),/Shift\s*下降/);
const start=await state();
await p.keyboard.down('Control');
assert(await p.locator('#ctrlTip').isVisible());
await p.waitForTimeout(250);
assert.equal((await state()).eye,start.eye);
await p.keyboard.up('Control');
assert(!await p.locator('#ctrlTip').isVisible());
await p.keyboard.down('e');
assert(await p.evaluate(()=>keys.has('KeyE')));
await p.keyboard.down('w');
await p.keyboard.down('Shift');
await p.waitForFunction(({y,eye})=>player.y>y+.25&&player.eye<eye-.25,start);
await p.keyboard.up('Shift');
await p.keyboard.up('w');
await p.keyboard.up('e');
assert(!await p.locator('#ctrlTip').isVisible());
console.log('OK W+Shift forward descent');
for(const [key,axis,sign] of [['Space','eye',1],['Shift','eye',-1],['ShiftRight','eye',-1],['w','y',1],['s','y',-1],['a','x',-1],['d','x',1]]){
 const prev=await state();
 await p.keyboard.down(key);
 await p.waitForFunction(([axis,value,sign])=>(player[axis]-value)*sign>.25,[axis,prev[axis],sign]);
 await p.keyboard.up(key);
 assert(!await p.locator('#ctrlTip').isVisible());
 if(axis!=='eye')assert.equal((await state()).eye,prev.eye);
 console.log('OK',key);
}
const settled=await state();await p.waitForTimeout(300);assert.deepEqual(await state(),settled);
await p.evaluate(()=>document.dispatchEvent(new MouseEvent('mousemove',{movementX:35,movementY:28})));
let now=await state();assert(now.yaw>settled.yaw&&now.pitch<settled.pitch);
await p.keyboard.press('h');assert(!await p.locator('#walkUI').isVisible());
await p.keyboard.press('r');await p.waitForFunction(()=>lastStop===0&&!dirty);
await snap('sky');
await p.keyboard.press('Escape');await p.waitForFunction(()=>!playing&&!menu.hidden&&!document.pointerLockElement);
await snap('flight-pause');
let pause=await state();
await p.click('#play');await p.waitForFunction(()=>playing&&locked);
assert.deepEqual(await state(),{...pause,playing:true,locked:true});
await p.keyboard.press('h');assert(await p.locator('#walkUI').isVisible());
await p.keyboard.press('n');await p.waitForFunction(()=>night);
await p.keyboard.press('2');await p.waitForFunction(()=>lastStop===1&&player.eye===320);
await p.keyboard.press('3');await p.waitForFunction(()=>lastStop===2&&player.eye===42);
await snap('flight-night');
await p.keyboard.press('Escape');await p.waitForFunction(()=>!playing&&!menu.hidden);
const gym=await p.evaluate(()=>flightStops.findIndex(([title])=>title==='体育馆正门'));
assert(gym>=0);await p.selectOption('#spot',String(gym));await p.click('#play');await p.waitForFunction(()=>playing&&locked&&player.eye===3.3);
await p.keyboard.press('n');
await p.keyboard.press('f');await p.waitForFunction(()=>!flying&&playing);
await p.keyboard.press('f');await p.waitForFunction(()=>flying&&playing&&player.eye===3.3);
console.log('PASS: flight, hover, pointer, H, reset, pause, resume, night, bookmarks, F');
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
