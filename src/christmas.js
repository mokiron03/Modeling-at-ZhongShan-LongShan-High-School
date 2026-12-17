// West roof spans 32 x 10.5 m. Centre of the third nearest the main building.
function createRoofTree(){
 const root=new T.Group();
 root.name='西翼楼天台 · 圣诞树';
 root.position.set(-27.25,11.76,-32*5/6);
 const tau=2*Math.PI, temp=new T.Object3D();
 function batch(geometry,points,glow=0){
   const mesh=new T.InstancedMesh(geometry,new T.MeshStandardMaterial({roughness:.64,flatShading:true,emissive:glow}),points.length);
   points.forEach(([x,y,z,w,h,d,color,angle=0,tilt=0],i)=>{
     temp.position.set(x,y,z);temp.scale.set(w,h,d);temp.rotation.set(tilt,angle,0,'YXZ');temp.updateMatrix();
     mesh.setMatrixAt(i,temp.matrix);mesh.setColorAt(i,new T.Color(color));
   });
   mesh.castShadow=!glow;mesh.receiveShadow=true;root.add(mesh);
 }
 const wood=0x733d28,gold=0xffb832,red=0xc52035;
 batch(new T.CylinderGeometry(1,1,1,24),[[0,.34,0,.77,.68,.77,red],[0,.66,0,.8,.095,.8,gold],[0,.06,0,.8,.12,.8,gold],[0,1,0,.24,1,.24,wood]]);
 const leaves=[],balls=[],lights=[],gifts=[];
 for(let j=0;j<9;j++){
   const y=.94+j*.8,r=2.48-.215*j,h=Math.min(2.7,8.26-y),n=Math.floor(13+r*9);
   leaves.push([0,y+h/2,0,r,h,r,0x104631,j]);
   for(let k=0;k<n;k++){
     const a=tau*k/n+j*2.4,x=Math.sin(a),z=Math.cos(a),s=.94+.07*Math.cos(19*a);
     leaves.push([x*r*.74,y+h*.25+.055*Math.sin(k*7),z*r*.74,r*.205,h*.65*s,r*.235,[0x126041,0x155337,0x207149,0x104e38][(k+j)%4],a,-Math.atan(r/h)]);
   }
   const cord=[];
   for(let k=0;k<=96;k++){
     const a=tau*k/96+j,b=.26+.14*Math.cos(a*6),R=r*(1.26-b/h),x=Math.sin(a)*R,z=Math.cos(a)*R;
     cord.push(new T.Vector3(x,y+b,z));
     if(k<96&&k%4===0)lights.push([x,y+b,z,.053,.053,.053,gold]);
     if(k<96&&k%8===2)balls.push([x,y+b-.15,z,.122,.145,.122,[red,gold,0xfff6d6,red][(j+(k>>3))%4]]);
   }
   root.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(cord),96,.022,5),new T.MeshStandardMaterial({color:gold,emissive:0x542700})));
 }
 batch(new T.ConeGeometry(1,1,10),leaves,0x021409);
 batch(new T.SphereGeometry(1,10,8),balls,0x301307);
 batch(new T.IcosahedronGeometry(1,1),lights,0xffc355);
 for(let i=0;i<11;i++){
   const a=i*tau/11,x=Math.sin(a)*1.35,z=Math.cos(a)*1.35,h=.33+.13*(i%4);
   gifts.push([x,h/2,z,.58,h,.52,[red,0xf1dfaa,0x006263][i%3],a],[x,h/2,z,.105,h+.014,.53,gold,a],[x,h/2,z,.59,h+.02,.09,gold,a]);
 }
 batch(new T.BoxGeometry(),gifts);
 const star=new T.Shape();
 for(let i=0;i<10;i++){
   const r=i%2?.242:.55,a=i*tau/10;
   star[i?'lineTo':'moveTo'](r*Math.sin(a),r*Math.cos(a));
 }
 star.closePath();
 const top=new T.Mesh(new T.ExtrudeGeometry(star,{depth:.12,bevelThickness:.048,bevelSize:.025,bevelSegments:1}),new T.MeshStandardMaterial({color:gold,emissive:0xff980a}));
 top.position.set(0,8.45,-.06);top.rotation.y=.42;root.add(top);
 root.scale.y=9/(new T.Box3().setFromObject(root).max.y-root.position.y);
 scene.add(root);
 return root;
}
const roofTree=createRoofTree();
