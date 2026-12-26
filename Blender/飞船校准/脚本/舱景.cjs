// 北京开场双翼投影。所有光照、云层、飞行器、星点和夜侧城市均由本脚本构造。
// 极宽素材按实体屏的 21.5 m × 11.9 m 掩膜构图，灯控选择时左右各自完整放映。
// 依赖 Playwright 和 Chrome。本地脚本不会请求网络。
const { chromium } = require('playwright'),fs=require('fs'),path=require('path')
function plate(id) {
const canvas=document.createElement('canvas')
canvas.width=3072;canvas.height=2048
const atlas=canvas.getContext('2d',{alpha:false})
atlas.fillStyle='#050608'
atlas.fillRect(0,0,3072,2048)
// 1536x1152 主幕，648x1152 竖幕，888x1152 回折，1024x400 环幕维持近黑。
// 正面联屏 0,1152 → 2048,2048。上下各 17%。像素非正方，先拟合实际投影。
const w=2048,h=592,ww=1068,hh=h,im=document.createElement('canvas')
im.width=w;im.height=h
const g=im.getContext('2d',{alpha:false})
const pixels=g.createImageData(w,h), data=pixels.data
const {sin,cos,floor,hypot,atan2,acos,abs,exp,sqrt,pow,min,max,PI}=Math,T=PI*2
let seed=id*117911
const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
const grid=Float32Array.from({length:1024*1024},rand)
function noise(x,y){
 const i=floor(x),j=floor(y),p=(i+j*1024)&1048575
 let f=x-i,t=y-j
 f=f*f*f*(f*(f*6-15)+10);t=t*t*t*(t*(t*6-15)+10)
 return (grid[p]+f*(grid[p+1&1048575]-grid[p]))*(1-t)+(grid[p+1024&1048575]+f*(grid[p+1025&1048575]-grid[p+1024&1048575]))*t
}
function fb(x,y,n=7,g=.52) {
 let z=0,a=1,s=0
 for(let k=0;k<n;k++){
  z+=a*noise(x,y);s+=a;a*=g
  const u=1.79*x-.955*y+77.44;y=.955*x+1.79*y+61.38;x=u
 }
 return z/s
}
const mix=(a,b,u)=>a+u*(b-a), sat=u=>max(0,min(1,u)), ease=u=>u*u*(3-2*u)
function smooth(a,b,x){return ease(sat((x-a)/(b-a)))}
function rgb(arr,i,r,g,b){arr[i]=r;arr[i+1]=g;arr[i+2]=b;arr[i+3]=255}
function grad(x,y,x1,y1,stops){let a=g.createLinearGradient(x,y,x1,y1);for(let [s,c] of stops)a.addColorStop(s,c);return a}
function fill(x,y,w,h,c,a=1) {g.fillStyle=c;g.globalAlpha=a;g.fillRect(x,y,w,h)}
function poly(pts,c,a=1,l=0) {
 g.beginPath();for(let p of pts)g.lineTo(...p)
 g.globalAlpha=a;if(!l){g.closePath();g.fillStyle=c;g.fill()}
 else{g.lineWidth=l;g.strokeStyle=c;g.stroke()}
}
function ellipse(x,y,rx,ry,c,a=1,stroke=0,start=0,end=T) {
 g.beginPath();g.ellipse(x,y,rx,ry,0,start,end);g.globalAlpha=a
 if(stroke){g.strokeStyle=c;g.lineWidth=stroke;g.stroke()}else{g.fillStyle=c;g.fill()}
}
function shine(x,y,r,colour,a=1,stretch=1){
 g.save();g.translate(x,y);g.scale(stretch,1)
 let bg=g.createRadialGradient(0,0,0,0,0,r)
 for(const [k,t] of [[0,'ff'],[.08,'a0'],[.23,'56'],[.46,'21'],[1,'00']])bg.addColorStop(k,colour+t)
 fill(-r,-r,2*r,2*r,bg,a);g.restore()
}
function randomGrain(k=1){return k*(rand()+rand()+rand()-1.5)}
function sunset(){
 // Continuous atmosphere and high clouds. Warm key is behind the right edge of the craft.
 const stops=[[34,28,53],[97,48,66],[207,86,65],[252,143,73],[255,206,124],[255,245,198]]
 for(let j=0,k=0;j<h;j++)for(let i=0;i<w;i++,k+=4){
   const x=i/w,y=j/h,d=hypot((x-.739)*.93,(y-.575)*.92)
   const w0=fb(8*x+140,11*y-33,5),w1=fb(2.6*x-97,7.4*y+.73*w0,6)
   let high=fb(6*x+1.81*w1,22*y+1.79*w0+18,7,.63)
   const cirrus=smooth(.5,.77,.46*high+.54*w1)
   const q=sat(.07+y*.86+.275*exp(-3.1*d*d)-.23*d+.36*(w1-.46)+.14*(w0-.5)+.08*(high-.5)+.33*exp(-22*d*d)-.087*cirrus)
   const n=q*4.998,u=floor(n),v=n-u,f=randomGrain(3.7)
   for(let c=0;c<3;c++)data[k+c]=mix(stops[u][c],stops[u+1][c],v)+f+cirrus*(5+c*3)
   data[k+3]=255
 }
 // Stacked projected cloud banks. Each uses its own erosion field, tangent light,
 // edge scatter, and aerial falloff. Details continue seamlessly between seven panels.
 const dims=[
   [.60,.08,12,.182,[168,57,65],[245,125,70],[255,204,111]],
   [.662,.119,9,.19,[123,33,56],[241,82,58],[255,182,84]],
   [.738,.158,8,.173,[78,20,45],[220,47,44],[255,135,55]],
   [.865,.228,6,.20,[36,15,34],[175,33,49],[255,98,49]],
   [1.032,.265,5,.156,[16,13,29],[85,25,49],[212,56,50]]
 ]
 for(let l=0;l<dims.length;l++){
   let [base,amp,n,warp,shadow,body,light]=dims[l],offset=9.51+81.22*l
   const field=new Float32Array(w*h), peaks=[]
   for(let i=-2;i<n+2;i++)peaks.push([(i+rand()*.82)/n, (.45+.62*rand())/n,amp*(.48+.87*rand())])
   const a=28/(l+1.5)
   for(let i=0;i<w;i++){
    let x=i/w,top=base
    for(let [cx,rx,ry] of peaks){
     let q=(x-cx)/rx
     let p=base-ry*exp(-1.39*q*q)
     let blend=max(0,.046-abs(top-p))
     top=min(top,p)-blend*blend/.184
    }
    const start=max(0,floor((top-.19)*h))
    for(let j=start;j<h;j++){
      let y=j/h,xx=(x+.017*y)*a+offset,yy=y*a*.61+offset*.714
      let q=fb(xx*.68,yy*.65,5,.58),r=fb(xx*2.1+q,yy*1.99+q,6,.59)
      let f=fb(xx+q*1.85+r*.53,yy+r*1.25,7,.574)
      field[j*w+i]=.5+(y-top)*1.55+warp*((f-.5)*2.8+(q-.5)*1.7+(r-.46)*.86)
    }
   }
   let steps=2+l,shift=steps*w
   for(let j=1;j<h;j++)for(let i=0;i<w;i++){
     let p=j*w+i,f=field[p]-.5
     if(f<-.032)continue
     let x=i/w,y=j/h,d=abs(x-.739)
     let dx=floor((.739-x)*(steps+1)*2)
     let slope=f+.5-field[p-shift+dx],a=smooth(-.024,.012,f)
     let ws=smooth(.02,.22,f)
     let rim=exp(-max(0,f)*8.22)
     let o=field[p-shift*7+dx*5]
     let b=sat(.31+.63*rim-.29*d-.43*ws+.93*(slope*4)+.18*(.5-o)+.22*max(0,1-d*4))
     let flame=sat((b-.65)*2.25+.23*rim)
     let k=p*4,grain=randomGrain(3)
     for(let c=0;c<3;c++){
       let target=mix(mix(shadow[c],body[c],sat(b*1.45)),light[c],flame)
       data[k+c]=mix(data[k+c],target+grain,a)
     }
   }
 }
 g.putImageData(pixels,0,0)
 g.save();g.scale(w/ww,1)
 g.globalCompositeOperation='screen'
 shine(782,295,196,'#ff8e37',.62,1.37)
 shine(786,296,35,'#ffdb8c',.38,2.9)
 for(let i=0;i<500;i++) {
  let x=rand()*ww,y=rand()*h; if(y<232)continue
  const d=rand()**4
  ellipse(x,y,.62+d*1.4,.36+d*.85,'#ffae49',.06+.57*rand())
 }
 g.globalCompositeOperation='source-over'
 // Distinct mountain silhouettes and a few spires of a settlement barely
 // visible between the sun and cumulus. No lettering or borrowed footage.
 for(let i=0;i<90;i++) {
  let x=702+rand()*392,y=319+6*sin(x*.03)+rand()*9
  let a=1+rand()**3*22
  fill(x,y-a,rand()*6+.5,a,'#7d3841',.17)
  if(i%12==0){fill(x,y-a*3,1,3*a,'#672d3d',.33);ellipse(x,y-a*3,1.2,.8,'#ffe39a',.68)}
 }
 // Foreshortened industrial ark. Deep shadow under the belly, bright metallic
 // relief on the sunward edge, and stacks of narrow rows of cabin ports.
 g.save();g.translate(151,198);g.rotate(.055)
 const rear='#150f20',wire='#332234',amber='#ff9c50'
 const bronze=grad(-180,-140,394,65,[[0,'#0e1021'],[.46,'#281927'],[.84,'#473038'],[1,'#dd7341']])
 const deck=grad(0,-45,25,100,[[0,'#4a2a30'],[.22,'#241426'],[.67,'#0e1022'],[1,'#311629']])
 function windows(x,y,cols,rows,step,dy,tilt,alpha){
  for(let row=0;row<rows;row++)for(let k=0;k<cols;k++){
    let a=rand(),px=x+k*step,py=y+row*dy+tilt*(k*step)
    fill(px,py,step*(.26+.42*rand()),.7+dy*.29*rand(),a>.93?'#ffdf92':a>.74?'#d57449':a>.57?'#738fa0':'#050816',alpha*(.25+.75*rand()))
  }
 }
 function block(x,y,b,t,depth=0){
  let face=rand()>.66?'#1a1320':'#291928'
  fill(x,y,b,t,face)
  fill(x+b-2,y,1.6,t,'#a34935',.36)
  fill(x+1,y+.6,b-4,.65,'#f68b51',.63)
  if(depth>0)poly([[x,y],[x+depth,y-depth*.62],[x+b+depth,y-depth*.62],[x+b,y]],'#824133',.63)
  windows(x+2,y+3,floor((b-3)/4.1),floor(t/6.1),4.1,5.1,.005,.88)
 }
 // Far nacelles visible under the forward plateau.
 ellipse(166,12,319,60,'#100d1d')
 for(let i=0;i<106;i++){
  let x=rand()*713-255,r=max(.001,1-((x-109)/370)**2)
  block(x,5+47*sqrt(r),6+rand()*19,3+rand()**3*25)
 }
 for(let i=0;i<4;i++){
   let x=-103+i*134
   poly([[x,6],[x+98,7],[x+62,86],[x+11,92]],'#17101b')
   for(let k=0;k<9;k++)fill(x+k*7,32+rand()*23,rand()*4,24,'#512336',.61)
   ellipse(x+38,79,41,12,'#130f20')
   ellipse(x+38,79,33,8,'#7f312d',.76,1.3)
   ellipse(x+38,79,23,4,'#ff9351',.7,1.8)
   g.save();g.globalCompositeOperation='screen'
   shine(x+38,80,27,'#f46027',.64,1.8)
   g.restore()
 }
 // Main dorsal superstructure, receding towers and antenna.
 for(let layer=0;layer<6;layer++){
  for(let i=0;i<57;i++){
   let x=-214+rand()*631,ht=20+215*exp(-max(0,x+76)*.007)*(rand()*.23+.78)
   ht*=1-layer*.12
   let y=-28-ht
   block(x,y,12+rand()*46,ht+10,rand()*5)
   if(rand()>.68){
    const L=rand()**3*96+12
    fill(x+9,y-L,.6+rand(),L,rear)
    fill(x+5,y-L+8,9,.9,wire)
    ellipse(x+9,y-L,1.42,1.05,'#ffb565',.7)
   }
  }
 }
 // A large curved structural brace emerging from outside frame.
 poly([[-245,-263],[14,-198],[105,-114],[336,-41],[374,-20],[10,-50],[-244,-100]],bronze)
 for(let j=0;j<12;j++) {
  const x=-176+j*35,y=-220+(x+185)*.39
  poly([[x,y+4],[x+28,y+16],[x+36,y+29],[x+13,y+19]],j%3?'#180f20':'#402333',.96)
  poly([[x,y+1],[x+26,y+12]],amber,.4,1.17)
 }
 for(let i=0;i<160;i++) {
  let x=-184+rand()*335,y=-136+rand()*78+.28*x
  fill(x,y,1+rand()*38,rand()*3,'#bd644d',rand()*.32)
 }
 ellipse(8,-5,477,69,bronze)
 ellipse(8,1,477,63,deck)
 ellipse(8,2,477,64,'#c77a54',.5,1.8,0,2.2)
 for(let k=0;k<40;k++){
  let a=k*.043,xx=8+476*cos(a),yy=64*sin(a),b=.038
  poly([[xx,yy-2],[8+476*cos(a+b),64*sin(a+b)-2],[8+435*cos(a+b),35*sin(a+b)+8],[8+435*cos(a),35*sin(a)+8]],k%5?'#0e0f19':'#503037',.74)
 }
 for(let row=0;row<4;row++){
  let ry=65-row*2.6
  for(let i=0;i<135;i++) {
    let a=.031+i*.0153
    let c=rand()**2
    ellipse(8+(477-row*2.8)*cos(a),ry*sin(a)-14+4.67*row,2.05*max(.24,sin(a)),1.1,c>.73?'#ffe5aa':c>.48?'#f88744':'#745052',.27+.73*c)
  }
 }
 ellipse(6,0,471,63,'#eba765',.61,1.15,0,1.95)
 for(let i=0;i<9;i++){
   let y=-8-i*3.32;ellipse(2,y,483-i*12,59-i*3,i%3?'#331526':'#ef965b',.74,1.1,0,2.24)
 }
 // Hundreds of inset plates follow the narrowing perspective of the dorsal plate.
 for(let i=0;i<2500;i++){
   let u=rand()**.79,v=rand(),x=-186+u*632
   let y0=-135+u*113,y1=3+42*sin(u*PI),y=mix(y0,y1,v)
   let L=.5+rand()**2*(3+18*(1-u)),d=.3+rand()*1.83
   let a=.34*(1-u)-.05
   poly([[x,y],[x+L,y+L*a],[x+L,y+L*a+d],[x,y+d]],rand()>.58?'#9d6b58':'#080716',.024+rand()*.28)
 }
 for(let i=0;i<11;i++){
   let x=107+i*30,z=(x-107)*.165-2,L=13+rand()*75
   let y=8+1.8*sin(i*.41)
   poly([[x,y],[x+26,y+1.6],[x+21,y+11],[x-2,y+10]],'#403038',.63)
   poly([[x,y],[x+26,y+1.6]],'#ff995d',.4,.66)
   if(i%3)continue
   fill(x,y+13,1,L,'#1d0d20',.82)
   fill(x+2,y+16,.53,L*.74,'#975237',.67)
   ellipse(x,y+11+L,1,1,'#ff9734',.89)
 }
 // Concentric mechanical ribs, broken guide lights and hull seams.
 for(let i=0;i<72;i++){
   let a=.046+i*.022,b=a+.017
   const loc=(angle,d)=>[5+(463+d)*cos(angle),(58+d/4)*sin(angle)]
   poly([loc(a,-6),loc(b,-6),loc(b,-23),loc(a,-23)],i%4?'#402331':'#171222',.64)
   poly([loc(a,-4),loc(a,-29)],'#c57951',.55,1.12)
   if(i%3)poly([loc(a,-5),loc(b,-5)],'#ffc286',.51,.6)
 }
 for(let i=0;i<85;i++){
   let x=-166+rand()*312,y=-99+(x+166)*.178+rand()*72,r=1+rand()**3*25
   poly([[x,y],[x+r,y+r*.193],[x+r,y+r*.193+rand()*3.2],[x,y+3]],'#6c4340',rand()*.74)
 }
 // Lower transport arm and engines seen in the near-left corner.
 poly([[-308,-92],[-29,-58],[144,-20],[192,13],[179,119],[112,185],[-30,227],[-239,204]],deck)
 for(let i=0;i<110;i++){
  let x=-239+rand()*403,y=-52+(x+190)*.187+rand()*39,t=18+rand()**2*131
  block(x,y,6+rand()*31,t,rand()*6)
 }
 for(let i=0;i<13;i++){
  let x=-172+26*i,y=-9+.138*x,z=129+.071*x
  let r=rand()
  poly([[x,y],[x+16,y+2],[x+17,z],[x,z-6]],r>.52?'#100f20':'#4d2935',.78)
  poly([[x,y],[x+1,z]],'#f58f58',r*.57,1.2)
  for(let a=y;a<z;a+=8){
    fill(x+3,a,12,5,'#131121',.84)
    fill(x+6,a,7,.86,'#e0a078',rand()*.42)
  }
 }
 poly([[-240,-110],[15,-68],[131,-37],[178,4],[58,-10],[-271,-56]],bronze)
 poly([[-190,-94],[42,-50],[172,-3]],'#f6a270',.62,2.05)
 for(let j=0;j<4;j++){
  let x=-132+j*77,y=114+j*8
  ellipse(x,y,54,22,'#150f1b')
  for(let a=0;a<5;a++)ellipse(x,y+5*a,51-a*4,14-a*.6,a%2?'#392330':'#171220')
  ellipse(x,y+19,32,9,'#ff7b39',.86,1.9)
  for(let i=0;i<22;i++){
   let a=i*PI/22
   let X=x+48*cos(a),Y=y+18*sin(a)
   poly([[X,Y],[x+32*cos(a),y+19+8*sin(a)]],i%2?'#d57046':'#2b1d24',.44,.75)
 }
 g.save();g.globalCompositeOperation='screen'
  let jet=grad(x,y+14,x,y+224,[[0,'#ffbe77b3'],[.18,'#ff713048'],[1,'#ff3c1200']])
  poly([[x-23,y+17],[x+23,y+17],[x+61,y+232],[x-72,y+240]],jet,.63)
  for(let j=0;j<38;j++){
   let px=x+rand()*46-23
   poly([[px,y+23],[px+.6,y+23],[px+rand()*13-6.5,y+44+rand()**2*69]],'#ff904c',rand()*.23)
  }
  shine(x,y+23,38,'#ff631e',.87,1.7);shine(x,y+41,55,'#f14322',.42,.64)
  ellipse(x,y+19,19,3,'#ffc27a',.84)
  g.restore()
 }
 g.save();g.globalCompositeOperation='screen'
 shine(456,17,78,'#ff8036',.46,2.24)
 shine(310,-35,6,'#ffbf60',.74,6)
 shine(478,-1,37,'#ff6a26',.91,2.1)
 shine(81,-104,13,'#fc804f',.87,1.37)
 g.restore();g.restore()
 // Backlit haze and a cumulus bank partly occlude the closest engine nozzles.
 g.globalCompositeOperation='screen'
 shine(595,218,177,'#fb6222',.33,1.71)
 shine(245,369,199,'#cc3220',.35,1.53)
 g.globalCompositeOperation='source-over'
 let front=g.getImageData(0,0,w,h),dst=front.data
 for(let j=105;j<h;j++)for(let i=0;i<w*.55;i++){
   let x=i/w,y=j/h,k=(j*w+i)*4
   const fog=fb(x*15+473,y*7+9,7)
   const a=smooth(.32,.58,y)*smooth(.453,.93,y+.67*(fog-.49))*(1-smooth(.25,.55,x))*.93
   for(let c=0;c<3;c++)dst[k+c]=mix(dst[k+c],data[k+c],a)
 }
 for(let j=0,k=0;j<h;j++)for(let i=0;i<w;i++,k+=4){
    let d=randomGrain(4),t=1-.14*pow(hypot(i/w-.51,j/h-.49),1.95)
    for(let m=0;m<3;m++)dst[k+m]=t*dst[k+m]+d
 }
 g.putImageData(front,0,0)
 g.restore()
}
function orbit(){
 // Perspective-correct spherical UV prevents cloud scale from staying constant at the limb.
 const radius=1.69,cx=-.35,cy=1.693,aspect=w/ww
 for(let y=0,k=0;y<h;y++)for(let x=0;x<w;x++,k+=4){
   const a=x/w,b=y/ww,X=a-cx,Y=b-cy,dist=hypot(X,Y)
   const depth=radius-dist,lat=atan2(X,-Y),sun0=exp(-3.61*(lat-.758)**2)
   const day=smooth(.073,.847,lat),litH=sun0*(.17+.83*day)
   let f0=fb(5*a+21,5*b+33,6),f1=fb(2*a-b*.84,3*b+1.28*a,6)
   let dust=exp(-13*(a+b-.32)**2)*pow(f0,1.65),halo=exp(-max(0,-depth)*35)
   let grain=randomGrain(1.67)
   let R=2.9+4.3*dust+grain,G=5.1+6.1*dust+grain,B=12.3+8*dust+grain
   if(depth>=0){
     // An oblique terminator with a blue ocean, continent silhouettes and spiral cloud bands.
     const Z=sqrt(max(0,1-(dist/radius)**2))
     const u=(lat*radius-.42)*2.88,v=Z*radius*2.88
     const uv=fb(3.45*u+59,3.45*v+41,5,.56)
     const vv=fb(1.9*u+42,1.9*v+79,6,.59)
     const terrain=fb(u+uv*.53-327,v+vv*.58-409,8,.6)
     const land=smooth(.51,.529,terrain),coast=exp(-abs(terrain-.512)*67)
     let t0=fb(3*u+31.41,3*v+61.62,7,.54)
     let dx=u-.391,dy=v-1.568,r=hypot(dx,dy)+1e-6,sw=2.16*exp(-5.2*r*r)
     let U=dx*cos(sw)-dy*sin(sw),V=dy*cos(sw)+dx*sin(sw)
     let g0=fb(1.92*U+39+t0*.66,V*3.43+71+uv*.45,7,.55)
     let g1=fb(U*8.5+3.1*g0+53,V*23+2*vv+2*t0+2*g0,6,.6)
     let g2=fb(U*45+3*g1,V*94+3*uv,5,.65)
     let cloud=smooth(.466,.746,.54*g0+.325*g1+.135*g2)
     let t=sat((.08+litH)*1.2*exp(-depth*10.5)+smooth(.59,.741,lat)*.312)
     const ocean0=3+3.8*land+6.3*coast+5.7*uv
     R=ocean0*(.33+.4*t)+2.3+land*4
     G=ocean0*(.75+.72*t)+3.1+day*4
     B=ocean0*(1.45+t)+10.5+6*day
     let skylight=(44+181*t)*(.72+.28*g2)
     R+=cloud*skylight*(.43+.38*litH)
     G+=cloud*skylight*(.57+.41*litH)
     B+=cloud*skylight*.99
     // Scattered amber city clusters and continuous coastal roads on the night side.
     // The falloff suppresses lights behind clouds or the daylight atmosphere.
     const city=fb(5.51*u+127,5.51*v+211,5,.56)
     let cluster=pow(smooth(.48,.763,city),1.68)*smooth(.42,.56,terrain)
     cluster=max(cluster,coast*.53*smooth(.39,.7,uv))
     let towns=fb(37*u,37*v,5,.56)
     let river=fb(2.7*u+46,2.7*v+99,5,.49)
     let line=exp(-148*abs(river-.527))*smooth(.46,.6,g2)
     let signal=cluster*(.044+.86*pow(max(0,towns-.44)*3.16,2.72)+.41*line)
     let lights=sat(signal*(1.47-.91*t)*(1-.66*cloud))*251*(.27+.73*rand())
     R+=lights*1.36;G+=lights*(.42+.34*uv);B+=lights*(.126+.227*uv)
     // Continuous blue edge using two optical depths and a warm sunrise in the lower right.
     const ice=pow(litH,.81)*.66+.34
     const section=exp(-depth*18),scatter=exp(-depth*78),rim=exp(-depth*225)
     const fire=exp(-202*(lat-.743)**2)
     R+=(26*section+61*scatter+149*rim)*ice+fire*exp(-depth*7.2)*178
     G+=(134*section+55*scatter+117*rim)*ice+fire*exp(-depth*7.8)*105
     B+=(174*section+39*scatter+113*rim)*ice+fire*exp(-depth*9.3)*51
     R+=grain;G+=grain;B+=grain
   }else{
     let amber=exp(-128*(lat-.736)**2)
     let k=(.232+.768*litH)
     const rim=exp(181*depth),thin=exp(443*depth),air=exp(25*depth)
     R+=k*(19*air+38*rim+142*thin)+amber*halo*62
     G+=k*(34*air+117*rim+127*thin)+amber*halo*36
     B+=k*(77*air+137*rim+110*thin)+amber*halo*10
   }
   rgb(data,k,R,G,B)
 }
 g.putImageData(pixels,0,0)
 g.save();g.scale(aspect,1);g.globalCompositeOperation='screen'
 // Local star field with a restrained diffraction core. Keep the upper right quiet.
 for(let i=0;i<1420;i++){
    let x=rand()*ww,y=rand()*hh
    let o=hypot(x/ww-cx,y/ww-cy)-radius
    if(o<.005)continue
    let q=rand()**7
    let a=(.146+.88*q)*smooth(.008,.091,o)
    let c=rand()>.9?'#ffe6c9':rand()>.47?'#a4baff':'#eff9ff'
    ellipse(x,y,.21+q*.69,.23+q*.64,c,a)
    if (q>.71)shine(x,y,.5+4*q,c,a*.29)
 }
 for(const [x,y,z] of [[687,66,1.1],[924,244,.72],[513,41,.62],[803,299,.45],[752,143,.36]]){
   shine(x,y,12*z,'#a5d5ff',.46)
   shine(x,y,2.06*z,'#ebf7ff',.68,5)
   shine(x,y,4.17*z,'#eff7ff',.61,.235)
   ellipse(x,y,z,z,'#f4faff',.89)
 }
 const gamma=.746
 const sx=ww*(cx+radius*sin(gamma)),sy=ww*(cy-radius*cos(gamma))
 shine(sx,sy,190,'#b85d37',.33)
 shine(sx,sy,65,'#ff9041',.75)
 shine(sx,sy,21,'#fff0ba',.52,2.9)
 g.restore()
}
if(id===34)sunset()
else if(id===35)orbit()
else throw new Error('unknown plate: '+id)
atlas.drawImage(im,0,1304,w,h)
return canvas.toDataURL('image/jpeg',.98).split(',')[1]
}
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try{
  const page=await browser.newPage()
  const out=path.resolve(__dirname,'画幅')
  fs.mkdirSync(out,{recursive:true})
  for(const key of [34,35]){
   if(process.argv.length>2&&!process.argv.slice(2).includes(String(key)))continue
   const data=await page.evaluate(plate,key)
   const f=path.join(out,String(key)+'.jpg')
   fs.writeFileSync(f,Buffer.from(data,'base64'))
   console.log(f,fs.statSync(f).size)
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
