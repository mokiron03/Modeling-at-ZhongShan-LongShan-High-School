#!/usr/bin/env python3
"""Prepare the Android viewer assets from the upstream single-file viewer.

- keeps the upstream viewer, CSS and UI untouched
- removes the inline base64 GLB and fetches Longshan.glb instead
  (smaller asset, lower memory use and faster start on a phone)
- adds a loading screen and wraps the entry script in an async function
- copies the model and the Three.js license next to the generated HTML

Run from anywhere:
    python3 android/tools/make_html.py
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # <repo>/android
REPO = ROOT.parent                                  # <repo>
ASSETS = ROOT / "app" / "src" / "main" / "assets"

source = REPO / "Longshan.html"
if not source.is_file():
    raise SystemExit("Longshan.html not found at " + str(source))

src = source.read_text("utf-8")

start_marker = 'const raw=Uint8Array.from(atob("'
mid_marker = '"),c=>c.charCodeAt(0)), marks='
try:
    start = src.index(start_marker)
    mid = src.index(mid_marker, start)
except ValueError as exc:
    raise SystemExit("Longshan.html no longer has the expected data block. "
                     "Update android/tools/make_html.py for the new viewer.") from exc

rest = src[mid + len(mid_marker):]   # begins with the upstream labels data

prefix = """(async()=>{
const loadMask=document.getElementById('loadMask');
let raw;
try{
 const response=await fetch('Longshan.glb',{cache:'no-store'});
 if(!response.ok)throw new Error('HTTP '+response.status);
 raw=new Uint8Array(await response.arrayBuffer());
}catch(error){
 console.error(error);
 if(loadMask){
  loadMask.classList.add('error');
  document.getElementById('loadText').textContent='校园模型加载失败';
  document.getElementById('loadSub').textContent='请确认应用完整，然后重试';
  document.getElementById('retryBtn').style.display='inline-block';
 }
 return;
}
const marks="""

out = src[:start] + prefix + rest

body_markup = """
<div id="loadMask" role="status" aria-live="polite">
 <div class="ring" aria-hidden="true"></div>
 <div id="loadText">正在加载龙山中学三维校园…</div>
 <div id="loadSub">首次打开需要几秒钟</div>
 <button id="retryBtn" type="button" onclick="location.reload()">重新加载</button>
</div>"""
if out.count("<body>") != 1:
    raise SystemExit("Longshan.html: expected exactly one <body> tag")
out = out.replace("<body>", "<body>" + body_markup, 1)

css = """
#loadMask{position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:24px;background:#e5ecee;color:#183e41;text-align:center;font:600 16px/1.5 "Microsoft YaHei",system-ui,sans-serif;transition:opacity .35s ease}
#loadMask.hide{opacity:0;pointer-events:none}
#loadMask .ring{width:42px;height:42px;border:4px solid #b9cfcb;border-top-color:#124e4c;border-radius:50%;animation:lsSpin .9s linear infinite}
#loadMask.error .ring{display:none}
#loadMask #loadSub{font:400 13px/1.5 system-ui,sans-serif;color:#5b7776}
#loadMask #retryBtn{display:none;border:0;border-radius:12px;background:#124e4c;color:#fff;padding:10px 22px;font:600 14px/1.5 system-ui,sans-serif;cursor:pointer}
@keyframes lsSpin{to{transform:rotate(360deg)}}
@media(prefers-reduced-motion:reduce){#loadMask .ring{animation:none}}
"""
if out.count("</style>") < 1:
    raise SystemExit("Longshan.html: no <style> block found")
out = out.replace("</style>", css + "</style>", 1)

old_ready = "Promise.all(imagesReady).then(()=>{if(walkActive)updateView();else render();window.ready=true});"
new_ready = ("Promise.all(imagesReady).then(()=>{if(walkActive)updateView();else render();window.ready=true;"
             "if(loadMask){loadMask.classList.add('hide');setTimeout(()=>loadMask.remove(),450)}});")
if out.count(old_ready) != 1:
    raise SystemExit("Longshan.html: ready handler not found (viewer changed?)")
out = out.replace(old_ready, new_ready, 1)

# Links should open in the system browser; target=_blank is swallowed by WebView.
out = out.replace(' target="_blank"', '')

# Close the async wrapper right before the final script end.
close_at = out.rindex("</script>")
out = out[:close_at] + "\n})();\n" + out[close_at:]

ASSETS.mkdir(parents=True, exist_ok=True)
(ASSETS / "Longshan.html").write_text(out, "utf-8")
shutil.copyfile(REPO / "Longshan.glb", ASSETS / "Longshan.glb")

third_party_license = REPO / "src" / "package" / "LICENSE"
if third_party_license.is_file():
    shutil.copyfile(third_party_license, ASSETS / "THIRD-PARTY-three.js-LICENSE.txt")

print("assets:", ASSETS)
print("  Longshan.html", len(out.encode("utf-8")), "bytes")
print("  Longshan.glb ", (ASSETS / "Longshan.glb").stat().st_size, "bytes")
