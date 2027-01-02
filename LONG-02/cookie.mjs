// Chapter 7. All geometry, including the deliberately impossible shot, is staged CG.
let shapes
function molds(T) {
  // Two solids share one irregular fracture line. The cat faces the camera,
  // so its anatomical right ear is on the viewer's left.
  const seam = [[-1.22,.48],[-1.10,.49],[-1.04,.60],[-.94,.55],
                [-.81,.70],[-.69,.69],[-.66,.81],[-.49,.91]]
  function bake(ear) {
    const s = new T.Shape()
    if (!ear) {
      s.moveTo(-.49,.91)
      s.quadraticCurveTo(0,1.015,.49,.91)
      s.lineTo(1.013,1.422)
      s.quadraticCurveTo(1.174,1.569,1.197,1.365)
      s.lineTo(1.22,.48)
      s.bezierCurveTo(1.924,-.46,1.008,-1.15,0,-1.15)
      s.bezierCurveTo(-1.008,-1.15,-1.924,-.46,-1.22,.48)
    } else s.moveTo(...seam[0])
    for (const v of seam.slice(1)) s.lineTo(...v)
    if (ear) {
      s.lineTo(-1.013,1.422)
      s.quadraticCurveTo(-1.174,1.569,-1.197,1.365)
      s.lineTo(-1.22,.48)
    }
    s.closePath()
    return new T.ExtrudeGeometry(s,{depth:.22,curveSegments:8,bevelEnabled:true,bevelSize:.038,bevelThickness:.05,bevelSegments:2}).translate(0,0,-.11)
  }
  const icing=new T.Shape()
  icing.moveTo(-.21,-.16)
  icing.lineTo(.13,.19)
  icing.quadraticCurveTo(.19,.245,.195,.14)
  icing.lineTo(.21,-.26)
  icing.closePath()
  return [bake(false),bake(true),new T.ExtrudeGeometry(icing,{depth:.025,bevelThickness:.009,bevelSize:.012,bevelSegments:1,curveSegments:3})]
}

export default function cookie(S) {
  const {T,group,ball,box,rod,mesh,show,txt,line,rect,ctx,id,u,t,clamp,ease,teal,gold,white,muted}=S
  if (!shapes) shapes=molds(T)
  const [face,ear,inlay]=shapes
  const biscuit=0xf4aa4b, toast=0xb9692e, choc=0x502533, sugar=0xffeed5, peach=0xef8664
  const ink='#0b2030', coral='#ff806c', tau=2*Math.PI, sin=Math.sin,cos=Math.cos
  const at=(a,b)=>ease(clamp((u-a)/(b-a)))
  const btn=(s,x,y,w,c=teal,h=46)=>{
    rect(x-w/2,y-h/2,w,h,c,13)
    txt(s,x,y,Math.round(h*.61),ink,'center',w-22)
  }
  function circle([x,y],r,c=gold,w=4,amount=1){
    ctx.beginPath();ctx.arc(x,y,r,-1.57,-1.57+tau*clamp(amount));ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke()
  }
  function spot([x,y],r,c){ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.fill()}
  function project(parent,x,y,z) {
    let v=parent.localToWorld(new T.Vector3(x,y,z))
    return [640+v.x*100,332-v.y*100]
  }
  function arrow(x,y,x2,y2,c=teal){
    line(x,y,x2,y2,4,c)
    let a=Math.atan2(y2-y,x2-x)
    for(const d of [-.58,.58]) line(x2,y2,x2-15*cos(a+d),y2-15*sin(a+d),4,c)
  }
  // Directional links are schematic only, never measured attention values.
  function link(a,b,d,h,c){
    if(d<=0)return
    let x=(a[0]+b[0])/2, y=Math.min(a[1],b[1])-h
    ctx.save();ctx.strokeStyle=c;ctx.lineWidth=4
    ctx.beginPath();ctx.moveTo(...a);ctx.quadraticCurveTo(x,y,...b);ctx.stroke()
    const m=(t*.59+d)%1
    const bead=[x,y].map((v,i)=>a[i]*(1-m)**2+2*m*(1-m)*v+b[i]*m*m)
    spot(bead,7,white)
    for (const pt of [a,b]){spot(pt,8,c);circle(pt,14,c,2)}
    ctx.restore()
  }
  function fingers(g,open=0) {
    // Two pads pinch the broken ear from opposite sides.
    const h=group(g);h.position.set(-1-4.6*open,1.05+.75*open,0)
    h.rotation.z=-.035
    const skin=0xf2aa85
    for (const i of [-1,1]){
      const z=i*(.30+.17*open), y=-i*.128
      rod(h,[-1.8,y*2.9,z],[-.23,y,z],.18,skin)
      ball(h,-.19,y,z,.31,.19,.184,skin)
      ball(h,-1.59,y*2.47,z,.41,.235,.21,skin)
    }
    ball(h,-.17,-.11,.47+.17*open,.17,.117,.032,0xffd8c7)
    ball(h,-2.16,.01,.01,.89,.64,.52,skin)
    for(let j=0;j<3;j++)ball(h,-1.49-j*.19,-.1-j*.21,-.26,.46,.15,.17,0xdd8669)
    rod(h,[-2.44,-.02,.02],[-3.69,-.24,.02],.44,skin)
    rod(h,[-3.05,-.09,.02],[-3.35,-.14,.02],.54,0xe3e9e8)
    rod(h,[-3.34,-.14,.02],[-9,-1.1,.02],.58,0x446c94)
  }
  function cat(parent,x,y,k,move=0,{hand=false,open=0,simple=false,tilt=0,yaw=0,missing=false}={}){
    const g=group(parent)
    g.position.set(x,y,0);g.scale.setScalar(k);g.rotation.y=yaw;g.rotation.z=tilt
    mesh(g,face,biscuit)
    const piece=group(g)
    piece.position.set(-1.5*move,.3*sin(move*2.6),.25*move)
    piece.rotation.z=.49*move
    if(!missing)mesh(piece,ear,biscuit)
    if(hand)fingers(piece,open)
    for(const i of [-1,1]){
      if(i>0||!missing){
        const a=mesh(i>0?g:piece,inlay,peach)
        a.position.set(.899*i,.914,.163)
        if(i<0){a.rotation.y=Math.PI;a.position.z=.19}
      }
      ball(g,i*.548,-.066,.186,.066,.102,.043,choc)
      if(!simple)ball(g,i*.552-.013,-.024,.223,.019,.025,.008,sugar)
      ball(g,i*.20,-.348,.19,.233,.166,.063,sugar)
      ball(g,i*.675,-.31,.18,.116,.063,.025,peach)
      for(const r of [-1,1])rod(g,[i*.875,-.23+.092*r,.18],[i*1.157,-.23+.146*r,.18],.023,choc)
      if(!simple){
        for(const [dx,dy] of [[1.246,.094],[1.067,.356],[1.073,-.599],[.82,-.765],[.526,-.88],[.271,-.933],[.525,.598],[.815,.396]]){
          ball(g,i*dx,dy,.153,.035,.035,.019,toast)
        }
        ball(g,i*.253,.682,.168,.048,.133,.018,toast).rotation.z=i*-.24
      }
    }
    ball(g,0,-.228,.256,.107,.058,.041,choc)
    ball(g,0,.685,.17,.068,.19,.025,toast)
    return {g,piece,tip:()=>project(piece,-.945,1.15,.186),eye:()=>project(g,.539,-.07,.21)}
  }
  function crumble(g,dt){
    if(dt<0||dt>1.13)return
    for(let j=0;j<19;j++){
      let a=j*2.4,v=.4+(j*.813%1)*2.4
      const n=(.021+.042*(j*.37%1))*clamp(1.4-dt)
      const y=.68+sin(a)*v*dt-3.6*dt*dt
      if(y< -1.6)continue
      const b=box(g,-.86+cos(a)*v*dt,y,.22+.23*dt,n*1.3,n,n,j%3?biscuit:toast)
      b.rotation.set(a+dt*2,a*.42+dt*3,a+8*dt)
    }
  }
  function snapMark(x,y,age){
    if(age<0||age>.44)return
    for(const a of [-2.7,-2.2,-1.6,-.98]){
      const r=30+age*125,d=r+26-47*age
      line(x+r*cos(a),y+r*sin(a),x+d*cos(a),y+d*sin(a),5,white)
    }
  }
  function film(y=0,k=.88,spacing=3.65,mode=0){
    const frames=[]
    for(let j=0;j<3;j++){
      const x=(j-1)*spacing
      const a=group()
      a.position.set(x,y,0);a.rotation.y=.095*sin(t*.81+j*.56)
      box(a,0,0,-.39,3.3,2.96,.125,mode===j?0x205664:0x163248,.105)
      const c=cat(a,0,-.092,k,j===1?.31:0,{simple:true,missing:j===2&&mode!==-2,tilt:.036*sin(t*.88+1.25*j)})
      frames.push(c)
    }
    return frames
  }
  if(id===67||id===68){
    const age=id===67?u-6.35:4, fly=ease(clamp(age/.97)),back=age>=1.22
    const done=id===68
    const turn=done?0:(-1+at(0,2.2))*.91+.13*sin(t*1.4)*(1-at(4,5.3))
    const k=done?1.41:1.11+.24*at(.07,3.4)
    const b=cat(null,.15,-.20,k,back?0:2*fly,{tilt:done?-.115*at(0,.47):-.025+.048*at(5.7,6.38)-.075*Math.exp(-Math.max(0,age)*7)*sin(26*Math.max(0,age)),
      yaw:turn, hand:age<1.01&&u>=4.24,open:1-at(4.24,5.78)})
    crumble(b.g,age)
    show()
    const pin=b.tip()
    btn('説明用 CG',1095,145,198,muted,42)
    if(!done){
      if(u<4.4){
        rect(103,156,18,18,coral,9);txt('REC',140,165,25,white,'left')
        for(const x of [111,1169])for(const y of [200,509]){
          line(x,y,x+(x<640?1:-1)*33,y,3,muted)
          line(x,y,x,y+(y<332?1:-1)*32,3,muted)
        }
      }
      snapMark(521,250,age)
    }else{
      circle(pin,59+4*sin(t*7),coral,6,at(0,.33))
      if(u>.27){line(pin[0]-60,pin[1],337,213,4,coral);txt('復活？',278,209,40,coral)}
    }
    return
  }
  if(id===69){
    if(u<6.47){
      const playing=u>=3.47
      const j=playing?Math.floor((u-3.47)*2.5)%3:Math.min(2,Math.floor(u/.98))
      film(-.015,.872,3.65,-2)
      show()
      for(let i=0;i<3;i++){
        const x=275+i*365
        txt(['割る前','割った直後','そのあと'][i],x,137,29,i===j?gold:muted)
        rect(x-145,500,290,6,i===j?gold:'#345068',3)
      }
      txt(playing?'続けて再生すると…':'一枚ずつ、確認',640,543,26,white)
      if(playing&&j===2)circle([923,242],44,coral,5)
      return
    }
    if(u<12.10){
      const elapsed=u-7.93
      const f=ease(clamp(elapsed/1.57))
      const b=cat(null,0,-.16,1.22,2*f,{hand:f<1,open:1-at(6.47,7.85),missing:f>=1,yaw:.12*sin(t)})
      crumble(b.g,elapsed)
      show()
      if(f>=.85){
        circle([528,221],58,teal,5,at(9.38,9.98))
        txt('欠けたまま',279,229,36,teal)
        line(410,227,460,221,3,teal)
      }
      return
    }
    const f=at(18.69,21.86)
    const b=cat(null,1.48,-.43,1.07,1.41*f,{hand:u>16.62,open:1-at(16.62,18.47)})
    crumble(b.g,(u-18.69)*.43)
    show()
    const tip=b.tip(), start=[687,252]
    btn('耳の動きを追う',1000,139,285,gold)
    if(f>.05){
      circle(start,38,muted,3)
      for(let i=1;i<14;i++){
        const m=i/14
        spot([start[0]+(tip[0]-start[0])*m,start[1]+(tip[1]-start[1])*m-11*sin(m*Math.PI)],3,gold)
      }
    }
    circle(tip,45,gold,5,at(12.72,13.46))
    if(u>13.48){circle(tip,5,white,4)}
    return
  }
  // Time slices and spacetime patches. Dimensions and colors are schematic.
  function slices(x,y,k,turn,spread,count=3){
    const stack=group()
    stack.position.set(x,y,0);stack.scale.setScalar(k)
    stack.rotation.y=turn;stack.rotation.x=-turn*.17
    for(let i=count-1;i>=0;i--){
      if(i>0&&spread<.24)continue
      const plane=group(stack)
      plane.position.z=(1-i)*spread
      box(plane,0,0,-.227,3.44,3,.107,i?0x214257:0x27556b,.064)
      cat(plane,0,-.115,.911,i===1?.29:0,{simple:true,missing:i===2})
    }
    return stack
  }
  function patchStack(x,y,k,gap,rotation,focus=0){
    const g=group()
    g.position.set(x,y,0);g.scale.setScalar(k)
    g.rotation.y=rotation;g.rotation.x=.259
    for(let zi=0;zi<3;zi++)for(let yi=0;yi<4;yi++)for(let xi=0;xi<5;xi++){
      let cx=(xi-2)*(.586+gap),cy=(yi-1.5)*(.586+gap),cz=(zi-1)*(.865+gap)
      let selected=xi===4&&yi===3&&zi===2
      let colors=[0x306978,0x368c99,0x47b0b4,0x68c6cc]
      let c=selected?biscuit:colors[(xi*3+zi+yi*2)%4]
      box(g,cx+(selected?.45*focus:0),cy+(selected?.22*focus:0),cz,.556,.556,.835,c,.041)
    }
    return g
  }
  if(id===70){
    if(u<6.4){
      const twist=at(2.12,4.71)
      slices(0,-.018,1.02-.082*twist,-twist*(1.05+.09*sin(u)),.018+2.31*twist)
      show()
      if(u<2.55){
        arrow(475,151,803,151)
        txt('横',640,121,29,teal)
        arrow(423,465,423,187)
        txt('縦',386,324,29,teal)
      }else{
        arrow(341,534,935,534,gold)
        txt('時間',640,500,29,gold)
      }
    }else{
      const focus=at(8.9,10.57)
      patchStack(-2.24*focus,-.02,1.09-.18*focus,.12*at(6.45,8.44),-.66+.24*sin(t*.89),focus)
      if(focus>0){
        const g=group();g.position.set(3.09,-.28,0)
        g.scale.setScalar(focus);g.rotation.set(.255,-.64+.14*cos(t),0)
        for(let i=0;i<3;i++){
          box(g,0,0,(i-1)*(.651+.163*sin(t*2.1)),1.75,1.75,.524,[0xfdc273,0xe5984a,0xbf6a34][i],.069)
        }
      }
      show()
      if(focus<.5)txt('時間も含むブロックに分割',640,133,33,white)
      else{
        txt('映像の一部',415,146,30,teal)
        txt('ひとつのブロック',951,146,30,gold)
        arrow(652,349,743,349,gold)
        if(u>13.08)txt('短い時間の変化を含む',950,532,27,gold)
      }
    }
    return
  }
  if(id===71){
    const shrink=at(6.17,9.7)
    slices(-2.65,-.21,.74-.28*shrink,-.74+.25*sin(t*.88),1.50-.54*shrink)
    patchStack(2.83,-.22,.77-.083*shrink,.037+.08*at(9.42,11.45),-.56+.25*sin(t*.91))
    show()
    txt('初期の Sora',640,134,39,white)
    txt('OpenAI 技術報告（2024）をもとにした模式図',640,185,25,muted)
    arrow(565,359,726,359,teal)
    txt(shrink>.22?'圧縮':'映像',shrink>.22?640:372,shrink>.22?316:522,30,teal)
    if(shrink>.22)txt('時空間のブロック',934,523,30,gold)
    return
  }
  function grain(x,y,w,h,level,seed){
    if(level<=0)return
    const step=13
    const phase=Math.floor(t*4.8)
    let n=3+seed*107+phase*43231
    const rand=()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296}
    const colors=['#243651','#6b8794','#315363','#c2d9d0','#e8ac67','#7a7669','#214757','#3c7586','#91a299']
    ctx.save()
    ctx.globalAlpha=Math.min(1,level*1.38)
    for(let i=0;i<w;i+=step)for(let j=0;j<h;j+=step){
      if(rand()>level)continue
      ctx.fillStyle=colors[Math.floor(rand()*colors.length)]
      ctx.fillRect(x+i,y+j,Math.min(w-i,step+.2),Math.min(h-j,step+.2))
    }
    ctx.restore()
  }
  function words(num,y,how=0){
    const sentence=['いつ','も','お','世','話','に']
    for(let j=0;j<num;j++){
      const x=640+(j-2.5)*100
      btn(sentence[j],x,y,83,j==num-1?gold:how?teal:muted,56)
    }
  }
  if(id===72){
    const both=u>=14.35
    if(!both){
      const frames=film(-.19,.878,3.65,0)
      show()
      let level=1-at(6.9,12.84)
      for(let j=0;j<3;j++)grain(114+365*j,207,322,286,level,j)
      if(u<4.2)txt('ノイズから始める',640,142,36,white)
      else btn('「猫のクッキーを割る」',640,142,438,teal,50)
      if(u>=6&&u<10.25) {
        link([274,263],[544,252],.08,114,teal)
        link([596,252],[904,247],.64,102,gold)
      }
      if(u<11.96){
        if(u>4.18)txt('ノイズを減らす',640,535,28,teal)
      }else txt('映像へ戻す',640,535,28,gold)
    }else{
      const start=at(18.67,19.63)
      if(start>0)for(let j=0;j<3;j++){
        let a=group();a.position.set(-1.03+j*2.22,-.958,0)
        a.scale.setScalar(start)
        box(a,0,0,-.288,2.01,1.84,.099,0x1d4658,.072)
        cat(a,0,-.081,.529,j===1?.34:0,{simple:true,missing:j===2,yaw:.1*sin(t)})
      }
      show()
      const n=Math.min(6,1+Math.floor((u-14.35)*1.39))
      txt('文章',236,201,38,gold)
      // Keep the language stream and video field visually distinct.
      ctx.save();ctx.translate(110,0);words(n,202);ctx.restore()
      if(n===6)txt('一つずつ、続きを選ぶ',750,274,26,gold)
      if(start>.04){
        txt('動画',236,416,38,teal)
        const level=1-at(22.25,26.36)
        for(let j=0;j<3;j++)grain(537+j*222-98*start,428-90*start,196*start,180*start,level,j)
        txt('あちこちを繰り返し描き直す',753,546,26,teal)
      }
    }
    return
  }
  if(id===73||id===74){
    const a=id===73, q=a?u:u+4.58
    if(q<7.74){
      const grow=ease(clamp((q-2.41)/1.15))
      if(grow>0){
        for(let i=0;i<3;i++){
          let g=group();g.scale.setScalar(grow);g.position.set((i-1)*2.73,-.934,0)
          box(g,0,0,-.33,2.42,2.17,.15,0x1f4052,.078)
          cat(g,0,-.071,.648,i===1?.24:0,{simple:true,missing:i===2,yaw:.095*sin(t)})
        }
      }
      show()
      let y=313-115*grow
      words(6,y,true)
      link([385,y-28],[892,y-28],.3,107,teal)
      link([588,y-28],[887,y-28],.63,67,gold)
      if(grow>.8)link([301,352],[571,354],.08,114,gold)
      else if(!grow)txt('アテンション',640,430,35,teal)
    }else{
      const f=film(-.14,.867,3.65,0)
      show()
      const cross=u>=6.24
      const a=f[0].tip(),b=f[1].tip()
      const c=f[0].eye(),d=f[2].eye()
      txt(cross?'違う時刻の関係':'離れた場所の関係',640,125,34,teal)
      if(!cross) link(a,c,.28,64,gold)
      else{
        link(a,b,.32,91,gold)
        if(u>7.61)link(c,d,.54,179,teal)
      }
      if(u>8.75)txt('複数のコマの情報を使う',640,535,29,white)
    }
    return
  }
  if(id===75){
    const keys=[]
    const age=u<5.94?u-1.24:u-7.67
    const f=ease(clamp(age/1.66))
    const recover=age>1.98
    for(let j=0;j<2;j++){
      let g=group();g.position.set((j-.5)*5.24,-.24,0)
      const c=cat(g,.23,0,.918,.77*f,{simple:false,yaw:.147*sin(t*.85)})
      if(j&&recover)mesh(c.g,ear,biscuit)
      if(j&&recover){
        const a=mesh(c.g,inlay,peach);a.position.set(-.899,.914,.19);a.rotation.y=Math.PI
      }
      crumble(c.g,age);keys.push(project(c.g,-.943,1.16,.16))
    }
    show()
    line(640,177,640,484,2,'#3d5867')
    btn('欠けたまま',377,150,222,teal)
    btn('耳が戻る例',903,150,222,coral)
    if(recover)for(let i=0;i<2;i++)circle(keys[i],45+2*sin(t*6),i?coral:teal,4,ease(clamp((age-1.98)/.48)))
    txt(u>5.88?'初期 Sora の技術報告（2024）  ／  映像は説明用 CG':'どちらも説明用 CG',640,529,26,muted)
    return
  }
  if(id===76){
    const vanish=at(2.77,3.17)
    const g=group();g.rotation.x=-.80;g.rotation.z=.08*sin(t*.79)
    g.position.x=-1.37;g.position.y=-.26
    if(S.cat)S.cat(3.06,-.22,0,.84,-.44+.08*sin(u*1.9),.08*vanish,t)
    ball(g,0,0,-.39,3.11,2.45,.25,0x789faa)
    ball(g,0,0,-.24,3.04,2.36,.205,0xffedd7)
    ball(g,0,0,-.165,2.64,1.97,.14,0xc3cacc)
    ball(g,0,0,-.119,2.58,1.91,.135,0xe8e6d9)
    const a=cat(g,0,-.08,1.16*(1-vanish),0,{tilt:.111*sin(t*1.72)})
    a.g.position.z=.208
    for(let i=0;i<37;i++){
      const theta=i*2.4,dist=.54+(i*.664%1)*1.55
      let v=(.038+.061*(i*.549%1))*(i<9?1:vanish)
      if(v<.003)continue
      box(g,cos(theta)*dist,sin(theta)*dist*.73,.046+v*.4,v,v*.8,v*.8,i%3?toast:biscuit).rotation.z=theta
    }
    show()
    if(vanish>.96)txt('……。',950,134,39,muted)
  }
}
