import * as T from 'three'
import {group,ball,box,mesh,rod,clamp,ease,pos} from './stage.mjs'
const fur=0xf89737,cream=0xffebc5,ink=0x24192a,stripe=0xa94525,metal=0x215673
const earGeo=new T.ConeGeometry(1,2,5)
export function cat(x,y,z,k,yaw,tilt,t){
 const g=pos(group(),x,y,z,k),h=pos(group(g),0,.34+.032*Math.sin(2.4*t),0)
 g.rotation.y=yaw*.68;h.rotation.y=yaw*.32;h.rotation.z=tilt
 ball(g,0,-.77,0,.94,1.12,.82,fur)
 ball(g,0,-.95,.28,.75,.91,.66,cream)
 ball(g,0,-.41,0,1.01,.225,.92,0xc83031)
 ball(g,0,-.62,.952,.157,.169,.14,0xffba26)
 ball(g,0,-.66,1.08,.036,.05,.02,ink)
 ball(h,0,0,0,1.34,1.0,1,fur)
 for(let i of [-1,1]){
  for(const [s,c,d] of [[1,fur,0],[.64,0xff7670,.255]]){
   let o=mesh(h,earGeo,c);o.scale.set(.6*s,.71*s,.49*s);o.position.set(i*.84,.78,d);o.rotation.z=-i*(.32+.035*Math.sin(t*2+i));o.rotation.y=.25
  }
  ball(g,i*.55,-1.66,.60,.409,.25,.48,cream)
  for(let j=0;j<2;j++)ball(h,i*1.134,.17-j*.23,.41,.117,.064,.20,stripe).rotation.y=i*.79
  ball(h,i*.52,.02,.943,.077,.139*(1-.88*ease(1-Math.abs((t+1.1)%4.73-2.3)*9)),.068,ink)
  ball(h,i*.52,.178,.924,.23,.028,.045,ink)
  ball(h,i*.175,-.325,.961,.253,.207,.116,cream)
  for(let j of [-1,1])rod(h,[i*.84,-.29+j*.063,.781],[i*1.54,-.33+j*.174,.795],.016,ink)
 }
 ball(h,0,-.213,1.09,.108,.065,.06,ink)
 for(let i=-1;i<2;i++)ball(h,i*.245,.69,.693-.024*Math.abs(i),.079,i?.196:.253,.061,stripe).rotation.x=-.7
 for(let j=0;j<16;j++){
  let f=j/15
  ball(g,1.39*Math.sin(f*1.8),-1.55+.71*f*f+.23*f*Math.sin(t*2),-.32,.2,.2,.21,j>12?cream:j%6<2?stripe:fur)
 }
 return g
}
export function phone(x,y,k,angle=0,hand=0){
 let g=pos(group(),x,y,1,k);g.rotation.y=angle
 box(g,0,0,0,3.43,5.08,.4,0x617b90,.195)
 box(g,0,0,.075,3.37,5.03,.42,0x090e1f,.198)
 box(g,0,0,.238,3.16,4.81,.137,0xf1e4ce,.066)
 box(g,0,2.2,.32,.85,.153,.045,ink,.02)
 box(g,1.735,.8,.04,.059,.7,.12,0xf2af50,.025)
 for(let j=0;j<3;j++)ball(g,-1.6,-1.86+.60*j,.02,.37,.295,.308,0xfba674)
 if(hand){let q=pos(group(g),1.46+hand*.5,-1.87-hand*.5,.7);q.rotation.z=.7
 ball(q,0,-.38,0,.40,1.06,.35,0xffad76);ball(q,0,.21,.24,.236,.293,.12,0xffdac3)}
 return g
}
export function paper(g,x,y,z,k,c=0xffefd2){
 let p=pos(group(g),x,y,z,k)
 box(p,0,0,0,3.6,2.47,.074,c,.034)
 box(p,-1.08,.744,.049,.85,.156,.033,0xfa7648)
 for(let j=0;j<4;j++)box(p,-.1-(j===3?.56:0),.28-j*.31,.049,j===3?1.68:2.81,.074,.03,0x7894ad)
 return p
}
export function desk(x,y,k,pitch,rot){
 let d=pos(group(),x,y,0,k);d.rotation.order='XYZ';d.rotation.x=pitch;d.rotation.y=rot
 box(d,0,-.22,0,8.6,.44,4.33,0xb6663d,.17)
 box(d,0,-.05,0,8.68,.19,4.38,0xffc17c,.09)
 box(d,.1,.051,.12,6.85,.081,3.4,0x1c656e,.04)
 for(let i of [-1,1]){
  for(let j of [-1,1])box(d,i*3.76,-1.52,j*1.78,.37,2.6,.37,0x713c32,.05)
  box(d,i*1.85,-.802,.92,3.56,.74,2.16,0x8d4a34,.1)
  box(d,i*1.85,-.765,2.03,3.44,.63,.115,0xe3894d,.04)
  ball(d,i*1.85,-.75,2.18,.144,.14,.115,0xffbd4a)
 }
 rod(d,[-3.55,.1,-1.43],[-3.55,.82,-1.43],.29,0xf35945)
 for(let j=0;j<4;j++)rod(d,[-3.55,.51,-1.43],[-3.85+.18*j,1.25+.2*(j%2),-1.45],.05,[cream,0xfebd35,0x49c7cc,ink][j])
 return d
}
export function machine(x,y,z,k,t,w=0){
 const g=pos(group(),x,y,z,k);g.rotation.y=.32*Math.sin(.82*t)-.22;g.rotation.x=.22+.1*Math.cos(t)
 box(g,0,0,0,3.03,2.75,2.41,metal,.29);box(g,0,0,1.07,2.8,2.52,.5,0x163242,.23)
 for(let i of [-1,1]){
  for(let j of [-1,1])ball(g,i*1.13,j*1,1.32,.079,.079,.052,0x689bbc)
  for(let j=0;j<6;j++)box(g,i*1.52,.39,j*.28-.72,.05,1.02,.134,ink,.024)
 }
 rod(g,[0,0,1.25],[0,0,1.48],.95,0x091526)
 for(let i=0;i<28;i++){
  let a=i*.2-2.7
  ball(g,.821*Math.sin(a),.821*Math.cos(a),1.495,.043,.043,.031,i<=14+5*w?0x39ebd1:0x264564)
 }
 rod(g,[0,0,1.5],[0,0,1.79],.68,0xffa331)
 rod(g,[0,0,1.79],[0,0,1.82],.592,0xffd975)
 let dial=pos(group(g),0,0,1.85);dial.rotation.z=-w
 box(dial,0,.315,0,.091,.44,.065,ink,.024)
 for(let j=0;j<5;j++)box(g,(j-2)*.38,1.44,0,.19,.153,.8,Math.sin(t*3+j)>0?0x45ead6:0x235068,.07)
 return g
}
export function tools(x,y,k,t){
 let g=pos(group(),x,y,0,k)
 g.rotation.y=.31*Math.cos(t);g.rotation.x=.19
 box(g,0,0,0,2.12,2.82,.59,0x38789b,.23)
 box(g,0,.814,.306,1.75,.55,.116,0x81ebce,.055)
 for(let i=0;i<12;i++)box(g,i%4*.43-.65,.25-Math.floor(i/4)*.52,.35,.34,.38,.21,i%4==3?0xffab42:0xc3e3e7,.08)
 const lens=pos(group(g),.65+.39*Math.cos(1.6*t),.24+.4*Math.sin(1.7*t),1)
 mesh(lens,new T.TorusGeometry(.78,.103,10,40),0xffbf57)
 rod(lens,[.53,-.53,0],[1.39,-1.39,0],.15,0xf55b36)
 return g
}
