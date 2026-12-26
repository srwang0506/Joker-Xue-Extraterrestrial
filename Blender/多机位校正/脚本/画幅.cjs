// Native screen plates. Each panel is painted in its physical format. No film frames sampled.
const {chromium}=require('playwright'), fs=require('fs')
function plate(id){
const c=document.createElement('canvas'),g=c.getContext('2d'),T=2*Math.PI,{cos,sin,abs,floor,pow,hypot}=Math
c.width=3072;c.height=2048
let state=id*1177427+9989,R=()=>((state=(Math.imul(1664525,state)+1013904223)>>>0)/4294967296)
function rect(x,y,w,h,col,a=1){g.globalAlpha=a;g.fillStyle=col;g.fillRect(x,y,w,h)}
function path(pts,col,a=1,l=0){g.beginPath();for(const p of pts)g.lineTo(...p);g.globalAlpha=a;if(l){g.strokeStyle=col;g.lineWidth=l;g.stroke()}else{g.closePath();g.fillStyle=col;g.fill()}}
function spot(x,y,r,col,a=1){g.globalAlpha=a;g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,T);g.fill()}
function grad(x,y,u,v,arr){let n=g.createLinearGradient(x,y,u,v);arr.forEach((q,k)=>n.addColorStop(k/(arr.length-1),q));return n}
function bloom(x,y,r,col,a=1){let q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,col);q.addColorStop(.22,col+'80');q.addColorStop(1,col+'00');rect(x-r,y-r,r*2,r*2,q,a)}
rect(0,0,3072,2048,'#070910')
const table=new Float32Array(1024*1024).map(()=>R())
function noise(x,y){let i=floor(x),j=floor(y),a=x-i,b=y-j; a=a*a*(3-2*a);b=b*b*(3-2*b);let p=(i+j*1024)&1048575;return (table[p]*(1-a)+table[(p+1)&1048575]*a)*(1-b)+(table[(p+1024)&1048575]*(1-a)+table[(p+1025)&1048575]*a)*b}
function fract(x,y){
 let z=0,v=.515;for(let i=0;i<8;i++){z+=noise(x,y)*v;let q=x;x=1.865*x+.92*y;y=-.92*q+1.865*y+9;v*=.515}return z}
const mix=(x,y,a)=>x+(y-x)*a,sat=x=>Math.min(1,Math.max(0,x))
function sky(w,h,cloud){
 let buf=g.createImageData(w,h),a=buf.data
 for(let j=0,k=0;j<h;j++)for(let i=0;i<w;i++,k+=4){
 let u=i/w,v=j/h,t=v-(cloud?.56:.49),z=abs(t),x=(u-.49)*w/h,y=1/(.33+z),A=x*y*1.36+8,B=y*2.15+9
 let f=fract(A,B),fog=sat((.27-z)*4),r=hypot(x*.72,t),rim=fract(A+f*.88,B+f*.6+.022),
 d=sat((f-.41)*3.7),lit=sat((rim-f)*2.2+.64),a1=sat((1-r)*.82+fog*.41),grain=R()*5
 let cols=cloud?[[3,9,22],[50,39,50],[233,155,112],[255,238,204]]:[[70,19,42],[183,52,42],[253,127,53],[255,219,148]]
 let b=cloud? sat((d*(.42+.53*lit)+.18*a1)*1.05):sat(.12+.52*a1+.53*(lit-.53)+d*.18-(t>0?.14:0))
 let n=b*2.999,l=floor(n);for(let z=0;z<3;z++)a[k+z]=mix(cols[l][z],cols[l+1][z],n-l)+grain;a[k+3]=255}
 let temp=document.createElement('canvas');temp.width=w;temp.height=h;temp.getContext('2d').putImageData(buf,0,0);g.globalAlpha=1;g.drawImage(temp,0,0)
 if(!cloud){
 bloom(w*.61,h*.47,w*.4,'#ff9032',.57)
 for(let j=0;j<6;j++){
 let X=w*(.35+R()*.21),Y=h*(.465+R()*.04),r=h*(.015+R()*.072)
 for(let t=0;t<34;t++){let dx=(R()-.5)*r*2,H=R()*R()*r*(1-abs(dx/r));rect(X+dx,Y-H,r*.072,H+r*.1,'#371520',.38)}
 path([[X-r,Y],[X+r,Y],[X+.26*r,Y+r*.41],[X-.46*r,Y+.25*r]],'#602629',.62)}
 for(let j=0;j<2400;j++){let x=R()*w,y=R()*h;spot(x,y,R()*1.7,'#ffd488',R()*.66)}
 }
}
function shard(x,y,d,t,colors){
 g.save();g.translate(x,y);g.rotate(t)
 let L=d*(.68+R()),c=colors[floor(R()*colors.length)],q=[[-L*.57,0],[-L*.25,-d*.14],[L*.65,-d*.048],[L*.28,d*.196]]
 path(q,grad(-.6*L,0,L*.62,d*.1,['#101425',c,'#192e5e','#97e0ff']),.96)
 path([q[1],q[2],[-.08*d,.046*d]],'#fff4fb',R()*.9)
 path([q[0],q[3],[0,0]],'#080d1c',.75)
 path([q[0],q[1],q[2]],c,.91,d*.009+1)
 g.restore()
}
let blue=['#a0bbff','#5278ed','#8fe9fe','#eef5fe','#7766ec','#4183c8'],prism=[...blue,'#fe696f','#ffb99d','#df62ec','#ffeff7']
function mirror(w,h){
 let x=w*.5,y=h*.48
 bloom(x,y,h*.68,'#3655a8',.53)
 for(let j=0;j<82;j++){
 let a=R()*T,r=h*(.06+R()*.7)
 shard(x+cos(a)*r*1.2,y+sin(a)*r,h*(.04+R()**2*.36),a+R()*.86-.38,id==6?prism:blue)}
 for(let k=0;k<4;k++){g.save();g.translate(x,y);g.scale(k%2?-1:1,k>1?-1:1)
 for(let j=0;j<3;j++){
 let d=h*(.185+j*.115),lx=.96*d,ly=.54*d
 path([[0,ly],[lx*.93,d*.066],[lx*.35,d*.56],[0,ly]],grad(0,0,lx,ly,['#1f315a','#cdeaff','#fbfbff','#6573ab']),.86)
 path([[0,ly],[lx*.22,d*.35],[lx*.85,d*.15]],'#273466',.9)}
 g.restore()}
}
function flow(w,h){
 bloom(0,h*.51,w*.66,'#153480',.55)
 for(let j=0;j<(id==6?73:33);j++){
 const band=id==6?['#14cbff','#5464ef','#3fb4ec','#e83892','#c58cff','#9ac2ff','#e3f2f7']:['#b7dcfa','#4d87da','#b1b7d1','#598db6']
 let a=(R()-.5)*(id==6?1.1:.78),len=w*(.2+R()*1.7),from=w*(R()*.9-.3),Y=h*.47+a*(from+w*.35),color=band[Math.floor(R()*band.length)],thick=(R()**2*.052+.003)*h
 path([[from,Y],[from+len,Y+a*len],[from+len,Y+a*len+thick],[from,Y+thick*.25]],grad(from,Y,from+len,Y+a*len,[color+'00',color,color+'88',color+'00']),R()*.36+(id==6?.23:.09))
}
for(let k=0;k<195;k++){
 let a=(R()-.5)*1.84,u=R()**1.36*w,X=u+w*.44,Y=h*.5+a*X,d=R()**4*h*.061+1,L=R()**1.6*w*1.4,cc=(id==6?prism:blue)[floor(R()*(id==6?prism:blue).length)]
 let gr=grad(u,Y,u+L,Y+a*L,[cc+'00',cc,cc+'00'])
 path([[u,Y],[u+L,Y+a*L],[u+L,Y+a*L+d],[u,Y+d*.41]],gr,.085+R()**3*.74)
 if(k%7==0)shard(u,Y,h*.045+R()**3*h*.42,Math.atan(a),id==6?prism:blue)}
 for(let j=0;j<480;j++)spot(R()*w,R()*h,R()*2.4,'#f8fbff',R())
}
function cloudscape(w,h,kind){
 let centre=kind=='centre',portrait=kind=='portrait'
 rect(0,0,w,h,grad(0,0,0,h,['#030717','#090c1a','#111327','#070714']))
 if(portrait){
  bloom(w*.32,h*.32,h*.64,'#083b9a',.87)
  for(let i=0;i<22;i++){
   let X=R()*w,Y=R()*h*.28+ramp(i)*24
   function ramp(i){return i%4}
   let a=30+R()*90
   path([[X,Y],[X-8,Y],[X+240-a,h],[X+240+a,h]],grad(X,Y,X,h,['#5183c5','#080e1a']),.07)
   spot(X,Y,R()*4,'#91dafa',.65);bloom(X,Y,40,'#5f98ff',.68)
  }
  for(let i=0;i<830;i++)spot(R()*w,h*(.84+R()*.16),R()*3,'#67a7fc',R()**1.8)
  return
 }
 let img=g.createImageData(w,h),d=img.data,seed=centre?0:kind=='wing'?95:191
 let balls=[]
 for(let j=0;j<16;j++){let x=R(),y=.69+.135*R(),r=.045+R()**2*.23;balls.push([x,y,r])}
 for(let j=0,k=0;j<h;j++)for(let i=0;i<w;i++,k+=4){
  let u=i/w,v=j/h,X=u*3.5+seed,Y=v*3.5,n=fract(X,Y),fine=fract(X*3,Y*3),Z=-1
  for(const [x,y,r] of balls)Z=Math.max(Z,r-Math.sqrt(((u-x)*1.16)**2+(v-y)**2))
  let t=v-(.64-.16*u)-.09*Math.sin(7*u+seed)
  let alt=fract(X+.12,Y-.045),op=sat((Z+(n-.46)*.33+.08*(fine-.5)) *21),shade=sat(.1+1.28*(n-.27)+(n-alt)*2.44+fine*.23-.86*sat((v-.64)/.3))
  let tuft=sat((fine+.23*n-.819)*9)*sat(1.22-Math.abs((t+.18)*4.4))
  let li=sat(op*(.14+shade*.92)+tuft*.41+R()*.029)
  let mist=sat(.82-abs(t)*2.8),a=sat(v*9)*sat((1-v)*4.6),br=li*a
  d[k++]=9+mist*14+br**1.09*216
  d[k++]=9+mist*10+br**1.56*160
  d[k++]=22+mist*10+br**1.37*116
  d[k++]=255;k-=4
 }
 let temp=document.createElement('canvas');temp.width=w;temp.height=h;temp.getContext('2d').putImageData(img,0,0)
 g.globalAlpha=1;g.drawImage(temp,0,0)
 for(let j=0;j<260;j++)spot(R()*w,R()*h*.52,R()*1.43,'#aed5ff',R()*.68)
}

function carousel(w,h){
 rect(0,0,w,h,grad(0,0,0,h,['#040415','#060615','#2b0f22']))
 for(let k=0;k<180;k++){let x=R()*w,y=R()*h;spot(x,y,R()*2,'#ffb470',R())}
 for(let j=0;j<7;j++){
 let x=(j+.5)*w/7,stop=(.12+R()*.75)*h
 let co=['#ffa15d','#ff676a','#f5cc68','#44bebb','#6eb5ff','#e5376c','#ffce85'][j]
 rect(x-1,0,2,stop,co,.8);rect(x-3,stop*.51,5,stop*.26,co,.63)
 for(let k=0;k<=8;k++)spot(x,stop*k/8,k===8?10:2,'#fff3bf')
 bloom(x,stop,36,co,.8)
 }
}
function belt(w,h){
 rect(0,0,w,h,'#03050b')
 if(id==8){
 rect(0,0,w,h,grad(0,0,0,h,['#6a2312','#190810','#66151a','#120615','#6b1709']))
 for(let x of [256,768]){
 for(let i=0;i<96;i++){let a=i*T/96;spot(x+cos(a)*237,h/2+sin(a)*166,i%2?2.1:4,'#ffd48b')}
 if(x===768){
 for(let d of [-1,1])for(let a of [-1,1])for(let j=0;j<36;j++){
 const t=j/36*T*1.44,r=1-j/36
 spot(x+(126+Math.sin(t)*62*r)*d,200+(73+Math.cos(t)*67*r)*a,4.5*r+1,'#ff9c42',.94)
 }
 for(let j=0;j<4;j++){let u=56+j*19,v=38+j*11;path([[x-u,200],[x,200-v],[x+u,200],[x,200+v],[x-u,200]],j%2?'#ff9a35':'#c86818',.92,3)}
 bloom(x,200,110,'#ff5315',.52);spot(x,200,12,'#ffd681');continue
}
for(let j=0;j<5;j++){let r=1-j*.113
 path([[x-208*r,200],[x-52*r,90],[x,33],[x+52*r,90],[x+208*r,200],[x+52*r,310],[x,367],[x-52*r,310],[x-208*r,200]],j%2?'#ef7934':'#ffd384',.88,3)}
 for(let i=0;i<24;i++){let a=i*T/24;g.save();g.translate(x,200);g.rotate(a);path([[0,0],[18,49],[0,110],[-18,49]],grad(0,0,0,110,['#80292e','#fffcc2','#f77244']));g.restore()}
 spot(x,200,42,'#fff7b7');bloom(x,200,160,'#ff9a3e',.68)
 }
 for(let i=0;i<36;i++)for(let y of [11,h-11])spot(14+i*28.5,y,5,'#fff6ad')
 }else if([2,3,4,5,6,9,11,13].includes(id)){
 let color=id==2||id==11?'#ff5447':id==5?'#40d5ff':id==6?'#ffa5e8':'#c3b9ff'
 rect(0,0,w,h,grad(0,0,0,h,['#131623','#070b15','#090c12','#16192b']))
 for(let x of [0,512,1024]){
 rect(x-30,0,60,h,grad(x-30,0,x+30,0,[color+'00',color,color+'00']),.66)
 rect(x-7,0,14,h,'#fbfbff')}
 for(let y of [11,h-11])rect(0,y-4,w,9,color,.65)
 }else{
 rect(0,0,w,h,grad(0,0,0,h,['#141923','#080c15','#151a21']))
 }
}
for(let [k,x,y,W,H] of [['centre',0,0,1536,1152],['wing',0,1152,2048,896],['portrait',1536,0,648,1152],['throat',2184,0,888,1152],['band',2048,1152,1024,400]]){
g.save();g.translate(x,y);g.beginPath();g.rect(0,0,W,H);g.clip()
let w=W,h=H,main=k=='centre',wing=k=='wing',side=k=='portrait',back=k=='throat'
rect(0,0,w,h,'#05070c')
if(id==11){
 if(k=='band'){
  rect(0,0,w,h,grad(0,0,0,h,['#061721','#475972','#e3f1fe','#23314b','#152132']))
  for(let j=0;j<19;j++)rect(0,j*h/19,w,3,'#dbe1ff',.53)
  for(let j=0;j<6;j++){rect(0,150+j*16,w,3,'#fceccf',.95)}
 }else if(main){
  rect(0,0,w,h,'#020409')
  for(let k=0;k<4;k++){for(let s of [-1,1]){
   let x=w*(.5+s*.23),y=h*(.52+.087*k)
   for(let j=0;j<7;j++)rect(x-33+j*10,y-20,4,39,'#efedef',.55)}}
  for(let j=0;j<100;j++)spot(R()*w,R()*h,R()*1.55,'#fee5da',.77)
 }else{
 for(let k=0;k<7;k++)for(let i=0;i<4;i++){
 let x=(k+.5)*w/7,y=h*(.197+i*.22),r=R()**.5
 rect(x-2,0,4,h,'#821716',.17);rect(x-8,y-26,18,65,'#ffedd9',.32+.68*r)
 bloom(x,y,67,'#ff683d',.72*r)
 for(let j=0;j<17;j++)rect(x+18,y+j*5,3,2,'#f98764')}
 }}
else if(k=='band')belt(w,h)
else if(id<3){
 if(wing){
 let z=H*.17;g.save();g.beginPath();g.rect(0,z,w,H-2*z);g.clip();g.translate(0,z);h=Math.round(H-2*z)
 if(id==0){
 rect(0,0,w,h,grad(0,0,w,h,['#0c151a','#205776','#153553','#07131d']))
 for(let j=0;j<350;j++){let X=R()*w,Y=R()*h;rect(X,Y,10+R()*80,.5+R()*4,'#7afcf8',R()*.63)}
 bloom(w*.6,h*.42,h*.42,'#5cf8ea',.51)
 }else sky(w,h,false)
 g.restore()
 for(let y of [z,H-z])rect(0,y,w,2,'#ffe5cb',.42)
 }
}else if(id==3||id==6){if(main)mirror(w,h);else if(side){bloom(w*.5,h*.48,h*.69,'#396dc6',.82);for(let j=0;j<31;j++)shard(R()*w,R()*h,15+R()**3*285,-.72,blue)}else flow(w,h)}
else if(id==4){bloom(w/2,h*.7,h*.65,'#1e3a69',.4);for(let j=0;j<258;j++){let X=R()*w,Y=R()*h;spot(X,Y,2*R(),'#bedcff',R());if(!(j%5))shard(X,Y,6+R()**5*h*.153,R()*T,blue)}}
else if(id==5){if(side){bloom(w*.53,h*.27,h*.61,'#114b89',.58)}else if(!main)for(let i=0;i<7;i++)for(let j=0;j<4;j++){
 let x=(i+.5)*w/7,y=(j+.5)*h/4
 bloom(x,y,65,'#9996ff',.55);rect(x-5,y-17,10,34,'#edeaff');rect(x-12,y-2,24,4,'#c4c3ff')}}
else if(id==7)cloudscape(w,h,k)
else if(id==8)carousel(w,h)
else if(id==9||id==11){
 let col=id==11?'#ffd792':'#ff90ca'
 for(let j=0;j<7;j++){let x=(j+.5)*w/7;rect(x-w/16,0,w/8,h,grad(0,0,0,h,['#090508',col,'#6e3441','#100b17']),.27)
 for(let a of [-1,1]){rect(x+a*w/17-2,0,5,h,col);rect(x+a*w/20,0,2,h,'#fff2e1');for(let u=0;u<34;u++)spot(x+a*w/19,u*h/33,3,'#fffbf4')}
 for(let k=0;k<8;k++)bloom(x,h*k/7,26,col,.75)}
}else if(id==10){
 for(let i=0;i<520;i++)spot(R()*w,R()*h,R()*2.2,'#b1daff',R())
 for(let i=0;i<44;i++){let x=R()*w,y=R()*h,r=R()**3*h*.145+3
 let z=g.createRadialGradient(x,y,.1,x,y,r);z.addColorStop(0,'#051327');z.addColorStop(.8,'#042a67');z.addColorStop(.96,'#2aaaff');z.addColorStop(1,'#aab5ff')
 spot(x,y,r,z,R()*.6+.4);bloom(x-r*.72,y-r*.55,r*.31,'#acd5ff',.9)}
}else if(id==13){
 rect(0,0,w,h,grad(0,0,0,h,['#221326','#998073','#eae5da','#150f1b']))
 for(let j=0;j<9;j++){let X=R()*w;for(let t=0;t<30;t++){let x=X+R()*80,y=R()*h;path([[X,h],[x,y],[x+5,y],[X+20,h]],'#1c1524',.5)}}
}
g.restore()}
return c.toDataURL('image/jpeg',.963).split(',')[1]
}
;(async()=>{process.chdir(__dirname);fs.mkdirSync('画幅',{recursive:true})
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
try{const p=await b.newPage()
for(let i=0;i<=13;i++){if(process.argv[2]&&!process.argv.slice(2).includes(''+i))continue;fs.writeFileSync('画幅/'+i+'.jpg',Buffer.from(await p.evaluate(plate,i),'base64'));console.log(i)}}finally{await b.close()}})()

