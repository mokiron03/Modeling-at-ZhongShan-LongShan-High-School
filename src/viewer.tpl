<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>龙山中学 · 全校漫游 V20</title>
<style>
*{box-sizing:border-box}body{margin:0;overflow:hidden;color:#183e41;background:#e5ecee;font:14px/1.5 "Microsoft YaHei",sans-serif}
html,body{width:100%;height:100%;overflow:hidden;overscroll-behavior:none}
canvas{position:fixed;width:100%!important;height:100%!important;inset:0;touch-action:none}
button{white-space:nowrap;border:0;font:inherit;color:inherit;background:transparent;padding:9px 9px;border-radius:10px;cursor:pointer}button:hover{background:#dcebe7}button.on{background:#124e4c;color:white}
#labs{position:absolute;inset:0;pointer-events:none;overflow:hidden}#labs span{position:absolute;transform:translate(-50%,-50%);padding:2px 6px;border-radius:5px;white-space:nowrap;background:#153e40e8;color:white;font-size:clamp(10px,1vw,15px);border:1px solid #ffffff99}#labs .stair{background:#92491c;padding:2px 4px}#labs .wc{background:#305579;padding:1px 2px;font-size:12px}#labs .roof{background:#916f29}#labs .hall{color:#174851;background:#e4f2f4d9;font-weight:600}#labs .office{background:#155856de;padding:3px 6px;font-size:clamp(9px,1.1vw,15px)}#info:not(:empty){background:#ffffffda;border-radius:8px;padding:4px 9px}
#labs.aerial span{padding:4px 9px;font-size:clamp(11px,1.35vw,22px);font-weight:600;box-shadow:0 2px 7px #1a292737}
/*WALK_CSS*/
</style></head><body>
<!--WALK_UI-->
<div id="labs"></div>
<script>/*THREE*/</script>
<script>
const raw=Uint8Array.from(atob("GLB_DATA"),c=>c.charCodeAt(0)), marks=LABELS_DATA;
const T=THREE, $=k=>document.querySelector(k),scene=new T.Scene();
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
document.body.prepend(renderer.domElement);renderer.setPixelRatio(Math.min(devicePixelRatio,2,2880/innerWidth));
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
scene.background=new T.Color('#e2ebee');
const sun=new T.DirectionalLight(0xfff6eb,2.48);sun.position.set(100,189,73);sun.target.position.set(-23,4,-88);scene.add(sun,sun.target);
sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);Object.assign(sun.shadow.camera,{left:-163,right:163,top:144,bottom:-144,near:65,far:520});sun.shadow.normalBias=.067;sun.shadow.bias=-.00023;
const hemi=new T.HemisphereLight(0xf3f7ff,0xe0d8cf,1.40);scene.add(hemi);
const fill=new T.DirectionalLight(0xd1e5f8,.39);fill.position.set(-65,45,-49);scene.add(fill);
const ground=new T.Mesh(new T.PlaneGeometry(1600,1600),new T.MeshStandardMaterial({color:0xd3dfe6}));ground.rotation.x=-Math.PI/2;ground.position.y=-.59;ground.receiveShadow=true;scene.add(ground);
const len=new DataView(raw.buffer).getUint32(12,true),g=JSON.parse(new TextDecoder().decode(raw.subarray(20,20+len))),off=28+len;
function acc(i){let a=g.accessors[i],v=g.bufferViews[a.bufferView],typ={5126:Float32Array,5123:Uint16Array,5125:Uint32Array,5121:Uint8Array}[a.componentType],n={VEC2:2,VEC3:3,SCALAR:1}[a.type];return new T.BufferAttribute(new typ(raw.buffer,off+(v.byteOffset||0)+(a.byteOffset||0),a.count*n),n)}
const imagesReady=[];
function loadEmbedded(id){
 const img=g.images[g.textures[id].source],v=g.bufferViews[img.bufferView],start=off+(v.byteOffset||0);
 const url=URL.createObjectURL(new Blob([raw.subarray(start,start+v.byteLength)],{type:img.mimeType}));
 const texture=new T.Texture();
 const image=new Image();
 imagesReady.push(new Promise((done,fail)=>{
   image.onload=()=>{texture.image=image;texture.needsUpdate=true;URL.revokeObjectURL(url);done()};
   image.onerror=fail;image.src=url;
 }));
 texture.colorSpace=T.SRGBColorSpace;texture.flipY=false;texture.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());return texture
}
const mats=g.materials.map(m=>{
 const a=m.pbrMetallicRoughness,glass=m.alphaMode==='BLEND',tile=m.extras?.tileSize,metal=m.name==='chrome';
 const mat=new T.MeshStandardMaterial({
   color:new T.Color().fromArray(a.baseColorFactor),roughness:a.roughnessFactor,
   metalness:a.metallicFactor,side:glass?T.FrontSide:T.DoubleSide,
   emissive:new T.Color().fromArray(m.emissiveFactor||[0,0,0]),
   opacity:a.baseColorFactor[3],transparent:glass,depthWrite:!glass
 });
 mat.name=m.name;mat.userData.tiled=!!tile;
 if(m.extras?.campus){
    mat.vertexColors=true;
    if(a.baseColorTexture){
        mat.map=loadEmbedded(a.baseColorTexture.index);
        if(m.alphaMode==='MASK')mat.alphaTest=m.alphaCutoff;
        else if(m.name==='Silk'||m.name==='NationalFlag'){mat.emissiveMap=mat.map;mat.emissive.setRGB(.23,.23,.23)}
    }
 }
 if(m.name.startsWith('Room_')){
    mat.emissiveMap=mat.map;
    mat.emissive.setScalar(m.name==='Room_多媒体'?.74:.14);
 }
 if(m.name==='SportsLED'){mat.emissiveMap=mat.map;mat.emissive.setScalar(1.65)}
 if(m.name==='RoomLight')mat.emissive.setRGB(.89,.88,.82);
 if(tile||glass||metal){
   mat.customProgramCacheKey=()=>m.name;
   mat.onBeforeCompile=shader=>{
     if(tile){
       shader.uniforms.tileSize={value:new T.Vector2(...tile)};
       shader.vertexShader='varying vec3 campusPos;\n'+shader.vertexShader.replace('#include <begin_vertex>',
         '#include <begin_vertex>\n campusPos=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;');
       shader.fragmentShader='varying vec3 campusPos;uniform vec2 tileSize;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
        #include <color_fragment>
        vec3 norm=abs(normalize(cross(dFdx(campusPos),dFdy(campusPos))));
        vec2 tiled=norm.y>.5?campusPos.xz:vec2(norm.x>.5?campusPos.z:campusPos.x,campusPos.y-.96);
        vec2 uvTile=tiled/tileSize;
        vec2 aa=max(vec2(.0001),fwidth(uvTile));
        vec2 edge=abs(fract(uvTile+.5)-.5);
        vec2 grout=vec2(.00175)/tileSize;
        vec2 joints=(1.-smoothstep(grout-aa*.5,grout+aa*.5,edge))*min(vec2(1.),2.*grout/aa);
        float line=max(joints.x,joints.y);
        float tone=fract(sin(dot(mod(floor(uvTile),256.),vec2(12.9898,78.233)))*43758.5453);
        if(norm.y>.5 && cameraPosition.y<campusPos.y)line=0.;
        diffuseColor.rgb*=mix(1.,.38,line)*(1.-.038*tone);
        `);
       if(m.name==='hall')shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
         // Approximate the reflection of the repeating ceiling lights in wing tiles.
         if(norm.y>.5 && cameraPosition.y>campusPos.y && abs(abs(campusPos.x)-23.24)<1.24 && campusPos.z< -4.4 && campusPos.z> -32.){
           vec3 ray=campusPos-cameraPosition;
           vec2 lamp=campusPos.xz+ray.xz*(3.321/max(-ray.y,.01));
           float centre=sign(campusPos.x)*23.24;
           float first=centre>0.?-30.85:-5.55;
           float dz=lamp.y-first;
           float y=abs(dz-4.6*clamp(floor(dz/4.6+.5),centre>0.?0.:-5.,centre>0.?5.:0.));
           float x=abs(lamp.x-centre);
           float softness=.18+.05*length(ray.xz);
           float shine=exp(-pow(x/softness,2.)-pow(y/(1.4*softness+.35),2.));
           float glow=exp(-pow(abs(campusPos.x-centre)*1.45,2.));
           outgoingLight+=vec3(1.,.99,.94)*(.028*glow+.14*shine)*(1.-line);
         }
         #include <opaque_fragment>`);
     }else{
       shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
        vec3 envDir=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
        float envY=envDir.y;
        vec3 skyTint=mix(vec3(.24,.20,.14),vec3(.67,.82,.92),smoothstep(-.1,.18,envY));
        `+(glass?`
        float rim=pow(1.-clamp(dot(normalize(vViewPosition),normal),0.,1.),3.);
        outgoingLight=mix(outgoingLight,skyTint,.58);
        diffuseColor.a+=.34*rim;
        `:`
        float glint=.65*exp(-pow(abs(envY-.32)*10.,2.))+.32*exp(-pow(abs(envY+.5)*16.,2.));
        outgoingLight+=.64*skyTint+glint;
        `)+ '\n#include <opaque_fragment>');
     }
   };
 }
 return mat
});
const geom=g.meshes.map(m=>{let p=m.primitives[0],q=new T.BufferGeometry();q.setAttribute('position',acc(p.attributes.POSITION));q.setAttribute('normal',acc(p.attributes.NORMAL));if(p.attributes.COLOR_0!=null)q.setAttribute('color',acc(p.attributes.COLOR_0));if(p.attributes.TEXCOORD_0!=null)q.setAttribute('uv',acc(p.attributes.TEXCOORD_0));q.setIndex(acc(p.indices));return [q,mats[p.material]]});
const batches=new Map(),objects=[];
function visit(id,path,p){const n=g.nodes[id];let a=new T.Matrix4();if(n.matrix)a.fromArray(n.matrix);else a.compose(new T.Vector3().fromArray(n.translation||[0,0,0]),new T.Quaternion().fromArray(n.rotation||[0,0,0,1]),new T.Vector3().fromArray(n.scale||[1,1,1]));a.premultiply(p);
 if(n.mesh!==undefined){const mesh=g.meshes[n.mesh].extras?.prototype??n.mesh;const key=path+'/'+mesh;if(!batches.has(key))batches.set(key,{mesh,path,trans:[]});batches.get(key).trans.push(a)}
 for(const j of n.children||[])visit(j,path+'/'+n.name,a)}
g.scenes[0].nodes.forEach(id=>visit(id,'',new T.Matrix4()));
let tri=0;
for(const {mesh,path,trans} of batches.values()){const o=new T.InstancedMesh(...geom[mesh],trans.length);trans.forEach((a,i)=>o.setMatrixAt(i,a));o.castShadow=o.receiveShadow=!o.material.transparent;o.name=path;const f=path.match(/\/(F|Roof)(\d+)/);o.userData={floor:f?+f[2]:1,roof:f&&f[1]=='Roof',building:path.split('/')[1]};scene.add(o);objects.push(o);tri+=trans.length*geom[mesh][0].index.count/3}
console.log('GLB:',g.nodes.length,'nodes',tri,'triangles',objects.length,'batches');
// Depth-based contact shading. Only render a still frame after a camera change.
const rt=new T.WebGLRenderTarget(16,16,{samples:4});
rt.depthTexture=new T.DepthTexture(16,16,T.UnsignedIntType);
const screen=new T.Scene(),scam=new T.OrthographicCamera(-1,1,1,-1,0,1);
const aoMat=new T.ShaderMaterial({uniforms:{tex:{value:rt.texture},depthTex:{value:rt.depthTexture},inv:{value:new T.Matrix4()},scale:{value:1},pixel:{value:new T.Vector2()},isPlan:{value:0}},
vertexShader:'varying vec2 coord;void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}',
fragmentShader:`varying vec2 coord;
uniform sampler2D tex,depthTex;uniform mat4 inv; uniform float scale,isPlan;uniform vec2 pixel;
vec3 positionAt(vec2 q){vec4 p=inv*vec4(2.*q-1.,2.*texture2D(depthTex,q).x-1.,1.);return p.xyz/p.w;}
void main(){
 vec3 rgb=texture2D(tex,coord).rgb;
 vec3 p=positionAt(coord);
 if(-p.z<240.){
 vec3 ex=vec3(pixel.x,0.,0.),ey=vec3(0.,pixel.y,0.);
 vec3 a=positionAt(coord+ex.xy)-p,b=p-positionAt(coord-ex.xy);
 vec3 c=positionAt(coord+ey.xy)-p,d=p-positionAt(coord-ey.xy);
 vec3 n=normalize(cross(length(a)<length(b)?a:b,length(c)<length(d)?c:d));
 float radius=min(155.,scale*2.5/mix(-p.z,1.,isPlan));
 float oc=0.;
 float phi=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005838))))*6.283;
 vec2 dir=vec2(sin(phi),cos(phi));
 for(int k=0;k<32;k++){
 float u=(float(k)+.55)/32.;
 vec2 uv=coord+dir*pixel*(1.+u*u*radius);
 vec3 v=positionAt(uv)-p;float l=max(.002,length(v));
 oc+=max(0.,dot(v,n)/l-.095-.012/l)*max(0.,1.-l/3.8);
 dir=mat2(-.737369,.67549,-.67549,-.737369)*dir;
 }
 rgb*=max(.32,1.-oc*.084);
 }
 gl_FragColor=vec4(rgb,1.);
 #include <colorspace_fragment>
}`});
screen.add(new T.Mesh(new T.PlaneGeometry(2,2),aoMat));
function draw(camera){
 if(!renderer.capabilities.isWebGL2){renderer.render(scene,camera);return}
 const size=renderer.getDrawingBufferSize(new T.Vector2());rt.setSize(size.x,size.y);
 aoMat.uniforms.pixel.value.set(1/size.x,1/size.y);aoMat.uniforms.inv.value.copy(camera.projectionMatrixInverse);
 aoMat.uniforms.scale.value=camera.projectionMatrix.elements[5]*size.y*.5;aoMat.uniforms.isPlan.value=camera.isPerspectiveCamera?0:1;
 renderer.setRenderTarget(rt);renderer.render(scene,camera);renderer.setRenderTarget(null);renderer.render(screen,scam)
}

const campusMarks=[['教学综合楼',-39,162,30],['体育馆',2,165,17],['图书馆',30,145,10],['饭堂',-84,103,10],['西侧楼群',-88,69,23],['聚龙亭',46,57,8.6],['龍山人',38,57,3],['操场',-9,95,1],['主楼',0,38,20],['书院',0,-3,8],['实验楼',-58,19,23],['西北楼群',-86,152,26]];
const views={
 campus:['全校鸟瞰',[-23,5,-74],[135,174,148],40],
 overhead:['校园俯视',[-23,0,-88],[-23,320,-87.99],48],
 field:['操场',[-10,2,-104],[0,42,-35],56],
 teach:['教学综合楼',[-38,13,-148],[-13,23,-83],41],
 atrium:['天井',[-38,12.4,-170],[-43.5,1.7,-154.2],71],
 gymfront:['体育馆正门',[2,6.1,-141],[2,3.3,-116.6],39],
 passage:['操场通道',[-25.26,2.34,-43],[-25.26,2.54,-32.43],58],
 rear19:['主楼后出口',[-25.26,2.46,-43.4],[-23.6,3.35,-52.4],43],
 open19:['综合楼架空层',[-39,4.36,-154],[-39,1.9,-128],50],
 gym:['体育馆全景', [12.1,7.55,-140],[-7,11.6,-87],37],
 canteen:['西侧饭堂',[-82,4,-102],[-44,23,-102],44],
 dorm:['西侧楼群',[-83,9,-100],[49,84,-45],44],
 park:['聚龙亭',[43,4.04,-57],[43.1,3.7,-40],35],
 rock:['龍山人',[38.38,1.24,-57],[36.7,1.76,-51.8],34],
 back18:['操场望主楼',[-9,8,-39],[-15,34,-103],40],
 recess17:['天台课间',[-22.25,12.76,-16.32],[-17.5,13.38,-14.15],31],
 eastward17:['天台望东翼',[-22.1,12.79,-16.26],[-26.89,13.46,-17.05],36],
 evening17:['院子全景',[0,8.45,-18.2],[1.8,18.5,20],48],
 lesson16:['西翼二楼教室',[-28.445,5.88,-20.57],[-28.445,6.30,-14.13],65],
 front16:['讲台与倒计时',[-28.445,6.31,-22.55],[-28.445,6.19,-18.38],60],
 back16:['毕业留言板',[-28.445,6.18,-13.89],[-28.445,6.37,-22.03],55],
 books16:['桌上书卷',[-29.57,5.39,-17.49],[-28.5,6.025,-16.64],49],
 gate15:['校门全景',[0,6.65,18],[-.8,11.7,69],28],
 name15:['校牌',[-12.53,1.46,22.69],[-10.02,1.62,28.8],36],
 garden14:['办公楼看西院',[-40.25,1.25,-15.5],[-40.83,10.2,-.45],54],
 overhead14:['西院俯瞰',[-41.25,.2,-15.2],[-41.25,32,-13.2],54],
 base13:['树池花坛',[0,1.6,-11.6],[0,10.4,1],52],
 courtyard13:['庭院俯瞰',[0,5.4,-18],[0,34,36],40],
 statue13:['院中雕像',[0,2.48,-10],[0,1.84,-3.75],45],
 west13:['西翼横幅',[-22,6.8,-16.5],[3,8,-16.5],39],
 suites:['办公室平面',[-37,8,5],[-37,104,5.004],0],
 rooms:['办公室剖视',[-35,8,5],[-35,35,-14],45],
 north:['办公楼内侧',[-38,11,0],[-41,14,-26],60],
 labcourt:['实验楼外廊',[-48,13,-23],[-30,27,-5],57],
 corner:['连廊转角',[-47,12,-29],[-36,15,-12],57],
 academy:['书院两侧',[0,3.1,4.5],[0,55,42],32],
 oblique:['书院斜俯视',[3.5,3,1.6],[39,34.5,32],39],
 eastgate:['书院东廊',[18.7,3.48,.85],[28.8,17.6,18.1],36],
 westgate:['书院西廊',[-19.6,3.25,-.26],[-10,10.6,-11],43],
 returngate:['院内回望',[0,3.4,2.3],[0,11,-25.4],67],
 terrace:['西翼天台',[-42.8,17.7,-15],[-30,62,52],32],
 office:['办公楼转角',[-46,15.6,1],[-70,49,36],47],
 joint:['西翼接主楼',[-30,14,-31],[1,37,-8],39],
 junction:['西侧楼梯',[-30,16.35,-32],[-29,28,0],43],
 side13:['主楼双梯',[0,10,-36],[0,36,-25],43],
 inside:['五楼内梯',[0,15,-36],[0,37,-27],42],
 all:['原教学区',[-12,6,-15],[25,66,113],35],
 front:['正面航拍',[-11,6,-14],[-11,47,111],35],
 high:['楼群俯视',[-14,5,-15],[-58,90,78],44],
 court:['院内主楼',[0,7.5,-32],[0,3.2,-1],62],
 west:['西翼与实验楼',[-22,9,-19],[42,44,21],40],
 eastjoin:['东翼接主楼',[19.7,9,-22],[16,54,56],26],
 east:['东翼',[22,6,-14],[-15,25,9],42],
 gate:['书院正面',[0,5.65,6.5],[1,11.6,43],39],
 rear:['主楼背面',[-14,8,-39],[-29,22,-123],41],
 deck:['主楼天台',[0,13,-36],[6,53,-2],49],
 plan:['平面',[-14,3,-15],[-14,120,-14.996],0]};
let cam,mid=new T.Vector3(),dist,theta,phi,vf,mode,cut=0,showNames=false,span=131;
const rad=Math.PI/180;
// Static camera bookmarks remain available for generating reference images.
function preset(key){mode=key;
 let [title,tar,eye,fov]=views[key];mid.fromArray(tar);const s=new T.Spherical().setFromVector3(new T.Vector3().fromArray(eye).sub(mid));dist=s.radius;theta=s.theta;phi=s.phi;vf=fov;
if(!fov){span=key==='suites'?40:131;cam=new T.OrthographicCamera(-60,60,40,-40,.05,900)}
else cam=new T.PerspectiveCamera(fov,1,key.endsWith('16')?.045:.38,900);
if(key==='suites'||key==='rooms'){showNames=true;cut=cut&&cut<=6?cut:3;if(key==='rooms'){mid.y=.96+(cut-1)*3.60;}}else if(key==='side13'){showNames=true;cut=3}else if(key==='inside'){showNames=true;cut=5}else if(key!='plan'){showNames=key==='terrace';cut=0}else{if(!cut)cut=1;showNames=true}
resize();levels()}
function resize(){const r=innerWidth/innerHeight;renderer.setSize(innerWidth,innerHeight);if(vf){cam.aspect=r;cam.fov=2/rad*Math.atan(Math.tan(vf*rad/2)*Math.max(1,1.63/r))}else{const w=span*Math.max(1,r/1.60);cam.left=-w/2;cam.right=w/2;cam.top=w/2/r;cam.bottom=-cam.top}cam.updateProjectionMatrix();render()}
const labs=$('#labs');
function levels(){
 lighting();
 for(let o of objects){const a=o.userData;o.visible=!(mode==='west13'&&a.building==='CourtGarden')&&(!cut||a.floor<=cut)&&!(mode==="suites"&&a.floor===cut&&a.building==="OfficeLintel")}
 renderer.shadowMap.needsUpdate=true;
 render()}
function render(){
 cam.position.setFromSpherical(new T.Spherical(dist,phi,theta)).add(mid);cam.lookAt(mid);cam.updateMatrixWorld();
 if(sky.visible)sky.position.copy(cam.position);
 draw(cam);
 labs.replaceChildren();labs.classList.toggle('aerial',mode==='terrace');
 const wide=['campus','overhead','field','dorm','back18','teach','gym','canteen','park','rock'].includes(mode);
 if(showNames&&wide)for(const [text,x,y,z] of campusMarks){
    const p=new T.Vector3(x,z,-y).project(cam);if(Math.abs(p.z)>1)continue;
    const tag=document.createElement('span');tag.textContent=text;tag.style.left=(1+p.x)*50+'%';tag.style.top=(1-p.y)*50+'%';labs.append(tag)
 }
 if(showNames&&!wide)for(let [text,x,y,n,kind] of marks){if(kind==='hall'){if(mode!=='suites')continue}
 else if(kind==='office'){
 if(mode!=='suites'&&mode!=='rooms')continue;
 text='办公室 '+text.slice(1);
}else if(mode==='suites'||mode==='rooms')continue;
 if(mode==='terrace'&&!cut){
 if(!['实验楼','连接段','西翼四楼天台','高三办公楼'].includes(text))continue;
 if(text==='高三办公楼')y=-5;
 if(text==='西翼四楼天台')y=22;
 if(text==='连接段'&&n===1){x=-30.51;y=32;text='主楼与实验楼相接处 · 梯1'}
 }
 if((mode==='inside'||mode==='side13')&&(kind!=='stair'&&kind!=='room'||text==='梯1'))continue;if(!cut&&kind!=='block'&&!(kind==='roof'&&n<6))continue;if(cut&&n!==cut)continue;if(!cut&&kind==='block'&&n!==1)continue;
 if(mode==='terrace'&&!cut&&text==='高三办公楼')text='高三办公楼 · 六层';
 if(mode==='terrace'&&!cut&&text==='实验楼')text='实验楼 · 六层';
 const p=new T.Vector3(x,(!cut?({'实验楼 · 六层':23,'高三办公楼 · 六层':23,'实验楼':23,'高三办公楼':23,'连接段':23,'主楼与实验楼相接处 · 梯1':18,'书院西廊':4.9,'书院东廊':4.9,'龙山书院':8}[text]||(.96+3.6*(n-1)+.24)):.96+(n-1)*3.6+1.1),-y).project(cam);if(p.z>1||p.z<-1)continue;
 const e=document.createElement('span');e.textContent=text;e.className=kind;e.style.left=(p.x+1)*50+'%';e.style.top='calc('+((1-p.y)*50)+'% + '+(kind==='wc'?(text==='男厕'?-14:14):kind==='stair'&&mode==='plan'&&(text==='梯1'||text==='梯5'||text==='梯6')?16:0)+'px)';labs.append(e)}
}
const cv=renderer.domElement;
cv.oncontextmenu=e=>e.preventDefault();
window.preview=(key,n=0,names=false)=>{if(walkActive)leave();document.body.classList.add('noui');preset(key);if(!['side13','inside','terrace','rooms','suites'].includes(key)){cut=n;showNames=names;}levels();return tri};
/*LIGHTING_JS*/
/*TREE_JS*/
/*WALK_JS*/
Promise.all(imagesReady).then(()=>{if(walkActive)updateView();else render();window.ready=true});
</script></body></html>
