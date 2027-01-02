// LONG-01のショート: 1080x1920。部屋・実験の映像・部品は ../draft/scenes.js のものを使う
import {clamp,lerp,seg,ease,hash,pop} from '/lib/util.js';import {init as base} from '/draft/scenes.js';
const CY='#7df0ff',RD='#ff5a4d',YE='#ffe14a',GR='#8df0a0';
export async function init(tl){
const A=await base({...tl,api:1}),{DL,NB,sx,TB}=A,cv=document.createElement('canvas');cv.width=1080;cv.height=1920;const x=cv.getContext('2d'),im={};x.imageSmoothingQuality='high';
const tx=(s,a,b,{f=NB(44),c='#fff',al='center',st='#14121c',sw=.2,max=0,k=1}={})=>{if(k<=0)return;x.save();x.translate(a,b);x.scale(k,k);x.font=f;x.textAlign=al;x.textBaseline='middle';x.lineJoin='round';const z=+f.match(/(\d+)px/)[1],w=x.measureText(s).width;if(max&&w>max)x.scale(max/w,max/w);if(st){x.lineWidth=z*sw;x.strokeStyle=st;x.strokeText(s,0,0)}x.fillStyle=c;x.fillText(s,0,0);x.restore()};
const box=(a,b,w,h,r,f,s,lw=5)=>{x.beginPath();x.roundRect(a,b,w,h,r);if(f){x.fillStyle=f;x.fill()}if(s){x.lineWidth=lw;x.strokeStyle=s;x.stroke()}};
const load=async f=>{if(!im[f]){const i=new Image();i.src=f;await i.decode();const ks=Object.keys(im);if(ks.length>40)delete im[ks[0]];im[f]=i}return im[f]};
const grid=t=>{x.fillStyle='#0b1c42';x.fillRect(0,0,1080,1920);const g=t*14%60;x.strokeStyle='rgba(110,200,255,.11)';x.lineWidth=2;x.beginPath();for(let i=0;i<34;i++){x.moveTo(i*60-g,0);x.lineTo(i*60-g,1920);x.moveTo(0,i*60-g);x.lineTo(1080,i*60-g)}x.stroke()};
const full=async(s,k,z=1,dim=0,ox=0)=>{x.drawImage(await load(`/out/vcg/${s}${String(k).padStart(3,'0')}.jpg`),540-540*z+ox,960-960*z,1080*z,1920*z);if(dim){x.fillStyle=`rgba(4,8,20,${dim})`;x.fillRect(0,0,1080,1920)}};
const note=()=>{};   // りきの希望: 小さい注意書きは画面に出さない（中身は概要欄に書く）
// 横長の画面（1920x1080の座標）を1枚描いて、窓の中に切り取る
const wide=async(fn,a,b,w,h,cx=960,sc=1)=>{A.x.fillStyle='#05060f';A.x.fillRect(0,0,1920,1080);await fn();const k=A.cv.width/1920,sh=1080/sc,sw=sh*w/h;x.drawImage(A.cv,(cx-sw/2)*k,(540-sh/2)*k,sw*k,sh*k,a,b,w,h)};
const head=()=>{box(60,232,960,84,16,'rgba(5,12,32,.88)','rgba(125,240,255,.75)',4);tx('フリーレンの防御魔法、作れる？',540,277,{f:DL(54),c:YE,max:900,st:null})};
const T1=.029333,T3=tl.win.D[0],tp=k=>k<48?-.004+k/24/60:k<68?T1+(k-48)/20*(T3-T1):T3+(k-68)/24/30;
const ROW=[['1号：横からの風','流すだけ'],['2号：光るプラズマ','素通り'],['3号：音の壁','弱すぎる']];
let FL=0;
const fn={
 vcg:async(p,T,d,t)=>{
  if(p.s==='M'){await full('M',Math.min(75,Math.floor(T*24+.01)),1+.03*clamp((T-3)/2))}
  if(p.s==='X'&&p.k===5){const b=tl.beat[1];await full('X',676,1.04+.12*T/d,.45);tx('最後の相手',540,420,{f:DL(130),c:CY,k:pop(T,0,.12)});if(T>.12)tx(`${Math.round(144*clamp(T/(2*b-.04)))}`,540,690,{f:DL(T<2*b?270:330),c:T<2*b?'#fff':YE,k:T<2*b?1:1+.25*Math.exp(-(T-2*b)*14)});tx('km/h',540,920,{f:DL(120),k:pop(T,3*b,.12)});tx('野球ボール',540,1110,{f:DL(150),c:RD,k:pop(T,4*b,.12),max:800})}
  else if(p.s==='X'&&p.k===4){await full('X',676,1.04+.08*T/d,.45);tx('最後の相手',540,420,{f:DL(110),c:CY,k:pop(T,.05)});tx('144',540,690,{f:DL(330),c:YE,k:pop(T,.7)});tx('km/h',540,920,{f:DL(110),k:pop(T,.8)});note('球は時速144kmとして計算')}
  else if(p.s==='X'){await full('X',676,1.04+.05*T/d,p.k===1?.12:.62);head();
   if(p.k===1){tx('ブロワ',300,455,{f:DL(110),c:CY,k:pop(T,.1)});tx('時速 約356km',540,1010,{f:DL(104),c:YE,k:pop(T,1.5),max:930});note('ブロワの最大の風速（カタログ値）。新幹線は時速320km')}
   else{tx('盾 1枚',540,440,{f:DL(110),c:CY});tx('144',540,650,{f:DL(p.k===2?250:170),c:'#fff'});tx('km/h',540,p.k===2?810:765,{f:DL(64)});if(p.k===3){tx('▼',540,845,{f:NB(70),c:YE});tx('143',540,985,{f:DL(230),c:RD,k:pop(T,.05)})}note('理想の計算（風が弱まらず、正面から当たる場合）')}}
  if(p.s==='G'){await full('G',60,1.1+.05*T/d,.1,40-60*T/d);tx('盾 86枚',540,390,{f:DL(150),c:CY,k:pop(T,.05)});if(!p.t)tx('ブロワ 516台',540,560,{f:DL(100),c:YE,k:pop(T,.35)})}
  if(p.s==='P'){let k=Math.min(151,Math.floor(T*24+.01)),j=k-68,hf=p.half&&j>=0,q=hf?T3+j/24/60:tp(k);if(p.hold){k=0;hf=false;q=0}if(p.mp){const m=p.mp;let i=0;while(i<m.length-2&&T>=m[i+1][0])i++;q=lerp(m[i][1],m[i+1][1],clamp((T-m[i][0])/(m[i+1][0]-m[i][0])));if(q<T1)k=Math.floor((q+.004)*1440+.5),hf=false;else if(q<T3-1e-6)k=48+Math.floor((q-T1)/(T3-T1)*20),hf=false;else{hf=true;j=Math.min(50,Math.floor((q-T3)*1440+.5))}}const [X,v]=sx(Math.max(0,q)),n=q>.477?1:TB.filter(z=>q<z).length,h=Math.round(v*3.6);await full(hf&&j%2?'Q':'P',hf?(j%2?j:68+j/2):k,p.hold?1+.10*ease(T/d):1+.02*clamp((T-6.3)/2));
   if(p.hook){note('スロー｜理想の計算｜飛び散る破片と音は演出');return}
   tx(`${h}`,600,330,{f:DL(200),c:h<40?RD:YE,al:'right'});tx('km/h',630,365,{f:DL(76),al:'left'});tx(`残り ${n}枚`,540,505,{f:DL(84),c:n<10?RD:CY});if(k>=48&&k<68&&!p.mp)tx('▶▶ 早送り',470,1180,{f:DL(70),c:YE});note('スロー｜理想の計算｜飛び散る破片と音は演出')}},

 words:async(p,T,d)=>{const b=tl.beat[1],i=Math.min(3,Math.floor(T/b+.02));await full('M',46+Math.min(29,Math.floor(T*12)),1.12+.05*T/d,.6);[['人類は、',190,'#fff'],['本気で',210,YE],['防御魔法を',190,CY],['作ろうとした',160,'#fff']].forEach(([s,z,c],j)=>{if(j<=i)tx(s,540,400+j*225,{f:DL(z),c,max:800,k:1+.45*Math.exp(-(T-j*b)*18)})})},
 cnt:async(p,T,d)=>{const b=tl.beat[1],i=Math.min(3,Math.floor(T/b+.02)),u=T-i*b;await full('G',60,1.04+.11*i+.06*Math.exp(-u*10),.12,30-35*i);tx(['盾 10枚','盾 30枚','盾 60枚','盾 86枚！'][i],540,410,{f:DL([130,150,170,190][i]),c:i===3?YE:CY,max:900,k:1+.35*Math.exp(-u*18)})},
 black:async()=>{x.fillStyle='#000';x.fillRect(0,0,1080,1920)},
 end:async(p,T,d)=>{const q=p.go?T:T-1.15;if(q<0){x.fillStyle='#000';x.fillRect(0,0,1080,1920);return}await full('G',60,1.12+.04*T/d,.7);tx('フリーレンの',540,500,{f:DL(130),c:CY,k:pop(q,0,.2),max:940});tx('防御魔法',540,680,{f:DL(210),c:CY,k:pop(q,.05,.2),max:940});tx('本気で作ってみた',540,870,{f:DL(104),c:YE,k:pop(q,.2,.2),max:940});note('CGと計算の動画。非公式のファン作品')},
 fail:async(p,T,d,t)=>{x.fillStyle='#07090d';x.fillRect(0,0,1080,1920);const V={1:['風',()=>A.foot({s:'c',a:175,b:238},T,d),960,1.15],2:['光',()=>A.cg({s:'L',a:60,b:120,src:'',quiet:1},T,d,t),1100,1.25],3:['音',()=>A.cg({s:'T',a:60,b:120,src:'',quiet:1},T,d,t),960,1.2]}[p.n];await wide(V[1],0,352,1080,930,V[2],V[3]);tx(V[0],250,420,{f:DL(230),c:CY,k:pop(T,.02,.15)});tx('✕',540,800,{f:NB(560),c:RD,k:pop(T,p.x||.42,.12)})},
 title:async(p,T,d)=>{if(p.t){await full('M',75,1.15+.05*T/d,.72);tx('人類は、本気で',540,560,{f:DL(110),k:pop(T,0,.2)});tx('防御魔法を',540,740,{f:DL(170),c:CY,k:pop(T,.5,.2),max:940});tx('作ろうとした。',540,920,{f:DL(120),k:pop(T,1.2,.2)});return}await full('M',75,1.15+.05*T/d,.72);tx('人類が本気で',540,520,{f:DL(96),k:pop(T,0,.2)});tx('フリーレンの',540,690,{f:DL(140),c:CY,k:pop(T,.1,.2),max:940});tx('防御魔法',540,860,{f:DL(200),c:CY,k:pop(T,.15,.2),max:940});tx('を作ったら？',540,1030,{f:DL(96),k:pop(T,.25,.2)})},
 rows:async(p,T,d,t)=>{grid(t);head();for(let i=0;i<3;i++){const y=352+i*232,on=i<p.n,nw=i===p.n-1;box(60,y,960,214,16,on?'rgba(5,12,32,.9)':'rgba(255,255,255,.04)',nw?YE:'rgba(125,240,255,.35)',nw?7:4);if(!on){tx('？',540,y+110,{f:DL(90),c:'rgba(125,240,255,.35)',st:null});continue}
   const TT=nw?T:9,D=nw?d:9;x.save();x.beginPath();x.roundRect(72,y+12,338,190,10);x.clip();if(i===0)await wide(()=>A.foot({s:'c',a:150,b:238},TT,D),72,y+12,338,190);else await wide(()=>A.cg({s:i===1?'L':'T',a:0,b:120,src:'',quiet:1},nw?TT:4,nw?D:4.1,t),72,y+12,338,190,i===1?1100:960,i===1?1.25:1.2);x.restore();
   tx(ROW[i][0],436,y+66,{f:DL(52),al:'left',max:560});tx('✕',462,y+150,{f:NB(74),c:RD,k:nw?pop(T,1.3):1});tx(ROW[i][1],516,y+150,{f:DL(64),c:RD,al:'left',max:480,k:nw?pop(T,1.4):1})}},
 egg:async(p,T,d,t)=>{x.fillStyle='#07090d';x.fillRect(0,0,1080,1920);if(!p.a)head();await wide(()=>A.cg({s:'H',a:4,b:60,quiet:1},T+(p.a||0),d+(p.a||0),t),0,352,1080,930,905);if(p.c)tx(`卵 ${p.c}個目`,540,440,{f:DL(120),c:YE,k:pop(T,.0,.15)});note('CG・スロー｜割れ方は演出');if(p.big&&T>=tl.beat[1])tx('全部、失敗。',540,500,{f:DL(140),c:RD,max:800,k:1+.5*Math.exp(-(T-tl.beat[1])*16)})},
 cost:async(p,T,d)=>{await full('G',60,1.15,.68);tx('お見積もり',540,520,{f:DL(110),k:pop(T,p.q?0:1.5)});tx('約2480万円',540,740,{f:DL(190),c:RD,k:pop(T,p.q?.1:2.1,.25),max:950});note('部品の値段を調べた見積もり。人件費と安全対策は別')}};
return async t=>{x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;const g=A.seg_.find(q=>t<q.b)||A.seg_.at(-1),T=t-g.a,d=g.b-g.a,[k,p]=g.v;
 if(tl.beat){ // 音ハメ: 拍ごとに画面が小さく跳ね、場面の頭と当たった瞬間は大きく跳ねて少し揺れる（部屋の場面は切り替わりだけ）
  const[b0,bt]=tl.beat,n=(t-b0+.005)/bt,u=(n-Math.floor(n))*bt,rm=k==='room'||k==='black',hit=[3,16,20,27,32,38,44],m=hit.map(h=>t-b0-h*bt+.005).filter(q=>q>=0).at(-1)??9,sc=1+(rm?0:.03*Math.exp(-u*9))+(rm?0:.09*Math.exp(-m*7)),sh=rm?0:26*Math.exp(-m*8);
  x.setTransform(sc,0,0,sc,540*(1-sc)+sh*Math.sin(t*95),800*(1-sc)+sh*Math.cos(t*83));FL=rm?0:.5*Math.exp(-m*11)}
 if(k==='room'){A.cam.fov=p.cam==='cat'||p.cam==='eggplay'?60:46;A.cam.updateProjectionMatrix();A.room(t,p,T-(p.dt||0),d);const w=A.cv.height*1080/1920;x.drawImage(A.cv,(A.cv.width-w)/2,0,w,A.cv.height,0,0,1080,1920);if(p.end){tx(p.end===1?'計算のぜんぶは':p.end,540,285,{f:DL(80),k:pop(T,.3)});tx('本編で！',540,410,{f:DL(140),c:YE,k:pop(T,.5)})}if(p.goro){if(!p.bill){tx('このあと、フリーレンの防御魔法を',540,262,{f:`800 54px Round`,max:920});tx('科学で本気で作ります',540,332,{f:`800 54px Round`,max:920})}for(let i=0;i<3;i++){const u=(T*.5+i/3)%1;x.globalAlpha=Math.sin(Math.PI*u);tx('ゴロゴロ',215+45*(i%2),930-190*u-20*i,{f:`800 ${44+4*i}px Round`,c:'#ffb347'});x.globalAlpha=1}}if(p.pi){box(190,1165,560,150,24,'#14121c','#fff',8);tx('ピーーーッ',470,1244,{f:DL(92),c:RD,k:pop(T,0,.12),st:null})}}else await fn[k](p,T,d,t);
 if(k!=='fail'&&!(k==='title'&&p.t))for(const c of tl.lines)if(c.cap&&t>=c.t0-.03&&t<Math.min(c.t1+.11,(tl.lines.find(q=>q.cap&&q.i>c.i)||{t0:1e9}).t0-.03)){const L=c.cap.split('\n'),z=Math.max(...L.map(s=>s.length))<9?92:62,K=.86+.14*pop(t,c.t0-.03,.16);L.forEach((q,i)=>tx(q,470,(p.bill?1320:1240)+(i-(L.length-1)/2)*86,{f:`800 ${z}px Round`,c:A.SC[c.s]||'#fff',sw:.24,max:800,k:K}))}
 if(tl.beat){x.setTransform(1,0,0,1,0,0);if(FL>.02){x.fillStyle=`rgba(235,240,255,${FL})`;x.fillRect(0,0,1080,1920)}}
 return cv.toDataURL('image/jpeg',.93).split(',')[1]}}
