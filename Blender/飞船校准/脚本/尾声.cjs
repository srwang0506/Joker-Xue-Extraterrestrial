/*
 * 五区投影图集，按 7 月鸟巢公开进度预览的明暗分布重绘。
 * BV1u3b7ehEBo P28 (00:10 / 02:17 / 04:55 / 06:30)
 * BV1kDcpecEDq P12 (00:49 / 01:56 / 04:07 / 04:45)
 * 副屏以无人物的舞台线稿和抽象点阵代替现场转播，不抄录姓名或歌词。
 * 47 使用原工程 art.mjs 按海报描绘的折线字标。无需网络。
 */
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url')
const {chromium}=require('playwright')
function paint({id,glyph}){
 const c=document.createElement('canvas');c.width=3072;c.height=2048
 const g=c.getContext('2d'),{PI,abs,hypot,floor,pow,sin,cos,min,max,exp}=Math
 let state=90313+id*13173
 const rnd=()=>((state=(Math.imul(1664525,state)+1013904223)>>>0)/4294967296)
 const clamp=x=>max(0,min(1,x)),lerp=(a,b,u)=>a+(b-a)*u,pick=a=>a[floor(rnd()*a.length)]
 function box(x,y,w,h,k,a=1){g.fillStyle=k;g.globalAlpha=a;g.fillRect(x,y,w,h)}
 function stroke(P,col,w=1,a=1,fill=false){
  g.beginPath();g.moveTo(...P[0]);for(let j=1;j<P.length;j++)g.lineTo(...P[j])
  g.globalAlpha=a
  if(fill){g.closePath();g.fillStyle=col;g.fill()}
  else{g.strokeStyle=col;g.lineWidth=w;g.stroke()}
 }
 function gradient(x,y,u,v,colors){
  const m=g.createLinearGradient(x,y,u,v)
  colors.forEach((q,i)=>m.addColorStop(i/(colors.length-1),q));return m
 }
 function point(x,y,r,k,a=1){
  g.beginPath();g.arc(x,y,r,0,2*PI);g.fillStyle=k;g.globalAlpha=a;g.fill()
 }
 function halo(x,y,d,col,a=1){
  const n=g.createRadialGradient(x,y,0,x,y,d)
  n.addColorStop(0,col);n.addColorStop(.1,col+'bb');n.addColorStop(.38,col+'42');n.addColorStop(1,col+'00')
  box(x-d,y-d,2*d,2*d,n,a)
 }
 function glint(x,y,r,k,a=1){
  halo(x,y,r*10,k,a*.73)
  stroke([[x-r*6,y],[x,y-r*.51],[x+r*6,y],[x,y+r*.51]],k,1,a*.7,true)
  stroke([[x,y-9*r],[x-r*.35,y],[x,y+9*r],[x+r*.35,y]],k,1,a*.79,true)
  point(x,y,r,ivory,a)
 }
 const ivory='#fff2d8',copper='#ff7135',gold='#ffb537'
 const basis=new Float32Array(262144).map(()=>rnd())
 function noise(x,y){
  let i=floor(x),j=floor(y),a=x-i,b=y-j
  a*=a*(3-2*a);b*=b*(3-2*b)
  const k=(i+j*512)&262143
  return lerp(lerp(basis[k],basis[(k+1)&262143],a),lerp(basis[(k+512)&262143],basis[(k+513)&262143],a),b)
 }
 function cloud(x,y,n=6){
  let k=.535,t=0
  for(let i=0;i<n;i++){
   t+=k*noise(x,y);let xx=1.799*x-.937*y+147.123
   y=.937*x+1.799*y+72.32;x=xx;k*=.47
  }
  return t
 }
 function ash(w,h,hot=false){
  const n=Math.ceil(w*.62),m=Math.ceil(h*.62),b=document.createElement('canvas');b.width=n;b.height=m
  const t=b.getContext('2d'),buf=t.createImageData(n,m),D=buf.data,seed=48*rnd()
  for(let j=0,q=0;j<m;j++)for(let i=0;i<n;i++){
   let u=i/n,v=j/m,x=(u-.48)*w/h,y=v-.51,p=1.62*x+seed,r=y*2.77+.87*x
   let A=cloud(p,r,5),B=cloud(p+23.71,r*.91+18.74,4),M=cloud(p*1.44+A*2.58,r*1.24+2.08*B,7)
   let C=cloud(p*3+4*M,r*3.37+3.2*A,6),rim=clamp(1.36-abs(2.6*(y+.31*x-.45*(A-.5))))
   let l=clamp(.76*rim+1.06*(M-.54)+.38*(C-.47)),ember=clamp(1-abs((C-.65)*12))
   let f=hot?.89:.48,gr=3.3*(rnd()-.5)
   D[q++]=9+238*pow(l,1.28)*f+21*pow(l,2.1)*ember+gr
   D[q++]=3+29*pow(l,2.5)*f+13*ember*l*l+gr
   D[q++]=10+33*pow(l,2.1)*f+gr
   D[q++]=255
  }
  t.putImageData(buf,0,0);g.globalAlpha=1;g.drawImage(b,0,0,w,h)
 }
 function flakes(w,h,count,co,gain=1){
  g.save();g.globalCompositeOperation='lighter'
  for(let j=0;j<count;j++){
   let x=w*rnd(),y=h*rnd(),r=.21+pow(rnd(),6)*2.8,a=(.12+.83*rnd())*gain
   if(j%59===0)glint(x,y,r+.75,co,a*.86)
   else if(j%17===0)halo(x,y,r*5,co,a*.7)
   else point(x,y,r,co,a)
  }
  g.restore()
 }
 function red(w,h,kind){
  ash(w,h,kind==='wing'||kind==='side')
  g.save();g.globalCompositeOperation='lighter'
  for(let j=0;j<31;j++){
   let x=w*rnd(),y=rnd()*h,dx=48+155*rnd(),dy=dx*(-.62-rnd()*.54)
   stroke([[x,y],[x+dx,y+dy]],gradient(x,y,x+dx,y+dy,['#f1172100','#ffa472','#e80e2400']),rnd()*2+.42,rnd()*.38)
  }
  if(kind==='wing'||kind==='throat'){
   for(let i=0;i<7;i++){
    let x=(i+.5)*w/7,d=w/7*.81,bright=kind==='wing'?.63:.31
    box(x-d/2,0,d,h,gradient(x-d/2,0,x+d/2,0,['#960413','#6b0110','#75111f','#aa0419']),bright)
    for(let s of [-1,1]){
     box(x+s*d*.5-1,0,2,h,'#ff5e58',.28)
     for(let a=0;a<3;a++){let y=(a+.48)*h/3
      halo(x+s*13,y,57,'#ff290f',.35);box(x+s*14-5,y-6,11,11,'#ffd2ad',.72)}
    }
   }
  }
  g.restore();flakes(w,h,w*h/1150,'#ff765b',.44)
 }
 // Alphabet of original nonverbal marks. Each glyph has a unique constellation.
 const strokes=[
  [[0,0],[6,0],[6,3],[3,3],[3,7],[7,7]],[[0,8],[0,3],[3,0],[7,0],[7,3],[3,7]],
  [[1,1],[7,1],[7,7],[3,7],[3,3],[0,3]],[[0,7],[4,7],[4,1],[7,1],[7,4],[0,4]],
  [[0,0],[4,4],[1,7],[6,7],[6,1],[3,1]],[[0,1],[7,1],[7,5],[4,8],[4,4],[0,4]],
  [[1,7],[1,1],[5,1],[5,6],[3,4],[6,4]],[[0,1],[4,1],[4,7],[7,7],[7,4],[0,4]],
  [[0,2],[0,0],[7,0],[7,4],[2,8],[2,4],[5,4]],[[0,1],[7,1],[4,4],[7,7],[1,7],[1,4]],
  [[0,8],[0,1],[5,1],[7,3],[7,6],[4,6],[4,4]],[[1,1],[7,1],[1,7],[7,7],[7,4],[1,4]]
 ]
 function mark(x,y,size,col,a){
  let P=pick(strokes).map(([u,v])=>[x+(u-3.5)*size/8,y+(v-4)*size/8])
  const [sx,sy]=P[0],edge=P[P.length-1]
  stroke(P,col,size*.24,a*.116);stroke(P,col,size*.089,a);stroke(P,ivory,size*.026,a*.71)
  for(let p of [P[0],edge])point(...p,.085*size,ivory,.81*a)
  if(rnd()>.5)box(sx+size*.25,sy-.122*size,size*.11,size*.048,col,a)
 }
 function dataRain(w,h,kind){
  const amber=id===45,close=id===47,main=kind==='centre',inside=kind==='throat'
  const lit=amber?gold:copper,red=amber?'#651804':'#621107'
  box(0,0,w,h,gradient(0,0,0,h,['#06060b','#0b060b','#0f0608',amber?'#411207':'#230505']))
  let N=inside?7:kind==='wing'?7:kind==='side'?4:9,step=w/N
  g.save();g.globalCompositeOperation='lighter'
  for(let j=0;j<N;j++){
   const base=(j+.5)*step
   let x=base+(rnd()-.5)*step*.14
   let count=8+floor(rnd()*5),height=h/count
   if(main&&j>1&&j<N-2)continue
   box(x-step*.39,0,step*.78,h,gradient(x-step*.39,0,x+step*.39,0,['#49070100',red,'#49070100']),.29)
   for(let r=0;r<7;r++){
    let X=x+(rnd()-.5)*step*.61,t=h*rnd(),d=h*(.2+rnd()*.8),w0=.68+2.1*rnd()
    box(X,t-d,w0,d,gradient(X,t-d,X,t,[lit+'00',lit+'33',lit]),.27*rnd())
    if(rnd()<.48)glint(X,t,w0,lit,.57)
   }
   let offset=-rnd()*height,hue=amber?'#ffb648':'#ff5727'
   for(let b=0;b<=count;b++){
    let y=(b+.52)*height+offset,A=.25+.68*rnd()**1.55
    if(rnd()<.16)continue
    let size=min(.44*step,height*.57)
    mark(x,y,size,hue,A);halo(x,y,size*1.55,hue,.12*A)
    for(let j=0;j<4;j++)box(x+.72*size,y-size*.34+.15*size*j,2+6*rnd(),1.1,hue,A*.83)
    if(rnd()<.4)glint(x+(rnd()-.5)*size*.93,y+.48*size,1+rnd()*2.3,lit,A)
   }
   if(!close){
    const u=base+step*.194
    for(let i=0;i<4;i++){
     let y=h*(i+.51)/4,span=(.58+rnd()*.36)*h/8
     if((j*3+i)%5===0)continue
     let a=.24+.59*rnd()**2
     box(u-1.85,y-span,3.7,2*span,gradient(0,y-span,0,y+span,[lit+'00',lit,ivory,lit,lit+'00']),a)
     for(let n of [-1,1]){halo(u,y+n*span*.54,29,lit,a*.52);point(u,y+n*span*.54,2.9,ivory,a*.89)}
    }
   }
  }
  if(!main)for(let i=0;i<4;i++)for(let j=0;j<N;j++){
   let x=(j+.5)*step,y=(i+.51)*h/4
   let color=amber?'#ffdf60':'#b1c8ff'
   for(let s of [-1,1])glint(x+s*step*.33,y,2+rnd()*2.7,color,.48+rnd()*.4)
  }
  g.restore()
  flakes(w,h,w*h/(main?1600:amber?380:701),lit,main?.36:amber?.65:.46)
 }
 function belt(w,h){
  let red=id===44,dim=id===45
  const c=red?'#ff141d':dim?'#77a0d8':'#a7dcff',white=red?'#ffad78':'#f0f8ff'
  box(0,0,w,h,gradient(0,0,0,h,red?['#7f0116','#1f020d','#4c0a12']:['#071321','#172434','#050917']))
  for(let k=0;k<2;k++){
   g.save();g.translate(k*512,0)
   const fg=red?'#c4122b':dim?'#283c58':'#799cc6'
   let path=[[7,48],[51,16],[460,16],[503,48],[503,354],[460,383],[51,383],[7,354],[7,48]]
   stroke(path,gradient(0,0,0,h,['#020611',fg,'#090c19',fg,'#0b0f14']),1,.98,true)
   stroke(path,c,3,.61)
   for(let j=0;j<7;j++){
    let y=54+j*47
    box(17,y,478,16,'#040815',.73)
    box(18,y,476,2,c,.52);box(21,y+11,455,2,white,.14)
    for(let v=0;v<27;v++)box(37+v*16.8,y+4,9.7,6.4,c,.15+.4*rnd())
   }
   for(let s of [-1,1]){
    const y=200+s*77
    stroke([[0,y],[101,y],[127,y+s*19],[301,y+s*19],[326,y],[512,y]],'#030716',23)
    stroke([[0,y],[101,y],[127,y+s*19],[301,y+s*19],[326,y],[512,y]],c,11,.93)
    stroke([[0,y],[101,y],[127,y+s*19],[301,y+s*19],[326,y],[512,y]],white,4,.98)
    for(let i=0;i<5;i++){
     let x=40+i*102,Y=200+s*155
     box(x-15,Y-6,31,13,'#070917');box(x-12,Y-3,24,6,white,.58)
    }
   }
   box(0,185,512,30,gradient(0,185,0,215,[c+'00',c,c+'00']),dim?.67:.96)
   box(0,197,512,6,white,.98)
   for(let x of [0,512]){
    box(x-18,0,36,h,'#02040d',.78)
    box(x-4,10,8,h-20,c,.86)
    for(let i=0;i<11;i++)box(x-13,26+i*34.2,26,3.1,white,.54)
   }
   for(let y of [9,h-9])box(0,y-3,512,6,c,.84)
   if(!red&&!dim)for(let x of [93,418])halo(x,200,163,c,.28)
   g.restore()
  }
 }
 function stage(w,h,night){
  // A scenic drawing on both vertical relay screens. Little amber rig lights,
  // offset line passes and bounced light along the beam edges suggest depth.
  box(0,0,w,h,gradient(0,0,0,h,['#020413','#210408','#0a060e','#18070a']))
  const heat=night?'#ff3826':'#ffa13c'
  function rim(x,y,rx,ry,start,end,co,k,alpha=1,count=0){
   let pts=[]
   for(let i=0;i<=105;i++){
    let a=lerp(start,end,i/105)
    pts.push([x+cos(a)*rx,y+sin(a)*ry])
   }
   stroke(pts,co,k,alpha)
   for(let j=0;j<count;j++){
    let a=lerp(start,end,(j+.5)/count),X=x+rx*cos(a),Y=y+ry*sin(a)
    halo(X,Y,25,co,.68);point(X,Y,k*.83,ivory,.95)
   }
  }
  const ox=.5*w,oy=.22*h
  halo(ox,oy,458,heat,.51)
  g.save();g.translate(ox,oy);g.rotate(-.148)
  for(let i=0;i<3;i++){
   let r=329-45*i,y=i*47
   rim(0,y,r,106-14*i,0,2*PI,'#510817',21)
   rim(0,y,r,106-14*i,0,2*PI,heat,4,.97,48)
   rim(0,y+14,r-3,106-14*i,0,2*PI,ivory,1,.76)
  }
  for(let j=0;j<24;j++){
   let a=2*PI*j/24,p=[cos(a)*328,sin(a)*106],b=[cos(a)*236,94+sin(a)*78]
   stroke([p,b],heat,8,.62);stroke([p,b],ivory,2,.73)
   stroke([[p[0],p[1]-404],p],heat,1.8,.29)
  }
  for(let j=0;j<16;j++){
   let a=j*PI/8,p=[cos(a)*221,97+sin(a)*67],b=[cos(a)*70,149+sin(a)*21]
   stroke([p,b],heat,11,.64);stroke([p,b],gold,2,.9)
   point(...p,4.5,ivory);if(j%4===1)glint(...b,6,heat)
  }
  rim(0,155,78,23,0,2*PI,gold,3,.9,18)
  g.restore()
  for(let s of [-1,1]){
   let edge=ox+s*80,top=590,py=793
   for(let i=0;i<9;i++){
    let x=edge+i*s*29,t=top-10*i
    for(let k=0;k<5;k++)stroke([[x+s*k*3,t],[x+s*k*3,py+4*i]],heat,2,.28+.51*rnd())
    for(let j=0;j<9;j++)point(x,t+(py+4*i-t)*j/8,1.7,ivory,.43+.53*rnd())
    stroke([[x,t-6],[ox+(rnd()-.5)*410,260+rnd()*100]],heat,.8,.39)
    glint(x,t,2+rnd()*2,gold,.88)
   }
   for(let k=0;k<4;k++)stroke([[ox+s*(65+k*6),815+k*7],[s>0?w:0,875+6*k]],heat,1.4,.7)
   stroke([[ox+s*63,815],[ox+s*247,h]],heat,18,.51)
   stroke([[ox+s*63,815],[ox+s*247,h]],gold,3,.92)
   for(let j=0;j<15;j++){let f=(j/15)**1.48;glint(ox+s*(63+184*f),815+(h-815)*f,1.1+f*4.3,heat,.94)}
   for(let j=0;j<480;j++){
    let x=rnd(),y=rnd(),r=.7+1.77*y*rnd()
    point(ox+s*(92+177*y+x*187),838+y*300,r,pick([ivory,gold,heat,heat]),.12+rnd()*.86)
   }
  }
  halo(ox,834,160,gold,.43)
  for(let i=0;i<5;i++){
   let y=797+i*5
   stroke([[ox-72,y],[ox+72,y]],i%2?ivory:heat,1.8,.79)
  }
  for(let j=0;j<24;j++){
   let x=ox+rnd()*344-172,Y=95+rnd()*191
   let X=ox+rnd()*218-109
   stroke([[x,Y],[X,797],[X+rnd()*28,797]],gradient(x,Y,X,797,[heat,heat+'00']),1,.24,true)
  }
  flakes(w,h,451,heat,.6)
 }
 function logo(x,y,scale){
  g.save();g.translate(x,y);g.scale(scale,scale)
  g.lineJoin='round';g.lineCap='round'
  for(let s of glyph){
   let p=new Path2D(s)
   for(let [k,r,a] of [['#ff6652',13,.1],['#ffb76e',6,.28],['#fff3e9',2.72,1]]){
    g.strokeStyle=k;g.lineWidth=r;g.globalAlpha=a;g.stroke(p)
   }
  }
  for(let [a,b] of [[191,58],[191,94],[251,94],[300,52],[341,95],[199,185],[199,214],[254,214],[163,248],[232,248],[199,278],[317,234],[317,300],[370,217],[414,234],[414,304],[274,374],[274,433],[333,374],[314,433],[388,429],[447,366]])point(a,b,4.23,'#ffffee')
  g.restore()
 }
 function curtain(w,h,main){
  box(0,0,w,h,gradient(0,0,0,h,['#19060d','#4c080c','#210610','#100408']))
  for(let j=0;j<38;j++){
   let X=w*rnd(),W=w*(.017+.14*rnd())
   box(X,0,W,h,gradient(X,0,X+W,0,['#38010d00','#9c2024','#38010d00']),.043+.21*rnd())
  }
  halo(w*.43,h*.43,w*.55,'#af3010',.27)
  for(let j=0;j<13;j++)stroke([[0,h*(.65+j*.019)],[w,h*(.32+j*.019)]],'#ff8054',1,.041)
  flakes(w,h,main?1200:540,'#ff8a4a',.38)
  if(main)logo(53,190,1.654)
  const start=main?996:129,end=w-(main?123:121)
  for(let i=0;i<(main?5:9);i++){
   let y=(main?295:148)+i*(main?127:111)
   let n=i%3===0?12:21
   let span=lerp(.55,.98,rnd())*(end-start),center=(start+end)/2
   for(let j=0;j<n;j++){
    let x=center+(j/n-.5)*span
    let sw=(span/n)*(.36+.46*rnd())
    let ht=(i%3===0?35:23)*(.47+.55*rnd())
    box(x,y-ht*.5,sw,ht,ivory,.78+.19*rnd())
   }
   if(i%3===0){
    let wid=span*.33
    for(let j=0;j<18;j++)point(center+(j/18-.5)*wid,y+32,1.7,ivory,.76)
   }else box(center-span*.38,y+24,span*.76,2,ivory,.32)
  }
  for(let side of [-1,1]){
   let x=side<0?47:w-47
   box(x,0,1,h,'#ff975e',.19)
   for(let j=0;j<19;j++)point(x,(j+.5)*h/19,1.6+1.68*rnd(),'#ffdfad',.33+rnd()*.65)
  }
 }
 box(0,0,c.width,c.height,'#020306')
 for(const [k,x,y,w,h] of [['centre',0,0,1536,1152],['wing',0,1152,2048,896],['side',1536,0,648,1152],['throat',2184,0,888,1152],['belt',2048,1152,1024,400]]){
  g.save();g.translate(x,y);g.beginPath();g.rect(0,0,w,h);g.clip()
  if(k==='belt')belt(w,h)
  else if(id===44)red(w,h,k)
  else if(id===47&&(k==='centre'||k==='side'))curtain(w,h,k==='centre')
  else if(k==='side')stage(w,h,id===46)
  else dataRain(w,h,k)
  g.restore()
 }
 const b=g.getImageData(0,0,c.width,c.height),a=b.data
 for(let j=0;j<a.length;j+=4){
  let d=3.1*(rnd()-.5)
  a[j]+=d;a[j+1]+=d;a[j+2]+=d
 }
 g.putImageData(b,0,0)
 return c.toDataURL('image/jpeg',.979).split(',')[1]
}
;(async()=>{
 const {glyph}=await import(pathToFileURL(path.resolve(__dirname,'../../../源码/art.mjs')).href)
 const b=await chromium.launch({executablePath:process.env.CHROME_BIN||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try{
  const p=await b.newPage(),out=path.join(__dirname,'画幅')
  fs.mkdirSync(out,{recursive:true})
  for(let id of [44,45,46,47]){
   if(process.argv[2]&&!process.argv.slice(2).includes(String(id)))continue
   let jpg=Buffer.from(await p.evaluate(paint,{id,glyph}),'base64')
   fs.writeFileSync(path.join(out,id+'.jpg'),jpg)
   console.log(id,jpg.length)
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
