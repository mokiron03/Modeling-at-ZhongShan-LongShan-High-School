const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1140,height:680},deviceScaleFactor:Number(process.env.RATIO||1)});
const errors=[];p.on('pageerror',e=>errors.push(e.stack));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>{if(e.type()==='error')errors.push(e.text().slice(0,550))});await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:45000});
const assert=require('node:assert/strict');
await p.selectOption('#spot',{label:'西翼天台 · 课间'});
await p.click('#timeSwitch');
await p.waitForFunction(()=>night);
await p.screenshot({path:'views/menu.png'});
await p.click('#play');
await p.waitForFunction(()=>playing&&night);
await p.waitForTimeout(500);await p.screenshot({path:'views/terrace-walk.png'});
const data=await p.evaluate(()=>{
 const unlit=objects.filter(o=>['Lab','Link'].includes(o.userData.building));
 const roofs=objects.filter(o=>o.userData.roof);
 return {students:objects.filter(o=>o.name.includes('/Students')).length,
    floor:player.h,lab:unlit.length,roofs:roofs.length,
    leak:unlit.some(o=>zoneOf(o)!==5)||roofs.some(o=>![5,7].includes(zoneOf(o)))||
      [...unlit,...roofs].some(o=>o.material.emissive.getHex()!==0||o.material.emissiveMap!=null)}
});
console.log(data);
assert.equal(data.students,3);assert.ok(data.lab>0&&data.roofs>0&&!data.leak&&Math.abs(data.floor-11.76)<.05);
await p.keyboard.press('n');await p.waitForFunction(()=>playing&&!night);
await p.keyboard.press('Escape');await p.waitForFunction(()=>!playing&&!menu.hidden);
await p.click('#timeSwitch');await p.waitForFunction(()=>night);
await p.click('#switchMode');await p.waitForFunction(()=>flying&&playing&&night);
await p.keyboard.press('n');await p.waitForFunction(()=>!night);
assert.ok(await p.evaluate(()=>objects.every(o=>o.material===o.userData.day)));
assert.deepEqual(errors,[]);
console.log('Day/night switches and restoration OK');
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
