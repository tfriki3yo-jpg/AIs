import fs from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {createCanvas} from '@napi-rs/canvas'
import * as T from 'three'
import * as stage from './stage.mjs'
import * as props from './props.mjs'
import intro from './intro.mjs'
const {ctx,canvas,width,height,rect,tag,txt,line,dot,ease,clamp,white,teal,gold,muted,red,dark}=stage
const rows=JSON.parse(fs.readFileSync('assets/timeline.json'))
const scenes=['','猫様へ','送信したのは、たった一行？','「お世話に」の続きは？','答えを教えると、何が動く？','更新で、何が変わる？','同じ質問で、何を比べる？','時間もいっしょに描く','お返事']
const memo=new Map()
function bg(room){
 if(!memo.has(room)){
  let b=createCanvas(width,height),c=b.getContext('2d');c.scale(width/1280,width/1280)
  let g=c.createRadialGradient(room?320:614,271,20,640,300,830)
  g.addColorStop(0,room?'#744350':'#18465a');g.addColorStop(.68,room?'#242137':'#0b2339');g.addColorStop(1,'#070e1c')
  c.fillStyle=g;c.fillRect(0,0,1280,720)
  if(room){
   c.fillStyle='#111c38';c.fillRect(726,0,485,448)
   for(let i=0;i<16;i++){
    let x=726+i*31,h=Math.sin(53*i)*71+134
    c.fillStyle='#102d46';c.fillRect(x,419-h,30,h)
    for(let j=0;j<h-16;j+=19){
     c.fillStyle=Math.sin(i+j)>0?'#64abde59':'#ffd78869';c.fillRect(x+8,426-h+j,10,5)
    }
   }
   c.fillStyle='#1e445b';c.fillRect(715,0,12,433);c.fillRect(963,0,16,433);c.fillRect(1211,0,11,433);c.fillRect(708,419,524,21)
   c.fillStyle='#643b39';c.fillRect(0,450,1280,300)
   for(let j=0;j<19;j++){c.fillStyle='#8f5646';c.fillRect(0,462+j*j,1280,1)}
   c.fillStyle='#1b2533';c.fillRect(149,187,16,263);c.fillRect(69,444,183,12)
   c.fillStyle='#ef9662';c.beginPath();c.moveTo(72,214);c.lineTo(105,128);c.lineTo(209,128);c.lineTo(242,214);c.fill()
   g=c.createRadialGradient(157,216,3,157,216,244);g.addColorStop(0,'#ffe591');g.addColorStop(.31,'#ffae5c66');g.addColorStop(1,'#ff944400');c.fillStyle=g;c.fillRect(0,0,450,550)
  }else{
   c.fillStyle='#8eeaff0b'
   for(let i=0;i<1280;i+=44)c.fillRect(i,0,1,720)
   for(let j=0;j<720;j+=44)c.fillRect(0,j,1280,1)
   c.fillStyle='#9ffaff2b'
   for(let i=0;i<1280;i+=44)for(let j=0;j<720;j+=44)c.fillRect(i-1,j-1,3,3)
  }
  memo.set(room,b)
 }
 ctx.drawImage(memo.get(room),0,0,1280,720)
}
let cookie,lesson
async function draw(t){
 const r=rows.find(row=>t<row.stop)||rows.at(-1),{id,ch,role}=r
 const u=t-r.start,p=clamp(u/r.duration)
 stage.reset();ctx.save();bg(id<=4||id===6||id>=78)
 const s={...stage,...props,T,t,u,p,...r,rows}
 if(id<=17||id>=77)intro(s)
 else if(ch===7){cookie??=(await import('./cookie.mjs')).default;cookie(s)}
 else{lesson??=(await import('./lesson.mjs')).default;lesson(s)}
 ctx.restore()
 // Header and captions stay inside the landscape title-safe region.
 let analy=id>=35&&id<=41||id===52||id===63
 const hdr=analy?'分析中   /   '+(id===52?'複数の指示':id===63?'十二文字テスト':'鳴き声の学習'):scenes[ch]
 rect(73,42,103+hdr.length*25,48,'#061929e8',12)
 if(analy)dot(111,66,7+Math.sin(5*t),red)
 else txt('0'+ch,111,66,25,gold)
 line(142,53,142,79,2,'#608996');txt(hdr,159,66,24,white,'left')
 let note=ch===1||ch===8?'架空の会話':ch===2?'クラウド型チャットの模式図':ch===3?id===23||id===24?'分割例   /   o200k_base':'仕組みのイメージ':ch===4?(id===38||id===39?'思考実験   /   入力は固定':id>=35&&id<=41?'実験 01   /   二択模型':'学習のイメージ'):ch===5?(id===52?'OpenAI   /   2025年4月':id===55||id===56?'OpenAI   /   GPT-4o':id<=51?'説明用の例':'更新のイメージ'):ch===6?'採点練習   /   4サービス実測は未収録':'説明用CG   /   初期のSoraを例に'
 let nw=note.length*20+35;rect(1205-nw,44,nw,43,'#081825cf',12);txt(note,1186,65,20,muted,'right')
 let g=ctx.createLinearGradient(0,555,0,720);g.addColorStop(0,'#030b1b00');g.addColorStop(.48,'#030b1bcf');g.addColorStop(1,'#030b1bf7');rect(0,555,1280,165,g)
 if(t>=r.start-.06&&t<=r.end+.32){
  let a=r.cues.filter(c=>u+.06>=c[0]).at(-1)?.[1]?.trim()
  if(a)txt(a,640,629,41,role==='ナレ'?'#8cebff':role==='俺'?'#ffdc66':white,'center',1112)
 }
 const begin=rows.find(i=>i.ch===ch).start,stop=rows.filter(i=>i.ch===ch).at(-1).stop
 rect(76,681,1128,3,'#2b4354');rect(76,681,1128*clamp((t-begin)/(stop-begin)),3,teal)
 if(id===80&&t>r.stop-.86)rect(0,0,1280,720,'rgba(3,9,18,'+ease((t-r.stop+.86)/.84)+')')
}
const [mode,...args]=process.argv.slice(2)
if(mode==='stills'){
 for(let a of args){
  let [i,q]=a.split('.'),r=rows[+i-1]
  await draw(r.start+r.duration*Number('0.'+(q||'5')))
  fs.writeFileSync('assets/frame'+a+'.jpg',canvas.toBuffer('image/jpeg',94))
 }
}else{
 let [a,b]=args.map(Number),start=a===1?0:rows[a-2].stop,frames=Math.round((rows[b-1].stop-start)*12)
 const proc=spawn('ffmpeg',['-nostdin','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s',width+'x'+height,'-r','12','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-threads','2','-crf','16','-r','24','-g','48','assets/'+mode+'.mp4'],{stdio:['pipe','inherit','inherit']})
 let now=Date.now()
 for(let i=0;i<frames;i++){
  await draw(start+i/12)
  if(!proc.stdin.write(canvas.data()))await once(proc.stdin,'drain')
  if(i%120===0)console.log(i,frames,(Date.now()-now)/1000,process.memoryUsage().rss/1e6)
 }
 proc.stdin.end();if((await once(proc,'close'))[0])throw Error('ffmpeg')
}
