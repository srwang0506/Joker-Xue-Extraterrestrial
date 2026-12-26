import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
export const clamp=(x,l=0,h=1)=>Math.min(h,Math.max(l,x)),mix=(a,b,k)=>a+(b-a)*k,smooth=x=>clamp(x)**2*(3-2*clamp(x))
export function locate(rows,t,key='t'){
 let l=0,r=rows.length
 while(l<r-1){let m=(l+r)>>1;if(rows[m][key]<=t)l=m;else r=m}
 return l
}
export const pad=n=>String(n).padStart(2,'0'),clock=t=>[Math.floor(t/3600),Math.floor(t/60)%60,Math.floor(t%60)].map(pad).join(':')
export const banks=['外环左','外环右','内环左','内环右','屏翼左','屏翼右','台唇左','台唇右','中轴左','中轴右','侧道左','侧道右']
export const patterns=['静光','扇面','交叉','光柱','扫射','波浪','隧道','冠冕'],effects=['关','雪','星尘','火花','彩片','花瓣']
export const newBank=()=>({gain:1,mute:false,pan:0,tilt:0,width:1,color:''})
export const mediaZone=i=>i==0?0:i<15?1:i<29?2:i==29?3:i==30?4:5
const {sin,cos,PI}=Math,V=(...a)=>new T.Vector3(...a),Col=x=>new T.Color(x)
export async function setup(canvas,P){
 const {total,shows,cues}=P.line,{lamps,cams}=P.model
 const renderer=new T.WebGLRenderer({canvas,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 const cam=new T.PerspectiveCamera(40,16/9,.09,480),scene=new T.Scene(),controls=new OrbitControls(cam,canvas)
 controls.minDistance=.25;controls.maxDistance=213;controls.maxPolarAngle=PI*.68
 const rig={},leds=[],materials=[],art=[]
 const main=new T.DirectionalLight(0xb6cbff,1.26);main.position.set(8,42,38)
 const fill=new T.HemisphereLight(0xe0edff,0x8da2ce,1.23)
 const side=new T.DirectionalLight(0xc7b2ff,1.4);side.position.set(-10,9,-7)
 scene.add(main,fill,side);scene.background=Col(0x01030b);scene.fog=new T.FogExp2(0x040617,.0032)
 const area=[]
 for(let i=0;i<6;i++){
   let q=new T.PointLight(0xffffff,530,45,2);q.position.set((i%3-1)*24,i<3?12:4,i<3?-1:11)
   scene.add(q);area.push(q)
 }
 const data=Uint8Array.from(atob(P.geom),c=>c.charCodeAt(0))
 const io=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))
 const raw=new Float32Array(await new Response(io).arrayBuffer()),buf=new T.InterleavedBuffer(raw,8)
 P.geom=null
 await Promise.all(P.art.map(async(src,i)=>{
  const t=await new T.TextureLoader().loadAsync(src);t.colorSpace=T.SRGBColorSpace;t.wrapS=T.RepeatWrapping;t.anisotropy=4;art[i]=t
 }))
 for(let q of P.model.groups){
  let g=new T.Group();rig[q.name]=g;g.name=q.name;g.position.fromArray(q.p);g.rotation.set(...q.r);g.scale.fromArray(q.s);g.userData.base=q
  ;(q.parent?rig[q.parent]:scene).add(g)
 }
 const beam={value:0}
 const rt=new T.WebGLRenderTarget(2,2,{type:T.UnsignedByteType,minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true})
 const postCam=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const post=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,
  uniforms:{inputTex:{value:rt.texture},bloom:{value:.9},intensity:{value:1}},
  vertexShader:'varying vec2 v; void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader:'varying vec2 v;uniform sampler2D inputTex;uniform float bloom,intensity;void main(){vec3 c=textureLod(inputTex,v,0.).rgb;vec3 h=textureLod(inputTex,v,2.4).rgb*.18+textureLod(inputTex,v,4.4).rgb*.28+textureLod(inputTex,v,6.35).rgb*.33;vec2 dx=1./vec2(textureSize(inputTex,0));vec3 streak=vec3(0.);for(int i=1;i<6;i++){vec2 p=vec2(float(i*i)*1.4,0.)*dx;streak+=max(textureLod(inputTex,v+p,1.).rgb+textureLod(inputTex,v-p,1.).rgb-vec3(1.),vec3(0.));} c=(c+(h+.011*streak)*bloom)*intensity;c*=1.-.25*dot(v-.5,v-.5);c=pow(max(vec3(0.),1.-exp(-clamp(c,vec3(0.),vec3(12.))*1.18)),vec3(.52));gl_FragColor=vec4(c,1.);}'
 }))
 const attrs={position:new T.InterleavedBufferAttribute(buf,3,0),normal:new T.InterleavedBufferAttribute(buf,3,3),uv:new T.InterleavedBufferAttribute(buf,2,6)}
 for(let info of P.model.mats){
  let {color,m,r,channel,glow,led}=info,material
  if(led!=null){
   material=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{tex:{value:art[0]},prev:{value:art[0]},fade:{value:1},light:{value:1},tm:{value:0},drift:{value:0},tint:{value:Col(0xffffff)}},
    vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'varying vec2 v;uniform float tm,fade,light,drift;uniform vec3 tint;uniform sampler2D tex,prev;void main(){vec2 p=v;p.x+=tm*drift;float scan=.95+.05*sin((p.y+.023*tm)*505.);vec3 c=mix(texture2D(prev,p).rgb,texture2D(tex,p).rgb,fade);gl_FragColor=vec4(c*tint*light*scan,1.);}'})
   leds.push([material,led])
  }else{
   material=new T.MeshStandardMaterial({color,metalness:m,roughness:r,emissive:glow?color:0,emissiveIntensity:glow,side:T.DoubleSide})
   if(channel==='crowd'){
     material.onBeforeCompile=shader=>{
      shader.uniforms.tm=beam
      shader.vertexShader='uniform float tm;varying float pulse;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n pulse=.46+.33*sin(position.x*.23+position.z*.1+tm*2.6)+.20*cos(tm*5.5+position.x*63.);')
      shader.fragmentShader='varying float pulse;\n'+shader.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n totalEmissiveRadiance*=pulse;')
     }
   }
  }
  materials.push(material)
 }
 let mirror=new T.WebGLRenderTarget(850,478,{type:rt.texture.type}),mirrorCam=new T.PerspectiveCamera(),mirrors=[]
 for(let m of P.model.meshes){
  let geom=new T.BufferGeometry();for(let [k,v] of Object.entries(attrs))geom.setAttribute(k,v)
  geom.setDrawRange(m.start,m.count)
  geom.boundingSphere=new T.Sphere(V(),220)
  let obj=new T.Mesh(geom,materials[m.mat]);obj.frustumCulled=false;rig[m.group].add(obj)
  if(P.model.mats[m.mat].led!=null)obj.userData.zone=mediaZone(P.model.mats[m.mat].led)
 }
 const mirMat=new T.ShaderMaterial({uniforms:{mapTex:{value:mirror.texture}},transparent:true,blending:T.AdditiveBlending,depthWrite:false,
  vertexShader:'varying vec4 mv;varying vec3 pos;void main(){pos=(modelMatrix*vec4(position,1.)).xyz;mv=projectionMatrix*viewMatrix*vec4(pos,1.);gl_Position=mv;}',
  fragmentShader:'varying vec4 mv;varying vec3 pos;uniform sampler2D mapTex;void main(){vec2 p=mv.xy/mv.w*.5+.5;p.x=1.-p.x;p.y+=.0015*sin(pos.z*83.);vec3 c=vec3(0.);for(int i=-2;i<=2;i++){c+=texture2D(mapTex,p+vec2(0.,float(i)*.003)).rgb;}gl_FragColor=vec4(c,.057);}'})
 for(let [x,z,w,h] of [[0,0,94,24],[0,36.5,7.7,49],[-43,24.25,7.9,24.5],[43,24.25,7.9,24.5]]){
   const refl=new T.Mesh(new T.PlaneGeometry(w,h),mirMat);refl.rotation.x=-PI/2;refl.position.set(x,.055,z);scene.add(refl);mirrors.push(refl)
 }
 const count=lamps.length,rayGeo=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1))
 rayGeo.instanceCount=count
 const attr=(key,arr,size)=>{const a=new T.InstancedBufferAttribute(new Float32Array(arr),size);rayGeo.setAttribute(key,a);return a}
 attr('src',lamps.flatMap(l=>l.p),3)
 const ends=attr('dst',count*3,3),colors=attr('rgb',count*3,3),widths=attr('span',count,1)
 const ray=new T.Mesh(rayGeo,new T.ShaderMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide,forceSinglePass:true,
 vertexShader:'attribute vec3 src,dst,rgb;attribute float span;varying vec3 col;varying vec2 v;void main(){vec3 D=normalize(dst-src);vec3 R=normalize(cross(cameraPosition-src,D));v=uv;col=rgb;vec3 p=mix(src,dst,uv.y)+R*(uv.x*2.-1.)*(.19+uv.y*span);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',
 fragmentShader:'varying vec3 col;varying vec2 v;void main(){float d=abs(v.x*2.-1.);float q=pow(max(0.,1.-d*d),2.8);float core=exp(-10.*d);float t=clamp(1.-v.y,0.,1.);gl_FragColor=vec4(col*((q*.68+core*.61)*pow(t,1.65)+2.9*exp(-clamp(v.y,0.,1.)*75.)*q),1.);}'
 }))
 ray.frustumCulled=false;scene.add(ray)
 const N=8600,particle=new T.BufferGeometry(),sp=new Float32Array(N*3)
 let seed=123;for(let i=0;i<sp.length;i++)sp[i]=((seed=Math.imul(seed,16807)>>>0)%100000)/100000
 particle.setAttribute('position',new T.BufferAttribute(sp,3))
 const shimmer=new T.Points(particle,new T.ShaderMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false,uniforms:{tm:{value:0},fx:{value:0},h:{value:1080},a:{value:Col(0xffffff)}},
 vertexShader:'uniform float tm,h,fx;uniform vec3 a; varying vec3 c;varying float k;void main(){vec3 s=position;float v=fract(s.y+tm*(.055+s.z*.064));vec3 p=vec3((s.x-.5)*84.+sin(7.*s.y+tm)*2.,(1.-v)*29.,s.z*51.-9.);c=vec3(.72,.9,1.);k=sin(3.14159*v);float sz=3.8;if(fx==2.){p.y=v*24.;sz=2.4;c=vec3(1.,.63,.31);}if(fx==3.){v=fract(tm*.85+s.y);p.x=9.*(floor(s.x*8.)-3.5)+sin(70.*s.y)*v*1.6;p.z=11.+cos(s.x*98.)*v;p.y=15.*v-10.*v*v;k=1.-v;sz=5.;c=vec3(3.,.6,.04);}if(fx==4.){c=.6+.6*sin(s.x*42.+vec3(0.,2.,4.));sz=6.;}if(fx==5.){sz=8.;c=vec3(1.,.21,.43);}vec4 vp=modelViewMatrix*vec4(p,1.);gl_PointSize=clamp(sz*h*.031/max(1.,-vp.z),1.,17.);gl_Position=projectionMatrix*vp;}',
 fragmentShader:'varying vec3 c;varying float k;void main(){vec2 p=gl_PointCoord-.5;gl_FragColor=vec4(c,k*max(0.,1.-4.*dot(p,p)));}'
 }))
 shimmer.frustumCulled=false;scene.add(shimmer)

 const desk={black:false,haze:.9,bloom:.58,master:1,mirror:true,LED:1,crowd:1,follow:.56,solo:-1,banks:banks.map(newBank),routes:Array(6).fill(-1)}
 const phase=[]
 function anchor(){phase.length=0;let v=0;for(let i=0;i<cues.length;i++){phase.push(v);if(i+1<cues.length)v+=(cues[i+1].t-cues[i].t)*(.22+cues[i].rate*1.54)}}
 anchor()
 function sample(t,edit=null){
  const j=locate(cues,t),c=edit||cues[j],p=edit||cues[Math.max(0,j-1)],u=c.fade?smooth((t-c.t)/c.fade):1
  let q={...c,idx:j,t,prev:p.art,u,main:Col(p.a).lerp(Col(c.a),u),accent:Col(p.b).lerp(Col(c.b),u),phase:phase[j]+(t-c.t)*(.22+1.54*c.rate)}
  for(let key of ['power','rate','density','tower','carousel','pod','lift','wall'])q[key]=mix(p[key],c[key],u)
  let a=P.samples,k=0,r=a.length
  while(k<r-1){let m=(k+r)>>1;if(a[m][0]<=t)k=m;else r=m}
  const f=a[k],g=a[Math.min(k+1,a.length-1)],w=smooth((t-f[0])/Math.max(1,g[0]-f[0]))
  const value=b=>mix(f[b],g[b],w)
  const amount=edit||c.manual?0:desk.follow
  q.main.lerp(Col(0).setRGB(value(1)/255,value(2)/255,value(3)/255,T.SRGBColorSpace),amount*value(5)*.62)
  q.power*=mix(1,.64+value(4)*.79,amount)
  q.level=b=>mix(1,.64+value(6+b)*.81,amount)
  return q
 }
 const dummy=V(),sun=Col(),m0=Col()
 function render(q,tm=q.t,ph=q.phase){
  const {main:a,accent:b,power:power}=q
  const pow=power*desk.master,lit=b.clone().lerp(Col(0xffffff),.39)
  beam.value=tm
  const lift=(g,h)=>{if(g){g.visible=h>.009;g.position.y=-(1-h)*(g===rig.carousel||g===rig.fairLights?16:12)}}
  lift(rig.carousel,q.carousel);lift(rig.fairLights,q.carousel)
  if(rig.carousel)rig.carousel.rotation.y=tm*.22
  if(rig.petals)rig.petals.rotation.y=tm*.05
  for(let i=0;i<9;i++)lift(i<8?rig['tower'+i]:rig.spire,q.tower)
  if(rig.pod){
   rig.pod.position.y=(1-q.pod)*19.9;rig.podCables.scale.y=25.68-rig.pod.position.y
   rig.pod.visible=rig.podCables.visible=q.pod>.001
  }
  for(let i=0;i<21;i++)rig['lift'+i].position.y=q.lift*2.5
  for(let i=1;i<=28;i++){
   let g=rig['wall'+i];g.rotation.y=g.userData.base.r[1]+q.wall*(i<=14?1:-1)*((i-1)%14<4?.55:1)
  }
  const routing=q.routes||desk.routes
  for(let [m,i] of leds){
    let z=mediaZone(i),picked=desk.routes[z]>=0?desk.routes[z]:routing[z]
    let idx=picked>=0?picked:q.art
    if(z!==0&&[0,19].includes(idx)&&picked<0)idx=z===5?2:1
    const uni=m.uniforms,old=z!==0&&[0,19].includes(q.prev)?1:q.prev
    uni.tex.value=art[idx];uni.prev.value=art[picked>=0?idx:old];uni.fade.value=q.u
    uni.tm.value=tm;uni.drift.value=z===5?.37:((z===1||z===2)&&![0,19].includes(idx)?.024:0)
    uni.light.value=desk.LED*(.54+power*.99)*(z===5?.89:1);uni.tint.value.copy(z===2?b:a).lerp(Col(0xffffff),.73)
  }
  rig.lightsticks.visible=desk.crowd>0
  for(let i=0;i<materials.length;i++){
    let m=materials[i],{channel:key,glow,color}=P.model.mats[i]
    if(!glow||m.isShaderMaterial)continue
    if(key==='crowd'){
     m.emissive.set(color).lerp(a,.63);m.emissiveIntensity=glow*desk.crowd*(.28+power*.78)
    }else{
     if(key)m.emissive.copy(key==='a'?a:key==='b'?b:key==='white'?lit:sun.copy(a).lerp(b,.21))
     m.emissiveIntensity=glow*(key==='trim'?.15+.8*pow:pow)
    }
  }
  for(let i=0;i<area.length;i++){
    let l=area[i];l.color.copy(i%2?a:b);l.intensity=445*pow*(.81+.19*sin(i*2+ph))
  }
  main.color.copy(lit);main.intensity=.39+.64*pow;fill.intensity=.36+.54*pow;side.color.copy(a);side.intensity=1.6*pow+.14
  const bankSet=q.banks||desk.banks
  for(let i=0;i<count;i++){
    let {p:[x,y,z],bank:k}=lamps[i],opts=bankSet[k],sign=k%2?1:-1
    let angle=Math.atan2(x,z+1.4),v=sin(ph+i*.183),end=dummy,pattern=q.pattern
    if(k<4){
     let r=k<2?17:6
     if(pattern===1)r*=1.27+.42*sin(ph+i*.11)
     if(pattern===2){angle+=2.9;r=13}
     if(pattern===3)r*=.96
     if(pattern===4)angle+=sin(ph)*1.37
     if(pattern===5)r*=.83+.64*v
     if(pattern===6)angle+=ph*.42
     if(pattern===7)r=29+6*v
     end.set(sin(angle)*r,0,cos(angle)*r-1.4)
     if(pattern===0)end.multiplyScalar(.18)
    }else if(k<6){
     end.set(x*.9+v*(pattern===4?37:9),pattern===0?3:15+12*cos(ph*.77+i*.34),48+6*v)
     if(pattern===2)end.x=-x*.81
     if(pattern===3)end.set(x,0,12)
    }else{
     let h=pattern?22+10*cos(ph*.6+i*.28):10
     end.set(x+sign*(k>7?15:5)*v,h,z+(k>7?6:18+9*v))
     if(pattern===1)end.x=x*1.46
     if(pattern===2)end.x=sign*8-x
     if(pattern===3)end.set(x,h,z-.7)
     if(pattern===4)end.x=x+22*sin(ph*.93)
     if(pattern===6)end.set(0,16+v*4,16)
     if(pattern===7)end.set(x*1.45+sign*8,32,z+v*8)
    }
    end.x+=opts.pan*.48;end.y+=opts.tilt*.42;ends.setXYZ(i,end.x,end.y,end.z)
    const width=opts.width*(pattern===4?.5:pattern===0?.84:1.13+.38*cos(ph*.58+i*.24))
    widths.setX(i,width)
    const col=m0.copy(k%2?b:a);if(opts.color)col.set(opts.color)
    if(i%5===1)col.lerp(lit,.5)
    let v0=(.86+.14*sin(ph*1.6+i*.32))*pow*desk.haze*opts.gain*q.level(k)*(.201/Math.sqrt(width))*(pattern===0?.29:1)
    if(opts.mute||desk.solo>=0&&desk.solo!==k)v0=0
    colors.setXYZ(i,col.r*v0,col.g*v0,col.b*v0)
  }
  ends.needsUpdate=colors.needsUpdate=widths.needsUpdate=true
  shimmer.visible=q.fx!==0&&q.density>0
  if(shimmer.visible){
   let u=shimmer.material.uniforms;u.tm.value=tm;u.h.value=canvas.height;u.fx.value=q.fx
   particle.setDrawRange(0,Math.round(q.density*N))
  }
  cam.updateMatrixWorld()
  for(let obj of mirrors)obj.visible=false
  if(desk.mirror&&cam.position.y>.06){
   mirrorCam.copy(cam);mirrorCam.position.y=-cam.position.y
   const target=cam.getWorldDirection(V());target.y=-target.y
   mirrorCam.lookAt(target.add(mirrorCam.position))
   mirrorCam.up.set(0,-1,0);mirrorCam.lookAt(target);mirrorCam.updateMatrixWorld()
   let hidden=[]
   for(let n of ['stageDeck','birdNest','lightsticks',...Array.from({length:21},(_,i)=>'lift'+i)]){
    if(rig[n]?.visible){hidden.push(rig[n]);rig[n].visible=false}
   }
   renderer.setRenderTarget(mirror);renderer.render(scene,mirrorCam)
   for(let obj of hidden)obj.visible=true
   for(let obj of mirrors)obj.visible=true
  }
  post.material.uniforms.bloom.value=desk.bloom;post.material.uniforms.intensity.value=desk.black?0:desk.master
  renderer.setRenderTarget(rt);renderer.render(scene,cam)
  renderer.setRenderTarget(null);renderer.render(post,postCam)
 }
 function resize(w,h){
   w=Math.max(2,Math.floor(w));h=Math.max(2,Math.floor(h))
   renderer.setSize(w,h,false);rt.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix()
   mirror.setSize(Math.floor(w*.46),Math.floor(h*.46))
 }
 function angle(id,v=.5,sign=1,shot=false){
   let {p,target,fov}=cams.find(x=>x.id===id)||cams[0]
   let center=V(...target),d=V(...p).sub(center),tight=d.length()<30
   let turn=(v-.5)*(id==='top'?.49:tight?.102:.165)*sign
   d.applyAxisAngle(V(0,1,0),turn).multiplyScalar(1+(v-.5)*(tight?.035:.096)*sign)
   cam.position.copy(d.add(center));cam.lookAt(center);cam.fov=fov;cam.updateProjectionMatrix()
   if(!shot){controls.target.copy(center);controls.update()}
 }
 function pick(x,y){
    const r=new T.Raycaster()
    r.setFromCamera({x,y},cam)
    const planes=[]
    for(const key in rig)for(const m of rig[key].children)if(m.userData.zone!=null)planes.push(m)
    return r.intersectObjects(planes,false)[0]?.object.userData.zone
 }
 return {cam,renderer,rig,scene,desk,resize,render,angle,sample,anchor,controls,pick}
}
