import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import {createCanvas, ImageData} from '@napi-rs/canvas'
import koffi from 'koffi'
const lib=koffi.load('./assets/raster.so')
const clear=lib.func("void clearFrame(int w,int h,void *buffer)")
const surface=lib.func("void surface(void *v,void *n,int count,void *idx,int size,void *model,void *normal,int c)")
export const width=+(process.env.WIDTH||1920),height=width*9/16,canvas=createCanvas(width,height),ctx=canvas.getContext('2d'),scale=width/1280
const plate=createCanvas(width,height),pic=plate.getContext('2d'),pixels=new ImageData(width,height)
ctx.scale(scale,scale)
const root=new T.Group(),M=new Float64Array(16),N=new Float64Array(9),normal=new T.Matrix3()
export function reset(){root.clear()}
export function show(){
 root.updateMatrixWorld(true)
 clear(width,height,pixels.data)
 root.traverseVisible(o=>{
  if(!o.isMesh)return
  const g=o.geometry
  if(!g.attributes.normal)g.computeVertexNormals()
  if(g.index&&!g.u32)g.u32=new Uint32Array(g.index.array)
  M.set(o.matrixWorld.elements);N.set(normal.getNormalMatrix(o.matrixWorld).elements)
  const p=g.attributes.position
  surface(p.array,g.attributes.normal.array,p.count,g.u32||null,g.index?.count||p.count,M,N,o.tint)
 })
 pic.putImageData(pixels,0,0)
 ctx.drawImage(plate,0,0,1280,720)
}
const cube=new T.BoxGeometry(),sphere=new T.SphereGeometry(1,32,22),mini=new T.SphereGeometry(1,16,12),tube=new T.CylinderGeometry(1,1,1,20),up=new T.Vector3(0,1,0),boxes=new Map(),mat=new T.MeshBasicMaterial()
export function group(parent){let g=new T.Group();(parent||root).add(g);return g}
export function mesh(parent,g,c){const o=new T.Mesh(g,mat);o.tint=c;(parent||root).add(o);return o}
function put(o,x,y,z,a,b,d){o.position.set(x,y,z);o.scale.set(a,b,d);return o}
export function ball(o,x,y,z,a,b,d,c){return put(mesh(o,Math.max(a,b,d)<.33?mini:sphere,c),x,y,z,a,b,d)}
export function box(o,x,y,z,a,b,d,c,r=0){
 if(!r)return put(mesh(o,cube,c),x,y,z,a,b,d)
 let key=[a,b,d,r].join()
 if(!boxes.has(key)){if(boxes.size>1200)boxes.clear();boxes.set(key,new RoundedBoxGeometry(a,b,d,2,r))}
 return put(mesh(o,boxes.get(key),c),x,y,z,1,1,1)
}
export function rod(o,a,b,r,c){
 let v=new T.Vector3(...a),w=new T.Vector3(...b),m=mesh(o,tube,c)
 m.position.lerpVectors(v,w,.5);m.scale.set(r,v.distanceTo(w),r)
 m.quaternion.setFromUnitVectors(up,w.sub(v).normalize());return m
}
export const teal='#5bf2df',gold='#ffbf64',white='#fff9ef',muted='#a9c9df',red='#ff8272',dark='#102637'
export const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>clamp(x)**2*(3-2*clamp(x)),lerp=(a,b,q)=>a+(b-a)*q
export function txt(str,x,y,size,c=white,align='center',max=1100){
 ctx.font='bold '+size+'px "Noto Sans CJK JP"';ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillStyle=c
 ctx.fillText(String(str),x,y-2,max)
}
export function rect(x,y,w,h,c,r=0){ctx.fillStyle=c;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill()}
export function line(x,y,a,b,w,c){ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(a,b);ctx.stroke()}
export function dot(x,y,r,c){ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill()}
export function shade(x,y,r,h){
 ctx.save();ctx.translate(x,y);ctx.scale(r,h)
 let g=ctx.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,'#000b1ce6');g.addColorStop(1,'#00061b00');rect(-1,-1,2,2,g);ctx.restore()
}
export function tag(s,x,y,c=teal,w=0){
 w=w||s.length*23+38;rect(x-w/2,y-21,w,42,c,9);txt(s,x,y,22,dark,'center',w-14)
}
export function panel(a,b,x,y,w=424,c=teal){
 rect(x-w/2,y-60,w,120,'#1e3b50',18);rect(x-w/2,y-54,6,108,c,3)
 txt(a,x,y-28,22,c);txt(b,x,y+14,32,white,'center',w-30)
}
export function pos(o,x,y,z,k=1){o.position.set(x,y,z);o.scale.setScalar(k);return o}
