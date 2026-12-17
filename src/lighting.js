// Night materials are cached by building use so a shared diffuser never lights the lab.
// All coordinates here are in the modeller's east, north, up frame.
let night=false;
const darkCache=new Map();
function zoneOf(o){
 const {building:b,roof,floor}=o.userData;
 if(b==='Lab'||b==='Link')return 5;
 if(roof||o.name.includes('/Roof'))return 7;
 if(b==='Teaching'||b==='Dining'||b==='Memorial')return 8;
 if(b.startsWith('Residence'))return 9;
 if(b==='WestClassroom')return 6;
 if(b==='West'||b==='East')return floor<=3?1:7;
 if(b==='Main')return floor<=5?2:7;
 if(b==='Office'||b==='OfficeLintel')return floor<=6?3:7;
 return 0;
}
const lightField=`
 uniform float zone;
 uniform float lampKind;
 varying vec3 nightPos;
 float nearLamp(float dx,float dz){
    return 1./(1.+dx*dx+dz*dz);
 }
 vec3 nightScene(vec3 albedo,vec3 N,vec3 ambient){
   vec3 p=vec3(nightPos.x,-nightPos.z,nightPos.y);
   float x=p.x, y=p.y, z=p.z;
   float ax=abs(x);
   float height=mod(z-.942,3.60);
   float level=floor((z-.942)/3.60);
   vec3 rgb=ambient;
   // Indirect contribution estimated from surrounding window bands. No emitters on roofs.
   float fromOffice=exp(-.19*abs(y))*smoothstep(19.,24.,-x)*(1.-smoothstep(46.,50.,-x));
   float fromMain=exp(-.165*abs(32.-y))*(1.-smoothstep(18.,28.,ax));
   float fromWing=exp(-.21*min(abs(ax-22.),abs(ax-32.5)))*(1.-smoothstep(10.1,15.5,z))
                *smoothstep(-1.,3.,y)*(1.-smoothstep(31.,36.,y));
   float courtyard=(1.-smoothstep(22.,26.,ax))*smoothstep(-3.,5.,y)*(1.-smoothstep(32.,36.,y));
   float bounced=.067*fromOffice+.075*fromMain+.036*fromWing+.009*courtyard;
   if(zone==5.)bounced=0.;
   if(zone==7.){
      // Side light from high office / main windows, strongest on pale clothing.
      float wrap=.56+.75*abs(N.z)+.34*max(N.y,0.);
      bounced*=.68;
      bounced+=wrap*(.046*fromOffice+.047*fromMain+.022*fromWing);
      rgb+=albedo*vec3(.47,.63,1.)*.023*max(N.y,0.);
   }
   if(zone==0. && z<1.1){
      float windowLight=exp(-.13*abs(32.-y))*(1.-smoothstep(17.,22.,ax));
      bounced+=courtyard*(.028+.095*windowLight+.07*fromWing);
   }
   vec3 warm=vec3(1.,.756,.459);
   rgb+=albedo*warm*bounced;
   if(lampKind==7.)return albedo*3.25;
   if(zone>=8.){
      float lit=zone==8.?.88:.30;
      vec3 light=zone==8.?vec3(.82,.93,1.):vec3(1.,.73,.43);
      if(lampKind==1.)return rgb+light*1.62;
      if(lampKind==3.){
         float pane=mod(floor(albedo.r*110.)+floor(z/3.6)*3.,9.);
         float windowLit=zone==8.?(pane<7.?.78:.045):(pane<3.?.62:.025);
         return rgb+light*windowLit;
      }
      float well=(1.-smoothstep(11.,13.,max(abs(x+39.),abs(y-162.))));
      float board=exp(-.67*length(vec2(y-142.55,z-8.56)))*(1.-smoothstep(10.,12.,abs(x-2.)));
      return rgb+albedo*(light*(.044+.061*lit+.26*well)+vec3(.30,.021,.014)*board);
   }
   if(zone==0.||zone==5.||zone==7.)return rgb;
   if(zone==2. && z>15.34 && ax>6.04)return rgb;
   if(zone==1. && z>=11.756)return rgb;
   if(zone==3. && z>=22.55)return rgb;
   bool wing=zone==1.||zone==6.;
   bool office=zone==3.;
   float depth=wing?ax-22.:(office?-y-.90:y-32.);
   float along=wing?(x<0.?y:36.4-y):x;
   float wallDist=depth-2.48;
   float width=wing?9.2:(office?4.6:11.6);
   float cell=wing?floor((along-4.4)/width):floor((along+(office?48.1:5.8))/width);
   float pattern=mod(cell*7.+level*3.+(x>0.?1.:2.),9.);
   float occupancy=office?(pattern<4.?1.:.04):((pattern<7.||zone==6.)?1.:.24);
   if(wing && x<0. && y>13.6 && y<22.8 && level==1.)occupancy=1.;
   if(wing && (along<4.4||along>32.))occupancy=.14;
   if(zone==2. && (ax>22.|| (ax>6.&&ax<10.4)))occupancy=.13;
   vec3 colour=mix(vec3(1.,.84,.63),vec3(.92,.968,1.),.16+.67*mod(pattern,3.)/2.);
   if(office)colour=vec3(1.,.736,.466);
   float front=wing?5.55:(office?-46.95:-4.80);
   float spacing=wing||office?4.6:4.;
   float across=abs(mod(along-front+spacing*.5,spacing)-spacing*.5);
   float dz=3.31-height;
   float hall=nearLamp(across*.59,(depth-1.24)*.85);
   float inRoom=smoothstep(-.16,.08,wallDist);
   float fall=smoothstep(-.38,.26,depth);
   float spot=hall*(.55+.75*exp(-dz*.94));
   float foot=.07+.21*hall;
   float windowBand=smoothstep(.6,1.1,height)*(1.-smoothstep(2.4,3.,height));
   float ceiling=.35+.27*exp(-.63*dz)+.17*exp(-pow(abs(depth-6.)*.44,2.));
   float intensity=mix(.046+.48*spot+.065*occupancy,occupancy*ceiling*1.23,inRoom);
   if(depth<.27 && N.y<.7)intensity*=.21;
   if(depth>10.28 && N.y<.7)intensity*=.12;
   if(z<.88)intensity*=.21;
   if(zone==2.&&depth<0.)intensity=.026+.10*exp(depth*.46);
   if(zone==6.)intensity=.72;
   if(lampKind==1.)return rgb+vec3(1.,.94,.76)*1.52;
   if(lampKind==2.)return rgb+albedo*.89;
   if(lampKind==3.)return rgb+colour*(.045+1.29*occupancy);
   if(lampKind==4.)intensity=occupancy*.91+.08;
   if(lampKind==5.)intensity+=.31*occupancy*windowBand;
   float diffuse=.58+.42*max(N.y,0.);
   rgb+=albedo*colour*intensity*diffuse;
   if(N.y>.92&&wallDist<0.&&height<.16){
     rgb+=colour*foot*fall*.24;
     vec3 ray=nightPos-cameraPosition;
     vec2 poi=nightPos.xz+ray.xz*(3.32/max(-ray.y,.04));
     float u=wing?(x<0.?-poi.y:36.4+poi.y):poi.x;
     float v=wing?abs(poi.x)-22.:(office?poi.y-.90:-poi.y-32.);
     float alongD=abs(mod(u-front+spacing*.5,spacing)-spacing*.5);
     float softness=.18+.046*length(ray.xz);
     rgb+=colour*.11*fall*exp(-pow(abs(v-1.24)/softness,2.)-pow(alongD/(.48+softness),2.));
   }
   return rgb;
 }`;
function darkMaterial(day,zone){
 const id=day.id+':'+zone;
 if(darkCache.has(id))return darkCache.get(id);
 const m=day.clone(),name=day.name;
 // The day glass, chrome reflections and emissive maps must not bleed into unlit wings.
 m.emissive.setScalar(0);m.emissiveMap=null;
 const kind=name==='SportsLED'?7:['diffuser','RoomLight'].includes(name)?1:name==='Room_多媒体'?2:(name==='glass'||name==='Pane18')?3:name==='jade'?4:name==='alloy'?5:0;
 m.customProgramCacheKey=()=>day.userData.tiled?'evening-tiles':'evening-v1';
 m.onBeforeCompile=shader=>{
   if(day.userData.tiled)day.onBeforeCompile(shader);
   shader.uniforms.zone={value:zone};shader.uniforms.lampKind={value:kind};
   shader.vertexShader='varying vec3 nightPos;\n'+shader.vertexShader.replace('#include <begin_vertex>',
     '#include <begin_vertex>\n nightPos=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;');
   shader.fragmentShader=lightField+'\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
     vec3 nWorld=inverseTransformDirection(normal,viewMatrix);
     outgoingLight=nightScene(diffuseColor.rgb,nWorld,outgoingLight);
     #include <opaque_fragment>`);
 };
 darkCache.set(id,m);return m;
}
function lighting(){
 const flat=!walkActive&&(mode==='plan'||mode==='suites');
 sun.castShadow=!night&&!flat;sun.intensity=night?0:flat?1.55:2.48;
 fill.intensity=night?.034:.39;
 hemi.intensity=night?.145:1.40;
 hemi.color.setHex(night?0x92b5ff:0xf3f7ff);hemi.groundColor.setHex(night?0x5e7197:0xe0d8cf);
 scene.background.setHex(night?0x102039:0xe2ebee);
 ground.material.color.setHex(night?0x7a91a5:0xd3dfe6);
 sky.visible=walkActive||(night&&!flat);
 sky.material.uniforms.evening.value=night?1:0;
 renderer.shadowMap.needsUpdate=true;
}
function setNight(value){
 night=value;
 for(const o of objects){
    o.userData.day??=o.material;
    o.material=night?darkMaterial(o.userData.day,zoneOf(o)):o.userData.day;
 }
 document.body.classList.toggle('evening',night);
 {
   const b=$('#timeSwitch');
   b.setAttribute('aria-pressed',String(night));
   b.textContent=night?'切换白天':'夜间模式';
   b.classList.toggle('on',night);
 }
 lighting();
 if(walkActive)updateView();else render();
}
