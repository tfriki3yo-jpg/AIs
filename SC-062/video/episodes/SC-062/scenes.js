import * as THREE from 'three';
import * as K from '/lib/chars.js';
import * as D from '/lib/dragon.js';
import * as N from '/lib/nature.js';
import {clamp,lerp,seg,ease,outBack,outCubic,outBounce,hash,pop} from '/lib/util.js';
import {makeStage,W,H,SP} from '/lib/stage.js';
Object.assign(SP,{nar:'#7df0ff',treeA:'#c5f29a',treeB:'#ffd9a0',weed:'#d9ff7a'});
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export async function init(tl){
const land=await(await fetch('/episodes/SC-062/land.json')).json();
const st=makeStage(tl),{x,L}=st,A=id=>L[id].t0,Z=id=>L[id].t1,sm=[];
const cap=(t,o={})=>st.caption(t,{y:1400,cx:510,max:850,...o});
const plane=(c,w=80,h=80,o={})=>{const f=new THREE.Mesh(new THREE.PlaneGeometry(w,h),K.mat(c,{roughness:.85,...o}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;return f};
const wall=(s,c,z,w=60,h=40)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),K.mat(c,{roughness:.95}));m.position.set(0,h/2,z);m.receiveShadow=true;s.add(m)};
const big=(s,y,o={})=>st.text(s,540,y,{size:150,font:'Dela',weight:400,fill:'#ffe14a',max:920,...o});
const fade=(k,c='0,0,0')=>{if(k>0){x.fillStyle=`rgba(${c},${k})`;x.fillRect(0,0,W,H)}};
const T2=5.95,T3=A('3a')-1.75,T3b=A('3b')-.15,T4=A('4a')-1.15,T5=A('5')-.12,T7=A('7a')-.6,T7b=A('7b')-.95,T7c=A('7c')-.65,END=Z('7c')+.12;

// ===== 1 部屋の観葉植物 =====
{const {s,cam}=st.scene({bg:'#ffe9b8',amb:.7,sun:2.9,sunPos:[-5,8,7]});s.add(plane('#d9a066'));wall(s,'#ffe3a6',-3.4);s.add(K.box(40,.35,.1,K.mat('#fff6dd'),0,.17,-3.35,.02));
 s.add(K.box(2.3,2.7,.12,K.mat('#fff'),-1.9,4.6,-3.3,.05),K.box(2.0,2.4,.05,new THREE.MeshBasicMaterial({color:'#a8e2ff'}),-1.9,4.6,-3.22,.02),K.box(.08,2.4,.06,K.mat('#fff'),-1.9,4.6,-3.18,.01),K.box(2,.08,.06,K.mat('#fff'),-1.9,4.6,-3.18,.01));for(const q of[-3.25,-.55])s.add(K.box(.5,3.2,.16,K.mat('#ff9c7a',{roughness:.95}),q,4.5,-3.1,.08));
 s.add(K.box(2.6,.12,.7,K.mat('#a86f42'),2.1,3.3,-3.0));['#ff7f7f','#5ec8f2','#ffd25e','#8ddc7a'].forEach((c,i)=>s.add(K.box(.2,.75-.08*(i%2),.5,K.mat(c),1.3+i*.24,3.75,-3,.02)));
 const p=N.houseplant(),o=K.ore(),c=K.cat(),w=N.watering();p.position.set(.15,.55,.6);p.scale.setScalar(1.12);s.add(K.group(K.box(1.7,.55,1.5,K.mat('#b77c4c'),.15,.27,.6,.06)),p,o,c,w);
 sm.push([0,T2,t=>{const wk=seg(t,.1,2.5),X=lerp(-4.6,4.8,wk),fol=clamp((X-.15)/3,-1,1);o.stand();o.position.set(X,1.0+.05*Math.abs(Math.sin(t*9)),-1.5);o.rotation.y=1.45;o.legs[0].rotation.x=.55*Math.sin(t*9);o.legs[1].rotation.x=-.55*Math.sin(t*9);o.R.rotation.set(-.9,0,.1);o.L.rotation.set(.4*Math.sin(t*9),0,-.15);o.face.set({mood:1,open:.25,wide:1.2});w.position.set(X+.75,1.15,-1.0);
  const a=ease(seg(t,.15,.6)),me=ease(seg(t,2.75,3.05)),tw=t>4.75&&t<5.35?1:0;p.pose(t,a,lerp(fol*1.1,-.12,me),tw);if(tw)p.leaves[4].rotation.z+=.3*Math.sin(t*24);
  c.scale.setScalar(.95);c.position.set(-1.0,0,2.3);c.rotation.y=lerp(1.0,2.0,seg(t,2.9,3.2));c.pose(t,{});c.head.rotation.x=-.28;if(t>2.8&&t<4.7)c.head.rotation.y=.12*Math.sin(t*3);
  const e=ease(seg(t,0,2.4)),z=ease(seg(t,2.7,T2));cam.fov=38;cam.position.set(lerp(1.7,.3,e)-.1*z,lerp(2.6,3.1,e)+.1*z,lerp(7.4,9.3,e)-lerp(0,2.6,z));cam.lookAt(lerp(.25,-.05,e)+.1*z,lerp(3.0,2.55,e)+.35*z,0);st.draw(s,cam);st.vignette(.16+.18*z);cap(t)}])}

// ===== 2 公共広告ふうの図解 =====
{const {s,cam}=st.scene({bg:'#7fd3f0',amb:.8,sun:2.4,sunPos:[4,9,8]});const sun=new THREE.Mesh(new THREE.CircleGeometry(2.1,64),new THREE.MeshBasicMaterial({color:'#fff0a8'}));sun.position.set(2.5,7.4,-7);s.add(sun);const rays=[];for(let i=0;i<14;i++){const r=new THREE.Mesh(new THREE.PlaneGeometry(.35,1.2),new THREE.MeshBasicMaterial({color:'#fff0a8'}));s.add(r);rays.push(r)}
 for(const [X,z,r,c]of[[-5,-6,5,'#7ccf6c'],[5,-5,5.4,'#8fdc78'],[0,-1.5,8.5,'#a6e886']]){const h=K.sphere(r,K.mat(c,{roughness:.95}),X,-r+.0+(z<-3?1.4:0),z,1.5,1,1);h.castShadow=false;s.add(h)}
 const cl=[0,1,2].map(i=>{const g=K.group(K.sphere(.5,K.mat('#fff'),0,0,0),K.sphere(.38,K.mat('#fff'),-.5,-.1,0),K.sphere(.4,K.mat('#fff'),.5,-.08,0));g.children.forEach(c=>c.castShadow=false);s.add(g);return g});
 const U=[[-1.55,'#ff8fb0','#ffd23c'],[0,'#ffb03c','#a4552a'],[1.55,'#b79bff','#ffe98a']].map(([X,c,c2],i)=>{const g=new THREE.Group(),p=N.pict('#ffffff'),f=N.flower(c,c2),stl=K.cyl(.07,.09,1,K.mat('#4c9d3c'),0,.5,0),l=[-1,1].map(q=>{const a=N.leaf(.75,.35,'#59b84a');a.position.set(0,.55,.02);a.rotation.z=q*-1.1;return a});g.add(p,stl,...l,f);g.position.set(X,.05-Math.abs(X)*.09,i===1?.6:.2);s.add(g);return{g,p,f,stl,l,i}});
 const h=K.hakaru();h.setSensor(N.hornSensor());h.slot.position.set(-.3,.55,0);s.add(h);const li=N.pict('#23407a');li.scale.setScalar(1.05);s.add(li);const c=K.cat();c.scale.setScalar(.7);s.add(c);
 sm.push([T2,T3,t=>{const e=t-T2,lis=ease(seg(t,A('2c')-.25,A('2c')+.35));rays.forEach((r,i)=>{const a=i/14*6.283+t*.25;r.position.set(2.5+Math.cos(a)*3,7.4+Math.sin(a)*3,-7.05);r.rotation.z=a-Math.PI/2});cl.forEach((g,i)=>g.position.set(((i*3.4+t*.35)%9)-4.5,6.1+i*.75,-5.5));
  U.forEach(u=>{const a=A('2b')+.35+u.i*.42,k=ease(seg(t,a,a+.4)),b=pop(t,a+.25,.4);u.p.visible=k<1;u.p.scale.set(1-k*.85,1+k*.12,1-k*.85);u.p.rotation.z=.06*Math.sin(t*5+u.i)*(1-k);u.p.position.y=.05*Math.abs(Math.sin(t*5+u.i))*(1-k);u.stl.visible=k>.3;u.stl.scale.y=.4+1.35*k;u.stl.position.y=.2+.68*k;u.l.forEach((q,j)=>{q.visible=b>0;q.scale.setScalar(Math.max(.01,b))});u.f.visible=b>0;u.f.set(clamp(b));u.f.scale.setScalar(Math.max(.01,b)*1.0);u.f.position.set(.05*Math.sin(t*2.5+u.i),1.78,.1);u.f.rotation.z=.12*Math.sin(t*2.5+u.i);u.g.position.x=lerp([-1.55,0,1.55][u.i],[-1.35,.05,2.6][u.i],lis);u.f.rotation.y=lis*.45*(u.i<2?1:0)});
  h.scale.setScalar(.62);h.position.set(lerp(-1.32,-5.5,lis),-.75,3.6);h.rotation.y=.45;h.talk(st.amp('nar',t),t);h.R.rotation.set(-1.9,0,.5+.1*Math.sin(t*4));
  li.visible=lis>0;li.position.set(lerp(4.5,1.75,lis),-.1,1.0);li.rotation.y=-.35;li.children[2].rotation.set(0,0,-2.6);li.children[2].position.set(-.42,1.45,.1);li.rotation.z=.1*lis;
  c.position.set(.75,-.45,3.4);c.rotation.y=3.0-lis*.0;c.pose(t,{});
  cam.fov=36;const z=ease(seg(t,T2,T2+1));cam.position.set(.2,2.9,lerp(16,14.4,z)-.4*lis);cam.lookAt(0,1.75,0);st.draw(s,cam);
  if(lis>.5){for(let i=0;i<4;i++){const u=((t*1.1+i/4)%1),a=st.project(V(.35,1.85,.8),cam),b=st.project(V(1.35,1.75,1),cam);x.strokeStyle=`rgba(255,255,255,${.95*Math.sin(u*Math.PI)})`;x.lineWidth=9;x.beginPath();x.arc(lerp(a[0],b[0],u)-40,a[1],45+u*25,-.75,.75);x.stroke()}
   const k=pop(t,A('2c')+.55);x.save();x.translate(470,590);x.scale(k,k);st.panel(-150,-75,300,150,60,'#fff');x.beginPath();x.moveTo(-20,60);x.lineTo(30,60);x.lineTo(10,125);x.closePath();x.fill();x.restore();st.text('……',470,580,{size:90,stroke:null,fill:'#2c5e3a',scale:k,shadow:false})}
  st.vignette(.12);const k=pop(t,T2+.35);x.save();x.translate(540,290);x.scale(k,k);st.panel(-400,-85,800,170,24,'rgba(255,255,255,.95)','#3d9b4f',7);x.textAlign='center';x.textBaseline='middle';x.fillStyle='#22613a';x.font='400 58px Dela';x.fillText('漫画『フールナイト』',0,-22,740);x.font='700 36px NotoB';x.fillStyle='#333';x.fillText('作：安田佳澄（小学館）　※図は独自のイメージ',0,42,740);x.restore();
  cap(t,{y:1570});st.flash(t,T2,.12)}])}

// ===== 3 1本=1人 → 森 → 地球 =====
{const {s,cam}=st.scene({bg:'#a9e3f5',amb:.75,sun:2.7,sunPos:[5,12,8]});s.fog=new THREE.Fog('#a9e3f5',30,95);s.add(plane('#8ed36f',300,300));const Tn=1500,f0=N.flock(N.treeGeo(1),Tn),f1=N.flock(N.treeGeo(1,1),Tn);s.add(f0,f1);for(let i=0;i<Tn;i++)for(const [k,f]of[[0,f0],[1,f1]]){let X=(hash(i*2.1+k*77)-.5)*110,z=16-hash(i*3.3+k*31)*105;if(Math.abs(X)<4.6&&z>-6)X+=X<0?-6:6;f.put(i,X,0,z,1.5+1.0*hash(i+k*5),hash(i)*6)}f0.done();f1.done();
 const o=K.ore(),big1=new THREE.Mesh(N.treeGeo(4),new THREE.MeshStandardMaterial({vertexColors:true,roughness:.8}));big1.castShadow=true;big1.scale.setScalar(1.75);s.add(o,big1);const c=K.cat();c.scale.setScalar(.8);s.add(c);
 // 地球
 const G=st.scene({bg:'#0b1540',amb:.45,sun:3.2,sunPos:[-6,5,8]});const cv=document.createElement('canvas');cv.width=2048;cv.height=1024;const g=cv.getContext('2d',{willReadFrequently:true});g.fillStyle='#2f8fd8';g.fillRect(0,0,2048,1024);g.fillStyle='#8ccf6a';for(const r of land){g.beginPath();r.forEach(([a,b],i)=>{const q=[(a+180)/360*2048,(90-b)/180*1024];i?g.lineTo(...q):g.moveTo(...q)});g.fill()}g.fillStyle='#f4fbff';g.fillRect(0,840,2048,184);const px=g.getImageData(0,0,2048,1024).data,tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;
 const E=new THREE.Group(),ball=new THREE.Mesh(new THREE.SphereGeometry(3,96,64),new THREE.MeshStandardMaterial({map:tx,roughness:.6}));E.add(ball);const at=new THREE.Mesh(new THREE.SphereGeometry(3.32,64,48),new THREE.MeshBasicMaterial({color:'#7fd0ff',transparent:true,opacity:.13,side:THREE.BackSide}));E.add(at);const Q=new THREE.Quaternion(),M=new THREE.Matrix4(),pts=[];for(let i=0;pts.length<2600&&i<20000;i++){const y=1-2*(i+.5)/9000;if(y<-1)break;const la=Math.asin(y),lo=((i*2.399963)%(2*Math.PI))-Math.PI;const u=Math.floor((lo+Math.PI)/(2*Math.PI)*2047),v=Math.floor((Math.PI/2-la)/Math.PI*1023),q=(v*2048+u)*4;const lat=la*57.3,lon=lo*57.3;const des=(lat>15&&lat<33&&lon>-17&&lon<60)||(lat>36&&lat<46&&lon>75&&lon<110)||(lat<-19&&lat>-31&&lon>118&&lon<142)||(lon>-55&&lon<-18&&lat>60)||lat>71;if(px[q]>120&&px[q]<200&&v<855&&!des)pts.push([la,lo])}
 const ft=N.flock(N.treeGeo(0),pts.length);pts.forEach(([la,lo],i)=>{const n=V(Math.cos(la)*Math.cos(lo),Math.sin(la),-Math.cos(la)*Math.sin(lo));Q.setFromUnitVectors(V(0,1,0),n);const k=.075+.04*hash(i);M.compose(n.multiplyScalar(2.985),Q,V(k,k*1.25,k));ft.setMatrixAt(i,M)});ft.instanceMatrix.needsUpdate=true;ft.castShadow=false;E.add(ft);G.s.add(E);
 const sp=new Float32Array(1800);for(let i=0;i<600;i++){sp[i*3]=(hash(i)-.5)*50;sp[i*3+1]=(hash(i+1e3)-.5)*70;sp[i*3+2]=-14-hash(i+2e3)*15}const pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(sp,3));G.s.add(new THREE.Points(pg,new THREE.PointsMaterial({color:'#fff',size:.11})));
 const TG=T3b+.35;
 sm.push([T3,T4,t=>{if(t<TG){const k=seg(t,T3+.35,T3+.35+.1),up=Math.pow(seg(t,T3b-.55,TG),1.6);o.stand();o.position.set(-1.45,.98,0);o.rotation.y=.3;o.face.set({mood:t>A('3a')?-.3:.6,open:t>A('3a')+1.6?.45:.1,blink:(t%2.3)<.1});o.head.rotation.set(0,t>A('3a')+.3?.65:.1,0);o.L.rotation.set(0,0,-.2);o.R.rotation.set(0,0,.2);
   big1.position.set(1.35,0,-.1);const tk=t<A('3a')-.1&&t>T3+.35?1:0;big1.rotation.set(0,.4,.02*Math.sin(t*2)+.035*tk*Math.sin(t*22));c.position.set(.15,0,1.4);c.rotation.y=.75;c.pose(t,{});c.head.rotation.x=-.3;
   cam.fov=36;cam.position.set(0,lerp(3.0,60,up),lerp(12.6,46,up));cam.lookAt(0,lerp(1.75,0,up),lerp(0,-14,up));st.draw(s,cam);
   const f=1-seg(t,T3b-.55,T3b-.3);if(f>0&&t>A('3a')+.05){x.globalAlpha=f;st.text('元人間 1人',285,520,{size:80,font:'Dela',weight:400,fill:'#fff',scale:pop(t,A('3a')+1.35),max:400});st.text('木 1本',790,520,{size:80,font:'Dela',weight:400,fill:'#fff',scale:pop(t,A('3a')+.25),max:400});st.text('＝',540,520,{size:100,font:'Dela',weight:400,fill:'#ffe14a',scale:pop(t,A('3a')+1.6)});x.globalAlpha=1}
   st.vignette(.12);fade(seg(t,TG-.12,TG),'255,255,255');if(t<A('3a')+3.4)st.note('「1本＝1人」は、この動画だけの仮定',1610,32)}
  else{const e=outCubic(seg(t,TG,TG+1.2));E.rotation.set(.35,-2.35+(t-TG)*.42,0);E.scale.setScalar(lerp(2.4,1,e));G.cam.fov=36;G.cam.position.set(0,.2,17.5);G.cam.lookAt(0,-.25,0);st.draw(G.s,G.cam);st.vignette(.25);fade(1-seg(t,TG,TG+.15),'255,255,255');big('約3兆本',330,{size:200,scale:pop(t,A('3b')+1.35)});if(t>A('3b')+.5){st.note('2015年の推定。幹の太さ10cm超の木',470,34)}if(t>A('3b')+1.7)st.note('※草は数えていません',1600,38)}cap(t)}])}

// ===== 4 人 vs 木（木26本に人1人の比で並べる） =====
{const {s,cam}=st.scene({bg:'#a9e3f5',amb:.75,sun:2.7,sunPos:[5,14,9]});const gr=plane('#8ed36f',300,300);s.add(gr);s.fog=new THREE.Fog('#a9e3f5',60,140);s.sun.shadow.camera.left=s.sun.shadow.camera.bottom=-26;s.sun.shadow.camera.right=s.sun.shadow.camera.top=26;s.sun.shadow.camera.far=70;s.sun.shadow.camera.updateProjectionMatrix();s.sun.position.set(12,30,18);
 const NX=13,NZ=20,DX=1.15,DZ=1.35,men=N.flock(N.manGeo(),10),tr=N.flock(N.treeGeo(2),10),un=N.flock(N.treeGeo(1),250);s.add(men,tr,un);const cc=new THREE.Color();const pos=i=>[(i%NX-(NX-1)/2)*DX,-Math.floor(i/NX)*DZ];const P10=[3,4,5,6,7,8,9,16+1,18+1,20+1].slice(0,10);const slot=[0,1,2,3,4,5,6,7,8,9].map(i=>i+1.5-1.5);const cols=['#ff8f7a','#ffd25e','#7fd0ff','#ffffff','#b79bff','#8de0a5'];for(let i=0;i<10;i++){men.setColorAt(i,cc.set(cols[i%6]));tr.setColorAt(i,cc.setRGB(9,.8,.7))}
 const sky=new THREE.Color(),q=[];
 sm.push([T4,T5,t=>{const cv=A('4b')+.05,dk=ease(seg(t,A('4b')+1.2,T5)),up=ease(seg(t,A('4b')+.7,A('4b')+2.0));sky.set('#a9e3f5').lerp(cc.set('#46606e'),dk);s.background.copy(sky);s.fog.color.copy(sky);s.sun.intensity=lerp(2.7,.9,dk);s.environmentIntensity=lerp(.75,.35,dk);
  // 手前の10マスだけが人。残り250マスは「誰のものでもない木」
  for(let i=0;i<10;i++){const X=(i-4.5)*DX,a=cv+i*.07,k=ease(seg(t,a,a+.28)),b=pop(t,a+.1,.35),en=pop(t,T4+.1+i*.05,.3);men.put(i,lerp((i-4.5)*.5,X,ease(seg(t,A('4a')+2.4,cv))),.09*Math.abs(Math.sin(t*6+i))*(1-k),(i%2)*.75*(1-ease(seg(t,A('4a')+2.4,cv))),en*(1-k)*1.25,.25*Math.sin(t*3+i*2));tr.put(i,X,0,0,b*.62,i,0,.03*Math.sin(t*2+i))}men.done();tr.done();
  let n=0;for(let i=0;i<260;i++){const r=Math.floor(i/NX),cI=i%NX;let X=(cI-(NX-1)/2)*DX,z=-r*DZ;if(r===0&&cI<10)continue;if(r===0){X=(cI-4.5)*DX;}if(r===0){X=(cI-10-1)*DX;z=-20*DZ}const g=pop(t,A('4b')+.75+(-z/DZ)*.045+hash(i)*.1,.3);un.setColorAt(n,cc.set('#ffffff').lerp(new THREE.Color('#5d7480'),.85));un.put(n++,X,0,z,g*.62,i,0,.02*Math.sin(t*1.5+i))}un.done();
  cam.fov=36;cam.position.set(0,lerp(2.8,23,up),lerp(15.5,20,up));cam.lookAt(0,lerp(1.4,0,up),lerp(0,-11.2,up));if(t<cv+.6){const z=ease(seg(t,A('4a')+2.15,A('4a')+3.0));cam.position.z+=lerp(0,15,z);cam.position.y+=2.5*z}else{cam.position.z+=15*(1-up)+1.5*up;cam.position.y+=2.5};st.draw(s,cam);st.vignette(lerp(.12,.5,dk));
  if(t<A('4b')-.05){big('約1,170億人',330,{size:165,scale:pop(t,A('4a')+2.0)});if(t>A('4a')+.6)st.note('2022年までに生まれた人の推定（今生きている人も含む）',470,32)}
  else{if(t<A('4b')+1.45)st.text('全員、木になりました',540,330,{size:78,font:'Dela',weight:400,fill:'#fff',scale:pop(t,A('4b')+.35),max:880});else{big('約2兆9,000億人 不足',320,{size:120,scale:pop(t,A('4b')+1.55)});st.note('3兆400億本 − 1,170億人',440,36)}
   if(t>A('4b')+2.0){const a=st.project(V(0,1.5,-12*DZ),cam);st.text('？',a[0],a[1],{size:330,font:'Dela',weight:400,fill:'#fff',alpha:.92,scale:pop(t,A('4b')+2.0)});const b=st.project(V(0,0,1.1),cam);tagp('元人間の木 1本',300,b[1]+48,'#ff8f5a');tagp('誰か不明の木 25本',770,b[1]+48,'#5d7480')}}
  cap(t,{y:1440})}]);
 const tagp=(s1,a,b,c)=>{x.font='900 38px Noto';const w=x.measureText(s1).width+40;st.panel(a-w/2,b-36,w,72,14,c,'#fff',4);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.fillText(s1,a,b+2)}}

// ===== 5-6 森の奥 =====
{const {s,cam}=st.scene({bg:'#16302f',amb:.28,sun:1.5,sunPos:[-5,12,5]});s.fog=new THREE.Fog('#1f4441',10,42);s.background=new THREE.Color('#1f4441');s.add(plane('#24402c',120,120));const a=N.bigTree(1,'#3d8a50'),b=N.bigTree(2.4,'#4a8a3d');a.position.set(-2.05,0,0);b.position.set(2.15,0,-.8);a.rotation.y=.22;b.rotation.y=-.25;s.add(a,b);const far=[];for(let i=0;i<22;i++){const z=-6-i*1.5,X=(hash(i*3)-.5)*(12+i)+(i%2?3:-3),g=K.cyl(.35,.5,14,K.mat('#33463a',{roughness:1}),X,7,z,10);s.add(g)}for(let i=0;i<60;i++){const w=N.leaf(.7+.5*hash(i),.2,'#2f6b3c');w.position.set((hash(i*7)-.5)*12,0,3.5-hash(i*5)*9);w.rotation.set(.3,hash(i)*6,(hash(i+3)-.5)*.9);s.add(w)}
 const rl=new THREE.SpotLight('#ffe9b0',90,40,.45,.9,1.2);rl.position.set(0,14,6);rl.target.position.set(0,2.5,0);s.add(rl,rl.target);const c=K.cat();c.scale.setScalar(.85);s.add(c);
 const fl=N.flock(new THREE.PlaneGeometry(.16,.1).toNonIndexed(),16,{vertexColors:false,color:'#a8c96a',side:2});s.add(fl);
 sm.push([T5,T7,t=>{const sa=t>=A('6a')-.12&&t<Z('6a')+.15,sb=t>=A('6b')-.12&&t<Z('6b')+.15;a.sway(t,sa?1.5:.12);b.sway(t,sb?1.5:.12);a.mouth.scale.y=.22+.16*st.amp('treeA',t);b.mouth.scale.y=.22+.16*st.amp('treeB',t);const q=seg(t,T5,A('6a')-.4);
  c.position.set(.05,0,3.6);c.rotation.y=3.1;c.pose(t,{});c.head.rotation.set(-.3,sa?.35:sb?-.45:0,0);c.head.rotation.y=lerp(0,t>A('6b')-.1?-.55:t>A('6a')-.1?.5:0,1);
  for(let i=0;i<16;i++){const on=i<8?t-A('6a'):t-A('6b'),X=(i<8?-2:2.1)+(hash(i)-.5)*3.4;const u=on+.1-hash(i*3)*.35;fl.put(i,X+.4*Math.sin(u*4+i),u>0?5.6-u*1.7:-1,1.3+hash(i+4),u>0?1:0,u*3+i,u*4)}fl.done();
  cam.fov=38;cam.position.set(.1,lerp(2.6,2.75,q),lerp(21,14.6,ease(q)));cam.lookAt(.05,lerp(3.6,2.95,ease(q)),0);st.draw(s,cam);st.vignette(.6);fade(1-seg(t,T5,T5+.3));
  if(t>=A('5')-.03&&t<Z('5')+.3){cap(t);}
  if(t>=A('6a')-.03&&t<A('6b')-.05)st.text('……知らん。',320,1330,{size:92,fill:SP.treeA,scale:.86+.14*pop(t,A('6a')-.03,.16),max:560});
  if(t>=A('6b')-.03)st.text('俺も知らん。',745,1330,{size:92,fill:SP.treeB,scale:.86+.14*pop(t,A('6b')-.03,.16),max:560})}])}

// ===== 7 庭 =====
{const {s,cam}=st.scene({bg:'#a9e3f5',amb:.75,sun:2.9,sunPos:[5,9,7]});s.add(plane('#86cc62'));const hs=K.group(K.box(9,6.2,.4,K.mat('#fff1d6'),0,3.1,-4,.03),K.box(9.4,.3,1.6,K.mat('#d9694a'),0,6.2,-3.5,.05),K.box(3.6,.3,1.4,K.mat('#b98455'),-2.1,.35,-3.1,.03),K.box(3.3,3.9,.15,K.mat('#fff'),-2.1,2.5,-3.78,.04),K.box(3.0,3.6,.1,K.mat('#6b5a4c',{roughness:.9}),-2.1,2.5,-3.7,.03));s.add(hs);for(let i=0;i<16;i++)s.add(K.box(.45,1.5,.1,K.mat('#ffffff'),3.4+i*.55,.75,-3.4+i*.1,.04));
 const wf=D.wife(),o=K.ore(),c=K.cat(),wd=N.weed(1.05);s.add(wf,o,c,wd);const oth=[[-2.3,1.5],[1.9,.3],[3.3,1.2],[-1.2,-.6],[-2.9,.2],[.4,-1.2],[-1.6,3.0]].map(([X,z],i)=>{const q=N.weed(.62+.2*hash(i));q.position.set(X,0,z);q.fl.visible=i%2;q.rotation.y=i;s.add(q);return q});wd.position.set(.8,0,1.75);
 for(let i=0;i<240;i++){}const gb=N.flock(new THREE.ConeGeometry(.03,.2,4).translate(0,.1,0).toNonIndexed(),500,{vertexColors:false,color:'#6fb84c'});for(let i=0;i<500;i++)gb.put(i,(hash(i)-.5)*12,0,5-hash(i*3)*8.5,.7+hash(i*7),0,.25*(hash(i+2)-.5));gb.done();s.add(gb);
 const hd=K.group();{const sk=K.mat('#f6c49b'),sl=K.mat('#f7f7f4');hd.add(K.sphere(.34,sk,0,0,0,1.15,.85,.85),K.capsule(.1,.34,sk,-.44,-.02,.13,.2,0,1.35),K.capsule(.1,.3,sk,-.42,.13,.1,.2,0,1.5),K.capsule(.1,.28,sk,-.36,-.2,-.05,-.3,0,1.1),K.capsule(.21,.8,sk,.75,.25,0,0,0,-1.2),K.capsule(.36,1.6,sl,1.9,.65,0,0,0,-1.2))}s.add(hd);
 const squat=t=>{o.legs.forEach((l,i)=>{l.rotation.set(-2.05,0,(i?1:-1)*.28);l.knee.rotation.set(2.25,0,0)});o.position.set(-.3,.78,.4);o.rotation.y=.72;o.body.rotation.set(.3,0,0)};
 sm.push([T7,T7c+0,t=>{const close=t>=T7b;const talk=st.amp('wife',t);wf.visible=!close;wf.scale.setScalar(.8);wf.position.set(-2.15,1.78,-3.0);wf.rotation.set(0,.35,0);wf.L.rotation.set(0,0,-.2);wf.R.rotation.set(-1.5,0,.15);wf.R.elbow.rotation.x=-.35;wf.face.set({open:talk*.8,mood:.4,blink:(t%2.4)<.1});
  wd.position.set(.8,0,1.75);oth.forEach((q,i)=>q.pose(t+i));
  if(!close){squat(t);const turn=ease(seg(t,A('7a')+.25,A('7a')+.6))*(1-ease(seg(t,A('7a')+1.9,A('7a')+2.3))),r=ease(seg(t,A('7a')+2.3,T7b));o.head.rotation.set(lerp(.1,-.1,turn),-1.35*turn,0);o.body.rotation.y=-.35*turn;o.face.set({mood:.3,open:.08,blink:(t%1.9)<.1});o.R.rotation.set(-.7-.55*r,0,.1);o.L.rotation.set(-.8,0,-.15);wd.pose(t);hd.visible=false;o.visible=true;c.visible=true;c.scale.setScalar(.95);c.position.set(1.75,0,2.4);c.rotation.y=-1.05;c.pose(t,{});c.head.rotation.x=.25;
   cam.fov=38;const z=ease(seg(t,A('7a')+1.8,T7b));cam.position.set(lerp(.2,.35,z),lerp(3.5,2.8,z),lerp(13.8,12.2,z));cam.lookAt(lerp(-.1,.25,z),lerp(1.95,1.1,z),0)}
  else{const g=ease(seg(t,T7b,A('7b')-.08)),st1=ease(seg(t,A('7b')+.0,A('7b')+.16));hd.visible=true;o.visible=false;c.visible=false;hd.scale.setScalar(.8);hd.position.set(lerp(2.6,1.32,g)+.05*st1,lerp(1.6,.62,g),1.95);hd.rotation.set(0,0,lerp(-.1,.05,g));const hn=outBack(seg(t,A('7b')-.02,A('7b')+.22));wd.pose(t,clamp(hn,0,1.2),st1*.6);cam.fov=30;const z=seg(t,T7b,T7c);cam.position.set(.75,1.35,6.9-.35*z);cam.lookAt(.8,.62,1.75)}
  if(!close)cam.lookAt(cam.position.x-.25,lerp(2.3,1.4,ease(seg(t,A('7a')+1.8,T7b))),0);st.draw(s,cam);st.vignette(close?.25:.12);if(t<T7+.12)fade(1-seg(t,T7,T7+.12),'255,255,255');if(t>=A('7b')-.03&&close)st.text('……待って。',400,440,{size:74,fill:SP.weed,scale:.86+.14*pop(t,A('7b')-.03,.16),max:560});cap(t,{skip:['7b'],y:400})}]);
 // 真顔の寄り → 暗転
 sm.push([T7c,1e9,t=>{if(t>END){x.fillStyle='#000';x.fillRect(0,0,W,H);return}squat(t);o.visible=true;hd.visible=false;wf.visible=false;c.visible=true;c.position.set(1.15,0,-.5);c.scale.setScalar(.95);c.rotation.y=.1;c.pose(t,{});c.head.rotation.x=-.05;o.rotation.y=.12;o.body.rotation.set(.1,0,0);o.head.rotation.set(.06,0,0);o.R.rotation.set(-1.1,0,.1);o.L.rotation.set(-.8,0,-.15);o.face.set({open:.55*st.amp('ore',t),mood:0,blink:0,wide:.8});wd.position.set(-1.0,0,2.3);wd.pose(t,1,.4);cam.fov=30;cam.position.set(-.1,2.2,8.6);cam.lookAt(-.1,1.85,.4);st.draw(s,cam);st.vignette(.2);cap(t)}])}

return t=>{const e=sm.find(q=>t>=q[0]&&t<q[1])||sm.at(-1);x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.clearRect(0,0,W,H);e[2](t);return st.cv.toDataURL('image/jpeg',.95).split(',')[1]}
}
