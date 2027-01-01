// 画面合成: WebGL → 2Dキャンバス。字幕・HUD・144p化・モザイクなどの共通演出
import * as THREE from 'three';
import {RoomEnvironment} from '/node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {clamp,seg,outBack,outCubic,pop,hash} from './util.js';
export const W=1080,H=1920;
export const SP={ore:'#ffe14a',hakaru:'#7df0ff',news:'#ffffff',wife:'#ffffff'};
export function makeStage(tl){
  const gl=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});gl.setSize(W,H,false);gl.shadowMap.enabled=true;gl.shadowMap.type=THREE.PCFShadowMap;gl.toneMapping=THREE.NeutralToneMapping;gl.toneMappingExposure=1.0;
  const env=new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(),.04).texture;
  const cv=document.createElement('canvas');cv.width=W;cv.height=H;const x=cv.getContext('2d',{willReadFrequently:false});document.body.append(cv);
  const L=Object.fromEntries(tl.lines.map(l=>[l.id,l]));
  const st={gl,x,cv,L,W,H};
  st.scene=({bg='#9fd8ef',amb=.55,sun=2.6,sunPos=[4,8,6],fov=36}={})=>{const s=new THREE.Scene();s.background=new THREE.Color(bg);s.environment=env;s.environmentIntensity=amb;const d=new THREE.DirectionalLight('#fff3df',sun);d.position.set(...sunPos);d.castShadow=true;d.shadow.mapSize.set(2048,2048);const c=d.shadow.camera;c.left=c.bottom=-6;c.right=c.top=6;c.far=30;d.shadow.bias=-.0004;d.shadow.normalBias=.03;d.shadow.radius=4;s.add(d,d.target);s.sun=d;const cam=new THREE.PerspectiveCamera(fov,W/H,.1,200);return{s,cam}};
  st.look=(cam,p,t,k=1.17,up=.24)=>{const T=new THREE.Vector3(...t),P=new THREE.Vector3(...p).sub(T).multiplyScalar(k).add(T);P.y+=up;T.y+=up;cam.position.copy(P);cam.lookAt(T)};
  st.draw=(s,cam)=>{gl.setScissorTest(false);gl.setViewport(0,0,W,H);cam.aspect=W/H;cam.updateProjectionMatrix();gl.render(s,cam);x.drawImage(gl.domElement,0,0)};
  st.inset=(s,cam,a,b,w,h,r=18)=>{gl.setViewport(0,H-h,w,h);gl.setScissor(0,H-h,w,h);gl.setScissorTest(true);cam.aspect=w/h;cam.updateProjectionMatrix();gl.render(s,cam);x.save();x.beginPath();x.roundRect(a,b,w,h,r);x.clip();x.drawImage(gl.domElement,0,0,w,h,a,b,w,h);x.restore()};
  st.amp=(who,t)=>{for(const l of tl.lines)if(l.s===who&&t>=l.t0&&t<l.t1)return clamp((l.env[Math.floor((t-l.t0)*30)]||0)*1.25);return 0};
  st.text=(s,a,b,{size=70,font='Round',weight=800,fill='#fff',stroke='#14121c',sw=.22,align='center',scale=1,rot=0,alpha=1,max=0,shadow=true}={})=>{x.save();x.globalAlpha=alpha;x.translate(a,b);x.rotate(rot);x.scale(scale,scale);x.font=`${weight} ${size}px ${font}`;x.textAlign=align;x.textBaseline='middle';if(max){const w=x.measureText(s).width;if(w>max){const k=max/w;x.scale(k,k)}}x.lineJoin='round';if(stroke){if(shadow){x.shadowColor='rgba(0,0,0,.45)';x.shadowBlur=size*.18;x.shadowOffsetY=size*.07}x.lineWidth=size*sw;x.strokeStyle=stroke;x.strokeText(s,0,0);x.shadowColor='transparent'}x.fillStyle=fill;x.fillText(s,0,0);x.restore()};
  st.panel=(a,b,w,h,r,fill,stroke,lw=6)=>{x.beginPath();x.roundRect(a,b,w,h,r);if(fill){x.fillStyle=fill;x.fill()}if(stroke){x.lineWidth=lw;x.strokeStyle=stroke;x.stroke()}};
  st.caption=(t,{y=1395,skip=[],cx=540,max=920}={})=>{for(const l of tl.lines){if(skip.includes(l.id)||t<l.t0-.03||t>l.t1+.22)continue;const n=tl.lines[tl.lines.indexOf(l)+1];if(n&&t>=n.t0-.03)continue;const ls=l.cap.split('\n'),sz=Math.max(...ls.map(s=>s.length))<8?104:84,k=.86+.14*pop(t,l.t0-.03,.16);ls.forEach((s,i)=>st.text(s,cx,y+(i-(ls.length-1)/2)*108,{size:sz,fill:SP[l.s],scale:k,max}))}};
  st.note=(s,y=338,size=30)=>{x.save();x.font=`700 ${size}px NotoB`;const w=x.measureText(s).width+36;st.panel(540-w/2,y-size*.85,w,size*1.7,10,'rgba(10,12,20,.62)');x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.fillText(s,540,y+1);x.restore()};
  // 「俺の足：？位」ボード
  st.board=(dy=0,o={})=>{const {txt='俺の足：',val='？',unit='位',sub='',rot=0,sx=1}=o;x.save();x.translate(540,205+dy);x.rotate(rot);x.scale(sx,1);x.fillStyle='#4a2f1a';x.fillRect(-250,-420,12,340);x.fillRect(238,-420,12,340);st.panel(-345,-82,690,164,26,'#2a1b12');st.panel(-333,-70,666,140,20,'#fff6da','#f0b429',8);x.textBaseline='middle';x.textAlign='left';x.fillStyle='#2a1b12';x.font='400 72px Dela';x.fillText(txt,-300,2);x.fillStyle='#e0322b';x.font='400 112px Dela';x.textAlign='center';x.fillText(val,130,4);x.fillStyle='#2a1b12';x.font='400 72px Dela';x.fillText(unit,245,2);x.restore();if(sub)st.note(sub,322+dy)};
  const tiny=document.createElement('canvas');const tx=tiny.getContext('2d');
  st.pixelate=(px,a=0,b=0,w=W,h=H,q=0)=>{const cw=Math.max(1,Math.round(w/px)),ch=Math.max(1,Math.round(h/px));tiny.width=cw;tiny.height=ch;tx.imageSmoothingEnabled=true;tx.imageSmoothingQuality='high';tx.drawImage(cv,a,b,w,h,0,0,cw,ch);if(q){const d=tx.getImageData(0,0,cw,ch);for(let i=0;i<d.data.length;i++)if(i%4<3)d.data[i]=Math.round(d.data[i]/q)*q;tx.putImageData(d,0,0)}x.imageSmoothingEnabled=false;x.drawImage(tiny,0,0,cw,ch,a,b,w,h);x.imageSmoothingEnabled=true};
  st.flash=(t,a,d=.12,c='255,255,255')=>{if(t>=a&&t<a+d){x.fillStyle=`rgba(${c},${1-(t-a)/d})`;x.fillRect(0,0,W,H)}};
  const gc=document.createElement('canvas');gc.width=270;gc.height=480;const gx=gc.getContext('2d'); // 明るい所だけをにじませる
  st.glow=(k=.5,b=7)=>{gx.clearRect(0,0,270,480);gx.filter=`contrast(1.9) brightness(.72) blur(${b}px)`;gx.drawImage(cv,0,0,270,480);gx.filter='none';x.save();x.globalCompositeOperation='lighter';x.globalAlpha=k;x.drawImage(gc,0,0,W,H);x.restore()};
  st.gray=(k=.5)=>{x.save();x.globalCompositeOperation='saturation';x.globalAlpha=k;x.fillStyle='#777';x.fillRect(0,0,W,H);x.restore()};
  st.vignette=(k=.35)=>{const g=x.createRadialGradient(540,900,500,540,960,1250);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${k})`);x.fillStyle=g;x.fillRect(0,0,W,H)};
  st.project=(v,cam)=>{const p=v.clone().project(cam);return[(p.x+1)*W/2,(1-p.y)*H/2]};
  return st}
