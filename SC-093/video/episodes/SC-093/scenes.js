import * as THREE from 'three';
import * as K from '/lib/chars.js';
import * as D from '/lib/dragon.js';
import {clamp,lerp,seg,ease,outBack,outCubic,outBounce,hash,pop} from '/lib/util.js';
import {makeStage,W,H,SP} from '/lib/stage.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export async function init(tl){
const st=makeStage(tl),{x,L}=st,A=id=>L[id].t0,Z=id=>L[id].t1;
const room=(s,wall='#f2c879',floor='#b9784a',base='#fff3d6',zw=-3.6)=>{const f=new THREE.Mesh(new THREE.PlaneGeometry(40,40),K.mat(floor,{roughness:.75}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;const w=new THREE.Mesh(new THREE.PlaneGeometry(40,24),K.mat(wall,{roughness:.95}));w.position.set(0,12,zw);w.receiveShadow=true;s.add(f,w,K.box(40,.35,.1,K.mat(base),0,.17,zw+.05,.02));for(let i=-8;i<9;i++){const l=new THREE.Mesh(new THREE.PlaneGeometry(.025,40),new THREE.MeshBasicMaterial({color:'#000',transparent:true,opacity:.14}));l.rotation.x=-Math.PI/2;l.position.set(i*.75,.004,0);s.add(l)}};
const say=(o,t,m={})=>o.face.set({open:st.amp('ore',t),blink:((t+1.6)%2.9)<.1,...m});
const sm=[];
// ===== 分析画面の共通部品 =====
const cap=(t,o={})=>st.caption(t,{y:1440,cx:510,max:850,...o});
const FX=40,FY=280,FW=1000,FH=680;
const pin=(cam,v)=>{const q=v.clone().project(cam);return[FX+(q.x+1)/2*FW,FY+(1-q.y)/2*FH]};
const hud=(t,s,a=1)=>{if(a<=0)return;x.save();x.globalAlpha=a;x.strokeStyle='rgba(125,240,255,.8)';x.lineWidth=6;for(const [a,b,c,d]of[[60,190,1,1],[1020,190,-1,1]]){x.beginPath();x.moveTo(a,b+60*d);x.lineTo(a,b);x.lineTo(a+60*c,b);x.stroke()}x.font='900 40px Noto';x.textAlign='left';x.textBaseline='middle';x.lineJoin='round';x.lineWidth=8;x.strokeStyle='rgba(6,18,46,.8)';x.strokeText(s,95,232);x.fillStyle='#7df0ff';x.fillText(s,95,232);x.fillStyle=(t*2%1)<.6?'#ff5a4d':'rgba(255,90,77,.25)';x.beginPath();x.arc(968,232,13,0,7);x.fill();x.restore()};
const desk=()=>{x.fillStyle='#0b1c42';x.fillRect(0,0,W,H);x.strokeStyle='rgba(110,200,255,.13)';x.lineWidth=2;for(let i=0;i<20;i++){x.beginPath();x.moveTo(i*60,0);x.lineTo(i*60,H);x.stroke()}for(let i=0;i<33;i++){x.beginPath();x.moveTo(0,i*60);x.lineTo(W,i*60);x.stroke()}};
const rim=()=>st.panel(FX,FY,FW,FH,20,null,'#7df0ff',7);
const inF=f=>{x.save();x.beginPath();x.roundRect(FX,FY,FW,FH,20);x.clip();f();x.restore()};
const poly=(P,k,c,w=9)=>{const n=P.length-1,m=n*clamp(k);if(m<=0)return;for(const [lw,col]of[[w+9,'rgba(4,10,28,.7)'],[w,c]]){x.lineWidth=lw;x.strokeStyle=col;x.lineCap=x.lineJoin='round';x.beginPath();x.moveTo(...P[0]);for(let i=1;i<=Math.floor(m);i++)x.lineTo(...P[i]);const j=Math.floor(m);if(j<n)x.lineTo(lerp(P[j][0],P[j+1][0],m-j),lerp(P[j][1],P[j+1][1],m-j));x.stroke()}};
const boxAt=(a,b,w,h,k,c)=>poly([[a-w,b-h],[a+w,b-h],[a+w,b+h],[a-w,b+h],[a-w,b-h]],k,c,8);
const row=(y,k,c,a,b)=>{if(k<=0)return;x.save();x.globalAlpha=clamp(k);x.translate((1-clamp(k))*-60,0);st.panel(60,y-46,960,92,16,'rgba(6,18,46,.92)',c,5);x.textBaseline='middle';x.textAlign='left';x.font='900 40px Noto';x.fillStyle=c;x.fillText(a,90,y+2);x.textAlign='right';x.font='400 46px Dela';x.fillStyle='#fff';x.fillText(b,990,y+2);x.restore()};
const R1=1040,R2=1146,R3=1252,on=(t,a)=>seg(t,a,a+.25);
const note=s=>st.note(s,1610,29);
const tag=(s,k=1)=>{if(k<=0)return;x.save();x.globalAlpha=clamp(k);x.font='900 46px Noto';const w=x.measureText(s).width+64;st.panel(60,196,w,86,14,'#c8242b','#fff',6);x.fillStyle='#fff';x.textAlign='left';x.textBaseline='middle';x.fillText(s,92,241);x.restore()};
// ===== 小道具 =====
const wood=K.mat('#e0b070',{roughness:.6}),wood2=K.mat('#c98f4e',{roughness:.6}),red=K.mat('#e0322b',{roughness:.22});
const kendama=(k=1)=>{const g=new THREE.Group(),ken=K.group(K.cyl(.045,.06,.62,wood,0,.0,0),K.cyl(.008,.045,.14,wood,0,.38,0),K.cyl(.1,.06,.09,wood2,0,-.34,0));const r=K.cyl(.075,.075,.34,wood2,0,.14,0);r.rotation.z=Math.PI/2;const a=K.cyl(.15,.09,.09,wood2,.2,.14,0),b=K.cyl(.12,.08,.08,wood2,-.2,.14,0);a.rotation.z=-Math.PI/2;b.rotation.z=Math.PI/2;ken.add(r,a,b);
 const ball=K.group(K.sphere(.21,red),K.cyl(.05,.05,.02,K.mat('#4a1512'),0,-.205,0));const str=new THREE.Mesh(new THREE.CylinderGeometry(.01,.01,1,6),K.mat('#fff'));g.add(ken,ball,str);g.ball=ball;g.scale.setScalar(k);
 // u:0=ぶら下がり 1=けん先に乗る。miss=1なら乗らずに落ちる
 g.set=(u,sw=0)=>{const q=ease(clamp(u));ball.position.set(sw+Math.sin(q*Math.PI)*.42,lerp(-.62,.56,q)+Math.sin(q*Math.PI)*.35,.06+.22*Math.sin(q*Math.PI));link()};
 const link=()=>{const a=V(0,.14,.02),b=ball.position,d=b.clone().sub(a);str.position.copy(a).addScaledVector(d,.5);str.scale.y=d.length();str.quaternion.setFromUnitVectors(V(0,1,0),d.normalize())};g.link=link;g.set(0);return g};
const hold=(o,kd,side='R',dy=.18)=>{o.updateMatrixWorld(true);const p=o[side].elbow.localToWorld(V(0,-.44,.06));kd.position.copy(p).add(V(0,dy,.06));return p};
const mic=()=>{const g=K.group(K.cyl(.06,.045,.42,K.mat('#22252c',{metalness:.5}),0,-.2,0),K.sphere(.12,K.mat('#b9c0c8',{metalness:.7,roughness:.3}),0,.08,0),K.cyl(.075,.075,.04,K.mat('#ffd23c'),0,.0,0));return g};
const micUp=(o,m)=>{o.R.rotation.set(-1.0,0,-.12);o.R.elbow.rotation.set(-1.55,0,-.55);o.updateMatrixWorld(true);const p=o.R.elbow.localToWorld(V(0,-.44,.03));m.position.copy(p).add(V(0,.16,.05));m.rotation.set(-.35,0,.25)};
// 猫に「耳をふさぐ前足」をつける
const cat=()=>{const c=K.cat(),o=K.mat('#e9923b',{roughness:.8}),w=K.mat('#fff4e4',{roughness:.8});c.paws=[-1,1].map(s=>{const g=K.group(K.capsule(.1,.62,o,s*.56,-.02,.12,0,0,s*.22),K.sphere(.16,w,s*.36,.42,.08,1,1,.9));c.head.add(g);return g});c.cover=k=>{c.paws.forEach((g,i)=>{g.visible=k>.02;g.position.set(0,-.9*(1-k),0)});c.head.children.filter(q=>q.geometry?.type==='ConeGeometry').forEach(q=>q.scale.y=1-.45*k);c.legs[0].visible=c.legs[1].visible=k<.5};c.cover(0);return c};
const flat=(c,o={})=>new THREE.MeshBasicMaterial({color:c,toneMapped:false,...o});
const glowTex=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.35,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,128,128);return new THREE.CanvasTexture(c)})();
const halo=(c,k)=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:c,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));s.scale.setScalar(k);return s};
// 音が広がる輪(下手な歌)
const waves=(cx,cy,t,a)=>{for(let i=0;i<5;i++){const p=((t-a)*1.7+i/5)%1;if(t-a<i/9)continue;x.save();x.translate(cx,cy);x.globalAlpha=(1-p)*.8;x.lineWidth=10+10*(1-p);x.strokeStyle=i%2?'#ff5a4d':'#b06cff';x.beginPath();for(let k=0;k<=80;k++){const q=k/80*6.283,r=120+p*760+(22+26*p)*Math.sin(q*13+t*30);x.lineTo(Math.cos(q)*r,Math.sin(q)*r)}x.closePath();x.stroke();x.restore()}};
// ===== 大みそかの居間 =====
const living=()=>{const S=st.scene({bg:'#f2c879',fov:38,sun:2.3}),{s,cam}=S;room(s,'#eec27c','#c9a86a');
 // 窓(夜)
 s.add(K.box(1.7,2,.12,K.mat('#fff'),1.35,3.3,-3.5,.05));const nw=new THREE.Mesh(new THREE.PlaneGeometry(1.45,1.75),flat('#152552'));nw.position.set(1.35,3.3,-3.43);s.add(nw);const mo=new THREE.Mesh(new THREE.CircleGeometry(.2,30),flat('#fff3b8'));mo.position.set(1.65,3.75,-3.42);s.add(mo,K.box(.07,1.8,.05,K.mat('#fff'),1.35,3.3,-3.4,.01),K.box(1.5,.07,.05,K.mat('#fff'),1.35,3.3,-3.4,.01));
 // テレビ(架空の番組)
 s.add(K.box(2.5,.7,.8,K.mat('#8a5a34'),-1.35,.35,-3.0,.05),K.box(2.2,1.45,.14,K.mat('#16181d'),-1.35,1.62,-3.05,.06));
 const tv=K.label(400,260,()=>{}, {k:.005});tv.position.set(-1.35,1.63,-2.96);s.add(tv);
 const tvd=t=>tv.redraw((c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#5b1fa0');g.addColorStop(1,'#ff5d8f');c.fillStyle=g;c.fillRect(0,0,w,h);for(let i=0;i<5;i++){c.fillStyle=`hsla(${(i*70+t*90)%360},95%,70%,.4)`;c.beginPath();c.moveTo(40+i*80,0);c.lineTo(40+i*80+90*Math.sin(t*2+i),h);c.lineTo(100+i*80+90*Math.sin(t*2+i),h);c.fill()}c.fillStyle='#2a0f3f';c.fillRect(0,h-46,w,46);c.beginPath();c.arc(200,130,24,0,7);c.fill();c.fillRect(178,150,44,76);c.fillStyle='#fff';c.font='900 34px Noto';c.textAlign='center';c.fillText('大みそか歌まつり',200,46)});
 // こたつ
 const ko=K.group(K.box(2.5,.62,1.7,K.mat('#c0453f',{roughness:1}),0,.31,0,.2),K.box(2.05,.1,1.35,K.mat('#a5673a'),0,.7,0,.04));for(let i=0;i<4;i++)ko.add(K.box(.12,.63,1.72,K.mat('#f3e2c0',{roughness:1}),-.9+i*.6,.315,0,.05));
 [[.55,.2],[.75,.05],[.62,.02,1]].forEach(([a,b,u])=>ko.add(K.sphere(.13,K.mat('#ff9a2e',{roughness:.6}),a,u?1.02:.86,b,1,.85,1)));ko.position.set(-.85,0,-.75);s.add(ko);
 const wf=D.wife();wf.scale.setScalar(.82);wf.position.set(-1.35,.88,-1.55);wf.rotation.y=.25;s.add(wf);
 const bowl=K.group(K.cyl(.24,.13,.2,K.mat('#23344f'),0,.1,0),K.cyl(.21,.21,.02,K.mat('#7a4a22'),0,.19,0));bowl.position.set(-1.25,.75,-.45);s.add(bowl);
 const nood=[0,1,2].map(i=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.018,.018,1,6),K.mat('#d8c39a'));s.add(m);return m}),hs=K.mat('#b3402e'),chop=[0,1].map(i=>{const m=K.cyl(.016,.012,.7,hs);s.add(m);return m});
 const eat=(t,k=1)=>{wf.L.rotation.set(-.8,0,.1);wf.L.elbow.rotation.x=-.7;wf.R.rotation.set(-1.05,0,-.25);wf.R.elbow.rotation.x=-.95-.08*Math.sin(t*6)*k;wf.updateMatrixWorld(true);const h=wf.R.elbow.localToWorld(V(0,-.46,.05)),mo=wf.head.localToWorld(V(0,-.26,.64));chop.forEach((c,i)=>{const e=mo.clone().add(V(-.02+i*.05,-.02,.06)),d=e.clone().sub(h);c.position.copy(h).addScaledVector(d,.5);c.scale.y=d.length()/.7;c.quaternion.setFromUnitVectors(V(0,1,0),d.normalize())});const b=V(-1.25,.95,-.45);nood.forEach((n,i)=>{n.visible=k>0;const a=mo.clone().add(V(-.04+i*.04,-.02,.05)),q=b.clone().add(V(-.06+i*.06+.02*Math.sin(t*18+i),0,0)),d=q.clone().sub(a);n.position.copy(a).addScaledVector(d,.5);n.scale.y=d.length();n.quaternion.setFromUnitVectors(V(0,1,0),d.normalize())})};
 const o=K.ore(),c=cat(),m=mic();o.position.x=.75;c.scale.setScalar(.95);c.position.set(-.55,0,1.05);c.rotation.y=.3;s.add(o,c,m);
 return{s,cam,o,c,m,wf,eat,tvd}};
const lk=(cam,p,t,k)=>{const d=.27;st.look(cam,[p[0],p[1]-d,p[2]],[t[0],t[1]-d,t[2]],k)};
const LV=living();
const sing=(t,a,b)=>{const {o,m,c}=LV,k=seg(t,a,a+.12);o.head.rotation.set(-.28*k,0,.05*Math.sin(t*31)*k);o.L.rotation.set(-.3,0,-1.5*k+.06*Math.sin(t*37));o.body.rotation.z=.04*Math.sin(t*23)*k;o.face.set({open:Math.max(.9*k,.2),mood:-1,wide:1.25,blink:1})};
const T1b=A('1b')-.12,T2=A('2')-.18,T3=A('3a')-.2;
sm.push([0,T3,t=>{const {s,cam,o,c,m,wf,eat,tvd}=LV;tvd(t);eat(t,1);o.stand();o.position.set(.75,.98,.25);o.rotation.y=-.12;o.legs.forEach(l=>l.rotation.x=0);m.visible=true;micUp(o,m);wf.face.set({mood:-.1,blink:(t%2.7)<.1});wf.head.rotation.set(0,0,0);c.pose(t,{});c.head.rotation.y=0;o.body.rotation.z=0;
 const s1=t>=T1b&&t<T2;
 if(t<T1b){o.L.rotation.set(-2.3*ease(seg(t,.1,.4)),0,-.25);o.head.rotation.set(-.05,0,0);say(o,t,{mood:1,wide:1.15});c.cover(0);c.head.rotation.y=.35;lk(cam,[.05,2.35,8.6-.5*seg(t,0,1.5)],[0,1.5,0])}
 else if(s1){sing(t,T1b+.05,T2);micUp(o,m);c.cover(outCubic(seg(t,T1b+.18,T1b+.36)));wf.head.rotation.y=.4;lk(cam,[.1,2.3,7.3+.05*Math.sin(t*60)],[.12+.03*Math.sin(t*71),1.45,0])}
 else{const e=t-T2;o.head.rotation.set(0,0,0);o.L.rotation.set(-.1,0,-.2);o.R.rotation.set(lerp(-1,-.3,ease(seg(e,0,.4))),0,.1);o.face.set({mood:-.8,blink:((t+1)%1.4)<.1});c.cover(1-ease(seg(e,.9,1.2)));o.updateMatrixWorld(true);m.position.copy(o.R.elbow.localToWorld(V(0,-.44,.03))).add(V(0,.1,.05));wf.head.rotation.y=.4;lk(cam,[.1,2.3,8.0],[.1,1.45,0])}
 st.draw(s,cam);if(s1){o.updateMatrixWorld(true);const p=st.project(o.head.localToWorld(V(0,-.3,.9)),cam);waves(p[0],p[1],t,T1b+.08)}st.vignette(.25);if(t<T2){busy(t);tag('2025年 大みそか',1)}cap(t,{y:s1?1420:1440})}]);

// 冒頭の「無駄に多い情報」。[出る時刻, 箱の中心x,y, 見出し, 中身, 色, 指す場所]
const tip=(t,a,bx,by,h,v,col,p)=>{const k=pop(t,a,.16);if(k<=0)return;if(p){x.save();x.globalAlpha=clamp(k);x.strokeStyle='#14121c';x.lineWidth=11;x.lineCap='round';for(const c of['#14121c','#fff']){x.strokeStyle=c;x.lineWidth=c==='#fff'?5:11;x.beginPath();x.moveTo(bx,by);x.lineTo(lerp(bx,p[0],k),lerp(by,p[1],k));x.stroke()}x.fillStyle=col;x.beginPath();x.arc(...p,11,0,7);x.fill();x.strokeStyle='#14121c';x.lineWidth=4;x.stroke();x.restore()}
 x.save();x.translate(bx,by);x.scale(k,k);x.rotate(.05*(hash(bx+by)-.5));x.font='900 36px Noto';const w1=x.measureText(h).width+26,w2=x.measureText(v).width+30,w=w1+w2;st.panel(-w/2,-32,w,64,10,'#fff','#14121c',6);x.fillStyle=col;x.beginPath();x.roundRect(-w/2+3,-29,w1,58,[7,0,0,7]);x.fill();x.fillStyle='#14121c';x.textAlign='center';x.textBaseline='middle';x.fillText(h,-w/2+w1/2+1,2);x.fillText(v,-w/2+w1+w2/2-1,2);x.restore()};
const ticker=(t,s)=>{x.save();x.fillStyle='#14121c';x.fillRect(0,92,W,72);x.fillStyle='#ffe14a';x.fillRect(0,86,W,7);x.fillRect(0,163,W,7);x.font='900 42px Noto';x.textAlign='left';x.textBaseline='middle';x.fillStyle='#fff';const w=x.measureText(s).width;x.fillText(s,20-(t*430)%w,130);x.fillText(s,20-(t*430)%w+w,130);x.fillStyle='#e0322b';x.fillRect(0,93,150,70);x.fillStyle='#fff';x.fillText('速報',32,130);x.restore()};
const busy=(t)=>{const {s,cam,o,c,m,wf}=LV;s.updateMatrixWorld(true);const P=(ob,X,Y,Q)=>st.project(ob.localToWorld(V(X,Y,Q)),cam);
 if(t<T1b){ticker(t,'俺、紅白に出たがる　／　妻、そばを優先　／　猫、特に動きなし　／　みかん、残り3個　／　');
  tip(t,-.3,800,240,'今年のヒット曲','0曲','#ff9fc4');tip(t,-.2,360,370,'俺','歌手歴0年','#ffe14a',P(o.head,-.6,.35,.6));tip(t,.10,185,545,'妻','興味なし','#ff9fc4',P(wf.head,-.1,.5,.5));tip(t,.24,150,1215,'猫','真顔','#ffb13c',P(c.head,-.32,.0,.35));tip(t,.38,905,905,'服','白衣（私服）','#7df0ff',P(o.body,.3,.55,.5));tip(t,.52,250,870,'そば','のびかけ','#e0b070',st.project(V(-1.25,1.05,-.45),cam));tip(t,.66,880,1310,'足','はだし（真冬）','#ffd0a8',P(o,.35,-.9,.4));tip(t,.80,905,770,'マイク','自前','#c9d2dc',m.getWorldPosition(V(0,0,0)).project(cam)&&st.project(m.position,cam));tip(t,.94,910,345,'月','関係ない','#fff3b8',st.project(V(1.65,3.75,-3.4),cam))}
 else{const a=T1b+.1;ticker(t,'音程、行方不明　／　猫、耳を閉店　／　近所の皆さま、すみません　／　');tip(t,a,800,240,'採点','測定不能','#ff5a4d');tip(t,a+.12,250,400,'音程','行方不明','#c9a0ff');tip(t,a+.24,190,480,'妻','ノーコメント','#ff9fc4',P(wf.head,-.1,.5,.5));tip(t,a+.36,205,985,'猫の耳','本日閉店','#ffb13c',P(c.head,-.3,.45,.2));tip(t,a+.48,865,1310,'近所','すみません','#8df0a0')}};

// ===== 3 分析:歌手の条件 =====
{const {s,cam}=st.scene({bg:'#12305f',amb:.6});const bw=new THREE.Mesh(new THREE.PlaneGeometry(30,30),K.mat('#1c4076',{roughness:.95}));bw.position.z=-1.6;s.add(bw);const o=K.ore(),m=mic();o.stand();s.add(o,m);
 const T=T3,TE=A('4')-.15;
 const gauge=(cx,cy,r,k,v,name,col,t)=>{x.save();x.lineCap='butt';for(let i=0;i<24;i++){if(i/24>k)break;const a=Math.PI*(1+i/24),b=Math.PI*(1+(i+.8)/24);x.strokeStyle=`hsl(${i*5},85%,58%)`;x.lineWidth=34;x.beginPath();x.arc(cx,cy,r,a,b);x.stroke()}const g=Math.PI*(1+v);x.strokeStyle='#fff';x.lineWidth=12;x.lineCap='round';x.beginPath();x.moveTo(cx,cy);x.lineTo(cx+Math.cos(g)*(r-6),cy+Math.sin(g)*(r-6));x.stroke();x.fillStyle='#fff';x.beginPath();x.arc(cx,cy,20,0,7);x.fill();x.restore();st.text(name,cx,cy+62,{size:44,font:'Noto',weight:900,fill:col,max:330})};
 sm.push([T,TE,t=>{desk();o.position.set(-1.55,.98,0);micUp(o,m);o.L.rotation.set(-.4,0,-.5);const z=t>A('3c')+.45;o.head.rotation.set(z?.35:-.1,0,0);o.face.set({open:z?0:.3+.3*Math.abs(Math.sin(t*7)),mood:z?-1:.8});cam.fov=30;cam.position.set(0,2.0,9.2);cam.lookAt(0,1.75,0);st.inset(s,cam,FX,FY,FW,FH,20);cam.updateMatrixWorld();
  const c=pin(cam,V(-1.55,1.9,0));const jit=(a)=>t>a?.0+.012*Math.abs(Math.sin(t*26)):0;
  inF(()=>{const k1=seg(t,A('3b')-.05,A('3b')+.35),k2=seg(t,A('3b')+.8,A('3b')+1.2);if(k1>0)gauge(745,FY+235,165,k1,jit(A('3b')+.4),'今年の活躍','#ffe14a',t);if(k2>0)gauge(745,FY+540,165,k2,jit(A('3b')+1.2),'世論の支持','#8df0a0',t)});rim();boxAt(c[0],c[1]+10,195,270,seg(t,T+.2,T+.7),'#ffe14a');
  row(R1,on(t,A('3b')+.1),'#ffe14a','今年の活躍',t>A('3c')+.35?'0':'測定中…');row(R2,on(t,A('3b')+.95),'#8df0a0','世論の支持',t>A('3c')+.35?'0':'測定中…');row(R3,on(t,A('3c')+.75),'#ff8f7a','判定','出られない');
  hud(t,'分析中：歌手の条件');st.vignette(.2);st.flash(t,T,.12);note('条件は2025年の会見の説明から。ほかに番組の企画・演出も');cap(t)}])}

// ===== 4 客席は!? =====
{const T=A('4')-.15,TE=A('5a')-.2;sm.push([T,TE,t=>{const {s,cam,o,c,m,wf,eat,tvd}=LV;tvd(t);eat(t,1);const e=t-T;o.stand();o.position.set(.55,.98+.25*Math.sin(Math.PI*seg(e,.05,.35)),.4);o.rotation.y=0;o.body.rotation.z=0;m.visible=false;o.R.elbow.rotation.set(-.3,0,0);o.R.rotation.set(-2.7,0,-.1);o.L.rotation.set(-.3,0,-.7);o.head.rotation.set(0,0,0);say(o,t,{mood:1,wide:1.25});c.cover(0);c.pose(t,{});c.head.rotation.y=.45;wf.head.rotation.y=.3;lk(cam,[.3,2.4,6.6],[.3,1.65,0]);st.draw(s,cam);st.vignette(.25);cap(t)}])}

// ===== 5 分析:客席の抽選 → 172年 =====
{const {s,cam}=st.scene({bg:'#12305f',amb:.7});const bw=new THREE.Mesh(new THREE.PlaneGeometry(40,30),K.mat('#1c4076',{roughness:.95}));bw.position.z=-2;s.add(bw);
 const N=172,WIN=101,geo=new THREE.BoxGeometry(.3,.2,.03),im=new THREE.InstancedMesh(geo,K.mat('#f6f1e4'),N);im.castShadow=true;im.frustumCulled=false;s.add(im);const win=K.box(.3,.2,.04,new THREE.MeshStandardMaterial({color:'#ffd23c',emissive:'#ff9d00',emissiveIntensity:.6}),0,0,0,.01),wh=halo('#ffd23c',1.6);s.add(win,wh);const M=new THREE.Object3D();
 const T=A('5a')-.2,TB=A('5b')-.2,TE=A('6')-.72;
 const place=(i,t)=>{const c=i%19,r=Math.floor(i/19);const a=T+.25+hash(i)*1.1,p=outCubic(seg(t,a,a+.5));M.position.set((c-9)*.365,lerp(5,1.05-r*.29,p),lerp(2,0,p));M.rotation.set((1-p)*6*hash(i+3),(1-p)*5,(1-p)*4*(hash(i+7)-.5));M.scale.setScalar(1)};
 sm.push([T,TB,t=>{desk();for(let i=0;i<N;i++){place(i,t);if(i===WIN){win.position.copy(M.position);win.rotation.copy(M.rotation);M.scale.setScalar(.001)}M.updateMatrix();im.setMatrixAt(i,M.matrix)}im.instanceMatrix.needsUpdate=true;const w=seg(t,A('5a')+2.05,A('5a')+2.4);win.scale.setScalar(1+1.6*outBack(w)*(w>0));win.position.z+=.5*w;wh.visible=w>0;wh.position.copy(win.position);wh.scale.setScalar(2.4*w+.01);
  win.material.color.set(w>0?'#ffd23c':'#f6f1e4');win.material.emissiveIntensity=w*.7;
  cam.fov=30;cam.position.set(0,-.1,9.5);cam.lookAt(0,-.1,0);st.inset(s,cam,FX,FY,FW,FH,20);rim();
  row(R1,on(t,T+.6),'#ffe14a','応募','22万2,356件');row(R2,on(t,T+1.2),'#8df0a0','当選','1,290件');row(R3,on(t,A('5a')+2.05),'#ff8f7a','倍率','約172倍');
  hud(t,'分析中：客席の抽選');st.vignette(.2);st.flash(t,T,.12);note('2025年の観覧応募。ハガキは172通に1通のイメージ');cap(t)}]);
 // 172年
 const B=st.scene({bg:'#bfe3f2',amb:.7});room(B.s,'#cfe6ef','#8fbf6a','#8fbf6a',-6);const o=K.ore({hair:'#2b1b17'}),c=cat();c.scale.setScalar(.95);B.s.add(o,c);const hairM=[];o.head.traverse(q=>{if(q.material&&q.material.color.getHexString()==='2b1b17')hairM.push(q.material)});const h0=new THREE.Color('#2b1b17'),h1=new THREE.Color('#f4f4f4');
 const beard=K.group(K.sphere(.42,K.mat('#f4f4f4',{roughness:1}),0,-.78,.62,.9,1.25,.5));o.head.add(beard);const post=K.group(K.cyl(.09,.11,1.1,K.mat('#b3201c'),0,.55,0),K.box(.9,1.0,.7,K.mat('#d8322b'),0,1.55,0,.12),K.box(.5,.07,.03,K.mat('#1b1b1b'),0,1.75,.36,.01));post.position.set(1.6,0,-.2);B.s.add(post);
 const card=K.box(.42,.28,.03,K.mat('#fffaf0'),0,0,0,.01);B.s.add(card);const grave=K.group(K.box(1.5,.3,1.1,K.mat('#9aa0a6'),0,.15,0,.04),K.box(1.1,.25,.8,K.mat('#aab0b6'),0,.42,0,.04),K.box(.7,1.5,.55,K.mat('#b9bfc5'),0,1.25,0,.06));const gl=K.label(120,260,(q,w,h)=>{q.fillStyle='#333';q.font='900 92px Noto';q.textAlign='center';q.fillText('俺',w/2,160)},{k:.005});gl.position.set(0,1.3,.285);grave.add(gl);B.s.add(grave);
 const YR=t=>{const p=seg(t,TB+.25,A('5c')+.9);return Math.max(1,Math.round(172*Math.pow(p,1.35)))};
 sm.push([TB,TE,t=>{desk();const y=YR(t),age=clamp(y/55),dead=y>=70,ph=(t*3.2)%1,end=y>=172;hairM.forEach(m=>m.color.copy(h0).lerp(h1,ease(age)));beard.visible=age>.45;beard.scale.setScalar(clamp((age-.45)*1.8)+.01);o.visible=!dead;grave.visible=dead;const gy=seg(t,0,1);o.stand();o.position.set(-.55,.98,0);o.rotation.y=.35;o.body.rotation.x=.38*age;o.R.rotation.set(-1.5+.25*Math.sin(ph*6.28),0,.1);o.L.rotation.set(-.1,0,-.15);o.head.rotation.x=-.2*age;o.face.set({mood:lerp(1,-.6,age)});
  grave.position.set(-.65,0,0);o.updateMatrixWorld(true);const h=dead?V(-.2,1.7,.3):o.R.elbow.localToWorld(V(0,-.5,.05)),q=end?0:ease(ph);card.position.set(lerp(h.x,1.6,q),lerp(h.y,1.8,q)+.35*Math.sin(q*Math.PI),lerp(h.z,.2,q));card.rotation.set(0,q*3,0);card.visible=!end;
  c.position.set(-2.0,0,.5);c.rotation.y=.55;c.pose(t,{});
  B.cam.fov=30;B.cam.position.set(-.1,2.2,9.6);B.cam.lookAt(-.1,1.98,0);st.inset(B.s,B.cam,FX,FY,FW,FH,20);inF(()=>{if(!end){x.globalAlpha=1;const n=Math.floor(t*3.2);st.text('はずれ',770+40*(hash(n)-.5),FY+185,{size:92,font:'Dela',weight:400,fill:'#7fb4ff',rot:.12*(hash(n+3)-.5),scale:pop(t,n/3.2,.15)})}else st.text('当選！',800,FY+190,{size:140,font:'Dela',weight:400,fill:'#ffd23c',scale:pop(t,A('5c')+.92,.25),rot:-.06})});rim();
  st.text(y+'年目',235,FY+90,{size:84,font:'Dela',weight:400,fill:'#fff'});
  row(R1,1,'#ff8f7a','倍率','約172倍');row(R2,on(t,TB+.3),'#ffe14a','1回で当たる確率','約0.58％');row(R3,on(t,A('5c')+.3),'#8df0a0','当たるまで平均','172年');
  hud(t,'分析中：毎年応募したら');st.vignette(.2);st.flash(t,TB,.12);note('毎年2025年と同じ倍率と仮定した計算');cap(t)}])}

// ===== 6 けん玉だ! =====
const T6=A('6')-.72,T7=A('7a')-.2;
{const kd=kendama(1);LV.s.add(kd);const kh=halo('#ffe9a0',2.2);LV.s.add(kh);LV.kd=kd;LV.kh=kh;kd.visible=kh.visible=false;
 sm.push([T6,T7,t=>{const {s,cam,o,c,m,wf,eat,tvd}=LV;tvd(t);eat(t,1);m.visible=false;c.cover(0);o.stand();o.body.rotation.set(0,0,0);o.rotation.y=0;wf.head.rotation.y=0;const cl=t<A('6')-.12;kd.visible=kh.visible=true;c.pose(t,{});
  if(cl){kd.rotation.set(0,0,-1.45);kd.position.set(-.72,.9,-.3);kd.scale.setScalar(1);kd.ball.position.set(-.02,.72,.12);kd.link();kh.position.set(-.3,1.05,-.6);kh.scale.setScalar(2.6+.5*Math.sin(t*9));o.position.set(5,.98,0);c.position.set(9,0,0);cam.position.set(-.4,2.7,3.6-1.1*ease(seg(t,T6,A('6')-.15)));cam.lookAt(-.35,.85,-.4);st.draw(s,cam);kh.visible=false}
  else{c.position.set(-.55,0,1.05);c.head.rotation.y=.4;kd.rotation.set(0,0,0);o.position.set(.5,.98,.4);o.L.rotation.set(-.2,0,-.5);o.R.rotation.set(-2.7,0,.42);o.R.elbow.rotation.set(0,0,0);o.head.rotation.set(-.08,0,0);say(o,t,{mood:1,wide:1.3});kd.scale.setScalar(1.15);kd.set(1);hold(o,kd,'R',.3);kh.position.copy(kd.position).add(V(0,.3,-.3));kh.scale.setScalar(3);lk(cam,[.45,2.6,7.9],[.4,1.85,0]);st.draw(s,cam)}
  st.vignette(.3);st.flash(t,A('6')-.12,.15);kd.visible=kh.visible=false;cap(t)}])}

// ===== 7 分析:けん玉 =====
{const {s,cam}=st.scene({bg:'#3a1a4a',amb:.6,sun:2.8,sunPos:[2,8,7]});const f=new THREE.Mesh(new THREE.PlaneGeometry(80,40),K.mat('#7a4b8e',{roughness:.5}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;const w=new THREE.Mesh(new THREE.PlaneGeometry(80,20),K.mat('#4b2463',{roughness:.9}));w.position.set(0,8,-3);s.add(f,w);
 const CO=['#e8564f','#4d9de0','#f2b134','#57b86b','#b06cd8','#f08fb0','#5cc3c0'],HR=['#2b1b17','#4a2f1a','#1d1d25','#6b4a2f'];const P=Array.from({length:14},(_,i)=>{const p=K.person({coat:CO[i%7],hair:HR[i%4],long:i%3===0}),k=kendama(.95);s.add(p,k);return{p,k}});
 const T=T7,TB=A('7b')-.2,TE=A('7d')-.15,G=1.75;
 sm.push([T,TB,t=>{desk();const u=ease(seg(t,T+.1,A('7a')+2.75)),pos=lerp(1,129,u);cam.fov=34;const cx=pos*G;cam.position.set(cx+2.6,2.7,7.6);cam.lookAt(cx-.6,1.5,0);const i0=Math.max(1,Math.min(129-13,Math.round(pos)-7));P.forEach(({p,k},j)=>{const n=i0+((j-i0%14)+28)%14;p.visible=k.visible=n<=129;p.position.set(n*G,.2,0);const done=n<=pos+.2;const h=seg(pos,n-1.2,n);p.L.rotation.set(-.15,0,-.2);p.R.rotation.set(-1.0,0,.62);p.R.elbow.rotation.x=-.35;p.face.set({mood:done?1:0,open:done?.5:0});p.updateMatrixWorld(true);const q=p.R.elbow.localToWorld(V(0,-.46,.05));k.position.copy(q).add(V(0,.25,.08));k.set(n===129?Math.max(h,0)*(t>A('7a')+2.6?1:.6):h)});f.position.x=w.position.x=cx;s.sun.position.set(cx+2,8,7);s.sun.target.position.set(cx,0,0);
  st.inset(s,cam,FX,FY,FW,FH,20);inF(()=>{if(t>A('7a')+2.8)for(let i=0;i<60;i++){const e=t-A('7a')-2.8-hash(i)*.3;if(e<0)continue;x.save();x.translate(FX+hash(i*3)*FW,FY-30+e*(420+260*hash(i*7)));x.rotate(e*8+i);x.fillStyle=CO[i%7];x.fillRect(-11,-7,22,14);x.restore()}});rim();
  st.text(Math.min(129,Math.floor(pos))+'人目',790,FY+95,{size:104,font:'Dela',weight:400,fill:t>A('7a')+2.7?'#ffe14a':'#fff',scale:1+.15*(t>A('7a')+2.7)*Math.max(0,1-(t-A('7a')-2.7)*3)});
  row(R1,on(t,T+.4),'#ffe14a','2025年','129人');row(R2,on(t,A('7a')+2.75),'#8df0a0','結果','全員 成功');
  hud(t,'分析中：けん玉');st.vignette(.2);st.flash(t,T,.12);cap(t)}]);
 // 312個の点(うち失敗1)
 const BAD=199,CL=24;
 sm.push([TB,TE,t=>{desk();x.fillStyle='rgba(6,18,46,.75)';x.beginPath();x.roundRect(FX,FY,FW,FH,20);x.fill();const a=A('7b')+.1,b=A('7c')+.7,k=seg(t,a,b)*312,z=seg(t,A('7c')+1.1,A('7c')+1.45);for(let i=0;i<312;i++){if(i>k)break;const X=FX+62+(i%CL)*38.1,Y=FY+100+Math.floor(i/CL)*43,bad=i===BAD;if(bad&&z>0)continue;x.globalAlpha=z>0?1-.55*z:1;x.fillStyle='#ff6a5c';x.beginPath();x.arc(X,Y,15,0,7);x.fillStyle=bad?'#7be39a':'#7be39a';x.fill();x.fillStyle='rgba(255,255,255,.55)';x.beginPath();x.arc(X-4,Y-5,4,0,7);x.fill()}x.globalAlpha=1;
  if(z>0){const X=FX+62+(BAD%CL)*38.1,Y=FY+100+Math.floor(BAD/CL)*43,r=15+44*outBack(z);x.fillStyle='#ff3d33';x.beginPath();x.arc(X,Y,r,0,7);x.fill();x.lineWidth=7;x.strokeStyle='#fff';x.stroke();st.text('失敗',X,Y+2,{size:46*z+1,font:'Noto',weight:900,fill:'#fff',sw:.12});const p=(t*1.4)%1;x.globalAlpha=1-p;x.lineWidth=6;x.strokeStyle='#ff8f7a';x.beginPath();x.arc(X,Y,r+p*70,0,7);x.stroke();x.globalAlpha=1}
  rim();row(R1,on(t,TB+.25),'#ffe14a','過去の結果（2017〜2025）','9回中 6回成功');row(R2,on(t,A('7b')+.8),'#7df0ff','1回の人数','平均 約126人');row(R3,on(t,A('7c')+1.1),'#8df0a0','1人に必要な成功率','約99.7％');
  hud(t,'分析中：必要な腕前');st.vignette(.2);st.flash(t,TB,.12);note('全員が同じ腕前と仮定した計算（312回に1回）');cap(t)}])}

// ===== 7d 倍率は!? → 募集が見つからない → うまくなれば呼ばれる! =====
{const {s:s2,cam:c2}=st.scene({bg:'#12305f',amb:.6});const bw=new THREE.Mesh(new THREE.PlaneGeometry(30,30),K.mat('#1c4076',{roughness:.95}));bw.position.z=-1.6;s2.add(bw);const ct=cat();s2.add(ct);
 const TD=A('7d')-.15,TA=A('7e')-.2,TB=A('7f')-.5,TE=A('8')-4.35;
 const rm=(t,f)=>{const {s,cam,o,c,m,wf,eat,tvd,kd}=LV;tvd(t);eat(t,1);m.visible=false;c.cover(0);c.pose(t,{});c.position.set(-.55,0,1.05);c.rotation.y=.3;c.head.rotation.y=.4;wf.head.rotation.y=.3;o.stand();o.body.rotation.set(0,0,0);o.rotation.y=0;o.R.elbow.rotation.set(0,0,0);o.L.elbow.rotation.set(0,0,0);kd.visible=true;kd.rotation.set(0,0,0);kd.scale.setScalar(1.15);f(LV);st.draw(s,cam);st.vignette(.25);kd.visible=false;cap(t)};
 sm.push([TD,TA,t=>rm(t,({cam,o,kd})=>{const e=t-TD;o.position.set(.55,.98+.2*Math.sin(Math.PI*seg(e,.03,.3)),.4);o.L.rotation.set(-1.5,0,-.5);o.R.rotation.set(-.5,0,.45);o.head.rotation.set(-.05,0,.05);say(o,t,{mood:1,wide:1.25});hold(o,kd,'R',.25);kd.set(0);lk(cam,[.35,2.4,6.9],[.35,1.65,0])})]);
 const P=[['歌手','条件あり','#ffe14a'],['客席','抽選','#8df0a0'],['けん玉','','#ff8f7a']];
 sm.push([TA,TB,t=>{desk();ct.position.set(-2.15,-1.5,1.2);ct.scale.setScalar(.8);ct.rotation.y=.5;ct.pose(t,{});ct.head.rotation.y=.25;c2.fov=30;c2.position.set(0,0,8.2);c2.lookAt(0,0,0);st.inset(s2,c2,FX,FY,FW,FH,20);const a=A('7e');const ts=[a-.02,a+.35,a+.75],end=a+1.3;
  inF(()=>{P.forEach(([n,v,col],i)=>{const X=FX+205+i*295,Y=FY+255,k=pop(t,TA+.05+i*.08,.22);x.save();x.translate(X,Y);x.rotate([-.04,.03,-.02][i]);x.scale(k,k);const no=i===2;st.panel(-128,-175,256,350,12,no?'rgba(255,255,255,.10)':'#fffaf0',no?'rgba(255,255,255,.65)':col,7);x.restore();if(k<=.1)return;st.text(n,X,Y-115,{size:58,font:'Noto',weight:900,fill:no?'#fff':'#23304f',stroke:no?'#14121c':null,scale:k});
    if(!no){x.fillStyle='#cfd6e2';for(let j=0;j<3;j++)x.fillRect(X-90,Y-55+j*32,180-j*26,14);if(t>ts[i]+.2)st.text(v,X,Y+95,{size:50,font:'Dela',weight:400,fill:col,rot:-.1,scale:pop(t,ts[i]+.2,.2),max:230})}else if(t>end)st.text('？',X,Y+45,{size:190,font:'Dela',weight:400,fill:'#ff8f7a',scale:pop(t,end,.25)})});
   const u=seg(t,TA+.15,ts[2]),w=t>ts[2]?26*Math.sin((t-ts[2])*7):0,X=lerp(FX+205,FX+795,ease(u))+w+70*seg(t,end-.1,end+.15),Y=FY+285+95*seg(t,end-.1,end+.15)+18*Math.sin(t*6);x.save();x.translate(X+40,Y+40);x.rotate(.75);x.fillStyle='#8a5a34';x.beginPath();x.roundRect(66,-15,130,30,12);x.fill();x.restore();x.lineWidth=16;x.strokeStyle='#e8eef5';x.beginPath();x.arc(X+40,Y+40,76,0,7);x.fillStyle='rgba(160,220,255,.18)';x.fill();x.stroke()});rim();
  row(R1,on(t,ts[0]+.2),'#ffe14a','歌手','条件あり');row(R2,on(t,ts[1]+.2),'#8df0a0','客席','抽選 約172倍');row(R3,on(t,end),'#ff8f7a','けん玉','一般の募集なし？');hud(t,'分析中：けん玉の応募方法');st.vignette(.2);st.flash(t,TA,.12);note('調べた範囲の結果。公式の説明は見つかっていません');cap(t)}]);
 sm.push([TB,TE,t=>rm(t,({cam,o,kd})=>{const k=ease(seg(t,A('7f')-.12,A('7f')+.12));o.position.set(.5,.98+.12*Math.sin(Math.PI*k),.4);o.L.rotation.set(-.2,0,lerp(-.1,-.6,k));o.R.rotation.set(lerp(-.4,-2.7,k),0,lerp(.15,.42,k));o.head.rotation.set(lerp(.28,-.1,k),0,0);say(o,t,{mood:k>.5?1:-1,wide:1.25,...(k<.5?{blink:1}:{})});hold(o,kd,'R',.3);kd.set(0);lk(cam,[.45,2.6,7.9],[.4,1.85,0])})])}

// ===== 8 特訓:春夏秋冬 =====
const T8=A('8')-4.35,TS=[0,1,2,3].map(i=>T8+i*1.02).concat([A('8')-.2]);
const G8=(()=>{const S=st.scene({bg:'#bfe8ff',fov:38}),{s,cam}=S;const gr=new THREE.Mesh(new THREE.CircleGeometry(30,48),K.mat('#8ac46a',{roughness:1}));gr.rotation.x=-Math.PI/2;gr.receiveShadow=true;s.add(gr);const lm=K.mat('#ff9fc4',{roughness:.9});const tree=K.group(K.cyl(.22,.34,3.0,K.mat('#6a4730',{roughness:1}),0,1.5,0));const blobs=[];for(let i=0;i<16;i++){const a=hash(i)*6.28,r=.55+.75*hash(i+9);const b=K.sphere(.62+.25*hash(i+4),lm,Math.cos(a)*r*1.2,3.5+1.0*(hash(i+2)-.3),Math.sin(a)*r*.8);blobs.push(b);tree.add(b)}tree.position.set(-1.6,0,-2.4);s.add(tree);
 const pg=new THREE.SphereGeometry(.06,8,6),pm=K.mat('#fff'),pt=new THREE.InstancedMesh(pg,pm,70);pt.frustumCulled=false;s.add(pt);const o=K.ore(),c=cat(),kd=kendama(1.1),kh=halo('#ffe28a',7);c.scale.setScalar(.95);s.add(o,c,kd,kh);
 const hat=K.group(K.sphere(.99,K.mat('#d8433b',{roughness:1}),0,.46,-.14,1.02,.66,1.02),K.sphere(.2,K.mat('#fff',{roughness:1}),0,1.2,-.14));o.head.add(hat);const capS=K.group(K.sphere(.2,K.mat('#fff',{roughness:1}),0,.42,0,1.9,.6,1.7));c.head.add(capS);
 return{s,cam,gr,lm,tree,blobs,pt,pm,o,c,kd,kh,hat,capS}})();
const SE=[{n:'春',bg:'#cfeeff',g:'#9ad07a',l:'#ff9fc4',p:'#ffc0d8',c:'#ff8fbd'},{n:'夏',bg:'#0f1c48',g:'#3f7a52',l:'#2f8a4a',p:null,c:'#7df0ff'},{n:'秋',bg:'#ffd9a0',g:'#c9a75a',l:'#e8662c',p:'#ff8a3c',c:'#ffb13c'},{n:'冬',bg:'#a9bfd8',g:'#f4f8fc',l:'#f4f8fc',p:'#ffffff',c:'#ffffff'}];
const M8=new THREE.Object3D();
const season=(i,t)=>{const e=SE[i],g=G8;g.s.background.set(e.bg);g.gr.material.color.set(e.g);g.lm.color.set(e.l);g.s.environmentIntensity=i===1?.35:.6;g.s.sun.intensity=i===1?1.7:2.6;g.pt.visible=!!e.p;if(e.p)g.pm.color.set(e.p);for(let k=0;k<70;k++){const p=(t*.28*(1+.5*hash(k))+hash(k*3))%1;M8.position.set((hash(k*5)-.5)*7+.4*Math.sin(t*2+k),5.4*(1-p),(hash(k*7)-.5)*5-.6);M8.rotation.set(t*3+k,t*2,k);M8.scale.set(1,i===3?1:.35,1.3-.3*(i===3));M8.updateMatrix();g.pt.setMatrixAt(k,M8.matrix)}g.pt.instanceMatrix.needsUpdate=true;g.hat.visible=i===3;g.capS.visible=i===3;g.kh.visible=false};
const pose8=()=>{const {o}=G8;o.stand();o.position.set(.35,.98,.2);o.rotation.y=0;o.body.rotation.set(0,0,0);o.L.rotation.set(-.25,0,-.35);o.R.rotation.set(-1.25,0,.05);o.R.elbow.rotation.set(-.35,0,0)};
sm.push([T8,TS[4],t=>{let i=0;while(i<3&&t>=TS[i+1])i++;const {s,cam,o,c,kd}=G8,a=TS[i],e=t-a;season(i,t);pose8();kd.scale.setScalar(1.1);
 const kick=.35;o.R.rotation.x=-1.25-.25*Math.sin(Math.PI*seg(e,.05,.4));const bend=Math.sin(Math.PI*seg(e,0,.35));o.position.y=.98-.07*bend;const u=seg(e,.12,.5);
 hold(o,kd,'R',.28);o.head.rotation.set(0,0,0);
 if(i===0){ // 額に当たる
  o.updateMatrixWorld(true);const fh=kd.worldToLocal(o.head.localToWorld(V(.1,.35,1.12)));if(e<.42){kd.set(0);kd.ball.position.lerp(fh,ease(seg(e,.12,.42)));kd.ball.position.y+=.3*Math.sin(Math.PI*seg(e,.12,.42))}else{kd.ball.position.copy(fh).lerp(V(.3,-.62,.2),ease(seg(e,.45,.75)))}kd.link();const h=seg(e,.42,.5)*(1-seg(e,.75,1.0));o.head.rotation.x=-.35*h;o.face.set({mood:-1,blink:e>.42,open:e>.42?.7:0})}
 else if(i===1){ // ひもが手に絡む(乗らずに落ちる)
  if(e<.45)kd.set(u*.92);else{kd.ball.position.set(.3*seg(e,.45,.7),lerp(.5,-.62,Math.pow(seg(e,.45,.72),2)),.25)}kd.link();o.face.set({mood:-.8,open:e>.45?.6:0});o.head.rotation.x=e>.5?.2:0}
 else{const m=i===2?1:2,r=(e*m/1.02)%1;kd.set(seg(r,.1,.55));o.face.set({mood:i===2?.7:.4,open:i===2&&r>.55?.6:0});if(i===3)o.head.rotation.x=.05}
 c.position.set(-1.2,0,.9);c.rotation.y=.5;c.cover(0);c.pose(t,{});c.head.rotation.y=.35;st.look(cam,[0,2.4,7.7-.2*e],[0,1.75,0]);st.draw(s,cam);
 if(i===1){ // 花火
  for(const [fx,fy,d,col]of[[760,430,.1,'#ff7ac0'],[330,560,.4,'#ffe14a']]){const q=outCubic(seg(e,d,d+.6));if(q<=0)continue;x.save();x.globalCompositeOperation='lighter';x.globalAlpha=1-.6*q;for(let k=0;k<28;k++)for(const r of[1,.62]){const an=k/28*6.283;x.fillStyle=r===1?col:'#fff';x.beginPath();x.arc(fx+Math.cos(an)*190*q*r,fy+Math.sin(an)*190*q*r+30*q*q,8,0,7);x.fill()}x.restore()}}
 if(i===0&&e>.42&&e<.85){o.updateMatrixWorld(true);const p=st.project(o.head.localToWorld(V(.1,.6,1.0)),cam);st.text('コツン',p[0]+150,p[1]-90,{size:88,font:'Dela',weight:400,fill:'#ff5a4d',stroke:'#fff',rot:.12,scale:pop(e,.42,.15)})}
 st.text(SE[i].n,175,330,{size:210,font:'Dela',weight:400,fill:SE[i].c,stroke:i===3?'#29436b':'#1b1530',scale:pop(t,a,.2),sw:.14});st.vignette(.25);st.flash(t,a,.1)}]);
// 1年後 → 完璧だ
sm.push([TS[4],A('10')-.95,t=>{const {s,cam,o,c,kd,kh}=G8,T=TS[4],e=t-T;season(3,t);pose8();const g=A('9')-.1,k=ease(seg(t,g-.25,g+.15));
 o.R.rotation.x=lerp(-1.25,-1.55,k);o.L.rotation.set(-.2,0,-.35-1.0*k);hold(o,kd,'R',.28);const r=seg(t,g-.4,g-.05);kd.set(r);kh.visible=k>0;kh.position.set(.35,2.7,-1.1);kh.scale.setScalar(6.5*k+.01+.3*Math.sin(t*5)*k);o.head.rotation.set(-.12*k,0,0);o.face.set({blink:1,mood:.7,open:st.amp('ore',t)});
 c.position.set(-1.2,0,.9);c.rotation.y=.5;c.pose(t,{});c.head.rotation.y=.35;st.look(cam,[0,2.4,7.3-1.0*k],[.1,1.85,0]);st.draw(s,cam);
 if(k>0){const p=st.project(V(.35,2.7,-1.1),cam);x.save();x.globalCompositeOperation='lighter';x.translate(...p);x.rotate(t*.35);for(let i=0;i<14;i++){x.rotate(6.283/14);x.globalAlpha=.16*k;x.fillStyle='#ffe28a';x.beginPath();x.moveTo(-22,-400);x.lineTo(22,-400);x.lineTo(60,-1100);x.lineTo(-60,-1100);x.lineTo(60,-1100);x.fill()}x.restore()}
 st.vignette(.25);st.flash(t,T,.12);if(t<g-.02)st.text('1年後',540,300,{size:190,font:'Dela',weight:400,fill:'#fff',scale:pop(t,A('8')-.05,.22)});cap(t,{skip:['8']})}]);

// ===== 10 扉をバーン =====
{const {s,cam}=st.scene({bg:'#23202a',fov:40,amb:.4,sun:1.6,sunPos:[2,7,7]});const f=new THREE.Mesh(new THREE.PlaneGeometry(20,40),K.mat('#4a4550',{roughness:.6}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;s.add(f);for(const q of[-1,1]){const w=new THREE.Mesh(new THREE.PlaneGeometry(40,9),K.mat('#5d5968',{roughness:.9}));w.rotation.y=-q*Math.PI/2;w.position.set(q*2.9,4.5,0);s.add(w)}
 const bk=K.mat('#5d5968',{roughness:.9});s.add(K.box(2,9,.3,bk,-2.55,4.5,-5,.01),K.box(2,9,.3,bk,2.55,4.5,-5,.01),K.box(6,4.4,.3,bk,0,6.6,-5,.01));const lit=new THREE.Mesh(new THREE.PlaneGeometry(3.1,4.4),flat('#fff6d8'));lit.position.set(0,2.2,-5.4);s.add(lit);
 const dr=[-1,1].map(q=>{const g=new THREE.Group();g.position.set(q*1.55,0,-4.85);const d=K.box(1.53,4.35,.12,K.mat('#b5463c'),-q*.77,2.18,0,.03),h=K.cyl(.05,.05,.7,K.mat('#ffd98a',{metalness:.7,roughness:.3}),-q*1.35,2.1,.12);g.add(d,h);s.add(g);return g});const sg=K.label(420,120,(q,w,h)=>{q.fillStyle='#1b6b3a';q.fillRect(0,0,w,h);q.fillStyle='#fff';q.font='900 70px Noto';q.textAlign='center';q.fillText('舞台',w/2,85)},{k:.004});sg.position.set(.75,4.95,-4.8);s.add(sg);
 for(let i=0;i<3;i++){s.add(K.box(.9,.7,.7,K.mat('#8a6a48'),-2.3,.35,-3+i*1.7,.03))}
 const kd=kendama(1.15),o=K.ore(),lh=halo('#fff1c0',11);s.add(o,kd,lh);const T=A('10')-.95,TB=A('10')-.14,TE=A('11')-.72;
 sm.push([T,TE,t=>{const op=outBack(seg(t,TB,TB+.22)),r=t<TB,e=t-T;dr[0].rotation.y=-1.75*op*-1;dr[1].rotation.y=-1.75*op;lit.visible=op>0;lh.visible=op>0;lh.position.set(0,2.4,-4.4);lh.scale.setScalar(9*op+.01);
  o.stand();if(r){const z=lerp(3.2,-3.6,seg(e,0,TB-T));o.rotation.y=Math.PI;o.position.set(0,.98+.12*Math.abs(Math.sin(e*17)),z);o.legs.forEach((l,i)=>{l.rotation.x=.9*Math.sin(e*17+i*Math.PI);l.knee.rotation.x=.6});o.L.rotation.set(1.0*Math.sin(e*17),0,-.2);o.R.rotation.set(-1.6,0,.2);cam.position.set(.0,3.0,z+6.2);cam.lookAt(0,2.0,z-2)}
  else{o.rotation.y=0;o.position.set(0,.98+.25*Math.sin(Math.PI*seg(t,TB,TB+.25)),-2.6);o.legs.forEach((l,i)=>{l.rotation.set(0,0,(i?1:-1)*.22);l.knee.rotation.x=0});o.R.rotation.set(-2.85,0,.15);o.L.rotation.set(-.3,0,-1.5);o.head.rotation.set(-.12,0,0);say(o,t,{mood:1,wide:1.35,open:Math.max(st.amp('ore',t),t<Z('10')?.5:.25)});const sh=.04*(1-seg(t,TB,TB+.4));cam.position.set(sh*Math.sin(t*90),2.4,5.9-.5*seg(t,TB,TE));cam.lookAt(sh*Math.sin(t*70),1.95,-2.6)}
  hold(o,kd,'R',.3);kd.set(1);s.sun.intensity=r?1.5:2.8;st.draw(s,cam);if(op>0){st.glow(.35,8)}
  if(r){x.save();x.strokeStyle='rgba(255,255,255,.35)';x.lineWidth=6;for(let i=0;i<22;i++){const a=hash(i+Math.floor(t*20))*6.283,q=560+300*hash(i*3+Math.floor(t*20));x.beginPath();x.moveTo(540+Math.cos(a)*q,860+Math.sin(a)*q*1.3);x.lineTo(540+Math.cos(a)*(q+260),860+Math.sin(a)*(q+260)*1.3);x.stroke()}x.restore()}
  st.vignette(.35);st.flash(t,TB,.16);tag('2026年 大みそか');cap(t)}])}

// ===== 11 だれもいない舞台 =====
{const {s,cam}=st.scene({bg:'#0b0a12',fov:38,amb:.13,sun:.35,sunPos:[1,8,5]});const f=new THREE.Mesh(new THREE.PlaneGeometry(40,40),K.mat('#5b3a26',{roughness:.45}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;s.add(f);for(let i=-14;i<15;i++)s.add(K.cyl(.34,.34,9,K.mat('#6b1d2a',{roughness:.95}),i*.52,4.5,-4.2));
 const sp=new THREE.SpotLight('#fff1cf',160,16,.34,.45,1.6);sp.position.set(0,9,3.2);sp.castShadow=true;sp.shadow.mapSize.set(1024,1024);s.add(sp,sp.target);const fr=new THREE.PointLight('#ffe9cf',26,0,1.6);fr.position.set(.2,2.6,6);s.add(fr);const cone=new THREE.Mesh(new THREE.ConeGeometry(2.1,9,40,1,true),new THREE.MeshBasicMaterial({color:'#fff1cf',transparent:true,opacity:.05,side:2,depthWrite:false,blending:THREE.AdditiveBlending}));cone.position.set(0,4.5,1);s.add(cone);
 const c=cat(),br=K.group(K.cyl(.035,.035,1.7,wood,0,.95,0),K.box(.5,.32,.12,K.mat('#d9a441',{roughness:1}),0,.12,0,.05));c.scale.setScalar(1.15);const o=K.ore(),kd=kendama(1.15);s.add(c,br,o,kd);const band=K.group(K.cyl(.51,.51,.1,K.mat('#fff'),0,.2,0),K.sphere(.09,K.mat('#fff'),.45,.2,-.2));c.head.add(band);
 const T=A('11')-.72,TB=A('12')-1.12,TE=A('13')-.95,DR=TB+.35;
 sm.push([T,TB,t=>{o.visible=kd.visible=false;br.visible=c.visible=true;const e=t-T,stp=t>A('11')+.25;c.position.set(0,0,1.0);c.rotation.y=.35;c.pose(stp?0:t,{});const sw=stp?0:.25*Math.sin(e*8);br.position.set(.82+sw*.6,0,1.4);br.rotation.z=.18+sw;c.legs[1].rotation.x=-1.1;c.head.rotation.y=stp?-.35*ease(seg(t,A('11')+.25,A('11')+.5)):.25;sp.target.position.set(0,0,1);cone.position.x=0;cam.position.set(0,2.3,8.4-.5*seg(t,T,TB));cam.lookAt(0,.95,0);st.draw(s,cam);st.vignette(.5);tag('2026年の紅白',seg(t,A('11')-.1,A('11')+.1));cap(t)}]);
 sm.push([TB,TE,t=>{o.visible=kd.visible=true;c.visible=br.visible=true;o.stand();o.position.set(.35,.98,.9);o.rotation.y=0;o.legs.forEach(l=>{l.rotation.set(0,0,0)});const dn=ease(seg(t,DR,DR+.7));o.R.rotation.set(lerp(-2.85,-.35,dn),0,.12);o.L.rotation.set(lerp(-.3,-.05,dn),0,lerp(-1.4,-.12,dn));o.head.rotation.set(.22*dn,0,0);o.body.rotation.x=.08*dn;o.face.set({mood:1,wide:lerp(1.2,.6,dn),open:st.amp('ore',t)*.5,blink:t>DR+.2&&t<DR+.3});hold(o,kd,'R',.28);kd.set(1);if(t>DR){const q=seg(t,DR,DR+.32);kd.ball.position.set(.32*q,lerp(.56,-.62,q*q),.2*q+.06);const w=t-DR-.32;if(w>0)kd.ball.position.x=.32*Math.exp(-w*2)*Math.cos(w*7);kd.link()}
  c.position.set(-1.35,0,.2);c.rotation.y=.8;c.pose(0,{});c.head.rotation.y=.1;br.position.set(-.85,0,.75);br.rotation.z=.15;sp.target.position.set(.2,0,.9);sp.position.x=.2;cone.position.x=.2;cam.position.set(.1,2.3,8.6);cam.lookAt(.1,1.6,0);st.draw(s,cam);st.vignette(.5);cap(t)}])}

// ===== 13 歌えば? =====
{const T=A('13')-.95,TS2=A('14')-.12;sm.push([T,TS2,t=>{const {s,cam,o,c,m,wf,eat,tvd,kd}=LV;tvd(t);const tk=t>A('13')-.25;eat(t,tk?0:1);if(tk){wf.R.rotation.set(-.8,0,-.1);wf.R.elbow.rotation.x=-.7}wf.head.rotation.y=.35*ease(seg(t,A('13')-.25,A('13')-.05));wf.face.set({open:st.amp('wife',t)*.8,mood:-.1,blink:(t%2.4)<.1});
 o.stand();o.position.set(.95,.98,.2);o.rotation.y=-.12;o.body.rotation.set(0,0,0);o.R.elbow.rotation.set(-.2,0,0);o.L.rotation.set(-.05,0,-.12);const h=t>Z('13')+.12;o.R.rotation.set(-.3,0,.1);o.head.rotation.set(h?-.1:.3,h?0:-.15,0);o.face.set({mood:h?1:-1,blink:!h&&(t%2)<.1,wide:h?1.2:1});m.visible=h;if(h){micUp(o,m)}
 kd.visible=!h;kd.scale.setScalar(1);kd.rotation.set(0,0,0);if(!h){hold(o,kd,'R',.2);kd.set(0)}c.position.set(h?-.55:.3,0,h?1.05:-.1);c.rotation.y=h?.3:-.2;c.cover(0);c.pose(t,{});c.head.rotation.y=.2;
 const z=ease(seg(t,A('13')-.3,A('13')));if(h)lk(cam,[.05,2.35,8.2],[0,1.5,0]);else lk(cam,[lerp(.05,-.75,z),lerp(2.35,2.3,z),lerp(8.3,5.2,z)],[lerp(0,-.7,z),lerp(1.5,1.6,z),0]);st.draw(s,cam);kd.visible=false;st.vignette(.25);cap(t)}]);
 sm.push([TS2,tl.dur+1,t=>{const {s,cam,o,c,m,wf,eat,tvd}=LV;tvd(t);eat(t,1);o.stand();o.position.set(.75,.98,.25);o.rotation.y=-.12;m.visible=true;sing(t,TS2+.05);micUp(o,m);c.position.set(-.55,0,1.05);c.pose(t,{});c.head.rotation.y=0;c.cover(outCubic(seg(t,TS2+.1,TS2+.28)));wf.head.rotation.y=.4;wf.face.set({mood:-.1});lk(cam,[.1,2.3,7.3+.05*Math.sin(t*60)],[.12+.03*Math.sin(t*71),1.45,0]);st.draw(s,cam);o.updateMatrixWorld(true);const p=st.project(o.head.localToWorld(V(0,-.3,.9)),cam);waves(p[0],p[1],t,TS2+.08);st.vignette(.25);cap(t,{y:1420})}])}

sm.sort((a,b)=>a[0]-b[0]);
return t=>{const e=sm.find(q=>t>=q[0]&&t<q[1])||sm.at(-1);x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.clearRect(0,0,W,H);e[2](t);return st.cv.toDataURL('image/jpeg',.95).split(',')[1]}
}
