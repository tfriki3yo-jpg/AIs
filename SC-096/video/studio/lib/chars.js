// 再利用キャラクターと小道具。すべてコードで生成（外部素材なし）
import * as THREE from 'three';
import {RoundedBoxGeometry} from '/node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {hash,lerp,clamp} from './util.js';
export const mat=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.55,metalness:0,...o});
const S=(r,m,x=0,y=0,z=0,sx=1,sy=1,sz=1)=>{const g=new THREE.Mesh(new THREE.SphereGeometry(r,40,28),m);g.position.set(x,y,z);g.scale.set(sx,sy,sz);g.castShadow=g.receiveShadow=true;return g};
const C=(r,l,m,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{const g=new THREE.Mesh(new THREE.CapsuleGeometry(r,l,10,24),m);g.position.set(x,y,z);g.rotation.set(rx,ry,rz);g.castShadow=g.receiveShadow=true;return g};
const B=(w,h,d,m,x=0,y=0,z=0,r=.06)=>{const g=new THREE.Mesh(new RoundedBoxGeometry(w,h,d,4,Math.min(r,w/2.01,h/2.01,d/2.01)),m);g.position.set(x,y,z);g.castShadow=g.receiveShadow=true;return g};
const Y=(a,b,h,m,x=0,y=0,z=0,n=40)=>{const g=new THREE.Mesh(new THREE.CylinderGeometry(a,b,h,n),m);g.position.set(x,y,z);g.castShadow=g.receiveShadow=true;return g};
const G=(...c)=>{const g=new THREE.Group();c.forEach(o=>g.add(o));return g};
export {S as sphere,C as capsule,B as box,Y as cyl,G as group};
export function label(w,h,draw,o={}){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');draw(x,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;
  const k=o.k||.01;const m=new THREE.Mesh(new THREE.PlaneGeometry(w*k,h*k),new THREE.MeshBasicMaterial({map:t,transparent:true,toneMapped:false,side:o.side??THREE.DoubleSide}));m.redraw=f=>{x.clearRect(0,0,w,h);f(x,w,h);t.needsUpdate=true};return m}

// ---- 足（裸足）。つま先が +z、足裏が -y
export function foot(k=1,skin='#f3b98c'){const m=mat(skin,{roughness:.6}),p=mat('#ea9f7c'),n=mat('#ffe3d2',{roughness:.3});const g=new THREE.Group();
  g.add(S(.3,m,0,.12,-.42,.95,.85,1.05),S(.33,m,0,.13,-.05,.86,.62,1.5),S(.37,m,.02,.1,.33,1.08,.56,.85),S(.27,p,.02,-.02,.34,1.1,.35,.8),S(.22,p,0,-.04,-.42,.95,.4,1),C(.19,.35,m,0,.5,-.42));
  const T=[[-.3,.17,.62],[-.08,.125,.7],[.1,.115,.68],[.25,.105,.61],[.38,.095,.5]];g.toes=T.map(([x,r,z])=>{const t=G(S(r,m,0,0,0,1,.9,1.25),S(r*.62,n,0,r*.55,r*.55,1,.35,.9),S(r*.7,p,0,-r*.35,r*.35,1,.6,1));t.position.set(x,.1,z);g.add(t);return t});
  g.scale.setScalar(k);return g}
export const wiggle=(f,t,a=1)=>f.toes.forEach((o,i)=>o.rotation.x=-a*.45*Math.max(0,Math.sin(t*9-i*.7)));

function face(head,{r=1,z=.86,ey=.06,ex=.3,es=.12,brow='#23160f',lash=false}={}){const k=mat('#1c1416',{roughness:.25}),w=new THREE.MeshBasicMaterial({color:'#fff'});const f=new THREE.Group();
  f.eyes=[-1,1].map(s=>{const e=G(S(es,k,0,0,0,.82,1.25,.45),S(es*.33,w,-.035,es*.55,es*.42));e.position.set(s*ex,ey,z);e.rotation.y=s*.28;f.add(e);return e});
  f.brows=[-1,1].map(s=>{const b=C(.045,.2,mat(brow),s*ex,ey+.3,z+.02,0,0,Math.PI/2);f.add(b);return b});
  f.mouth=G(S(.15,mat('#6b1c22'),0,0,0,1,1,.4),S(.1,mat('#ef7f86'),0,-.06,.03,1,.5,.4));f.mouth.position.set(0,-.33,z+.0);f.add(f.mouth);
  // open 0..1, mood -1(怒/困)..1(喜), blink
  f.set=({open=0,mood=0,blink=0,wide=1}={})=>{f.mouth.scale.set(lerp(1.05,.95,open)*wide,lerp(.13,1.15,open),1);f.eyes.forEach(e=>e.scale.y=blink?.12:1);f.brows.forEach((b,i)=>{const s=i?1:-1;b.rotation.z=Math.PI/2+s*mood*-.35;b.position.y=ey+.3+(mood>0?.05:-.02)})};f.set();head.add(f);return f}

export function arm(m,hand,len=.75,r=.15){const a=new THREE.Group();a.add(C(r,len*.42,m,0,-len*.27,0));const e=new THREE.Group();e.position.y=-len*.55;e.add(C(r*.92,len*.4,m,0,-len*.25,0),S(r*1.15,hand,0,-len*.56,0));a.add(e);a.elbow=e;return a}

// ---- 主人公「俺」
export function ore(o={}){const skin=mat('#f6c49b'),coat=o.coat||mat('#f7f7f4',{roughness:.7}),sleeve=o.sleeve||coat,hair=mat(o.hair||'#2b1b17',{roughness:.7}),pants=mat(o.pants||'#34507d',{roughness:.8}),shirt=mat(o.shirt||'#ff7a2f');const g=new THREE.Group();
  const body=new THREE.Group();const pts=[[.02,0],[.56,.0],[.6,.08],[.53,.5],[.42,.95],[.25,1.13],[.02,1.15]].map(p=>new THREE.Vector2(...p));const c=new THREE.Mesh(new THREE.LatheGeometry(pts,44),coat);c.castShadow=c.receiveShadow=true;body.add(c);
  body.add(S(.34,shirt,0,.86,.2,.62,.85,.6));if(!o.plain){body.add(B(.03,.8,.03,mat('#cfd2d4'),0,.38,.565,.01));[.18,.4,.6].forEach(y=>body.add(S(.035,mat('#7d8791'),.07,y,.57-y*.05)));body.add(B(.2,.2,.04,mat('#e9ebec'),-.27,.55,.46,.02),B(.04,.17,.04,mat('#e23b3b'),-.27,.66,.48,.01))}
  const head=new THREE.Group();head.position.y=1.84;head.scale.setScalar(.88);head.add(S(.92,skin,0,0,0,1.02,.95,.97),S(.17,skin,-.92,-.08,0,.6,1,1),S(.17,skin,.92,-.08,0,.6,1,1),S(.1,mat('#f0ae84'),0,-.13,.9,1,.8,.8));
  for(const s of[-1,1])head.add(S(.15,mat('#f79f86',{transparent:true,opacity:.65}),s*.53,-.2,.72,1,.6,.35));
  const cap=new THREE.Mesh(new THREE.SphereGeometry(.97,44,24,0,Math.PI*2,0,1.25),hair);cap.position.set(0,.03,-.07);cap.rotation.x=-.32;cap.castShadow=true;head.add(cap);
  for(let i=0;i<13;i++){const a=i/13*Math.PI*2,q=new THREE.Mesh(new THREE.ConeGeometry(.23,.62,14),hair);q.position.set(Math.sin(a)*.5,.8+.05*Math.cos(i*3),Math.cos(a)*.42-.12);q.rotation.set(Math.cos(a)*.62-.25,0,-Math.sin(a)*.72);q.castShadow=true;head.add(q)}
  for(const x of[-.42,-.12,.2,.48]){const q=new THREE.Mesh(new THREE.ConeGeometry(.15,.42,12),hair);q.position.set(x,.56-.1*Math.abs(x),.76-.25*Math.abs(x));q.rotation.set(2.75,0,x*.55);head.add(q)}
  const f=face(head);body.add(head);g.add(body);
  const L=arm(sleeve,skin),R=arm(sleeve,skin);L.position.set(-.5,.98,0);R.position.set(.5,.98,0);body.add(L,R);
  const legs=[-1,1].map(s=>{const l=new THREE.Group();l.position.set(s*.24,.08,0);const u=C(.17,.3,pants,0,-.2,0);const kn=new THREE.Group();kn.position.y=-.42;kn.add(C(.155,.26,pants,0,-.16,0));const ft=foot(.62);ft.position.set(0,-.58,.12);if(s<0)ft.scale.x*=-1;kn.add(ft);l.add(u,kn);l.knee=kn;l.foot=ft;g.add(l);return l});
  Object.assign(g,{body,head,face:f,L,R,legs});
  g.stand=()=>{body.position.y=0;legs.forEach(l=>{l.rotation.set(0,0,0);l.knee.rotation.set(0,0,0)});g.position.y=.98};
  g.sit=()=>{legs.forEach(l=>{l.rotation.set(-1.45,0,0);l.knee.rotation.set(1.45,0,0)})};g.stand();return g}

// ---- ハカル。頭のセンサーは setSensor() で毎回付け替える
export function hakaru(){const w=mat('#e9eef2',{roughness:.32,metalness:.15}),d=mat('#38424f',{roughness:.4,metalness:.4}),cy=new THREE.MeshStandardMaterial({color:'#49e3ff',emissive:'#29c8f0',emissiveIntensity:1.3}),o=mat('#ff9a3c');const g=new THREE.Group();
  g.add(B(1.05,1.05,.8,w,0,.98,0,.22),B(.62,.42,.06,d,0,1.02,.4,.05),B(1.1,.12,.84,o,0,.56,0,.05));g.gauge=S(.09,cy,-.15,1.05,.45);g.add(g.gauge,S(.06,o,.05,1.05,.45),S(.06,mat('#7ee08a'),.2,1.05,.45));
  for(const s of[-1,1]){const h=Y(.3,.3,.22,d,s*.42,.3,0);h.rotation.z=Math.PI/2;const hb=Y(.13,.13,.24,o,s*.42,.3,0);hb.rotation.z=Math.PI/2;g.add(h,hb)}
  const head=new THREE.Group();head.position.y=2.1;head.add(Y(.13,.16,.3,d,0,-.6,0),B(1.5,1.05,1.0,w,0,0,0,.3),B(1.22,.74,.1,mat('#101722',{roughness:.15}),0,0,.49,.12));
  const eg=new THREE.CapsuleGeometry(.075,.13,8,16);g.eyes=[-1,1].map(s=>{const e=new THREE.Mesh(eg,new THREE.MeshBasicMaterial({color:'#67f0ff'}));e.position.set(s*.4,.1,.56);head.add(e);return e});
  g.mouth=new THREE.Mesh(new RoundedBoxGeometry(.34,.05,.02,2,.02),new THREE.MeshBasicMaterial({color:'#67f0ff'}));g.mouth.position.set(0,-.26,.56);head.add(g.mouth);
  head.add(Y(.025,.025,.35,d,.55,.68,-.1),S(.08,o,.55,.88,-.1));for(const s of[-1,1]){const e=Y(.2,.2,.14,o,s*.8,0,0);e.rotation.z=Math.PI/2;head.add(e)}
  g.add(head);g.head=head;g.slot=new THREE.Group();head.add(g.slot);g.setSensor=o=>{g.slot.clear();g.slot.add(o)};
  g.L=arm(d,w,.8,.1);g.R=arm(d,w,.8,.1);g.L.position.set(-.62,1.3,0);g.R.position.set(.62,1.3,0);g.L.rotation.z=-.18;g.R.rotation.z=.18;g.add(g.L,g.R);
  g.talk=(a,t)=>{g.mouth.scale.set(1-.35*a,1+3.2*a,1);const b=(t%3.7)<.1;g.eyes.forEach(e=>e.scale.y=b?.1:1)};return g}
export function noseSensor(k=1){const m=mat('#f2a98c',{roughness:.45}),n=mat('#5d2a24');const g=G(C(.17,.38,m,0,.2,.02,-.25),S(.27,m,0,-.08,.2,1,.9,1),S(.18,m,-.24,-.13,.08,1,.85,1),S(.18,m,.24,-.13,.08,1,.85,1),S(.085,n,-.14,-.27,.2,1.1,.6,1.2),S(.085,n,.14,-.27,.2,1.1,.6,1.2));g.scale.setScalar(k);return g}

// ---- 猫。無言で行動する
export function cat(){const o=mat('#e9923b',{roughness:.8}),d=mat('#c46a1f',{roughness:.8}),w=mat('#fff4e4',{roughness:.8}),k=mat('#1b1512',{roughness:.2}),p=mat('#f08a8a');const g=new THREE.Group();const body=new THREE.Group();
  body.add(S(.42,o,0,.45,-.1,.9,.92,1.25),S(.32,w,0,.42,.16,.75,.85,.7));for(const z of[-.4,-.18,.02])body.add(S(.42,d,0,.475,z,.88,.9,.13));
  const legs=[[-.2,.22],[.2,.22],[-.2,-.42],[.2,-.42]].map(([x,z])=>{const l=G(C(.095,.16,o,0,-.1,0),S(.11,w,0,-.24,.04,1,.65,1.25));l.position.set(x,.3,z);body.add(l);return l});
  const head=new THREE.Group();head.position.set(0,1.0,.28);head.add(S(.46,o,0,0,0,1.08,.92,.92),S(.17,w,-.1,-.15,.36,1,.8,.7),S(.17,w,.1,-.15,.36,1,.8,.7),S(.05,p,0,-.06,.5,1.2,.8,.7));
  for(const s of[-1,1]){const e=new THREE.Mesh(new THREE.ConeGeometry(.17,.34,4),o);e.position.set(s*.29,.42,0);e.rotation.set(0,Math.PI/4,-s*.28);e.castShadow=true;const i=new THREE.Mesh(new THREE.ConeGeometry(.1,.22,4),p);i.position.set(s*.29,.41,.07);i.rotation.set(0,Math.PI/4,-s*.28);head.add(e,i)}
  for(const x of[-.12,0,.12])head.add(S(.05,d,x,.34,.27,.6,1.8,.8));
  const eyes=[-1,1].map(s=>{const e=G(S(.095,mat('#f7e26a',{roughness:.2}),0,0,0,1,1,.45),S(.06,k,0,0,.028,.6,1.2,.5),S(.105,o,0,.075,.0,1.05,.75,.62));e.position.set(s*.19,.05,.375);e.rotation.y=s*.35;head.add(e);return e});
  const wm=new THREE.MeshBasicMaterial({color:'#fff'});for(const s of[-1,1])for(const y of[-.12,-.18]){const h=Y(.008,.008,.34,wm,s*.38,y,.36);h.rotation.set(0,s*-.4,Math.PI/2+s*(y+.15)*3);head.add(h)}
  const tail=new THREE.Group();tail.position.set(0,.55,-.55);let q=tail;const ts=[];for(let i=0;i<6;i++){const n=new THREE.Group();n.position.y=i?.15:0;n.add(S(.105-.004*i,i%2?d:o,0,.06,0,1,1.15,1));q.add(n);q=n;ts.push(n)}
  body.add(head,tail);g.add(body);Object.assign(g,{body,head,legs,eyes,tail:ts});
  g.pose=(t,{walk=0,sleep=0,awake=1}={})=>{ts.forEach((n,i)=>n.rotation.x=(i?-.22:-.75)+.1*Math.sin(t*3-i*.6)*(1-sleep));legs.forEach((l,i)=>l.rotation.x=walk*.6*Math.sin(t*13+(i%3?Math.PI:0)));body.position.y=walk*.045*Math.abs(Math.sin(t*13))-sleep*.17;head.position.y=1.0-sleep*.32;head.rotation.z=sleep*.25;eyes.forEach(e=>{e.children[2].position.y=awake?.075:.0;e.children[2].scale.set(1.05,awake?.75:1.1,.72)})};g.pose(0);return g}
export function moverCap(){const b=mat('#2467c9');const g=G(S(.3,b,0,0,0,1.05,.62,1.05),B(.44,.04,.3,b,0,-.03,.32,.02));g.position.set(0,.4,.02);g.scale.setScalar(.8);return g}
export function suitcase(c='#d8433b'){const g=G(B(.62,.46,.24,mat(c),0,.27,0,.07),B(.26,.05,.06,mat('#3b2a25'),0,.6,0,.02),B(.04,.1,.05,mat('#3b2a25'),-.11,.55,0,.01),B(.04,.1,.05,mat('#3b2a25'),.11,.55,0,.01));for(const x of[-.2,.2])g.add(B(.06,.47,.25,mat('#f4d9a0'),x,.27,0,.02));return g}
export function carton(t='足から遠い所へ'){const g=G(B(.8,.62,.62,mat('#c99a5f',{roughness:.9}),0,.31,0,.02),B(.14,.63,.63,mat('#e8d3a4'),0,.31,0,.01));const l=label(260,90,(x,w,h)=>{x.fillStyle='#5a3a1c';x.font='900 40px Noto';x.textAlign='center';x.fillText(t,w/2,58,240)},{k:.0029});l.position.set(0,.4,.32);g.add(l);return g}

// ---- 臭いもの代表
export function skunk(){const k=mat('#1d1d22',{roughness:.75}),w=mat('#f6f6f6',{roughness:.8}),p=mat('#ff9aa8'),e=mat('#fff',{roughness:.2});const g=G(S(.5,k,0,.55,0,.9,1,.95),S(.2,w,0,.92,-.26,.7,1.7,.7),S(.42,k,0,1.25,.12,1.05,.95,.95),S(.13,w,0,1.5,.4,.45,1.4,.5),S(.09,p,0,1.18,.55,1.1,.8,.8));
  for(const s of[-1,1]){g.add(S(.13,k,s*.3,1.62,.05),S(.1,e,s*.17,1.34,.46,.8,1.1,.5),S(.055,mat('#111'),s*.16,1.33,.51),C(.09,.25,k,s*.5,.62,.15,0,0,s*.7),S(.15,k,s*.24,.1,.14,1,.6,1.4))}
  const t=new THREE.Group();for(let i=0;i<9;i++){const a=i/8;t.add(S(.24+.24*Math.sin(a*Math.PI*.85+.2),i%3==1?w:k,.35*a+.25*Math.sin(a*3),a*1.9,-.25-.3*Math.sin(a*3),1,.85,.9))}t.position.set(0,.45,-.5);g.add(t);g.tail=t;return g}
export function durian(){const m=mat('#a9b33a',{roughness:.6}),g=new THREE.Group();const b=new THREE.Group();b.add(S(.72,m,0,0,0,1,1.08,1));const q=new THREE.InstancedMesh(new THREE.ConeGeometry(.12,.27,6),mat('#8d9a2c',{roughness:.6}),190);const M=new THREE.Matrix4(),Q=new THREE.Quaternion(),U=new THREE.Vector3(0,1,0);for(let i=0;i<190;i++){const y=1-2*(i+.5)/190,r=Math.sqrt(1-y*y),a=i*2.39996,n=new THREE.Vector3(Math.cos(a)*r,y,Math.sin(a)*r);const hide=n.z>.72&&Math.abs(n.y)<.45;Q.setFromUnitVectors(U,n);M.compose(n.clone().multiply(new THREE.Vector3(.8,.86,.8)),Q,new THREE.Vector3(1,1,1).multiplyScalar(hide?.001:1));q.setMatrixAt(i,M)}q.castShadow=true;b.add(q,Y(.09,.11,.35,mat('#6d5127'),0,.95,0));
  for(const s of[-1,1])b.add(S(.12,mat('#fff',{roughness:.2}),s*.2,.06,.69,1,1.1,.4),S(.06,mat('#111'),s*.18,.05,.75),C(.035,.16,mat('#4b4f16'),s*.2,.24,.75,0,0,Math.PI/2+s*.45));b.add(S(.09,mat('#4a2a12'),0,-.2,.72,1.3,.35,.4));b.position.y=1.05;g.add(b,S(.17,mat('#6d5127'),-.27,.1,.1,1,.6,1.4),S(.17,mat('#6d5127'),.27,.1,.1,1,.6,1.4));g.body=b;return g}
export function can(){const m=mat('#d9dee2',{roughness:.22,metalness:.75}),g=new THREE.Group(),b=new THREE.Group();const pts=[[.01,-.42],[.4,-.5],[.7,-.36],[.78,-.33],[.76,-.26],[.8,0],[.76,.26],[.78,.33],[.7,.36],[.4,.53],[.01,.6]].map(p=>new THREE.Vector2(...p));const c=new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(pts).getPoints(60),64),m);c.castShadow=c.receiveShadow=true;b.add(c);
  const cv=document.createElement('canvas');cv.width=1024;cv.height=200;const x=cv.getContext('2d');x.fillStyle='#e8402f';x.fillRect(0,0,1024,200);x.fillStyle='#ffd23c';x.fillRect(0,0,1024,18);x.fillRect(0,182,1024,18);x.fillStyle='#fff';x.font='110px Dela';x.textAlign='center';for(const q of[256,768])x.fillText('にしん',q,138);const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;const lb=new THREE.Mesh(new THREE.CylinderGeometry(.805,.805,.44,48,1,true),new THREE.MeshStandardMaterial({map:tx,roughness:.5}));lb.rotation.y=Math.PI/2+Math.PI;b.add(lb);b.position.y=.95;g.add(b);for(const s of[-1,1]){g.add(S(.16,mat('#555'),s*.3,.1,.1,1,.6,1.4),C(.06,.25,mat('#555'),s*.3,.3,0))}
  g.body=b;return g}
export function judge(i=0){const hair=['#3a2a22','#777','#1c1c1c','#8a5a2b','#c9c9c9','#4a3326'][i%6],skin=['#f3c39c','#eab58c','#f7cfae'][i%3];const g=new THREE.Group(),s=mat(skin);g.add(C(.42,.5,mat('#fff',{roughness:.7}),0,.55,0),B(.16,.4,.05,mat(['#2c6fd1','#b23a48','#2d8a57'][i%3]),0,.75,.4,.02));const h=new THREE.Group();h.position.y=1.5;h.add(S(.5,s),S(.52,mat(hair),0,.1,-.09,1.02,.95,.95));const n=noseSensor(.62);n.position.set(0,-.02,.45);h.add(n);const f=face(h,{z:.44,ey:.14,ex:.2,es:.06,brow:hair});f.brows.forEach(b=>b.scale.set(.6,.6,.6));f.mouth.scale.multiplyScalar(.5);f.mouth.position.set(0,-.32,.41);const o=f.set;f.set=a=>{o(a);f.brows.forEach(b=>b.position.y=.3);f.mouth.scale.multiplyScalar(.55)};f.set();g.add(h);g.head=h;g.face=f;g.nose=n;return g}
export function person({coat='#7a89b8',hair='#3a2620',long=false}={}){const s=mat('#f6c9a6'),c=mat(coat,{roughness:.8}),h=mat(hair,{roughness:.6}),g=new THREE.Group();g.add(C(.55,.55,c,0,.6,0));const d=new THREE.Group();d.position.y=1.95;d.add(S(.66,s),S(.7,h,0,.1,-.12,1.03,1,.95));if(long)d.add(S(.35,h,-.55,-.35,-.1,.7,1.7,.8),S(.35,h,.55,-.35,-.1,.7,1.7,.8));const f=face(d,{z:.6,ey:.02,ex:.23,es:.085,brow:hair});g.add(d);const L=arm(c,s,.8,.14),R=arm(c,s,.8,.14);L.position.set(-.55,1.15,0);R.position.set(.55,1.15,0);g.add(L,R);Object.assign(g,{head:d,face:f,L,R});return g}
export function sock(c='#dfe3e8',c2='#5673a8'){const m=mat(c,{roughness:.95}),n=mat(c2,{roughness:.95});return G(C(.17,.55,m,0,.15,0),C(.175,.38,m,.2,-.28,0,0,0,1.25),S(.18,n,.44,-.36,0),S(.18,n,-.02,-.25,0),Y(.185,.185,.12,n,0,.5,0),Y(.186,.186,.06,n,0,.32,0))}
export function crown(){const m=mat('#ffc928',{metalness:.7,roughness:.25,emissive:'#7a4a00',emissiveIntensity:.35}),g=G(Y(.36,.34,.18,m));for(let i=0;i<7;i++){const a=i/7*Math.PI*2,c=new THREE.Mesh(new THREE.ConeGeometry(.12,.32,4),m);c.position.set(Math.cos(a)*.3,.22,Math.sin(a)*.3);g.add(c,S(.05,mat(i%2?'#e8453c':'#3c8be8',{roughness:.2}),Math.cos(a)*.3,.4,Math.sin(a)*.3))}return g}
export function flask(c='#a6d94a'){const gl=new THREE.MeshPhysicalMaterial({color:'#dff6ff',transparent:true,opacity:.32,roughness:.05,side:THREE.DoubleSide,depthWrite:false});const pts=[[.01,0],[.62,0],[.68,.08],[.2,.95],[.2,1.35],[.26,1.4]].map(p=>new THREE.Vector2(...p));const a=new THREE.Mesh(new THREE.LatheGeometry(pts,40),gl);const lq=[[.01,.03],[.6,.04],[.63,.1],[.42,.5],[.01,.5]].map(p=>new THREE.Vector2(...p));const b=new THREE.Mesh(new THREE.LatheGeometry(lq,40),mat(c,{roughness:.2,emissive:c,emissiveIntensity:.25}));return G(b,a)}
export function dome(){const w=mat('#f4f3ec',{roughness:.7}),g=new THREE.Group();g.add(Y(1.5,1.55,.4,mat('#cfd6db'),0,.2,0,64));const t=new THREE.Mesh(new THREE.SphereGeometry(1.5,64,24,0,Math.PI*2,0,Math.PI/2),w);t.scale.y=.42;t.position.y=.4;t.castShadow=t.receiveShadow=true;g.add(t);const l=new THREE.LineBasicMaterial({color:'#a9b2b5'});for(let k=0;k<2;k++)for(let i=-4;i<=4;i++){const p=[];for(let j=0;j<=40;j++){const u=i/4.6,v=lerp(-1,1,j/40)*Math.sqrt(1-u*u);const X=k?u:v,Z=k?v:u;p.push(new THREE.Vector3(X*1.503,.402+.632*Math.sqrt(Math.max(0,1-X*X-Z*Z)),Z*1.503))}g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(p),l))}for(let i=0;i<24;i++){const a=i/24*Math.PI*2;g.add(B(.12,.2,.03,mat('#4d6f8f',{emissive:'#ffd27a',emissiveIntensity:.25}),Math.sin(a)*1.54,.2,Math.cos(a)*1.54,.01));g.children.at(-1).rotation.y=a}return g}
export function dropper(){const g=G(Y(.2,.2,.55,mat('#5ec8f2',{roughness:.2,transparent:true,opacity:.85}),0,.45,0),new THREE.Mesh(new THREE.ConeGeometry(.12,.25,24),mat('#fff')),B(.3,.2,.02,mat('#fff'),0,.45,.2,.02));g.children[1].rotation.x=Math.PI;g.children[1].position.y=.05;return g}
export function truck(){const b=mat('#2467c9'),w=mat('#fff'),k=mat('#222');const g=G(B(2.6,1.7,1.3,w,-.4,1.35,0,.06),B(.95,1.15,1.25,b,1.45,1.05,0,.15),B(.05,.5,.95,mat('#9fd4ee',{roughness:.1}),1.93,1.3,0,.02));for(const x of[-1.1,1.35])for(const z of[-.6,.6]){const r=Y(.32,.32,.2,k,x,.32,z);r.rotation.x=Math.PI/2;g.add(r)}const l=label(600,200,(x,W,H)=>{x.fillStyle='#2467c9';x.font='84px Dela';x.textAlign='center';x.fillText('ねこの引越',W/2,130)},{k:.0036});l.position.set(-.4,1.45,.67);g.add(l);return g}

// ---- 臭いの煙（決定的）
const puffTex=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,4,64,64,62);g.addColorStop(0,'rgba(255,255,255,.85)');g.addColorStop(.5,'rgba(255,255,255,.35)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new THREE.CanvasTexture(c)})();
export function stink(n=26,c1='#8bd13a',c2='#9a5fd0',seed=1){const g=new THREE.Group();for(let i=0;i<n;i++){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:puffTex,color:new THREE.Color(c1).lerp(new THREE.Color(c2),hash(i+seed*9)),transparent:true,depthWrite:false}));g.add(s)}
  g.update=(t,{spread=.5,h=2,k=1,a=.75,rate=.45}={})=>g.children.forEach((s,i)=>{const p=(t*rate+hash(i*1.7+seed))%1,x=(hash(i*3.1+seed)-.5)*2;s.position.set(x*spread*(.4+p)+.18*Math.sin(t*2.5+i),p*h,(hash(i*5.3+seed)-.5)*spread);s.scale.setScalar(k*(.35+p*.9));s.material.opacity=a*Math.sin(p*Math.PI)});return g}

export function sneaker(){const r=mat('#d63a34',{roughness:.6}),w=mat('#f7f3ea'),g=new THREE.Group();g.add(S(.3,r,0,.16,.3,1,.8,1.25),S(.29,r,0,.24,-.28,.95,1.2,1),C(.25,.45,r,0,.16,.02,Math.PI/2),S(.17,w,0,.12,.6,1.3,.75,.6),Y(.2,.2,.05,mat('#5a1512'),0,.56,-.3));
  const so=C(.33,.62,w,0,-.04,.02,Math.PI/2);so.scale.set(1,1,.42);g.add(so);
  for(let i=0;i<8;i++)g.add(B(.42-(Math.abs(i-3.5)>3?.16:0),.05,.07,mat('#a89c90'),0,-.165+(Math.abs(i-3.5)>3?.03:0),-.5+i*.15,.02));for(let i=0;i<3;i++)g.add(B(.24,.04,.05,w,0,.44-i*.035,.08+i*.13,.015));return g}

// ---- モーツァルト（独自デザイン。白いかつら、赤い上着、えり飾り）
export function mozart(){const red=mat('#b3222f',{roughness:.6}),gold=mat('#e8b53a',{metalness:.55,roughness:.35}),wh=mat('#fbfaf4',{roughness:.75}),wig=mat('#f1ece0',{roughness:.85}),blk=mat('#1d1a20',{roughness:.5});
  const g=ore({coat:red,shirt:'#fbfaf4',pants:'#efe4c8',hair:'#8a5a34',plain:true});
  g.head.children.filter(o=>o.isMesh&&(o.geometry.type==='ConeGeometry'||(o.geometry.type==='SphereGeometry'&&o.geometry.parameters.radius===.97))).forEach(o=>o.visible=false);
  const w=new THREE.Group();const cap=new THREE.Mesh(new THREE.SphereGeometry(1.0,44,24,0,Math.PI*2,0,1.3),wig);cap.position.set(0,.05,-.1);cap.rotation.x=-.42;cap.castShadow=true;w.add(cap,S(.86,wig,0,.1,-.32,1.06,1.02,.85));
  for(let i=0;i<7;i++){const a=(i-3)/3;w.add(S(.27,wig,a*.6,.92-.2*a*a,.38-.16*Math.abs(a),1,1.05,1))} // 前髪のふくらみ
  for(const s of[-1,1])for(let j=0;j<3;j++){const c=C(.15,.3,wig,s*1.0,.2-j*.29,-.02,Math.PI/2);w.add(c);w.add(S(.07,mat('#d9d0bd'),s*1.0,.2-j*.29,.29,1,1,.5))} // 横の巻き髪
  w.add(B(.5,.2,.12,blk,0,-.45,-1.05,.05),S(.09,blk,0,-.45,-1.1));for(let j=0;j<4;j++)w.add(S(.17-.02*j,wig,0,-.66-j*.2,-1.02));
  g.head.add(w);g.wig=w;g.face.brows.forEach(b=>b.children?0:0);
  const b=g.body;for(const s of[-1,1]){const l=B(.06,.95,.05,gold,s*.17,.42,.555,.02);l.rotation.x=-.13;l.rotation.z=s*-.06;b.add(l)}for(let i=0;i<4;i++)b.add(S(.045,gold,.28,.2+i*.18,.53-i*.035),S(.045,gold,-.28,.2+i*.18,.53-i*.035));
  for(let i=0;i<4;i++)b.add(S(.15-.012*i,wh,0,.98-i*.13,.36+.05*i,1.25-.12*i,.62,.6)); // えり飾り
  // 胸の名札
  const nt=label(620,230,(x,w,h)=>{x.fillStyle='#fff';x.beginPath();x.roundRect(6,6,w-12,h-12,34);x.fill();x.fillStyle='#e0322f';x.beginPath();x.roundRect(6,6,w-12,56,[34,34,0,0]);x.fill();x.strokeStyle='#15101f';x.lineWidth=9;x.beginPath();x.roundRect(6,6,w-12,h-12,34);x.stroke();x.textAlign='center';x.textBaseline='middle';x.fillStyle='#fff';x.font='900 36px Noto';x.fillText('な ま え',w/2,37);x.fillStyle='#15101f';x.font='400 92px Dela';x.fillText('モーツァルト',w/2,146,w-50)},{k:.00168});nt.position.set(0,.82,.65);nt.rotation.x=-.13;nt.rotation.z=.03;b.add(nt);g.nameTag=nt;
  for(const a of[g.L,g.R])a.elbow.add(Y(.2,.18,.09,gold,0,-.29,0),Y(.21,.24,.12,wh,0,-.37,0));
  for(const l of g.legs){l.foot.visible=false;l.knee.add(S(.23,blk,0,-.5,.12,.85,.65,1.45),B(.16,.1,.05,gold,0,-.42,.38,.02))}
  return g}
export function kotatsu(){const f=mat('#c8505a',{roughness:1}),w=mat('#8a5a34',{roughness:.5});const q=new THREE.Mesh(new THREE.CylinderGeometry(1.5,2.0,.66,4,1).toNonIndexed().rotateY(Math.PI/4),f);q.geometry.computeVertexNormals();q.scale.set(1.16,1,.8);q.position.y=.33;q.castShadow=q.receiveShadow=true;const g=G(q,B(2.45,.1,1.6,w,0,.72,0,.04));for(let i=0;i<4;i++)g.add(S(.13,mat('#ff9a2a',{roughness:.6}),.72+[0,.24,.12,.12][i],.88+(i===3?.2:0),.3+[0,0,-.2,-.06][i],1,.85,1));return g}
export function portal(){const g=new THREE.Group();const m=c=>new THREE.MeshBasicMaterial({color:c,toneMapped:false,transparent:true});g.add(new THREE.Mesh(new THREE.CircleGeometry(1.25,48),m('#2a1050')));for(let i=0;i<5;i++){const r=new THREE.Mesh(new THREE.TorusGeometry(1.25-i*.23,.055-.006*i,8,48,Math.PI*1.45),m(['#ffd76a','#ff9adf','#8fd9ff','#c79bff','#ffffff'][i]));r.position.z=.02+i*.01;g.add(r)}g.update=t=>g.children.slice(1).forEach((r,i)=>r.rotation.z=t*(2.2+i*.8)*(i%2?-1:1));return g}
export function sheet(){return label(210,290,(x,w,h)=>{x.fillStyle='#fff6dc';x.fillRect(0,0,w,h);x.strokeStyle='#5a4632';x.lineWidth=2;for(let k=0;k<5;k++)for(let j=0;j<5;j++){x.beginPath();x.moveTo(14,30+k*52+j*7);x.lineTo(w-14,30+k*52+j*7);x.stroke()}x.fillStyle='#2a1b12';for(let k=0;k<5;k++)for(let i=0;i<9;i++){const a=26+i*19,b=30+k*52+hash(k*9+i)*28;x.beginPath();x.ellipse(a,b,6,4.4,-.4,0,7);x.fill();x.fillRect(a+4,b-22,2,22)}},{k:.0028})}
