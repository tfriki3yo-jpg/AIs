import * as THREE from 'three';
import * as K from '/lib/chars.js';
import * as D from '/lib/dragon.js';
import {clamp,lerp,seg,ease,outBack,outCubic,outBounce,hash,pop} from '/lib/util.js';
import {makeStage,W,H} from '/lib/stage.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z),{U,DIM,LEN}=D,R=DIM.loop,TOT=LEN+DIM.head;
export async function init(tl){
const st=makeStage(tl),{x,L}=st,A=id=>L[id].t0,Z=id=>L[id].t1,sm=[];
const cap=(t,o={})=>st.caption(t,{y:1400,cx:510,max:840,...o});
const plane=(c,w=80,h=80,o={})=>{const f=new THREE.Mesh(new THREE.PlaneGeometry(w,h),K.mat(c,{roughness:.8,...o}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;return f};
const basic=(c,o={})=>new THREE.MeshBasicMaterial({color:c,...o});
// 寸法線（3Dの2点を画面に投影して描く）
const dim=(cam,a,b,txt,{k=1,c='#ffe14a',off=[0,0],size=74,lx=0,ly=0,lab=1,tick=22}={})=>{cam.updateMatrixWorld();const p=st.project(a,cam),q=st.project(b,cam);p[0]+=off[0];q[0]+=off[0];p[1]+=off[1];q[1]+=off[1];const e=[lerp(p[0],q[0],k),lerp(p[1],q[1],k)],l=Math.hypot(q[0]-p[0],q[1]-p[1])||1,n=[-(q[1]-p[1])/l*tick,(q[0]-p[0])/l*tick];
 for(const [lw,col] of[[16,'rgba(8,16,40,.75)'],[7,c]]){x.lineWidth=lw;x.strokeStyle=col;x.lineCap='round';x.beginPath();x.moveTo(...p);x.lineTo(...e);for(const m of[p,e]){x.moveTo(m[0]-n[0],m[1]-n[1]);x.lineTo(m[0]+n[0],m[1]+n[1])}x.stroke()}
 if(lab>0&&txt)st.text(txt,(p[0]+q[0])/2+lx,(p[1]+q[1])/2+ly,{size,font:'Dela',weight:400,fill:c,scale:lab})};
const tag=(s,a,b,k,{size=40,c='#7df0ff',max=900}={})=>{if(k<=0)return;x.save();x.translate(a,b);x.scale(k,k);x.font=`900 ${size}px Noto`;const w=Math.min(max,x.measureText(s).width+48);st.panel(-w/2,-size*.9,w,size*1.8,12,'rgba(6,18,46,.86)',c,4);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.fillText(s,0,2,max-40);x.restore()};
const hud=(t,s,a=1)=>{x.save();x.globalAlpha=a;x.strokeStyle='rgba(125,240,255,.75)';x.lineWidth=6;for(const [a,b,c,d]of[[60,190,1,1],[1020,190,-1,1]]){x.beginPath();x.moveTo(a,b+60*d);x.lineTo(a,b);x.lineTo(a+60*c,b);x.stroke()}x.font='700 38px NotoB';x.textAlign='left';x.textBaseline='middle';x.fillStyle='#7df0ff';x.fillText(s,95,232);x.fillStyle=(t*2%1)<.6?'#ff5a4d':'rgba(255,90,77,.25)';x.beginPath();x.arc(968,232,13,0,7);x.fill();x.restore()};

// ===== 剣士と水の龍の世界（夜の竹林 ⇔ 分析室） =====
const TF=A('1a')-.3,TS=.5;                       // 時間が止まる瞬間 / 龍が出る瞬間
const {s,cam}=st.scene({bg:'#0a1330',amb:.45,sun:2.6,sunPos:[5,9,7],fov:58});s.sun.shadow.camera.left=s.sun.shadow.camera.bottom=-9;s.sun.shadow.camera.right=s.sun.shadow.camera.top=9;s.sun.shadow.camera.updateProjectionMatrix();
const night=new THREE.Group(),lab=new THREE.Group();s.add(night,lab);
night.add(plane('#1c2f3a',90,90,{roughness:.35,metalness:.2}));{const mo=new THREE.Mesh(new THREE.CircleGeometry(5.2,64),basic('#fff2cf',{fog:false}));mo.position.set(-5.5,16,-34);night.add(mo);const ha=new THREE.Mesh(new THREE.CircleGeometry(8.5,64),basic('#5d7bd6',{transparent:true,opacity:.22}));ha.position.set(-5.5,16,-34.3);night.add(ha);
 const bm=[K.mat('#2f7a56',{roughness:.6}),K.mat('#1d5544',{roughness:.7}),K.mat('#123a3a',{roughness:.8})];for(let i=0;i<46;i++){const z=-7-hash(i)*20,X=(hash(i+50)-.5)*34;if(Math.abs(X)<2&&z>-12)continue;const q=K.group();const r=.13+.1*hash(i+7);for(let j=0;j<7;j++)q.add(K.cyl(r,r,2.9,bm[z>-13?0:z>-20?1:2],0,1.5+j*3,0,14),K.cyl(r*1.14,r*1.14,.12,bm[2],0,3+j*3,0,14));q.position.set(X,0,z);q.rotation.z=(hash(i+3)-.5)*.16;night.add(q)}
 for(let i=0;i<26;i++){const g=K.sphere(.35+.5*hash(i),K.mat('#27404a',{roughness:.9}),(hash(i+9)-.5)*20,.02,-1-hash(i+4)*10,1,.55,1);if(Math.abs(g.position.x)>4.4)night.add(g)}}
{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle='#0d2350';g.fillRect(0,0,256,256);g.strokeStyle='rgba(110,200,255,.55)';g.lineWidth=4;g.strokeRect(0,0,256,256);g.strokeStyle='rgba(110,200,255,.18)';g.lineWidth=2;for(let i=1;i<5;i++){g.beginPath();g.moveTo(i*51.2,0);g.lineTo(i*51.2,256);g.moveTo(0,i*51.2);g.lineTo(256,i*51.2);g.stroke()}
 const mk=(w,h)=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(w/U,h/U);t.anisotropy=8;return new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:t,roughness:.9,emissive:'#12306b',emissiveIntensity:.5}))};const f=mk(40*U,40*U);f.rotation.x=-Math.PI/2;f.receiveShadow=true;const w=mk(40*U,24*U);w.position.set(0,12*U,-7*U);lab.add(f,w)}
const setLab=on=>{night.visible=!on;lab.visible=on;s.background.set(on?'#0d2350':'#0a1330');s.fog=on?null:new THREE.Fog('#12224f',14,40);s.environmentIntensity=on?.75:.45};
const sw=D.swordsman(),dg=D.dragon(),hk=K.hakaru(),ct=K.cat(),ms=D.meterSensor();hk.setSensor(ms);hk.slot.position.set(0,.92,0);ms.scale.setScalar(.8);s.add(sw,dg,hk,ct);
const spl=D.splash(90);s.add(spl);
const arcs=[0,1,2].map(i=>{const m=new THREE.Mesh(new THREE.TorusGeometry(2.0+i*.28,.13-.03*i,8,60,Math.PI*1.25),D.water({su:9,foam:.9}));s.add(m);return m});
const sparks=new THREE.InstancedMesh(new THREE.BoxGeometry(.05,.05,1),basic('#ff6a3d'),70);sparks.frustumCulled=false;s.add(sparks);
const YT=3.75,RISE=3.1;
const ringAt=S=>{const e=S/R;if(S<0)return V(R,YT-RISE,S);if(S<=DIM.body)return V(R*Math.cos(e),YT-RISE+RISE*S/DIM.body,R*Math.sin(e));return V(R,YT+(S-DIM.body)*.1,S-DIM.body)};
const poseHero=(t)=>{sw.stand();const a=ease(seg(t,.12,.5)),b=outCubic(seg(t,.42,.62)),fr=t>=TF;sw.position.set(0,.98-.2*a+.12*b,0);sw.rotation.set(0,lerp(-.75,.3,b),0);sw.body.rotation.set(.12-.22*b,lerp(-.5,.4,b),0);sw.head.rotation.set(-.05,lerp(.45,-.3,b),0);
 sw.R.rotation.set(lerp(-2.7,-1.35,b),0,lerp(.55,.75,b));sw.R.elbow.rotation.set(lerp(-.9,-.1,b),0,0);sw.L.rotation.set(lerp(-2.3,.5,b),0,lerp(.7,-.95,b));sw.legs[0].rotation.set(-.55,0,-.22);sw.legs[0].knee.rotation.x=.55;sw.legs[1].rotation.set(.42,0,.28);sw.legs[1].knee.rotation.x=.25;
 sw.face.set({open:t<.42?.15:1,mood:-1,blink:0,wide:1.1});sw.wind(t)};
const shake=(t,a,k=.25)=>{const e=t-a;return e<0||e>.5?0:k*Math.exp(-e*8)*Math.sin(e*70)};
const world=(t,lb)=>{setLab(lb);const T=Math.min(t,TF);poseHero(T);
 const S=lerp(-11,DIM.body,Math.pow(seg(T,TS,TF),.8));const lift=lb?ease(seg(t,A('2a')-.2,A('2a')+.3))*3.4:0,wig=T*8;
 dg.visible=T>TS;if(dg.visible)dg.update(d=>{const p=ringAt(S-d);p.y+=lift+.12*Math.sin(d*1.1-wig)*(1-ease(seg(T,TF-.5,TF)));return p},T,{open:lerp(.25,.6,seg(T,1.2,TF)),headDir:S>DIM.body-2?V(-.25,-.12,1):null,spray:1.5});
 arcs.forEach((m,i)=>{m.visible=T<1.0&&!lb;const u=seg(T,0,.95);m.position.set(0,2.0,0);m.rotation.set(1.15+.25*i,.3*i,-T*13-i*1.6);m.scale.setScalar((.72+u*.9)*(1-ease(seg(T,.75,1.0)))+.001);m.material.uniforms.t.value=T});
 const M=new THREE.Matrix4(),Q=new THREE.Quaternion();for(let i=0;i<70;i++){const u=(T*1.6+hash(i))%1,an=hash(i*3)*6.28,r=1+u*8,p=V(Math.cos(an)*r,2+Math.sin(an)*r*.8,1.5*hash(i+5)+u*3);Q.setFromUnitVectors(V(0,0,1),V(Math.cos(an),Math.sin(an)*.8,.4).normalize());const k=lb?0:(1-u)*(T<TF?1:.8);M.compose(p,Q,V(k||1e-4,k||1e-4,.9*k||1e-4));sparks.setMatrixAt(i,M)}sparks.instanceMatrix.needsUpdate=true;
 spl.visible=!lb&&T>TS;spl.update(V(0,.05,0),T,1.5,4.4,2.4)};
const camHero=t=>{const T=Math.min(t,TF),a=ease(seg(T,0,.42)),b=outCubic(seg(T,.42,1.25)),c=ease(seg(T,1.1,TF)),ho=ease(seg(t,TF+.45,A('2a')-.1));
 const p=V(-1.5,1.2,5.4).lerp(V(-.6,1.9,4.2),a).lerp(V(-3.4,1.1,10.5),b).lerp(V(3.0,1.0,10.6),c);p.x+=ho*-2.2;p.y+=ho*.7;p.z+=ho*.8;const q=V(.1,2.4,0).lerp(V(0,3.0,0),b).lerp(V(1.25,2.55,0),c);const hS=lerp(-11,DIM.body,Math.pow(seg(T,TS,TF),.8)),hp=ringAt(hS+1.5),fo=ease(seg(T,.75,1.0))*(1-ease(seg(T,1.6,2.0)));q.x+=hp.x*.42*fo;q.y+=(hp.y-2.2)*.35*fo-.2*fo;p.z-=1.2*fo;p.x+=shake(T,.46,.4)+shake(T,1.75,.22);p.y+=shake(T,.46,.3);cam.fov=lerp(58,62,b)-ho*2;cam.position.copy(p);cam.lookAt(q);cam.rotateZ(lerp(-.12,.05,b)*(1-c))};
const speed=(t,k)=>{x.save();x.globalAlpha=k;x.fillStyle='#dff4ff';for(let i=0;i<46;i++){const a=hash(i+Math.floor(t*15)*7)*6.283,r=760+260*hash(i*3+Math.floor(t*15)),w=.006+.012*hash(i);x.beginPath();x.moveTo(540+Math.cos(a)*r,900+Math.sin(a)*r);x.lineTo(540+Math.cos(a-w)*1700,900+Math.sin(a-w)*1700);x.lineTo(540+Math.cos(a+w)*1700,900+Math.sin(a+w)*1700);x.fill()}x.restore()};

// ----- 1 戦闘 → 停止 -----
sm.push([0,A('2a')-.2,t=>{const T=Math.min(t,TF),fz=t>=TF;world(t,false);camHero(t);
 const e=ease(seg(t,TF+.12,TF+.5));hk.visible=ct.visible=fz&&t>TF+.1;
 hk.scale.setScalar(.85);hk.position.set(lerp(-5,-.25,outCubic(seg(t,TF+.1,TF+.55))),0,5.2);hk.rotation.y=.55;hk.talk(st.amp('hakaru',t),t);hk.R.rotation.set(-1.5-.2*Math.sin(t*3)*0,0,.5);hk.head.rotation.set(-.12,t>A('1b')?.35:.0,0);ms.spin(t*2);
 const cw=seg(t,A('1b')-.1,A('1b')+1.0);ct.scale.setScalar(.95);ct.position.set(lerp(5.4,2.4,cw),0,5.6);ct.rotation.y=cw<1?-1.45:lerp(-1.45,-.6,ease(seg(t,A('1b')+1,A('1b')+1.25)));ct.pose(t,{walk:cw>0&&cw<1?1:0});ct.head.rotation.x=cw<1?0:-.45;
 st.draw(s,cam);st.glow(.42);if(!fz)speed(t,T<TS?.28:.5*(1-seg(t,1.0,1.7)));st.flash(t,.44,.12);
 st.vignette(.4);if(fz){st.gray(.38*seg(t,TF,TF+.08));st.flash(t,TF,.1)}
 if(t>A('1b')+.45){const k=pop(t,A('1b')+.45);x.save();x.translate(400,430);x.rotate(.09+.03*Math.sin(t*5));x.scale(k,k);st.panel(-215,-92,430,184,24,'#fff','#e0322b',10);x.fillStyle='#e0322b';x.font='400 46px Dela';x.textAlign='center';x.textBaseline='middle';x.fillText('水道代',0,-44);x.font='400 92px Dela';x.fillText('？円',0,38);x.restore()}
 cap(t)}]);

// ----- 2 身長 → 龍のスキャン -----
const camM=t=>{const a=ease(seg(t,A('2b')-.15,A('2b')+.5)),b=ease(seg(t,A('2b')+.3,A('2c')-.1));cam.fov=40;const p=V(lerp(-.6,.35,seg(t,A('2a')-.2,A('2b'))),2.4,12.3).lerp(V(-3.2,6.5,20.5),a).lerp(V(4.4,7.3,20),b);cam.position.copy(p);cam.lookAt(V(.15,1.5,0).lerp(V(.35,3.2,0),a))};
sm.push([A('2a')-.2,A('2c')-.14,t=>{hk.visible=ct.visible=false;const w=seg(t,A('2a')-.2,A('2a')+.3);world(t,true);camM(t);st.draw(s,cam);
 if(w<1){const y=H*ease(w);x.save();x.beginPath();x.rect(0,y,W,H-y);x.clip();world(t,false);dg.visible=true;st.draw(s,cam);st.gray(.38);x.restore();x.fillStyle='#7df0ff';x.shadowColor='#7df0ff';x.shadowBlur=40;x.fillRect(0,y-5,W,10);x.shadowBlur=0}
 const top=3.72,k=ease(seg(t,A('2a')+.7,A('2a')+1.35)),f=1-seg(t,A('2b')+.1,A('2b')+.35);
 if(k>0&&f>0){x.globalAlpha=f;dim(cam,V(1.62,0,0),V(1.62,top,0),'165cm',{k,lab:pop(t,A('2a')+1.15),lx:-300,ly:-495,size:140});x.setLineDash([16,14]);x.lineWidth=5;x.strokeStyle='rgba(255,225,74,.85)';for(const y of[0,top*k]){const a=st.project(V(-1.5,y,0),cam),b=st.project(V(1.6,y,0),cam);x.beginPath();x.moveTo(...a);x.lineTo(...b);x.stroke()}x.setLineDash([]);x.globalAlpha=1}
 if(t>A('2b')){const u=seg(t,A('2b')+.15,A('2c')-.25);for(let i=0;i<14;i++){const d=i/13*DIM.body;if(i/13>u)continue;const p=ringAt(DIM.body-d);p.y+=3.4;const q=st.project(p,cam),r=34+8*Math.sin(t*8+i);x.strokeStyle='#ffe14a';x.lineWidth=5;x.strokeRect(q[0]-r,q[1]-r,2*r,2*r)}tag('対象：水の龍',510,360,pop(t,A('2b')+.1))}
 hud(t,'身体測定',seg(t,A('2a')+.1,A('2a')+.3));st.vignette(.3);st.note('身長は公式設定。3Dの剣士は同じ165cmで作った独自モデル',1640,31);cap(t)}]);

// ----- 2.5 止めた映像に線を引いて測る（数字は measurements.json の実測値。絵は独自の再現図） -----
const FX=40,FY=280,FW=1000,FH=680,WPX=[115,103,83,102,130],WS=[5.72,4.95,2.35,1.4,.72];
const pin=v=>{const q=v.clone().project(cam);return[FX+(q.x+1)/2*FW,FY+(1-q.y)/2*FH]};
const poly=(P,k,c,w=9)=>{const n=P.length-1,m=n*clamp(k);if(m<=0)return;for(const [lw,col]of[[w+9,'rgba(4,10,28,.7)'],[w,c]]){x.lineWidth=lw;x.strokeStyle=col;x.lineCap=x.lineJoin='round';x.beginPath();x.moveTo(...P[0]);for(let i=1;i<=Math.floor(m);i++)x.lineTo(...P[i]);const j=Math.floor(m);if(j<n)x.lineTo(lerp(P[j][0],P[j+1][0],m-j),lerp(P[j][1],P[j+1][1],m-j));x.stroke()}};
const row=(y,k,c,a,b)=>{if(k<=0)return;x.save();x.globalAlpha=clamp(k);x.translate((1-clamp(k))*-60,0);st.panel(60,y-46,960,92,16,'rgba(6,18,46,.88)',c,5);x.textBaseline='middle';x.textAlign='left';x.font='900 40px Noto';x.fillStyle=c;x.fillText(a,90,y+2);x.textAlign='right';x.font='400 46px Dela';x.fillStyle='#fff';x.fillText(b,990,y+2);x.restore()};
const TA=A('2c')-.14,TB2=A('3a')-.18;
sm.push([TA,TB2,t=>{hk.visible=ct.visible=false;const run=A('2c')+.75,T=Math.min(TF,TF-.75+(t-TA)*.85);const fz=t>=run;world(fz?TF:Math.min(T,TF-.02),false);
 x.fillStyle='#0b1c42';x.fillRect(0,0,W,H);x.strokeStyle='rgba(110,200,255,.13)';x.lineWidth=2;for(let i=0;i<20;i++){x.beginPath();x.moveTo(i*60,0);x.lineTo(i*60,H);x.stroke()}for(let i=0;i<33;i++){x.beginPath();x.moveTo(0,i*60);x.lineTo(W,i*60);x.stroke()}
 cam.fov=37;cam.position.set(.9,3.0,lerp(11.3,10.7,seg(t,run,TB2)));cam.lookAt(.35,2.35,0);cam.rotation.z=0;st.inset(s,cam,FX,FY,FW,FH,20);cam.updateMatrixWorld();
 if(fz){x.save();x.beginPath();x.roundRect(FX,FY,FW,FH,20);x.clip();x.fillStyle='rgba(5,12,34,.34)';x.fillRect(FX,FY,FW,FH);const f=1-seg(t,run,run+.12);if(f>0){x.fillStyle=`rgba(255,255,255,${f})`;x.fillRect(FX,FY,FW,FH)}x.restore()}
 st.panel(FX,FY,FW,FH,20,null,'#7df0ff',7);
 // 再生バー
 const by=FY+FH+34,pg=fz?.72:lerp(.6,.72,seg(t,TA,run));x.fillStyle='rgba(255,255,255,.25)';x.fillRect(FX+90,by-5,FW-100,10);x.fillStyle='#ff5a4d';x.fillRect(FX+90,by-5,(FW-100)*pg,10);x.beginPath();x.arc(FX+90+(FW-100)*pg,by,16,0,7);x.fill();x.fillStyle='#fff';if(fz){x.fillRect(FX+20,by-20,13,40);x.fillRect(FX+44,by-20,13,40)}else{x.beginPath();x.moveTo(FX+20,by-22);x.lineTo(FX+58,by);x.lineTo(FX+20,by+22);x.fill()}
 if(fz&&t<A('2d')-.05){const k=pop(t,run);x.save();x.translate(540,FY+FH/2);x.scale(k,k);x.fillStyle='rgba(6,14,36,.72)';x.beginPath();x.arc(0,0,105,0,7);x.fill();x.fillStyle='#fff';x.fillRect(-42,-50,28,100);x.fillRect(14,-50,28,100);x.restore()}
 // 黄: 頭〜ベルト
 const hx=-.02,hz=1.0,hy=pin(V(hx,3.62,hz)),bl=pin(V(hx,1.42,hz)),ky=ease(seg(t,A('2d')+.05,A('2d')+.75));
 if(ky>0){poly([hy,bl],ky,'#ffe14a',11);for(const [q,on]of[[hy,ky>0],[bl,ky>=1]])if(on)poly([[q[0]-34,q[1]],[q[0]+34,q[1]]],1,'#ffe14a',9);st.text('232px',hy[0]-95,hy[1]-52,{size:60,font:'Dela',weight:400,fill:'#ffe14a',scale:pop(t,A('2d')+.7)})}
 // 桃: 頭, 水: 中心線, 白: 太さ
 const te=A('2e')-.25,kp=pop(t,te),kc=ease(seg(t,te+.05,te+.95));
 if(kc>0){const P=[];for(let i=0;i<=90;i++)P.push(pin(ringAt(DIM.body*(1-i/90))));poly(P,kc,'#49e6ff',7)}
 if(kp>0){const c=pin(ringAt(DIM.body+DIM.head*.45)),w=88*kp,h=92*kp;x.lineWidth=8;x.strokeStyle='#ff8fc4';x.strokeRect(c[0]-w,c[1]-h,2*w,2*h)}
 WS.forEach((e,i)=>{const a=te+.55+i*.24,k=pop(t,a,.2);if(k<=0)return;const p=ringAt(e*R),u=pin(V(p.x,p.y+DIM.a*1.25,p.z)),d=pin(V(p.x,p.y-DIM.a*1.25,p.z));poly([u,d],1,'#ffffff',10);for(const q of[u,d])poly([[q[0]-17,q[1]],[q[0]+17,q[1]]],1,'#ffffff',8);st.text(WPX[i]+'px',u[0],i===1?u[1]-34:d[1]+38,{size:42,font:'Dela',weight:400,fill:'#fff',scale:k})});
 // 計算の手順
 row(1082,seg(t,A('2d')+.7,A('2d')+.95),'#ffe14a','頭〜ベルト（身長の4割と仮定）','約66cm');
 row(1186,seg(t,A('2d')+1.25,A('2d')+1.5),'#49e6ff','232px ÷ 66cm','1cm＝約3.5px');
 row(1290,seg(t,te+1.8,te+2.05),'#ffffff','胴の太さ 5か所の平均','約107px');
 x.font='900 46px Noto';hud(t,fz?'分析中':'再生中');st.vignette(.2);st.note('数字は実際の映像で測った値。絵は独自に描いた再現図',1640,31);cap(t,{y:1468})}]);

// ----- 3 太さ・1周・まっすぐ -----
const N3=400,curl=(u,t)=>{const ds=LEN/N3,P=[V(0,0,0)];let h=0,a=0,b=0;const k=(1-u)/R;for(let i=1;i<=N3;i++){const dist=i*ds;if(dist>DIM.tail)h+=k*ds;a+=Math.cos(h)*ds;b+=Math.sin(h)*ds;P.push(V(a,b,dist))}
 const th=ease(u)*Math.PI/2,F=V(0,Math.sin(th),Math.cos(th)),an=V(R,YT-RISE,-DIM.tail).lerp(V(1.35,0,0),ease(u));return d=>{const i=clamp((LEN-d)/ds,0,N3-1e-3),j=Math.floor(i),p=P[j].clone().lerp(P[j+1],i-j),r=clamp((p.z-DIM.tail)/DIM.body);return an.clone().addScaledVector(F,p.x).add(V(-p.y,r*RISE*(1-u),0)).add(V(0,0,.1*Math.sin(d*.9-t*4)))}};
const T3=A('3c')-.25,US=t=>ease(seg(t,T3,T3+1.0));
const camLine=t=>{const c=V(-1.2+.6*Math.sin((t-T3)*.8),12.6,57);return[c,V(1.3,13.0,0)]};
const body3=(t,o={})=>{setLab(true);poseHero(TF);const u=US(t);sw.position.y=lerp(sw.position.y,.98,u);sw.position.x=-3.6*ease(seg(u,0,.5));if(u>.5){sw.stand();sw.position.set(-3.6,.98,0);sw.rotation.y=0;sw.body.rotation.set(0,0,0);sw.head.rotation.set(-.35,.3,0);sw.R.rotation.set(-.2,0,.25);sw.R.elbow.rotation.x=0;sw.L.rotation.set(0,0,-.25);sw.face.set({open:.7,mood:1})}dg.visible=true;const P=curl(u,t);dg.update(P,t,{open:.3,headDir:u<.05?V(-.2,0,1):null,up:V(0,lerp(1,0,u),lerp(0,1,u)+.01),ref:V(0,lerp(1,.1,u),lerp(0,1,u)),spray:.7,...o});arcs.forEach(m=>m.visible=false);sparks.visible=spl.visible=false;return P};
sm.push([A('3a')-.18,A('4a')-.12,t=>{hk.visible=ct.visible=false;const near=t<A('3b')-.12;const P=body3(t);sw.visible=!near;
 if(near){cam.fov=36;const e=seg(t,A('3a')-.18,A('3b'));const p=P(DIM.body*.74);cam.position.set(p.x-1.7+1.2*e,p.y+1.0,p.z+5.4-.5*e);cam.lookAt(p.x,p.y+.12,p.z);st.draw(s,cam);const k=outCubic(seg(t,A('3a')+.15,A('3a')+.65));
  // ノギス
  const c=p.clone(),h=DIM.a*1.02,f=st.project(V(c.x,c.y+h,c.z),cam),g=st.project(V(c.x,c.y-h,c.z),cam),open=(1-k)*150;x.save();x.fillStyle='#e9eef2';x.strokeStyle='#26334a';x.lineWidth=6;const X=f[0]+210;x.beginPath();x.rect(X,330,86,960);x.fill();x.stroke();for(let i=0;i<48;i++){x.fillStyle='#26334a';x.fillRect(X,340+i*20,i%5?26:46,4)}
  for(const [y,s1]of[[f[1]-open,-1],[g[1]+open,1]]){x.fillStyle='#e9eef2';x.beginPath();x.moveTo(X+86,y+s1*70);x.lineTo(X-420,y+s1*22);x.lineTo(X-440,y);x.lineTo(X+86,y);x.closePath();x.fill();x.stroke()}x.restore();
  if(k>.6){dim(cam,V(c.x-.9,c.y+h,c.z),V(c.x-.9,c.y-h,c.z),'',{});st.text('約30cm',500,480,{size:190,font:'Dela',weight:400,fill:'#ffe14a',scale:pop(t,A('3a')+.55),max:760})}
 }else{const a=ease(seg(t,A('3b')-.12,A('3b')+.55)),u=ease(seg(t,T3-.1,T3+.7));cam.fov=36;const an=.5+(t-A('3b'))*.22,q=V(1.5,5,16).lerp(V(Math.sin(an)*9,23,Math.cos(an)*13.5),a),lo=V(0,1.4,0).lerp(V(.9,.4,2.1),a);const [c2,l2]=camLine(t);cam.position.copy(q.lerp(c2,u));cam.lookAt(lo.lerp(l2,u));st.draw(s,cam);cam.updateMatrixWorld();
  if(t<T3-.05){const w=ease(seg(t,A('3b')+.35,A('3b')+1.75));x.lineWidth=11;x.strokeStyle='#ffe14a';x.setLineDash([30,20]);x.beginPath();for(let i=0;i<=80*w;i++){const an2=i/80*Math.PI*2,q=st.project(V(Math.cos(an2)*(R+.75),.1,Math.sin(an2)*(R+.75)),cam);i?x.lineTo(...q):x.moveTo(...q)}x.stroke();x.setLineDash([]);tag('ぐるっと1周と仮定',510,400,pop(t,A('3b')+1.2),{size:58,c:'#ffe14a'})}
  if(t>T3+.8){const top=TOT,k=ease(seg(t,T3+.85,T3+1.35)),Xr=3.3;const g=n=>st.project(V(Xr,n*U,0),cam);x.strokeStyle='#ffe14a';x.lineWidth=6;x.beginPath();x.moveTo(...g(0));x.lineTo(...g(12.69*k));x.stroke();x.textAlign='left';x.textBaseline='middle';for(let m=0;m<=12;m++){if(m>12.69*k)break;const q=g(m);x.fillStyle='#ffe14a';x.fillRect(q[0],q[1]-3,m%5?22:40,6);x.fillStyle='#fff';x.font='900 34px Noto';x.fillText(m+'m',q[0]+(m%5?30:48),q[1])}const e=g(12.69*k);x.fillStyle='#ffe14a';x.fillRect(e[0]-24,e[1]-4,64,8);
   st.text('約13m',330,640,{size:180,font:'Dela',weight:400,fill:'#ffe14a',scale:pop(t,T3+1.25),max:560});dim(cam,V(-4.7,0,0),V(-4.7,3.7,0),'165cm',{lx:60,ly:-130,size:54,tick:14,lab:pop(t,T3+1.0)})}}
 hud(t,'身体測定');st.vignette(.3);st.note(near?'映像から独自に測った推定値':'公式設定ではなく、映像と仮定からの推定値',1640,31);cap(t,t>=A('3c')-.03?{y:1130,cx:400,max:560}:{})}]);

// ----- 4 本物の水 → 660L -----
const TK=st.scene({bg:'#cfeaf4',amb:.7,sun:2.6,sunPos:[4,9,7]});const s4=TK.s,c4=TK.cam;s4.add(plane('#d7e3e8'));{const w=new THREE.Mesh(new THREE.PlaneGeometry(80,50),K.mat('#bfe0ea',{roughness:.95}));w.position.set(0,24,-6);s4.add(w)}
const TW=1.0*U,TH=1.1*U,TD=.66*U,TY=.5,dg4=D.dragon(),sp4=D.splash(70),pl=D.pool(TW,TH,TD);pl.position.y=TY;s4.add(dg4,sp4,pl);const o4=K.ore(),ct4=K.cat();s4.add(o4,ct4);
{const g=new THREE.MeshPhysicalMaterial({color:'#e8fbff',transparent:true,opacity:.2,roughness:.04,depthWrite:false}),b=new THREE.Mesh(new THREE.BoxGeometry(TW+.1,TH+.25,TD+.1),g);b.position.y=TY+(TH+.25)/2;const e=new THREE.LineSegments(new THREE.EdgesGeometry(b.geometry),new THREE.LineBasicMaterial({color:'#2a6f96'}));e.position.copy(b.position);b.renderOrder=5;s4.add(b,e,K.box(TW+.7,.42,TD+.6,K.mat('#3b4a5c'),0,.24,0,.08),K.box(1.3,.3,.05,K.mat('#0c1820'),0,.24,TD/2+.31,.02))}
const kg=K.label(300,70,()=>{},{k:.0042});kg.position.set(0,.24,TD/2+.35);s4.add(kg);
const F0=A('4b')-.75,F1=Z('4b')-.35;
sm.push([A('4a')-.12,F0,t=>{hk.visible=ct.visible=false;const r=ease(seg(t,A('4a')+.15,A('4a')+.75));body3(t,{real:r});const e=ease(seg(t,A('4a')+.1,F0));const [c,l]=camLine(t);cam.fov=36;cam.position.copy(c.lerp(V(-3.5,17,19),e));cam.lookAt(l.lerp(V(1.0,23.6,0),e));st.draw(s,cam);hud(t,'材質：本物の水');st.vignette(.3);cap(t)}]);
const drop=(t)=>{const u=seg(t,F0,F1),yh=lerp(8.5,-LEN+.6,u),lv=[TY+.02];const sub=clamp((TY+.8-yh)/(LEN)),f=clamp(sub*1.02);const y=TY+f*TH*(1/1.1);return[yh,f,y]}; // 水槽の内寸は1.0×0.66×1.1m。水深1.0mで660L
sm.push([F0,A('5a')-.75,t=>{const [yh,f,y]=drop(t);pl.level(f/1.1,t,1.2);dg4.visible=f<1;dg4.update(d=>V(.16*Math.sin(d*.8-t*7),yh+d,.1*Math.cos(d*.7-t*6)),t,{open:.6,real:.55,lv:y,up:V(0,0,1),ref:V(0,0,1),headDir:V(0,-1,.12),spray:1.2});sp4.visible=f>0&&f<1;sp4.update(V(0,y,0),t,1.3,1.6,1.9);
 o4.stand();o4.position.set(-2.1,.98,.0);o4.rotation.y=.75;o4.head.rotation.set(-.3+.35*f,.1,0);const w=f<1?1:0;o4.L.rotation.set(-2.6*w,0,-.4);o4.R.rotation.set(-2.6*w,0,.4);o4.face.set({open:.75*w+.1,mood:w?.6:.1});ct4.position.set(1.95,0,1.0);ct4.scale.setScalar(.9);ct4.rotation.y=-.7;ct4.pose(t,{});ct4.head.rotation.x=-.4*w;
 kg.redraw((q,a,b)=>{q.fillStyle='#ff5346';q.font='900 52px Noto';q.textAlign='center';q.fillText(f<1?Math.round(f*660)+' kg':'約660 kg',a/2,54)});
 const e=ease(seg(t,F0+.2,F1));c4.fov=36;c4.position.set(lerp(-2.6,.5,e),lerp(5.4,3.2,e),lerp(18.5,16.2,e));c4.lookAt(-.05,lerp(3.2,1.55,e),0);st.draw(s4,c4);
 const q=st.project(V(TW/2+.12,y,TD/2),c4);x.lineWidth=8;x.strokeStyle='#e0322b';x.beginPath();x.moveTo(q[0],q[1]);x.lineTo(q[0]+90,q[1]);x.stroke();
 if(f<1)st.text(Math.round(f*660)+'L',540,400,{size:170,font:'Dela',weight:400,fill:'#fff'});else st.text('約660L',540,400,{size:220,font:'Dela',weight:400,fill:'#ffe14a',scale:pop(t,F1),max:900});
 st.vignette(.15);cap(t)}]);

// ----- 5 浴槽 -----
const TB=st.scene({bg:'#bfe6e2',amb:.7,sun:2.4,sunPos:[4,12,10]}),s5=TB.s,c5=TB.cam;s5.sun.shadow.camera.left=s5.sun.shadow.camera.bottom=-12;s5.sun.shadow.camera.right=s5.sun.shadow.camera.top=12;s5.sun.shadow.camera.updateProjectionMatrix();
{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');g.fillStyle='#cdeeea';g.fillRect(0,0,128,128);g.strokeStyle='#ffffff';g.lineWidth=6;g.strokeRect(0,0,128,128);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(40,40);globalThis.tileTex=t;const w=new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.MeshStandardMaterial({map:t,roughness:.35}));w.position.set(0,6,-1.6);w.receiveShadow=true;s5.add(w)}
const tubs=[0,1,2,3].map(i=>{const b=D.tub({h:.95});b.scale.setScalar(1.25);b.position.set(i%2?.95:-.95,8.1-i*2.0,0);s5.add(b,K.box(3.9,.16,1.9,K.mat('#8a6a4a',{roughness:.7}),b.position.x,b.position.y-.09,0,.03));return b});
const sts=[0,1,2,3].map(()=>{const q=D.stream(.13);s5.add(q);return q});const ducks=[0,1,2,3].map(i=>{const r=i===2?K.cat():K.group(K.sphere(.2,K.mat('#ffd23c',{roughness:.4}),0,.1,0,1,.75,1.25),K.sphere(.13,K.mat('#ffd23c',{roughness:.4}),0,.3,.16),K.box(.11,.04,.12,K.mat('#ff8a2a'),0,.28,.3,.015),K.sphere(.022,K.mat('#111'),-.06,.34,.27),K.sphere(.022,K.mat('#111'),.06,.34,.27));if(i===2){r.scale.setScalar(.72);r.legs.forEach(l=>l.visible=false)}s5.add(r);return r});
const B0=A('5a')-.75,B1=A('5a')+1.45,BF=[.86,.86,.86,.45]; // 各浴槽を満たす時間の配分
const bT=[0,1,2,3].map(i=>B0+.05+i*.6),bE=[0,1,2,3].map(i=>bT[i]+(i<3?.6:.3));
sm.push([B0,A('5b')-.1,t=>{tubs.forEach((b,i)=>{const l=seg(t,bT[i],bE[i])*(i<3?1:.316);b.level(l,t,.9);const y=b.position.y+(.12+.75*l)*1.25;ducks[i].visible=l>.05;ducks[i].position.set(b.position.x+(i%2?-.7:.7)+(i===2?-.1:0),y-(i===2?.35:.03)+.03*Math.sin(t*5+i),.15);ducks[i].rotation.set(0,i%2?.6:-.5,.06*Math.sin(t*4+i));if(i===2)ducks[i].pose(t,{});
  const on=t>bT[i]&&t<bE[i],q=sts[i];q.visible=on;if(on){const e=V(b.position.x,y,0),a=i?V(tubs[i-1].position.x+(i%2?1.75:-1.75),tubs[i-1].position.y+1.15,0):V(b.position.x,16,0);const m=a.clone().lerp(e,.5);m.y=a.y-(i?.1:0)-.2*(i?1:0);if(i){m.x=lerp(a.x,e.x,.55);m.y=a.y+.05}q.set(i?[a,m,e]:[a,m,e],t,1.35)}});
 const e=ease(seg(t,B0,B1-.2));c5.fov=36;c5.position.set(.4*Math.sin(t),lerp(7.2,5.2,e),lerp(15.5,24.2,e));c5.lookAt(lerp(-.7,0,e),lerp(7.2,4.75,e),0);st.draw(s5,c5);c5.updateMatrixWorld();
 tubs.forEach((b,i)=>{const k=pop(t,bE[i]-.03);if(k<=0)return;const q=st.project(V(b.position.x+(i%2?-2.75:2.75),b.position.y+.75,.8),c5);if(i<3)st.text((i+1)+'杯',q[0],q[1],{size:100,font:'Dela',weight:400,fill:'#ffe14a',scale:k});else{st.text('約3割',q[0]-4,q[1],{size:84,font:'Dela',weight:400,fill:'#ffffff',scale:k})}});
 st.text('約3.3杯',540,290,{size:170,font:'Dela',weight:400,fill:'#ffe14a',scale:pop(t,bE[3]+.05),max:800});st.vignette(.15);st.note('お風呂1杯＝200Lで計算',1640,31);cap(t)}]);
// 蛇口で55分
const FC=st.scene({bg:'#cfe7f2',amb:.7,sun:2.4,sunPos:[4,9,7]}),s6=FC.s,c6=FC.cam;s6.add(plane('#d9c3a0'));{const w=new THREE.Mesh(new THREE.PlaneGeometry(40,24),K.mat('#cfe7f2',{roughness:.9}));w.position.set(0,12,-3);s6.add(w)}
const pl6=D.pool(TW,TH,TD),fc=D.faucet(),st6=D.stream(.07),o6=K.ore(),ct6=K.cat(),stl=K.group(K.cyl(.5,.5,.14,K.mat('#e2574c'),0,.72,0),K.cyl(.07,.07,.66,K.mat('#777',{metalness:.6}),0,.36,0),K.cyl(.38,.42,.08,K.mat('#777',{metalness:.6}),0,.04,0));pl6.position.set(1.0,.1,0);{const g=new THREE.MeshPhysicalMaterial({color:'#e8fbff',transparent:true,opacity:.2,roughness:.04,depthWrite:false}),b=new THREE.Mesh(new THREE.BoxGeometry(TW+.1,TH+.25,TD+.1),g);b.position.set(1.0,.1+(TH+.25)/2,0);const e=new THREE.LineSegments(new THREE.EdgesGeometry(b.geometry),new THREE.LineBasicMaterial({color:'#2a6f96'}));e.position.copy(b.position);s6.add(b,e)}
fc.scale.setScalar(1.25);fc.position.set(1.0,3.15,-.75);s6.add(pl6,fc,K.cyl(.12,.12,2.2,K.mat('#dfe5ea',{metalness:.9,roughness:.2}),1.0,2.1,-1.1),st6,o6,ct6,stl);
sm.push([A('5b')-.1,A('6a')-.18,t=>{const T0=A('5b')+.05,T1=Z('5b')-.45,u=ease(seg(t,T0,T1)),mn=55*u;pl6.level(u/1.1,t,.8);const sy=.1+u*TH/1.1;st6.visible=u<1;st6.set([V(1,3.55,.12),V(1,3.0,.12),V(1,sy,.12)],t);
 stl.position.set(-1.55,0,.5);o6.sit();const nod=seg(t,T0+1,T0+1.6);o6.position.set(-1.55,.86,.5);o6.rotation.y=.55;o6.body.rotation.x=.1+.12*nod+.05*Math.sin(t*3)*nod;o6.head.rotation.set(.35*nod+.06*Math.sin(t*3),.0,.18*nod);o6.L.rotation.set(-.6,0,-.2);o6.R.rotation.set(-.6,0,.2);if(u>=1){o6.head.rotation.set(-.05,0,0);o6.body.rotation.x=0}o6.face.set({open:u>=1?.5:.1*nod,mood:-.2,blink:nod>.4&&u<1});ct6.position.set(-.35,0,1.6);ct6.rotation.y=-.3;ct6.pose(t,{sleep:u<1?nod:0,awake:nod<.4||u>=1});
 const e=seg(t,A('5b')-.1,A('6a')-.18);s6.background.set('#cfe7f2');c6.fov=36;c6.position.set(lerp(-1.6,.6,e),3.4,16.8);c6.lookAt(-.1,1.9,0);st.draw(s6,c6);
 // 窓の外の時間の代わりに大きな時計
 x.save();x.translate(275,400);x.scale(.8,.8);x.fillStyle='#fff';x.strokeStyle='#26334a';x.lineWidth=16;x.beginPath();x.arc(0,0,215,0,7);x.fill();x.stroke();x.beginPath();x.moveTo(0,0);x.arc(0,0,200,-Math.PI/2,-Math.PI/2+mn/60*Math.PI*2);x.closePath();x.fillStyle='rgba(44,159,230,.4)';x.fill();for(let i=0;i<12;i++){x.save();x.rotate(i*Math.PI/6);x.fillStyle='#26334a';x.fillRect(-5,-200,10,i%3?22:38);x.restore()}x.lineCap='round';x.strokeStyle='#e0322b';x.lineWidth=12;x.beginPath();x.moveTo(0,0);x.lineTo(Math.sin(mn/60*6.283)*180,-Math.cos(mn/60*6.283)*180);x.stroke();x.restore();
 const k=t<T1?1:pop(t,T1);st.text(u<1?Math.floor(mn)+'分':'約55分',705,400,{size:u<1?140:150,font:'Dela',weight:400,fill:u<1?'#fff':'#ffe14a',scale:k});
 st.vignette(.15);st.note('蛇口は1分に12Lで計算（東京都水道局の目安）',1640,31);cap(t)}]);

// ===== 6 料金発表 =====
const G0=A('6a')-.18,GR=Z('6a')+.05,GS=Z('6a')+1.25,GO=Z('6a')+1.85; // 伝票登場 / 静寂 / 発表
const AW=st.scene({bg:'#140a1e',amb:.18,sun:1.2,sunPos:[0,8,10]}),s7=AW.s,c7=AW.cam;s7.add(plane('#3a1420',60,60,{roughness:.25,metalness:.3}));{const cu=K.mat('#8c1626',{roughness:.7});for(let i=-9;i<=9;i++)s7.add(K.cyl(.62,.7,20,cu,i*1.05,9,-4.5,20));for(let i=0;i<3;i++)s7.add(K.cyl(3.6-i*.6,3.8-i*.6,.28,K.mat(i%2?'#e2b13c':'#f3efe6',{metalness:i%2?.6:0,roughness:.3}),0,.14+i*.28,0,64))}
const spots=[-1,1,0].map(i=>{const l=new THREE.SpotLight(i?'#ffd9a0':'#ffffff',260,40,.26,.6,1.4);l.position.set(i*7,15,8);s7.add(l,l.target);return l});const cone7=[-1,1].map(i=>{const g=new THREE.ConeGeometry(2.4,18,32,1,true);g.translate(0,-9,0);const m=new THREE.Mesh(g,basic('#ffdf9e',{transparent:true,opacity:.1,side:2,depthWrite:false,blending:THREE.AdditiveBlending}));m.position.set(i*6,16,-1);s7.add(m);return m});
const bill=K.label(760,1000,(q,w,h)=>{q.fillStyle='#fffdf5';q.fillRect(0,0,w,h);q.fillStyle='#1c5fb0';q.fillRect(0,0,w,150);q.fillStyle='#fff';q.font='400 84px Dela';q.textAlign='center';q.fillText('水道料金',w/2,106);q.fillStyle='#223';q.textAlign='left';q.font='900 54px Noto';q.fillText('品名　水の龍　1匹',56,250);q.fillText('使用量　約660L',56,345);q.strokeStyle='#1c5fb0';q.lineWidth=6;q.strokeRect(40,420,w-80,380);q.font='900 44px Noto';q.fillText('ご請求額',64,484);q.font='700 36px NotoB';q.fillText('※計算上の架空の伝票です',170,880)},{k:.0058});bill.material.side=2;
const bg=new THREE.Group();bg.add(bill);s7.add(bg);const cov=K.box(3.95,2.15,.12,K.mat('#d23a3a',{roughness:.5}),0,-.64,.12,.05);bg.add(cov,K.box(4.7,6.1,.1,K.mat('#d9b04a',{metalness:.7,roughness:.3}),0,0,-.08,.05));const qm=K.label(300,300,(q,w,h)=>{q.fillStyle='#fff';q.font='400 230px Dela';q.textAlign='center';q.fillText('？',w/2,235)},{k:.0062});qm.position.set(0,-.64,.2);bg.add(qm);
const COIN=[[50,1],[10,4],[1,3]].flatMap(([v,n])=>Array(n).fill(v)),coins=COIN.map((v,i)=>{const r={50:.33,10:.36,1:.31}[v],m=K.mat(v===10?'#b8703a':'#d5dade',{metalness:.55,roughness:.35}),g=K.group();const c=K.cyl(r,r,.07,m,0,0,0,40);c.rotation.x=Math.PI/2;g.add(c);const l=K.label(100,100,(q)=>{q.fillStyle=v===10?'#4a2508':'#3a4550';q.font='900 58px Noto';q.textAlign='center';q.fillText(v,50,70)},{k:.0052});l.position.z=.045;g.add(l);s7.add(g);return g});
const o7=K.ore(),h7=K.hakaru(),ct7=K.cat(),ms7=D.meterSensor();h7.setSensor(ms7);h7.slot.position.set(0,.92,0);ms7.scale.setScalar(.8);s7.add(o7,h7);
sm.push([G0,A('7a')-1.2,t=>{const sil=t>=GS&&t<GO,done=t>=GO,b=outBounce(seg(t,GR,GR+.55));bg.position.set(0,lerp(15,4.55,b),.6);bg.rotation.set(-.03,(1-b)*2.2,.012*Math.sin(t*60)*(t>GR+.55&&t<GS?1:0));
 const off=outCubic(seg(t,GO,GO+.12));cov.visible=qm.visible=off<1;cov.position.y=-.64-off*3;qm.position.y=-.64-off*3;
 spots.forEach((l,i)=>{const sp=i<2&&!sil&&!done?Math.sin(t*4.2+i*2.6)*3.4:0;l.target.position.set(sp,i<2?3.2:4,.5);l.intensity=(i===2?(t>GR?230:60):(sil?20:done?120:260))});cone7.forEach((m,i)=>{m.rotation.z=(i?-1:1)*(.33+.24*Math.sin(t*4.2+i*2.6)*(sil||done?0:1));m.material.opacity=sil?.02:done?.04:.12});
 o7.stand();o7.scale.setScalar(.72);o7.position.set(-1.95,1.0,2.6);o7.rotation.y=.75;const pr=!done&&t>GR;o7.L.rotation.set(pr?-2.0:0,0,pr?.55:-.2);o7.R.rotation.set(pr?-2.0:0,0,pr?-.55:.2);o7.L.elbow.rotation.x=o7.R.elbow.rotation.x=pr?-.7:0;o7.body.rotation.z=pr&&!sil?.02*Math.sin(t*50):0;o7.head.rotation.set(-.15,done?.0:.1,0);o7.face.set({open:done?0:pr?.5:.15,mood:done?0:-.5,blink:done&&((t-GO)%1.1)>1.0});
 h7.scale.setScalar(.72);h7.position.set(1.85,.29,2.6);h7.rotation.y=-.6;h7.talk(st.amp('hakaru',t),t);h7.L.rotation.set(0,0,-.18);h7.R.rotation.set(0,0,.18);ms7.spin(t*(done?0:9));ct7.scale.setScalar(.7);ct7.position.set(.95,0,4.2);ct7.rotation.y=done?-.25:3.0;ct7.pose(t,{});
 COIN.forEach((v,i)=>{const a=GO+.35+i*.07,e=seg(t,a,a+.35);const c=coins[i];c.visible=e>0;c.scale.setScalar(.75);c.position.set(-.78+(i%4)*.52,lerp(4.4,i<4?1.75:1.2,outBounce(e)),3.1);c.rotation.set(-.12,(1-e)*9,0)});
 const e=ease(seg(t,G0,GR)),z=ease(seg(t,GR+.3,GS)),y=outCubic(seg(t,GO,GO+.25));c7.fov=36;c7.position.set(lerp(-3.4,0,e),lerp(8,4.4,e),lerp(21,18.6,e)-z*2.4-y*.5+seg(t,GO,A('7a'))*.0);if(t>GR+.2&&t<GS)c7.position.x+=shake(t,GR+.22,.3);c7.lookAt(0,lerp(3.2,3.9,e),0);st.draw(s7,c7);st.glow(done?.12:.35);
 st.vignette(sil?.75:.4);
 if(done){const q=st.project(V(0,3.9,.75),c7);st.text('約93円',540,q[1],{size:250,font:'Dela',weight:400,fill:'#e0322b',stroke:'#ffffff',sw:.16,scale:t<GO+.12?1.25-.25*seg(t,GO,GO+.12):1,max:900})}
 if(!done&&t<GR+.05){st.text('料金発表',540,330,{size:150,font:'Dela',weight:400,fill:'#ffd65a',stroke:'#4a0d16',scale:pop(t,G0+.15,.4)})}
 if(done){const k=1;st.panel(110,205,860,196,20,'rgba(8,14,34,.9)','#ffe14a',6);x.textAlign='center';x.textBaseline='middle';x.fillStyle='#ffe14a';x.font='900 56px Noto';x.fillText('東京23区・上水のみ・税込概算',540,264,820);x.fillStyle='#fff';x.font='700 36px NotoB';x.fillText('3人世帯が追加で使った分。下水道込みなら約170円',540,346,820)}
 cap(t,{y:t>GO?1345:1420})}]);

// ===== 7 風呂場 =====
const C0=A('7a')-1.2,CS=Z('7a')+.42,PL=Z('7b')+.42; // 構え / 妻で停止 / 栓
const BR=st.scene({bg:'#8fc9cf',amb:.6,sun:2.5,sunPos:[4,9,8],fov:40}),s8=BR.s,c8=BR.cam;{const t=globalThis.tileTex.clone();t.repeat.set(24,16);t.needsUpdate=true;const w=new THREE.Mesh(new THREE.PlaneGeometry(24,16),new THREE.MeshStandardMaterial({map:t,roughness:.3}));w.position.set(0,8,-3);w.receiveShadow=true;const f=plane('#9fb7bd',24,24,{map:t,roughness:.35});s8.add(w,f);s8.add(K.box(1.9,1.5,.12,K.mat('#ffffff'),2.1,5.3,-2.95,.05));const g=new THREE.Mesh(new THREE.PlaneGeometry(1.65,1.25),basic('#26406e'));g.position.set(2.1,5.3,-2.87);s8.add(g)}
const TX=.75,tb8=D.tub({w:3.7,h:1.45,d:1.9,glass:false});tb8.position.set(TX,0,-.9);s8.add(tb8);const fc8=D.faucet();fc8.position.set(TX+1.0,2.0,-2.85);fc8.scale.setScalar(1.35);s8.add(fc8);const st8=D.stream(.09);s8.add(st8);
// 栓と排水口（浴槽の手前の縁の外からでも分かるよう、寄りの別カットを作る）
const o8=K.ore(),k8=D.katana('#e8f4fb',.12),wf=D.wife(),ct8=K.cat();o8.R.elbow.add(k8);k8.position.set(0,-.42,.05);k8.rotation.x=Math.PI/2;s8.add(o8,wf,ct8);const dg8=D.dragon({rings:180}),sp8=D.splash(80);s8.add(dg8,sp8);const arc8=[0,1].map(i=>{const m=new THREE.Mesh(new THREE.TorusGeometry(2.0+i*.3,.14,8,60,Math.PI*1.3),D.water({su:9}));s8.add(m);return m});
const plug=()=>{const g=K.group(K.cyl(.2,.17,.16,K.mat('#23262e',{roughness:.5}),0,0,0),K.cyl(.24,.24,.05,K.mat('#23262e',{roughness:.5}),0,.09,0));const r=new THREE.Mesh(new THREE.TorusGeometry(.07,.016,8,24),K.mat('#d5dade',{metalness:.9,roughness:.2}));r.position.y=.17;g.add(r);return g};const pg=plug();wf.R.elbow.add(pg);pg.position.set(0,-.6,.08);pg.scale.setScalar(1.1);
const wall8=(t,k)=>{x.save();x.globalAlpha=k*.82;const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0a1330');g.addColorStop(.55,'rgba(10,19,48,.35)');g.addColorStop(1,'#0a1330');x.fillStyle=g;x.fillRect(0,0,W,H);x.restore()};
const spiral=S=>{const e=S/2.5;return V(-.55+2.25*Math.cos(e),.6+S*.155,.35+1.75*Math.sin(e))};
sm.push([C0,PL-.32,t=>{const ep=t<CS,TT=Math.min(t,CS);const a=ease(seg(t,C0+.45,A('7a')-.05)),b=outCubic(seg(t,A('7a')+.35,A('7a')+.55));
 o8.stand();o8.position.set(-.55,.98-.18*a,.35);if(ep){o8.rotation.y=lerp(-.35,.25,b);o8.body.rotation.set(.1-.15*b,lerp(-.3,.25,b),0);o8.R.rotation.set(lerp(-1.2,-2.75,a)*(1-b)-1.4*b,0,lerp(.2,.5,a)+.2*b);o8.R.elbow.rotation.x=lerp(-.4,-.8,a)*(1-b)-.1*b;o8.L.rotation.set(lerp(-1.2,-2.3,a)*(1-b)+.4*b,0,lerp(-.2,.6,a)*(1-b)-.9*b);o8.legs[0].rotation.set(-.5*a,0,-.2*a);o8.legs[0].knee.rotation.x=.5*a;o8.legs[1].rotation.set(.4*a,0,.25*a);o8.legs[1].knee.rotation.x=.25*a;o8.head.rotation.set(0,lerp(.3,-.2,b),0);o8.face.set({open:t<A('7a')-.05?0:Math.max(.25,st.amp('ore',t)),mood:-1})}
 else{o8.body.rotation.set(-.03,.12,0);o8.R.rotation.set(-1.4,0,.7);o8.R.elbow.rotation.x=-.1;o8.L.rotation.set(.2,0,-.5);o8.rotation.y=lerp(.25,.55,ease(seg(t,CS+.2,CS+.5)));o8.head.rotation.set(0,.25,0);o8.face.set({open:.12,mood:-.1,blink:((t-CS)%1.3)>1.2})}
 const S=lerp(-6,17.6,Math.pow(seg(t,A('7a')+.35,CS-.25),.7));dg8.visible=ep&&t>A('7a')+.35;if(dg8.visible)dg8.update(d=>spiral(S-d),t,{open:.65,headDir:S>15?V(-.45,-.1,1):null,spray:1.4,scale:.72});arc8.forEach((m,i)=>{m.visible=ep&&t>A('7a')-.35&&t<A('7a')+.75;m.position.set(-.55,2.1,.35);m.rotation.set(1.2+.2*i,.3*i,-t*13-i*2);m.scale.setScalar(.8+.6*seg(t,A('7a')-.35,A('7a')+.75));m.material.uniforms.t.value=t});sp8.visible=dg8.visible;sp8.update(V(-.55,.05,.35),t,1.2,3,2.2);
 // 蛇口の水は出たまま、栓がないので溜まらない
 st8.set([V(TX+1,2.5,-1.98),V(TX+1,1.8,-1.98),V(TX+1,.15,-1.98)].map(p=>p.add(V(0,0,.35))),t);tb8.level(0,t);
 const wk=ease(seg(t,CS+.05,CS+.62)),bow=ease(seg(t,Z('7b')-.75,Z('7b')-.05));wf.visible=t>CS;wf.position.set(lerp(6.2,1.85,wk),1.62+.07*Math.abs(Math.sin(t*10))*(wk<1&&wk>0?1:0),1.05-bow*.15);wf.rotation.set(0,lerp(-1.3,lerp(-.35,-2.6,bow),wk),0);wf.L.rotation.set(0,0,-.2);wf.R.rotation.set(lerp(-1.0,-1.25,bow)*wk,0,.25);wf.R.elbow.rotation.x=lerp(-1.2,-.1,bow);wf.head.rotation.set(bow*.35,lerp(-.3,0,wk),0);wf.face.set({open:st.amp('wife',t)*.5,mood:0,blink:((t+.4)%2.3)<.1,wide:.7});
 ct8.scale.setScalar(.85);ct8.position.set(-1.75,0,1.9);ct8.rotation.y=ep?.9:lerp(.9,1.35,seg(t,CS+.3,CS+.6));ct8.pose(t,{});
 const e=seg(t,C0,A('7a')),z=outCubic(seg(t,A('7a')+.35,A('7a')+.8)),w=ease(seg(t,CS,CS+.5));c8.fov=40;const p=V(-2.2,1.5,6.6).lerp(V(-1.2,1.3,5.6),e).lerp(V(-1.6,1.6,11.6),z).lerp(V(.75,2.9,13.4),w),l=V(-.45,2.5,0).lerp(V(0,2.75,0),z).lerp(V(.75,2.0,0),w);p.x+=shake(t,A('7a')+.36,.35);c8.position.copy(p);c8.lookAt(l);if(ep)c8.rotateZ(-.08*(1-z));st.draw(s8,c8);
 if(ep){wall8(t,seg(t,C0+.2,C0+.6));st.glow(.35);speed(t,.22+.3*seg(t,A('7a')-.1,A('7a')));st.flash(t,A('7a')+.33,.12);st.vignette(.5)}else st.vignette(.12);
 if(t>=A('7a')-.03&&t<CS)st.text('水の呼吸！！',510,1400,{size:150,font:'Dela',weight:400,fill:'#ffe14a',scale:(.8+.2*pop(t,A('7a')-.03,.14))*(1+.02*Math.sin(t*60)),rot:-.05,max:860});cap(t,{skip:['7a']})}]);
// 栓の寄り
const PG=st.scene({bg:'#eef6f8',amb:.75,sun:2.2,sunPos:[3,8,4]}),s9=PG.s,c9=PG.cam;{s9.add(plane('#f3f9fb',30,30,{roughness:.18}));const r=new THREE.Mesh(new THREE.TorusGeometry(.62,.09,16,64),K.mat('#cfd7dd',{metalness:.95,roughness:.15}));r.rotation.x=Math.PI/2;r.position.y=.03;s9.add(r,K.cyl(.56,.56,.02,K.mat('#0e1318'),0,.012,0));const wb=new THREE.Mesh(new THREE.PlaneGeometry(30,10),K.mat('#e2eef2',{roughness:.3}));wb.position.set(0,5,-5);s9.add(wb)}
const p9=plug();p9.scale.setScalar(2.55);const hd=K.group();{const sk=K.mat('#f6c9a6'),sl=K.mat('#e08aa6',{roughness:.8});hd.add(K.sphere(.42,sk,0,0,0,1,.8,.9),K.capsule(.11,.36,sk,-.2,-.34,.16,.25,0,.12),K.capsule(.11,.36,sk,.02,-.38,.2,.25,0,0),K.capsule(.11,.34,sk,.22,-.33,.14,.25,0,-.12),K.capsule(.12,.26,sk,-.1,-.28,-.26,-.3,0,.3),K.capsule(.26,1.0,sk,.35,.75,-.1,0,0,-.45),K.capsule(.42,1.6,sl,1.1,2.2,-.15,0,0,-.5))}s9.add(p9,hd);
const rip=[0,1,2].map(()=>{const m=new THREE.Mesh(new THREE.RingGeometry(.97,1,64),basic('#7fc4e8',{transparent:true}));m.rotation.x=-Math.PI/2;m.position.y=.02;s9.add(m);return m}),flow=[0,1,2,3,4].map(i=>{const q=D.stream(.05);s9.add(q);return q});
sm.push([PL-.32,1e9,t=>{const e=seg(t,PL-.3,PL),tw=ease(seg(t,PL,PL+.22)),up=ease(seg(t,PL+.45,PL+.75));p9.position.y=lerp(1.6,.17,ease(e))-.1*tw;p9.rotation.y=tw*1.4;hd.position.set(0,p9.position.y+1.02+up*4,0);hd.rotation.y=tw*.5;
 flow.forEach((q,i)=>{q.visible=t<PL;const a=i*1.257+.4;q.set([0,1,2,3].map(j=>{const r=4.2-j*1.22,b=a+j*.35+t*.4;return V(Math.cos(b)*r,.05,Math.sin(b)*r)}),t,1-.0*e)});rip.forEach((m,i)=>{const u=seg(t,PL+.05+i*.09,PL+.6+i*.09);m.scale.setScalar(.7+u*2.4);m.material.opacity=u>0?(1-u)*.9:0});
 c9.fov=36;const z=seg(t,PL,PL+1.1);c9.position.set(-.8,4.9-.25*z,7.6-.4*z);c9.lookAt(.15,.75,0);st.draw(s9,c9);st.vignette(.15);
 if(t>PL)st.text('キュッ',430,520,{size:190,font:'Dela',weight:400,fill:'#fff',stroke:'#1c5fb0',scale:pop(t,PL,.16),rot:-.12});cap(t)}]);

return t=>{const e=sm.find(q=>t>=q[0]&&t<q[1])||sm.at(-1);x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.clearRect(0,0,W,H);sparks.visible=true;e[2](t);return st.cv.toDataURL('image/jpeg',.95).split(',')[1]}
}
