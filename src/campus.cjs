const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:1140,height:680},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>{console.log(e.stack);process.exitCode=1});p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:60000});





async function snap(key,name){
 await p.evaluate(k=>preview(k),key);await p.waitForTimeout(350);await p.screenshot({path:'views/'+name+'.png'});
}
console.log('scene',await p.evaluate(()=>[objects.length,tri,stops.length]));
for(const key of process.argv.slice(2)){
 if(key==='night'){await p.keyboard.press('n');continue}
 await snap(key, key+(await p.evaluate(()=>night)?'-night':''));
}
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
