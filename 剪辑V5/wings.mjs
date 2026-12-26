import * as T from 'three'
import {addFlight} from './flight.mjs'
const clamp=v=>Math.max(0,Math.min(1,v))
export function applyWalls({P,rig,scene,art}){
 const B=P.bake,ship=addFlight({scene,rig,art}),hinges=[],uniforms=[]
 function transform(o,[p,r,s]){o.position.fromArray(p);o.rotation.set(...r);o.scale.fromArray(s)}
 const rib=new T.MeshStandardMaterial({color:0x101521,metalness:.36,roughness:.47})
 const lit=new T.MeshBasicMaterial({color:0xbcefff})
 const lights=new T.InstancedMesh(new T.CylinderGeometry(.149,.149,.15,10),lit,28*12)
 const slot=new T.InstancedMesh(new T.BoxGeometry(.51,18.74,.25),rib,28)
 const tr=new T.Object3D()
 for(let i=0;i<=30;i++){
  let o=rig['wall'+i];transform(o,B.walls[i])
  for(let m of o.children){
   if(m.userData.zone!=null)m.visible=false
   else if(i>0&&i<29&&((i-1)%14)<7)m.scale.z=.445
  }
  if(!i||i>28)continue
  const [p,r]=B.walls[i],j=(i-1)%14
  const a=B.wash[i-1][0]
  let x=a[0]-Math.sin(r[1])*1.17,z=a[2]-Math.cos(r[1])*1.17
  tr.position.set(x,9.55,z);tr.rotation.set(0,r[1],0);tr.updateMatrix();slot.setMatrixAt(i-1,tr.matrix)
  for(let k=0;k<12;k++){
   tr.rotation.set(Math.PI/2,0,-r[1]);tr.position.set(x+.15*Math.sin(r[1]),1.04+k*1.532,z+.15*Math.cos(r[1]));tr.updateMatrix()
   lights.setMatrixAt((i-1)*12+k,tr.matrix)
  }
 }
 scene.add(lights,slot)
 const sideTex={}
 for(const [k,t] of Object.entries(P.side))sideTex[+k]=art[+t]
 for(let m of B.panels){
  const g=new T.BufferGeometry()
  for(const [key,n] of [['pos','position'],['uv','uv'],['live','rawUV'],['same','sameUV'],['ray','rayUV']])g.setAttribute(n,new T.Float32BufferAttribute(m[key].flat(),key==='pos'?3:2))
  const u={tex:{value:art[0]},old:{value:art[0]},f:{value:1},loc:{value:new T.Vector2(...m.pivot)},focus:{value:new T.Vector2(...m.focus)},clock:{value:0},mode:{value:0},tone:{value:new T.Color()},strength:{value:1}}
  let mat=new T.ShaderMaterial({uniforms:u,side:T.DoubleSide,vertexShader:`
 attribute vec2 sameUV,rayUV,rawUV;
 varying vec2 v,v1,v2,v3;
 void main(){v=uv;v1=rawUV;v2=sameUV;v3=rayUV;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`
 uniform sampler2D tex,old;
 uniform vec2 loc,focus;
 uniform float mode,clock,strength,f;
 uniform vec3 tone;
 varying vec2 v,v1,v2,v3;
 void main(){
  vec3 c;vec2 p=v;
  if(mode<20.){c=mix(texture2D(old,v).rgb,texture2D(tex,v).rgb,f);}
  else if(mode<34.){c=texture2D(tex,v1).rgb;}
  else{
   bool slow=(mode<36.||mode==43.);
   bool radial=(mode==36.||mode==37.||mode==41.);
   bool rain=(mode>=44.&&mode<=46.);
   p=slow?v2:v3;
   vec2 target=radial?focus:loc;
   float rate=radial?.47:slow?.07:rain?.25:.16;
   vec2 delta=(target-p)*(radial?.45:slow?.055:rain?.13:.091);
   if(rain)delta.y+=.019;
   float a=fract(clock*rate);
   c=mix(texture2D(tex,p+a*delta).rgb,texture2D(tex,p+fract(a+.5)*delta).rgb,.5+.5*cos(a*6.2831853));
  }
  float scan=.962+.038*cos(v.y*324.+clock*3.);
  gl_FragColor=vec4(c*strength*scan*tone+vec3(.003,.004,.008),1.);
 }`})
  let parent=rig['wall'+m.id]
  if(m.hinge){
   let isolation=new T.Group();isolation.scale.x=1/parent.scale.x;parent.add(isolation)
   let pivot=new T.Group();transform(pivot,m.hinge);isolation.add(pivot);parent=pivot
   hinges.push([pivot,Math.sign(pivot.position.x)])
   let b=new T.Mesh(new T.BoxGeometry(.48,17.99,.12),rib)
   b.position.set(Math.sign(pivot.position.x)*.241,0,.011);pivot.add(b)
  }
  parent.add(new T.Mesh(g,mat));uniforms.push([m.id,u])
 }
 const white=new T.Color(1,1,1)
 return (q,tm,state)=>{
  const w=q.wall+(state.铰链-q.wall)*state.翼控
  for(let i=1;i<=28;i++){
   let g=rig['wall'+i],inner=((i-1)%14)<7
   g.rotation.y=B.walls[i][1][1]+w*(i<=14?1:-1)*(inner?.396*B.ret:.24)
  }
  for(let [h,d] of hinges)h.rotation.y=d*1.557*w*(1.655-.655*w)
  lit.color.copy(q.accent).lerp(white,.36).multiplyScalar(.025+clamp((w-.17)*1.75)*1.15)
  for(let [id,u] of uniforms){
   let field=id===0?'主面':id>=29?'转播':'翼面',idx=state[field],custom=true
   if(idx<0&&state.分镜>=0)idx=20+state.分镜
   if(idx<0){idx=q.art;custom=false}
   if(!custom&&id>0&&(idx===0||idx===19))idx=1
   u.mode.value=idx;u.tex.value=(id>=29&&sideTex[idx])||art[idx]
   u.old.value=custom?u.tex.value:art[id>0&&[0,19].includes(q.prev)?1:q.prev]
   u.f.value=custom?1:q.u;u.clock.value=tm;u.tone.value.copy(id>14?q.accent:q.main).lerp(white,custom?.97:.8)
   u.strength.value=idx===32?.0:custom?.99+q.power*.62:.6+q.power*.9
  }
  state.a=q.main;state.b=q.accent;state.art=q.art;state.power=q.power
  if(state.舷面<0&&state.环幕>=0)state.舷面=20+state.环幕
  ship(state,tm)
 }
}
