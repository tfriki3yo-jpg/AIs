// 水の龍と、SC-004で新規に作った小道具。龍の寸法は検証モデル(calc.pyの標準推定)と同じ比率
import * as THREE from 'three';
import * as K from './chars.js';
import {hash,lerp,clamp} from './util.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z),{mat,sphere:S,capsule:C,box:B,cyl:Y,group:G}=K;
export const U=3.65/1.65;                       // 1mが何単位か（剣士の身長3.65単位=165cm）
export const DIM={a:.3033*U/2,b:.2123*U/2,loop:3.0696*U/2,body:9.6433*U,tail:1.8302*U,head:1.2168*U};
export const LEN=DIM.body+DIM.tail;
// ---- 流れる水の質感
export function water(o={}){return new THREE.ShaderMaterial({side:o.side??THREE.FrontSide,transparent:!!o.alpha,uniforms:{t:{value:0},lv:{value:-1e4},real:{value:0},al:{value:o.alpha||1},su:{value:o.su??1},foam:{value:o.foam??1},base:{value:o.base??0}},
 vertexShader:`varying vec2 q;varying vec3 n,vw,wp;void main(){q=uv;n=normalize(normalMatrix*normal);vec4 m=modelMatrix*vec4(position,1.);wp=m.xyz;vec4 e=viewMatrix*m;vw=normalize(-e.xyz);gl_Position=projectionMatrix*e;}`,
 fragmentShader:`uniform float t,lv,real,al,su,foam,base;varying vec2 q;varying vec3 n,vw,wp;
 float h(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
 float N(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
 void main(){if(wp.y<lv)discard;float a=q.y*6.28318;vec3 c=vec3(q.x*su*.42-t*2.6,cos(a)*1.5,sin(a)*1.5);
  float w=N(c)*.65+N(c*2.1+3.)*.35;                       // ゆっくりした乱れ
  float s=sin(a*4.+w*7.);float s2=sin(a*9.+w*12.+1.5);
  vec3 deep=vec3(.012,.07,.42),mid=vec3(.02,.27,.86),lite=vec3(.16,.74,1.),wh=vec3(.93,.99,1.);
  vec3 col=mix(deep,mid,smoothstep(-.35,-.2,s));col=mix(col,lite,smoothstep(.45,.58,s));
  col=mix(col,wh,foam*smoothstep(.86,.93,s2)*smoothstep(.42,.6,w));
  float nv=clamp(dot(normalize(n),vw),0.,1.),d=dot(normalize(n),normalize(vec3(.35,.8,.55)));
  col*=mix(.55,1.18,smoothstep(-.25,.35,d));col=mix(col,wh,base);
  float r=1.-nv;col=mix(col,wh,foam*smoothstep(.62,.7,r+(w-.5)*.5));col+=vec3(.5,.8,1.)*pow(max(dot(reflect(-vw,normalize(n)),normalize(vec3(.35,.8,.55))),0.),30.)*.8;
  vec3 cl=mix(vec3(.12,.56,.93),vec3(.72,.93,1.),smoothstep(.35,.95,r)+.35*smoothstep(.4,.9,s));col=mix(col,cl,real);
  gl_FragColor=vec4(col,al*mix(1.,.72+.28*r,real));
  #include <colorspace_fragment>
 }`})}
// 点の列を、弧の長さで引ける道にする。範囲外は直線で延ばす
export function path(pts,n=600){const c=new THREE.CatmullRomCurve3(pts,false,'centripetal'),P=c.getPoints(n),D=[0];for(let i=1;i<P.length;i++)D.push(D[i-1]+P[i].distanceTo(P[i-1]));const L=D.at(-1);
 const at=s=>{if(s<=0)return P[0].clone().addScaledVector(P[0].clone().sub(P[1]).normalize(),-s);if(s>=L)return P.at(-1).clone().addScaledVector(P.at(-1).clone().sub(P.at(-2)).normalize(),s-L);let a=0,b=D.length-1;while(b-a>1){const m=a+b>>1;D[m]<=s?a=m:b=m}return P[a].clone().lerp(P[b],(s-D[a])/(D[b]-D[a]||1))};at.len=L;return at}

const cone=(r,h,m,p,dir,sz=1)=>{const c=new THREE.Mesh(new THREE.ConeGeometry(r,h,10),m);c.position.copy(p);c.quaternion.setFromUnitVectors(V(0,1,0),dir.clone().normalize());c.scale.z=sz;return c};
// 頭: 口先が+z。首の付け根が原点
export function dragonHead(){const w=water({su:3,foam:.55}),f=water({su:2,base:.62,foam:.8}),tooth=new THREE.MeshBasicMaterial({color:'#f4fdff'}),dark=new THREE.MeshBasicMaterial({color:'#062b86',side:2}),g=new THREE.Group(),k=DIM.head/2.7;
 const up=G(S(.5,w,0,.12,.42,.95,1,1.15),S(.36,w,0,.1,1.35,.95,.72,1.95),S(.25,w,0,.2,1.98,1.12,.85,.9),S(.1,f,-.15,.37,2.08),S(.1,f,.15,.37,2.08),S(.3,dark,0,-.1,1.2,.85,.35,2.4));
 for(const s of[-1,1]){up.add(S(.17,f,s*.33,.42,.95,.7,.8,1.6),S(.115,new THREE.MeshBasicMaterial({color:'#ffd23c'}),s*.36,.3,1.03,.6,.95,1.1),S(.05,new THREE.MeshBasicMaterial({color:'#120a00'}),s*.415,.3,1.08,.5,1.7,.8));
  for(let i=0;i<7;i++)up.add(cone(.055,i<2?.34:.2,tooth,V(s*(.17+.035*i),-.16-(i<2?.05:0),2.08-i*.17),V(s*.1,-1,.05)));
  const hp=[V(s*.24,.5,.5),V(s*.42,.95,.1),V(s*.5,1.2,-.5),V(s*.42,1.62,-1.05)],hc=new THREE.CatmullRomCurve3(hp);for(let i=0;i<14;i++){const u=i/13;up.add(S(.12*(1-u*.88),f,...hc.getPoint(u).toArray(),1,1,1.35))}
  up.add(cone(.09,.55,f,V(s*.46,.6,.55),V(s*.6,.6,-1)))}
 const jaw=new THREE.Group();jaw.position.set(0,-.12,.42);jaw.add(S(.27,w,0,-.12,.62,1.05,.42,2.5),S(.2,f,0,-.1,1.2,1.1,.6,.8),S(.15,new THREE.MeshBasicMaterial({color:'#5fd2ff'}),0,.02,.62,.9,.3,3));
 for(const s of[-1,1])for(let i=0;i<6;i++)jaw.add(cone(.05,i<1?.3:.18,tooth,V(s*(.14+.03*i),.08,1.22-i*.17),V(s*.1,1,0)));
 for(let i=0;i<5;i++)jaw.add(cone(.07,.42,f,V((i-2)*.09,-.26,.95-.1*Math.abs(i-2)),V((i-2)*.15,-1,-.6)));
 const mane=new THREE.Group();for(let i=0;i<46;i++){const a=hash(i*3.3)*Math.PI*2,r=.32+.16*hash(i+9),l=.75+.75*hash(i*7.7);const c=cone(.13+.05*hash(i),l,i%3?f:w,V(Math.cos(a)*r,Math.sin(a)*r+.1,.12-.35*hash(i*1.9)),V(Math.cos(a)*1.0,Math.sin(a)*1.0,-1.1),.6);c.translateY(l*.35);c.userData.q=c.quaternion.clone();mane.add(c)}
 const wh=[-1,1].map(s=>{const o=new THREE.Group();let q=o;o.position.set(s*.26,.12,2.05);o.seg=[];for(let i=0;i<13;i++){const n=new THREE.Group();n.position.z=i?-.15:0;n.add(S(.045*(1-i/15),f,0,0,-.07,1,1,2));q.add(n);q=n;o.seg.push(n)}o.s=s;g.add(o);return o});
 g.add(up,jaw,mane);g.scale.setScalar(k);g.jaw=jaw;const ms=[w,f];g.ms=ms;
 g.update=(t,{open=.5,real=0,lv=-1e4}={})=>{jaw.rotation.x=open;up.rotation.x=-open*.22;ms.forEach(m=>{m.uniforms.t.value=t;m.uniforms.real.value=real;m.uniforms.lv.value=lv});mane.children.forEach((c,i)=>{c.quaternion.copy(c.userData.q);c.rotateX(.13*Math.sin(t*7+i));c.rotateZ(.13*Math.cos(t*6+i*2))});wh.forEach(o=>o.seg.forEach((n,i)=>{n.rotation.y=(i?0:o.s*-2.2)+o.s*.10+.16*Math.sin(t*5-i*.6);n.rotation.x=.08*Math.sin(t*4-i*.5+o.s)+(i<4?.12:-.06)}))};return g}

// 龍の全身。update(P,…) の P(d) は、首から尾へ距離 d の位置
export function dragon({rings=250,seg=22,foam=230}={}){const g=new THREE.Group(),m=water({}),fm=water({su:2,base:.6}),head=dragonHead(),nV=(rings+1)*(seg+1),pos=new Float32Array(nV*3),nor=new Float32Array(nV*3),uv=new Float32Array(nV*2),ix=[];
 for(let i=0;i<=rings;i++)for(let j=0;j<=seg;j++){const q=i*(seg+1)+j;uv[q*2]=i/rings*LEN;uv[q*2+1]=j/seg;if(i<rings&&j<seg)ix.push(q,q+1,q+seg+1,q+1,q+seg+2,q+seg+1)}
 const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(pos,3));geo.setAttribute('normal',new THREE.BufferAttribute(nor,3));geo.setAttribute('uv',new THREE.BufferAttribute(uv,2));geo.setIndex(ix);const mesh=new THREE.Mesh(geo,m);mesh.frustumCulled=false;m.side=THREE.DoubleSide;
 const nf=74,fins=new THREE.InstancedMesh(new THREE.ConeGeometry(.1,.5,7),fm,nf),dr=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.05,1),new THREE.MeshBasicMaterial({color:'#e9fbff'}),foam);fins.frustumCulled=dr.frustumCulled=false;g.add(mesh,fins,dr,head);g.head=head;g.drops=dr;
 const M=new THREE.Matrix4(),Q=new THREE.Quaternion(),X=V(0,1,0),sc=V(1,1,1);
 g.radius=d=>d<DIM.body?1:Math.max(0,1-(d-DIM.body)/DIM.tail);
 g.update=(P,t,{open=.5,up=null,spray=1,real=0,lv=-1e4,ref=null,scale=1,headDir=null}={})=>{m.uniforms.t.value=fm.uniforms.t.value=t;m.uniforms.real.value=fm.uniforms.real.value=real;m.uniforms.lv.value=fm.uniforms.lv.value=lv;
  const pts=[];for(let i=0;i<=rings;i++)pts.push(P(i/rings*LEN));const F=[];let n=null;
  for(let i=0;i<=rings;i++){const T=pts[Math.max(0,i-1)].clone().sub(pts[Math.min(rings,i+1)]).normalize();if(!n){n=(ref||X).clone();if(Math.abs(n.dot(T))>.95)n=V(0,0,1)}n=n.clone().addScaledVector(T,-n.dot(T)).normalize();const b=T.clone().cross(n);F.push([T,n,b]);const d=i/rings*LEN,r=g.radius(d)*(1+.05*Math.sin(d*2.1-t*9)+.03*Math.sin(d*5-t*14))*scale;
   for(let j=0;j<=seg;j++){const a=j/seg*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a),q=(i*(seg+1)+j)*3,A=DIM.a*r*ca,Bb=DIM.b*r*sa,nx=ca/DIM.a,ny=sa/DIM.b,nl=1/Math.hypot(nx,ny);
    pos[q]=pts[i].x+n.x*A+b.x*Bb;pos[q+1]=pts[i].y+n.y*A+b.y*Bb;pos[q+2]=pts[i].z+n.z*A+b.z*Bb;nor[q]=(n.x*nx+b.x*ny)*nl;nor[q+1]=(n.y*nx+b.y*ny)*nl;nor[q+2]=(n.z*nx+b.z*ny)*nl}}
  geo.attributes.position.needsUpdate=geo.attributes.normal.needsUpdate=true;
  const at=d=>{const f=clamp(d/LEN)*rings,i=Math.min(rings-1,Math.floor(f));return[pts[i].clone().lerp(pts[i+1],f-i),F[i]]};
  for(let i=0;i<nf;i++){const d=.3+(i/nf)*(LEN-1),[p,[T,N]]=at(d),r=g.radius(d)*scale;const dir=N.clone().multiplyScalar(1).addScaledVector(T,-1.1-.2*Math.sin(t*8+i)).normalize();Q.setFromUnitVectors(X,dir);const k=(.6+.7*hash(i*2.7))*r;sc.set(k,k,k*.6);p.addScaledVector(N,DIM.a*r*.95).addScaledVector(dir,.17*k);if(p.y<lv)sc.setScalar(1e-4);M.compose(p,Q,sc);fins.setMatrixAt(i,M)}fins.instanceMatrix.needsUpdate=true;
  for(let i=0;i<foam;i++){const u=(t*(.5+.6*hash(i*1.3))+hash(i*4.1))%1,d=hash(i*7.9)*LEN,[p,[T,N,b2]]=at(d),a=hash(i*3.7)*6.283,r=DIM.a*(1+u*2.6*(.4+hash(i)))*g.radius(d);p.addScaledVector(N,Math.cos(a)*r).addScaledVector(b2,Math.sin(a)*r).addScaledVector(T,-u*1.2);p.y-=u*u*.9;const k=spray*(1-u)*(.4+1.5*hash(i*5.5)**2);sc.set(k,k*(1+.6*hash(i)),k);if(p.y<lv||k<=0)sc.setScalar(1e-4);Q.set(0,0,0,1);M.compose(p,Q,sc);dr.setMatrixAt(i,M)}dr.instanceMatrix.needsUpdate=true;
  const T=(headDir||F[1][0]).clone().normalize();let u=(up||X).clone();u.addScaledVector(T,-u.dot(T)).normalize();const rx=u.clone().cross(T);head.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(rx,u,T));head.position.copy(pts[0]).addScaledVector(T,-.05);head.update(t,{open,real,lv})};
 return g}

// ---- 剣士（俺の体型を使った独自デザイン: 藍の法被、白い鉢巻、背中に水滴の印）
export function katana(blade='#dfeaf2',glow=0){const m=mat(blade,{metalness:.85,roughness:.18,emissive:'#2aa7ff',emissiveIntensity:glow}),g=G(C(.055,.5,mat('#22315e',{roughness:.8}),0,0,0),Y(.17,.17,.04,mat('#c9a24a',{metalness:.7,roughness:.3}),0,.34,0));const s=new THREE.Shape();s.moveTo(-.05,0);s.quadraticCurveTo(-.02,1.2,.12,2.25);s.quadraticCurveTo(.1,1.1,.06,0);const b=new THREE.Mesh(new THREE.ExtrudeGeometry(s,{depth:.025,bevelEnabled:true,bevelSize:.008,bevelThickness:.012,bevelSegments:1}),m);b.position.set(0,.36,-.012);b.castShadow=true;g.add(b);g.blade=b;return g}
export function swordsman(){const nv=mat('#23408f',{roughness:.8}),w=mat('#f4f1e6',{roughness:.9}),o=K.ore({coat:nv,sleeve:nv,hair:'#16161c',pants:'#e9e4d6',shirt:'#f4f1e6',plain:true});
 o.body.add(Y(.615,.63,.1,w,0,.1,0),Y(.565,.585,.13,mat('#e8a33a'),0,.36,0));for(const s of[-1,1]){const e=B(.1,.62,.05,w,s*.15,.72,.45,.02);e.rotation.set(-.3,0,s*-.28);o.body.add(e)}
 const hb=new THREE.Mesh(new THREE.TorusGeometry(.94,.07,10,48),w);hb.rotation.x=Math.PI/2-.12;hb.position.set(0,.36,-.02);hb.scale.set(1,.98,1.6);o.head.add(hb);o.tails=[-1,1].map(s=>{const q=new THREE.Group();q.position.set(s*.08,.42,-.95);q.add(B(.16,1.1,.03,w,0,-.5,0,.01));o.head.add(q);return q});
 for(const l of o.legs){l.knee.add(Y(.175,.17,.3,nv,0,-.2,0))}
 for(const a of[o.L,o.R])a.elbow.add(Y(.16,.15,.1,w,0,-.24,0));
 const k=katana('#dff3ff',.25);o.R.elbow.add(k);k.position.set(0,-.42,.05);k.rotation.x=Math.PI/2;o.sword=k;o.wind=(t,a=1)=>o.tails.forEach((q,i)=>{q.rotation.x=a*(1.15+.25*Math.sin(t*11+i));q.rotation.z=(i?1:-1)*.2+.12*Math.sin(t*9+i*2)});return o}

// ---- 水道メーターの頭（ハカル用センサー）
export function meterSensor(){const d=K.label(256,256,(x,w)=>dial(x,.0),{k:.0036});function dial(x,a){x.fillStyle='#fff';x.beginPath();x.arc(128,128,122,0,7);x.fill();x.lineWidth=10;x.strokeStyle='#1c5fb0';x.stroke();x.fillStyle='#123';x.font='900 34px Noto';x.textAlign='center';x.fillText('m³',128,88);x.fillStyle='#111';x.fillRect(58,104,140,40);x.fillStyle='#fff';x.font='700 32px NotoB';x.fillText('0000',128,136);x.save();x.translate(128,188);x.rotate(a);x.strokeStyle='#e0322b';x.lineWidth=8;x.beginPath();x.moveTo(0,8);x.lineTo(0,-34);x.stroke();x.restore()}
 const b=mat('#2c78c8',{roughness:.4}),h=Y(.5,.5,.22,b);h.rotation.x=Math.PI/2;const p=Y(.13,.13,1.5,mat('#c79a4b',{metalness:.7,roughness:.3}),0,-.05,-.08);p.rotation.z=Math.PI/2;d.position.z=.125;const g=G(h,p,d);g.spin=a=>d.redraw(x=>dial(x,a));return g}
// ---- 浴槽。前面は透明で水位が見える。1杯200L
export function tub({w=2.6,h=1.2,d=1.35,c='#f7fbfd',glass=true}={}){const m=mat(c,{roughness:.25}),g=G(B(w,.12,d,m,0,.06,0,.05),B(.12,h,d,m,-w/2,h/2,0,.05),B(.12,h,d,m,w/2,h/2,0,.05),B(w,h,.12,m,0,h/2,-d/2,.05),B(w+.3,.13,.24,m,0,h,-d/2,.06),B(.24,.13,d+.2,m,-w/2,h,0,.06),B(.24,.13,d+.2,m,w/2,h,0,.06));
 const gm=new THREE.MeshPhysicalMaterial({color:'#dff6ff',transparent:true,opacity:.22,roughness:.05,depthWrite:false});if(glass)g.add(new THREE.Mesh(new THREE.BoxGeometry(w-.1,h,.05),gm));else g.add(B(w,h,.12,m,0,0,0,.05));g.children.at(-1).position.set(0,h/2,d/2);const wt=pool(w-.14,h-.2,d-.14);wt.position.y=.12;g.add(wt);g.level=(l,t)=>wt.level(l,t);g.w=w;g.h=h;return g}
// 直方体の水。level(0..1)
export function pool(w,h,d){const m=new THREE.MeshStandardMaterial({color:'#2c9fe6',roughness:.08,transparent:true,opacity:.78,emissive:'#0f6fc4',emissiveIntensity:.28}),b=new THREE.Mesh(new THREE.BoxGeometry(w,1,d),m),s=new THREE.PlaneGeometry(w,d,40,14);s.rotateX(-Math.PI/2);const top=new THREE.Mesh(s,new THREE.MeshStandardMaterial({color:'#8fe0ff',roughness:.05,emissive:'#49b9ef',emissiveIntensity:.35,side:2}));const g=G(b,top),y0=s.attributes.position.clone();
 g.level=(l,t,wave=1)=>{g.visible=l>.002;b.scale.y=Math.max(.001,h*l);b.position.y=h*l/2;top.position.y=h*l+.004;for(let i=0;i<y0.count;i++)s.attributes.position.setY(i,.035*wave*Math.sin(y0.getX(i)*4+t*9)*Math.cos(y0.getZ(i)*3+t*6));s.attributes.position.needsUpdate=true;s.computeVertexNormals()};g.h=h;return g}
// 蛇口からの水や、浴槽から浴槽への流れ
export function stream(r=.09){const m=water({su:6,foam:.8}),g=new THREE.Mesh(new THREE.BufferGeometry(),m);g.frustumCulled=false;g.set=(pts,t,k=1)=>{g.geometry.dispose();g.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),24,r*k,12);m.uniforms.t.value=t};m.uniforms.real.value=.45;return g}
export function faucet(){const m=mat('#dfe5ea',{metalness:.9,roughness:.15}),g=G(Y(.12,.12,.5,m,0,.25,0),C(.1,.55,m,0,.5,.3,Math.PI/2),C(.09,.14,m,0,.4,.64),Y(.05,.05,.2,m,0,.62,0),C(.05,.4,m,0,.73,0,0,0,Math.PI/2),S(.075,mat('#e23b3b'),-.27,.73,0),S(.075,mat('#2c78c8'),.27,.73,0));return g}
export const splash=(n=60)=>{const g=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.07,1),new THREE.MeshBasicMaterial({color:'#dff7ff'}),n);g.frustumCulled=false;const M=new THREE.Matrix4(),Q=new THREE.Quaternion();g.update=(p,t,k=1,R=.8,H=1.6)=>{for(let i=0;i<n;i++){const u=(t*1.7+hash(i*2.3))%1,a=hash(i*5.1)*6.283,v=.4+.6*hash(i*3.3),s=k*(1-u)*(.4+hash(i*8.8));M.compose(V(p.x+Math.cos(a)*R*u*v,p.y+H*v*(u*2.6-2.6*u*u),p.z+Math.sin(a)*R*u*v),Q,V(s||1e-4,s||1e-4,s||1e-4));g.setMatrixAt(i,M)}g.instanceMatrix.needsUpdate=true};return g};
export function floatRing(){const g=new THREE.Group();for(let i=0;i<10;i++){const r=new THREE.Mesh(new THREE.TorusGeometry(.5,.17,14,8,Math.PI/5+.01),mat(i%2?'#ff5d5d':'#ffffff',{roughness:.4}));r.rotation.set(Math.PI/2,0,i*Math.PI/5);r.castShadow=true;g.add(r)}return g}
export function wife(){const g=K.person({coat:'#e08aa6',hair:'#3a2620',long:true}),sk=mat('#5b6a92',{roughness:.85}),s=mat('#f6c9a6');const pts=[[.02,-1.15],[.74,-1.15],[.7,-1.05],[.56,-.1],[.53,.45],[.02,.5]].map(p=>new THREE.Vector2(...p)),k=new THREE.Mesh(new THREE.LatheGeometry(pts,36),sk);k.castShadow=true;g.add(k,B(.74,1.0,.06,mat('#fff6e6',{roughness:.9}),0,.35,.56,.03));
 for(const q of[-1,1]){g.add(C(.11,.3,s,q*.24,-1.25,0),S(.2,mat('#f3a9bf'),q*.24,-1.5,.12,.9,.55,1.4));const h=S(.3,g.head.children[1].material,q*.16,.42,.42,1.1,.62,.7);h.rotation.z=q*-.35;g.head.add(h)}g.base=1.6;return g}
