const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>console.log(e.message));p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,160)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:10000});
const assert=require('node:assert/strict');
for(const view of ['suites','rooms']){
 for(const i of [1,2,3,4,5,6]){
   await p.evaluate(([v,n])=>{cut=n;preview(v,n,true)},[view,i]);
   assert.equal(await p.locator('#labs .office').count(),6);
   assert.deepEqual(await p.evaluate(()=>[mode,cut]),[view,i]);
 }
 console.log(view,'levels 1-6 passed');
}
await p.evaluate(()=>preview('campus'));
for(let k of process.argv.slice(2)){
if(k!=='ui') console.log(k,await p.evaluate(k=>window.preview(k.match(/^f/)&&k.length==2?'plan':k,k.length===2?Number(k[1]):0,k.length==2),k));
await p.screenshot({path:'views/'+k+'.png',timeout:60000})}
}finally{await b.close()}})()
