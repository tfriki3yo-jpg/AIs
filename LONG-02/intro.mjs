export default function intro(S){
 const {ctx,group,ball,box,rod,show,txt,line,rect,tag,panel,dot,shade,id,u,p,t,clamp,ease,teal,red,gold,white,muted,dark,cat,phone,paper,desk,machine,tools,lerp,stop,end}=S
 const sin=Math.sin,cos=Math.cos
 function message(n,x,y,k,a=0,f=0){
  phone(x,y,k,a,f);show()
  ctx.save();ctx.translate(640+x*100,332-y*100);ctx.scale(k*cos(a),k)
  txt(n===1?'23:59':n===80?'05:00':'00:00',0,-179,23,dark)
  if(n===80){
   txt('アラーム',0,-90,29,dark);txt('05:00',0,-12,73,dark)
   tag('オフ',0,75,red)
  }else{
   rect(-119,-144,251,88,'#275b70',18)
   txt(n===1?'取引先への返信は':'うちの猫に、',7,-121,23,white)
   txt(n===1?'いつもの挨拶で。':'誕生日のお祝いを一言。',7,-87,22,white)
   if(n===1||n===3){
    rect(-136,-37,268,155,'#fffef6',17)
    txt(n===1?'返信案':'猫様',-111,-6,22,'#bf5226','left')
    txt(n===1?'お世話に':'いつもお世話に',-111,36,25,dark,'left')
    txt('なっております。',-111,71,25,dark,'left')
    rect(-108,91,211*ease(u*1.1),4,'#f38030')
   }else if(n===7){
    rect(-135,-24,270,125,'#193c56',18)
    txt('新しいモデルが',0,12,26,teal);txt('登場しました',0,56,26,white)
   }
   rect(-128,151,190,39,'#fffdf4',18);txt('メッセージ',-33,170,17,'#667386')
   dot(96,170,25,clamp(f)<.16?red:'#139684');txt('↑',96,169,25,white)
  }
  ctx.restore()
 }
 if(id<=4||id===6||id===7||id>=78){
  let rewind=id===7&&t>=stop-2,freeze=id===7&&t>=stop-.76
  let close=id===4||id===6||id===79||id===80
  let turn=id===1?-.86+.29*p:id===2?-.58+.52*p:id===3?-.22+.35*p:.09*sin(t)
  let x=close?.15:2.56,y=close?-.63:-.45,k=close?1.96+u*.034:1.25
  shade(640+x*100,536,210,38)
  cat(x,y,0,k,turn,.035*sin(t*1.5)+(id===4?.115:0),t)
  if(close){
   if(id===80&&t>end+.22){message(80,-3.68,0,.83,.26);tag('起床係   /   麦',865,510,gold)}
   else show()
   if(id===6){
    ['ご確認くださいにゃ','承知しましたにゃ','よろしくですにゃ'].forEach((v,i)=>{
     let q=ease((u-1.2-.47*i)*4)
     if(q){ctx.save();ctx.globalAlpha=q;tag(v,[282,988,269][i],164+i*151-42*q,i===1?gold:teal);ctx.restore()}
    })
   }
   if(id===4||id===79)txt('・・・・・・',949,186,29,white)
  }else if(rewind){
   let q=ease((t-stop+2)/1.24)
   message(q<.4?3:2,-2.31+.4*sin(q*3.14),0,.96,.29,.75-.7*q)
   for(let j=0;j<20;j++)rect(80+(j*271+t*950)%930,108+j*22,120,2,'#aefaff47')
   if(freeze){
    rect(0,0,1280,720,'#061426b9');txt('AI の仕組み',640,282,93,white);txt('「覚えた」とき、何が変わる？',640,391,41,teal)
   }else tag('◀◀   巻き戻し',873,196,gold)
  }else{
   message(id===78?2:id,-2.01+.09*sin(t),.045,.945+.03*cos(t),.19*cos(t*.92),id===2?.79-.75*ease((u-3.1)/.89):id===78?.6-.55*p:0)
   if(id===2)tag('本日、誕生日。',910,150,gold)
   if(id===7&&p>.47)tag('何が変わった？',896,159,teal)
  }
 }else if(id===5){
  let f=ease((u-3)/2)
  paper(null,-2.85+.4*sin(t),0,0,1.18).rotation.y=.37*sin(t)
  for(let j=0;j<5;j++){
   let a=(j-2)*.94
   machine(2.41+2.42*sin(a)*f,1.16*cos(2*a)*f,-j*3,j===2?.9-f*.44:.003+f*.43,t+j,p*2)
  }
  show();tag('メールを一通、修正',367,344,gold)
  txt(u<3?'覚えた？':'世界中のAIが、敬語に？',640,123,37)
  if(f>.7)for(let i=0;i<3;i++)tag(['です','であります','でございます'][i],633+212*i,467-28*sin(t*3+i),teal)
 }else if(id===8||id===9&&u<4.6){
  let s=id===8?u:u+3.58,q=ease(s/2.3)
  let g=group()
  for(let i of [-1,1])for(let j=0;j<6;j++){
   let f=(j/6+s*.18)%1
   let rack=group(g);rack.position.set(i*(1.55+6*f),0,-12+f*10);rack.scale.setScalar(.33+f*1.1);rack.rotation.y=-i*.84
   box(rack,0,0,0,1.36,4.11,1.06,0x163b51,.085)
   for(let b=0;b<11;b++){
    box(rack,0,b*.327-1.64,.57,1.15,.235,.09,0x071826)
    ball(rack,-.4,b*.327-1.64,.641,.057,.053,.04,sin(b+j+5*t)>0?0x4dfdde:0xfbb53d)
   }
  }
  if(id===8)phone(-3-5*q,0,.87,-q*1.6)
  let sheet=group();sheet.position.set(-2.7+2.7*q,.13*sin(t*2),3);sheet.rotation.y=(1-q)*1.1+.08*sin(t)
  box(sheet,0,0,0,6.59,1.16,.14,0xffeed8,.065)
  show()
  txt('うちの猫に、誕生日のお祝いを一言。',370+270*q,332-13*sin(t*2),31,dark,'center',610*cos(sheet.rotation.y))
  tag(id===8?'送信':'今回の入力',640,198,gold)
 }else if(id===77&&p<.5){
  paper(null,-3.6,0,0,.8).rotation.y=.3*sin(t)
  machine(0,0,0,1.15,t,.77);tools(3.41,0,1,t);show()
  ;['資料','重み','道具'].forEach((v,i)=>tag(v,288+i*350,519,[teal,gold,red][i]))
 }else if(id===16||id===17&&p<.68){
  let a=ease(u/1.1);let m=machine(2.79,0,0,1.23,t,0)
  paper(null,-2.86,0,0,1.12).rotation.z=.08*sin(t)
  show();tag('この返事に使う',354,344,teal)
  tag('後日の学習に使う？',916,520,gold)
  txt('≠',620,334,67,white)
  txt(id===16?'会話は、勉強の材料に？':'サービス・契約・設定を確認',635,142,36)
 }else{
  let f=id===9?ease((u-4.6)/1.1):1
  let clear=id===13?ease(p*2):id===14||id===15?1:0
  let d=desk(0,-.59-(1-f)*5,1,.55+.13*sin(t*.64),.24*sin(.62*t))
  let count=id===9?Math.min(4,1+Math.floor((u-4.6)/2.13)):4
  let overflow=id===11?ease((u-3.85)/2):0
  for(let j=0;j<count;j++){
   let fall=id===9?ease((u-4.6-j*2.13)/.84):1
   let card=paper(d,(j-1.5)*1.51-clear*12-(j===0?7*overflow:0),.2+.081*j+4.1*(1-fall),j*.2-.39,.73,j===3?0xffdf7b:0xfff6e1)
   card.rotation.order='YXZ';card.rotation.set(-1.56,-.24+j*.16,0)
  }
  if(clear>0){
   let h=id===14?ease(u/2.35):id===15?1:0
   paper(null,2-2*h,-1+1.49*h,3,.1+h*1.03,0xffd269).rotation.y=(1-h)*1.49+.15*sin(t)
  }
  show()
  let s=id===9?['メールの依頼','返ってきた下書き','もう少し短くして','今回の質問 ＋ これまでの会話'][count-1]:id===10?'全部？':id===11?u<4?'一度に扱える量には上限がある':u<7?'古い部分を省く':u<10.2?'長い会話を要約する':'机の上 ＝ 今回使える情報':id===12?'いつもお世話になっております':id===13?'新しいチャットなのに？':id===14||id===15?'保存したメモを取り出す':id===77?'新しい会話 ＋ メモの設定を確認':'この返事だけでは、判別できない'
  if(f>.4)tag(s,640,128,gold)
  if(id===14&&u>2.25||id===15)rect(463,238,354,77,'#ffe3a0',9);if(id===14&&u>2.25||id===15)txt('猫と暮らしている',640,275,33,dark)
  if(id===11&&u>7&&u<10.2)tag('要約',390,343,teal)
  if(id===12)tag('前のメールにある！',646,335,teal)
  if(id===13||id===14&&u<2.25)tag('保存メモ',844,486,teal)
 }
}
