// Beijing 2024. Y up. Radial dimensions use the same local frame as the Blender hull.
// Geometry batches are separated by articulation, not by individual fasteners.
import * as T from 'three'
const PI=Math.PI, tau=PI*2,{sin,cos}=Math, signs=[-1,1],V=(...v)=>new T.Vector3(...v)
const soot=0,graphite=1,steel=2,alloy=3,bright=4,lip=5,belly=6,cyan=7,glass=8,white=9,amber=10,waist=11,seam=12
const shell=[0x080b12,0x1b2230,0x424f63,0x7e8b9c,0xaebfd1]
function batch(parent,mat){
 let pts=[],id=[],indices=[],c=1,s=0
 const angle=a=>{c=cos(a);s=sin(a)}
 function vert([x,y,z],m){pts.push(x*c+z*s,y,z*c-x*s);id.push(m)}
 function quad(m,a,b,d,e){
   const i=id.length
   vert(a,m);vert(b,m);vert(d,m);vert(e,m)
   indices.push(i,i+1,i+2,i,i+2,i+3)
 }
 function profile(rows,n=128){
  for(let j=1;j<rows.length;j++){
   let [r,y]=rows[j-1],[u,h,m]=rows[j]
   for(let k=0;k<n;k++){
    let a=tau*k/n,b=tau*(k+1)/n
    quad(m,[sin(a)*r,y,cos(a)*r],[sin(b)*r,y,cos(b)*r],[sin(b)*u,h,cos(b)*u],[sin(a)*u,h,cos(a)*u])
   }
  }
 }
 function ring(r,y,h,t,m,n=96){profile([[r-t,y],[r,y,m],[r,y+h,m],[r-t,y+h,m]],n)}
 function bar(m,a,b,w,h=w){
   const p=V(...a),q=V(...b),d=q.clone().sub(p).normalize()
   const u=V().crossVectors(d,Math.abs(d.x)<.88?V(1,0,0):V(0,0,1)).normalize().multiplyScalar(.5*h)
   const v=V().crossVectors(u,d).normalize().multiplyScalar(.5*w)
   const loop=t=>[[1,1],[-1,1],[-1,-1],[1,-1]].map(([k,l])=>t.clone().addScaledVector(u,k).addScaledVector(v,l).toArray())
   const A=loop(p),B=loop(q)
   quad(m,...A);quad(m,...B.reverse());B.reverse()
   for(let i=0;i<4;i++){const j=(i+1)%4;quad(m,A[i],A[j],B[j],B[i])}
 }
 function box(m,x,y,z,w,h,t){bar(m,[x,y,z-.5*t],[x,y,z+.5*t],w,h)}
 function finish(){
   let g=new T.BufferGeometry()
   g.setAttribute('position',new T.Float32BufferAttribute(pts,3));g.setAttribute('grade',new T.Float32BufferAttribute(id,1))
   g.setIndex(indices);g.computeVertexNormals();g.computeBoundingSphere()
   let obj=new T.Mesh(g,mat);parent.add(obj);return obj
 }
 return {angle,quad,bar,box,ring,profile,finish}
}
export function addFlight({scene,rig,art}){
 const root=new T.Group(),body=new T.Group()
 root.name='北京 / 飞船 V5';root.position.z=-1.4;scene.add(root)
 rig.shipHull.visible=false
 const K=1.386,KY=1.255
 body.scale.set(K,KY,K);body.position.y=19.9*(1-KY);root.add(body)
 for(const o of [rig.pod,rig.podCables])o.scale.x=o.scale.z=.9*K
 rig.podCables.position.y=28.0615
 const paint=new T.ShaderMaterial({side:T.DoubleSide,
  uniforms:{chase:{value:new T.Vector3()},paint:{value:shell.map(k=>new T.Color(k))},env:{value:new T.Color()},rim:{value:new T.Color()},rib:{value:new T.Color()},lower:{value:new T.Color()},core:{value:new T.Color()},sun:{value:.5},pin:{value:new T.Color()}},
  vertexShader:`attribute float grade; varying float kind;varying vec3 n,P;
  void main(){kind=grade;P=(modelMatrix*vec4(position,1.)).xyz;n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
  fragmentShader:`uniform vec3 chase,paint[5],env,rim,rib,lower,core,pin;uniform float sun;
    varying float kind;varying vec3 n,P;
    void main(){
      vec3 D=normalize(cameraPosition-P),N=normalize(n);if(dot(N,D)<0.)N=-N;
      float glint=pow(max(dot(reflect(-D,N),normalize(vec3(-.3,.86,.2))),0.),12.);
      float fres=pow(1.-max(0.,dot(D,N)),3.);
      vec3 c;
      if(kind<4.5){
         vec3 base=paint[int(kind+.5)];
         float ambient=.13+.24*sun+.55*sun*max(0.,N.y+.28);
         vec3 sheen=vec3(.6,.76,1.)*(.046*fres+.12*glint)*(.04+.35*sun+.065*kind);
         c=base*(vec3(ambient)+env*(.42+.35*abs(N.z))+.45*max(0.,N.y)*sun)+sheen;
      } else if(kind<5.5)c=rim;
      else if(kind<6.5)c=rib;
      else if(kind<7.5)c=lower;
      else if(kind<8.5)c=core;
      else if(kind<9.5)c=pin;
      else if(kind<10.5)c=pin*vec3(1.1,.28,.03);
      else {
        float phi=atan(P.x,P.z+1.4);
        float flash=.07+5.*pow(max(0.,cos(phi*3.-chase.x*1.7)),6.);
        float sweep=.09+.91*min(1.,1.4+1.35*cos(phi*2.-chase.x*1.11));
        c=kind<11.5 ? mix(pin,rim,.37)*chase.y*mix(1.,flash,chase.z) : rim*mix(1.,sweep,chase.z);
      }
      gl_FragColor=vec4(c,1.);
    }`})
 const u=paint.uniforms
 const B=batch(body,paint)
 const {bar,box,quad,profile,ring,angle}=B
 // Crown, 32 bay return skirt, structural centre well and the two separate lower rings.
 profile([[1.58,29.45],[1.58,18.343,graphite],[1.936,18.343,alloy],[2.291,18.787,steel],[2.371,20.02,graphite],[2.735,20.63,steel],[2.735,21.72,soot],[8.32,21.72,graphite],[8.48,20.32,soot],[8.68,20.32,steel],[8.68,21.48,soot],[9.45,21.48,graphite],[9.965,22.96,soot],[10.3,23.24,steel],[17.94,24.59,graphite],[18.04,24.91,steel],[18.84,26.88,soot],[18.84,27.33,soot],[18.065,29.29,soot],[17.84,29.64,alloy],[15.42,29.64,alloy],[14.94,29.53,steel],[1.58,29.45,steel]])
 for(const [r,y] of [[18.24,24.55],[18.27,29.29]]){
   ring(r,y,.36,.41,steel,192);ring(r+.068,y+.098,.15,.08,lip,192)
   for(let v of [.015,.281])ring(r+.07,y+v,.052,.07,bright,192)
 }
 ring(19.142,26.875,.45,.34,graphite,192)
 for(let v of [26.91,27.25])ring(19.172,v,.05,.065,alloy,192)
 for(let r of [2.42,4.36,9.1,14.55,15.26,17.28,17.94])ring(r,r<15?29.48:29.64,.153,.131,alloy)
 for(let [r,y] of [[10.12,22.96],[9.48,21.47],[8.69,20.33],[8.69,21.29],[2.43,19.05],[2.30,18.83],[1.695,18.31]]){
  ring(r,y,.115,.142,alloy);ring(r+.018,y+.035,.066,.065,r>9?lip:belly)
 }
 for(let r of [3.09,5.21,7.12,8.42])ring(r,21.55,.158,.135,steel)
 // Linear facets and continuous UVs around two sloped display belts.
 let xyz=[],uv=[]
 for(let j=0;j<32;j++){
  let a=j*tau/32,b=(j+1)*tau/32
  angle(a)
  for(let [r,y,h,t,v] of [[18.202,24.91,19.02,26.885,0],[19.02,27.31,18.22,29.286,.5]]){
    bar(soot,[0,y,r+.029],[0,t,h+.029],.204,.085)
    bar(alloy,[0,y,r+.078],[0,t,h+.078],.117,.036)
    bar(seam,[0,y,r+.112],[0,t,h+.112],.063,.043)
    for(let [l,top] of [[0,0],[1,0],[1,1],[1,1],[0,1],[0,0]]){
      let A=l?b:a,R=top?h:r
      xyz.push(R*sin(A),top?t:y,R*cos(A));uv.push((j+l)*.125,v+top*.5)
    }
  }
  bar(steel,[0,29.61,2.21],[0,29.705,17.64],.1,.037)
  for(let r of [5.28,13.41])box(graphite,0,29.75,r,.51,.34,.68)
  for(let k=0;k<8;k++)box(steel,.81,29.72,15.75+k*.122,1.11,.088,.089)
  const rise=r=>23.19+.1764*(r-10.18)
  for(let sg of signs){
    for(let y of [-.082,.166])bar(alloy,[sg*.42,rise(10.34)+y,10.34],[sg*.42,rise(17.88)+y,17.88],.056,.065)
    for(let k=0;k<17;k++){
      const r=10.34+k*.44
      bar(steel,[sg*.42,rise(r)-.082,r],[sg*.42,rise(r+.44)+.17,r+.44],.037)
      bar(steel,[sg*.42,rise(r)+.17,r],[sg*.42,rise(r+.44)-.082,r+.44],.032)
    }
    for(let [lo,hi] of [[10.61,13.64],[15.04,16.58]]){
      const p=(r,d)=>[sg*.133,rise(r)+d,r]
      bar(soot,p(lo,-.057),p(hi,-.057),.18,.096)
      for(let k=0;k<6;k++)bar(belly,p(lo+(hi-lo)*k/6,-.118),p(lo+(hi-lo)*(k+1)/6-.024,-.118),.087,.032)
    }
    bar(steel,[sg*.4,21.45,9.47],[-sg*.4,22.96,10],.043)
  }
  bar(alloy,[0,21.44,9.47],[0,22.96,10.02],.044)
  angle(a+PI/32)
  for(let r of [11.01,12.46,14.52,16.71]){
    box(soot,0,rise(r)-.017,r,1.09,.109,.94);box(steel,0,rise(r)-.072,r,.93,.046,.81)
    for(let k=-1;k<=1;k++)box(graphite,0,rise(r)-.105,r+k*.135,.676,.036,.077)
  }
 }
 for(let i=0;i<96;i++){
   angle(tau*(i+.5)/96)
   box(steel,0,27.088,19.19,.465,.274,.158)
   for(let x of [-.099,.099])box(waist,x,27.068,19.29,.121,.111,.065)
 }
 for(let [n,r,y] of [[32,14.52,23.44],[24,7.15,20.54]]){
  for(let j=0;j<n;j++){
    angle(tau*j/n)
    box(soot,0,y+.362,r,.541,.623,.563)
    box(steel,0,y+.135,r,.438,.162,.459)
    box(belly,0,y+.031,r,.328,.047,.326)
    for(let s of signs)bar(alloy,[s*.311,y+.25,r],[s*.433,y+.895,r],.085,.117)
    if(n===24){
      bar(steel,[0,21.606,2.43],[0,21.604,8.38],.113,.115)
      box(steel,0,19.56,2.392,.313,.83,.215)
      for(let k=0;k<4;k++)box(soot,0,19.29+.07*k,2.512,.219,.034,.062)
    }
  }
 }

 for(let i=0;i<64;i++){
    angle(tau*(i+.5)/64)
    const r=8.72
    box(steel,0,20.94,r,.096,1.04,.065)
    for(let h of [20.57,20.96,21.29])box(alloy,0,h,r+.042,.121,.054,.031)
    for(let j=-1;j<=1;j++)box(graphite,j*.172+.40,20.945,r-.013,.107,.869,.059)
    for(let h of [20.51,21.374])box(alloy,0,h,8.71,.785,.031,.082)
    bar(steel,[.12,21.409,8.59],[.32,21.777,9.39],.044,.067)
 }
 for(let j=0;j<24;j++){
   angle(tau*j/24)
   box(steel,0,24.443,1.545,.125,9.04,.078)
   for(let r of [3.4,5.91,7.97]){
     box(steel,0,21.31,r,.45,.41,.578)
     box(graphite,0,21.076,r,.325,.105,.435)
     for(let s of signs)box(alloy,.206*s,21.31,r,.063,.496,.441)
   }
   for(let r of [3.65,5.94,8.22]){
     box(alloy,.264,21.632,r,.672,.124,.062)
     bar(steel,[0,21.587,r],[.956,21.43,r+.751],.074)
   }
 }
 angle(0)
 for(let h of [19.01,19.63,20.71,21.52,23.47,26.55]){
    ring(1.58,h,.143,.081,steel)
    ring(1.524,h+.056,.031,.037,h<21.6?white:alloy)
 }
 profile([[.001,28.65],[1.562,28.65,graphite]])
 B.finish()
 const belt=new T.BufferGeometry()
 belt.setAttribute('position',new T.Float32BufferAttribute(xyz,3));belt.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 const feed=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{tex:{value:art[0]},brightness:{value:0},clock:{value:0},day:{value:0},mode:{value:0}},
 vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec2 v;uniform sampler2D tex;uniform float brightness,clock,day,mode;
 void main(){
  vec2 p=vec2(fract(v.x+clock*.13),v.y*.89+.052);
  vec3 c=texture2D(tex,p).rgb;
  float speed=clock*1.65;
  float t=sin(v.y*76.+1.32*sin(v.x*18.85+speed)+clock);
  float fleck=sin(v.y*46.+cos(v.x*18.85+speed+v.y*22.)+2.6*cos(16.*v.y-.61*speed));
  vec3 sky=vec3(.48,.7,1.)*(.2+.14*t*t+.18*pow(abs(t),12.)+.3*smoothstep(.77,1.,fleck)+.18*fleck*fleck);
  c=mix(c,sky,mode);
  float reflectivity=.034+.017*cos(v.x*6.283);
  gl_FragColor=vec4(c*brightness+day*reflectivity*vec3(.55,.65,1.),1.);}`})
 body.add(new T.Mesh(belt,feed))
 // The eight lamp cassettes rotate about their outside clevises.
 // Build one module, share buffers and animate the telescope lengths separately.
 let pivots=[],rods=[]
 const pivot=new T.Group(),blade=batch(pivot,paint)
 function local(x,h,r){return [x,h-19.91,r-7.88]}
 function point(s,r,offset,h){
    let half=.537+.0351*(r-2.486)
    if(r<2.486)half-=.105*(2.486-r)/.156
    if(r>7.922)half-=.075*(r-7.922)/.084
    return local(s*(half-offset),18.77+.107*(r-2.305)+Math.max(0,r-7.626)*.873+h,r)
 }
 const st=[2.33,2.485,7.636,7.923,8.006]
 for(let k=0;k<st.length-1;k++){
   const a=st[k],b=st[k+1]
   for(let [inset,h,material] of [[0,0,graphite],[.032,-.012,cyan],[.091,-.021,glass],[.132,-.031,soot]]){
      const p=(s,r)=>point(s,r,inset,h)
      const lo=a+(k===0?inset*.95:0),hi=b-(k===3?inset*.45:0)
      blade.quad(material,p(-1,lo),p(-1,hi),p(1,hi),p(1,lo))
   }
   for(let s of signs){
      let p=(r,h)=>point(s,r,.019,h)
      blade.quad(glass,p(a,0),p(a,.476),p(b,.476),p(b,0))
      for(let [h,m,w] of [[.044,graphite,.081],[.112,cyan,.054],[.396,cyan,.052],[.482,steel,.099]]){
        blade.bar(m,p(a,h),p(b,h),.075,w)
      }
   }
 }
 for(let r of [2.33,8.006]){
   blade.quad(graphite,point(1,r,0,.48),point(-1,r,0,.48),point(-1,r,0,0),point(1,r,0,0))
   for(let h of [.067,.38])blade.bar(cyan,point(-1,r,0,h),point(1,r,0,h),.055,.043)
 }
 for(let j=0;j<8;j++){
   let r=2.55+j*.72
   for(let s of signs){
     blade.bar(graphite,point(s,r,-.045,.012),point(s,r,-.045,.51),.074,.079)
     if(j<7)blade.bar(steel,point(s,r,.088,.462),point(s,r+.72,.088,.035),.046)
   }
   blade.bar(steel,point(1,r,0,.469),point(-1,r,0,.469),.066)
   blade.bar(graphite,point(1,r,0,-.037),point(-1,r,0,-.037),.012)
 }
 blade.finish()
 const hubs=batch(body,paint)
 const shaft=new T.Group(),strut=batch(shaft,paint)
 for(let s of signs){
   strut.box(bright,s*.291,-.5,0,.072,1,.072)
   strut.box(steel,s*.291,-.25,0,.124,.5,.124)
   strut.box(bright,s*.291,-.5,0,.163,.068,.163)
 }
 strut.finish()
 for(let j=0;j<8;j++){
   const a=j*PI/4+PI/8,az=new T.Group()
   az.rotation.y=a;body.add(az)
   const h=pivot.clone();h.position.set(0,19.91,7.88);az.add(h);pivots.push(h)
   hubs.angle(a)
   for(let s of signs){
      hubs.box(steel,s*.65,20.11,7.88,.283,.67,.367)
      hubs.box(alloy,s*.721,19.91,7.88,.471,.215,.214)
   }
   for(let r of [3.36,5.84]){
     let g=shaft.clone();g.position.set(0,20.025,r);az.add(g)
     rods.push([g,r])
     for(let s of signs)hubs.box(steel,s*.291,20.72,r,.214,1.576,.212)
   }
 }
 hubs.finish()
 // Full-size hatch and staggered leaves in stage coordinates, independent of the hull scaling.
 const lock=batch(root,paint)
 lock.profile([[2.056,17.98],[2.056,17.476,steel],[2.122,17.435,alloy],[2.724,17.435,steel],[2.814,17.506,steel],[2.814,17.79,graphite],[2.745,17.838,alloy],[2.695,17.98,graphite]])
 for(let [r,w,m] of [[2.154,.028,white],[2.24,.036,soot],[2.658,.024,cyan],[2.701,.033,steel]])lock.ring(r+w,17.408,.051,w,m)
 for(let j=0;j<48;j++){
   lock.angle(j*tau/48)
   lock.box(graphite,0,17.409,2.437,.272,.074,.249)
   lock.box(soot,0,17.368,2.437,.213,.043,.123)
   for(let s of [-1,0,1])lock.box(j%4===0?amber:white,.056*s,17.341,2.437,.029,.021,.082)
   for(let s of signs)lock.box(bright,.112*s,17.357,2.443,.023,.021,.024)
 }
 for(let s of signs){
   lock.angle(s<0?PI:0)
   for(let r of [2.08,2.16])lock.box(steel,0,17.66,r,5.12,.05,.061)
   for(let x of signs)lock.box(graphite,x*2.41,17.684,2.12,.29,.281,.294)
 }
 lock.finish()
 const doors=[]
 for(let j=0;j<3;j++){
    const panel=new T.Group(),d=batch(panel,paint),x=.007+.689*j,y=17.503+.102*j
    d.box(graphite,x+.339,y,0,.68,.079,4.129)
    for(let k=-5;k<=5;k++){
       let z=k*.365
       d.box(steel,x+.34,y-.042,z,.619,.012,.354)
       for(let s of signs)d.box(bright,x+.34+s*.282,y-.054,z+.136,.026,.011,.025)
       for(let k=0;k<5;k++)d.box(graphite,x+.26,y-.051,z+k*.034-.106,.34,.006,.016)
       d.box(alloy,x+.523,y-.052,z-.026,.039,.007,.23)
    }
    d.box(j===0?white:alloy,x+.055,y-.053,0,.018,.007,3.935)
    for(let r of [.714,1.495,1.845]){
      if(r<=x+.01)continue
      const hi=Math.acos((x+.01)/r),lo=Math.acos(Math.min(x+.67,r)/r)
      for(let s of signs){
        function pt(k){let a=lo+(hi-lo)*k/18;return [r*cos(a),y-.065,s*r*sin(a)]}
        for(let i=0;i<18;i++)d.bar(r>1.8?cyan:bright,pt(i),pt(i+1),.024)
      }
    }
    d.finish()
    for(let s of signs){
       let left=panel.clone();left.rotation.y=s<0?PI:0;root.add(left)
       doors.push([left,s*(2.079-j*.685)])
    }
 }
 // The original platform contains its four rope sockets. Keep those and add the V5 underside.
 const platform=batch(rig.pod,paint)
 for(let r of [.216,.442,.872,1.17])platform.ring(r+.02,.004,.051,.04,alloy)
 for(let [r,y,h,m] of [[1.441,.078,.014,steel],[1.477,.112,.015,bright],[1.491,.139,.025,graphite],[1.492,.266,.012,steel],[1.486,.289,.008,bright]])platform.ring(r,y,h,.027,m)
 for(let j=0;j<36;j++){
   platform.angle(tau*j/36)
   if(j%3===0){
     platform.box(alloy,0,.028,.745,.074,.043,1.076)
     platform.box(white,0,.093,1.445,.147,.02,.021)
   }
   platform.box(steel,.133,.216,1.48,.156,.069,.017)
   for(let k=-2;k<=2;k++)platform.box(soot,.133+.028*k,.216,1.495,.013,.047,.018)
 }
 platform.angle(0)
 platform.ring(1.499,.235,.022,.026,white)
 platform.ring(1.499,.176,.017,.026,alloy)
 platform.finish()
 // Camera-facing, soft local mist fading to zero above the release valve.
 const vaporMat=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,
   uniforms:{gain:{value:0},clock:{value:0}},
   vertexShader:`varying vec2 v;void main(){v=uv;vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.);p.xy+=position.xy;gl_Position=projectionMatrix*p;}`,
   fragmentShader:`varying vec2 v; uniform float gain,clock;
     void main(){vec2 p=(v-.5)*2.;float z=(v.y+clock*.43)*24.;
       float mask=pow(max(0.,1.-dot(p,p)),2.);
       float swirl=sin(p.x*12.+z*.73+2.4*cos(z*.42))+cos(14.*p.x-1.73*z+sin(p.x*32.));
       gl_FragColor=vec4(vec3(.69,.79,1.)*gain*mask*(.8+.143*swirl),1.);}`})
 const vapor=new T.Mesh(new T.PlaneGeometry(9.6,11.2),vaporMat);vapor.frustumCulled=false;root.add(vapor)
 const color=new T.Color(), ice=new T.Color(.11,.68,1.), winter=new T.Color(.64,.78,1.)
 const uniforms=feed.uniforms
 return function update(state,tm){
   const pass=state.舱位,open=Math.max(state.门片,Math.min(1,pass*11.5))
   for(const [leaf,stroke] of doors)leaf.position.x=stroke*open
   const tilt=state.内盘*.177
   for(const p of pivots)p.rotation.x=-tilt
   for(const [rod,r] of rods)rod.scale.y=.1155+(7.88-r)*Math.tan(tilt)+(19.91-(18.77+.107*(r-2.305)+.463))/cos(tilt)
   const q=state.power,day=state.day??state.天光,flash=state.出舱光,pulse=state.盘灯
   const idx=state.舷面,main=idx<0?state.art:idx
   if(state.t<595 || state.t>=9861)color.setRGB(state.通道0,state.通道1,state.通道2)
   else color.copy(state.a).lerp(state.b,.29)
   u.chase.value.set(tm,state.影区?2.2*(state.腰闪??1):1,state.扫舷??0)
   u.sun.value=day
   u.env.value.copy(color).multiplyScalar(.12+.39*pulse+.27*q).addScalar(.054)
   u.rim.value.copy(color).multiplyScalar(state.舷灯*1.62+.025)
   u.rib.value.copy(color).lerp(winter,.32).multiplyScalar(pulse*1.74+flash*2.1+.007)
   u.lower.value.copy(color).lerp(ice,state.内盘).multiplyScalar(.018+pulse*(.94+state.内盘*1.29)+flash*2.3)
   u.core.value.copy(u.lower.value).multiplyScalar(.184)
   u.pin.value.copy(winter).multiplyScalar(.021+pulse*.78+flash*2.9)
   uniforms.tex.value=art[main]||art[0]
   uniforms.day.value=day;uniforms.clock.value=tm
   uniforms.mode.value=main===45||main===46?1:0
   uniforms.brightness.value=main===32?0:(main>=34&&main<=42?.079:main===45||main===46?.92:.55)*(.45+.61*q)
   const smoke=state.烟口
   vapor.visible=smoke+flash>.004
   vapor.position.y=14.55-2.52*smoke
   vaporMat.uniforms.gain.value=.47*smoke+.9*flash
   vaporMat.uniforms.clock.value=tm
 }
}
