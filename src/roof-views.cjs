const {chromium}=require(process.env.USERPROFILE+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('url'),path=require('path');
(async()=>{const b=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader'],executablePath:process.env.LOCALAPPDATA+'/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-win64/chrome-headless-shell.exe'});try{const p=await b.newPage({viewport:{width:800,height:450},deviceScaleFactor:Number(process.env.RATIO||1)});
p.on('pageerror',e=>{console.log(e.stack);process.exitCode=1});p.on('requestfailed',r=>console.log('fail',r.url()));

p.on('console',e=>console.log(e.text().slice(0,550)));await p.goto(pathToFileURL(path.resolve('Longshan.html')).href);await p.waitForFunction(()=>window.ready,undefined,{timeout:60000});


for (const [name,target,eye,fov] of [
 ['main-hip',[4,19,-32],[12,22,-22],30],
 ['lab-hip',[-35,24,-34],[-42,30,-25],39],
 ['gallery',[-39,16,-136],[-38,17,-90],38],
 ['balcony',[-83,18,-118],[-70,22,-93],35],
 ['school-hip',[-50,29,-143],[-66,35,-126],39]
]){
 await p.evaluate(args=>{views.check=args;window.preview('check')},[name,target,eye,fov]);
 await p.screenshot({path:'views/'+name+'.png'})
}
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
