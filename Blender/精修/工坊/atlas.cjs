// Draw the four LED aspect ratios from scratch. Textures are precomputed, then packed in the blend.
const {chromium}=require('playwright'),fs=require('fs')
async function draw(i){
 const c=document.createElement('canvas');c.width=3072;c.height=2048
 const g=c.getContext('2d');g.fillStyle='#000104';g.fillRect(0,0,c.width,c.height)
 let seed=32+i*507
 const r=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296),T=Math.PI*2,{sin,cos,pow}=Math
 const palette=['','86bfff d7edff 3d41eb','9f93ce e6edff 57449a','3587fe b9ecff 3923bf','e51e0b ff9e73 830412','93bbde daedff 9487c0','fe9851 ffe997 ff2958','4298ba adf9ff 0d4885','2fecca e9fff1 1431bf','f7570f ffd0a4 b70714','7061ff c5fcff 06a2f9','ed5186 ffa671 8d40cc','b64061 d6dbff 381c86','ed224d ffc9a5 940739','f29246 fff5dc 7b2225','9b48d5 b6e3ff 1c4bc6','76aeff e6f5ff 635bcf','ed3548 fff4df 891826'][i]
 const [A,B,C]=palette.split(' ').map(v=>'#'+v)
 const wh='#f8ffff'
 function dot(x,y,r,k,a=1){g.globalAlpha=a;g.beginPath();g.arc(x,y,r,0,T);g.fillStyle=k;g.fill()}
 function line(P,k,w=1,a=1,fill=false){
  g.beginPath();g.moveTo(...P[0]);for(let p of P.slice(1))g.lineTo(...p)
  g.globalAlpha=a;g.strokeStyle=k;g.lineWidth=w;if(fill){g.closePath();g.fillStyle=k;g.fill()}else g.stroke()
 }
 function flare(x,y,r,k,a){
  let m=g.createRadialGradient(x,y,0,x,y,r);m.addColorStop(0,k);m.addColorStop(.128,k+'7e');m.addColorStop(.41,k+'29');m.addColorStop(1,k+'00')
  g.fillStyle=m;g.globalAlpha=a;g.fillRect(x-r,y-r,2*r,2*r)
 }
 function circle(x,y,r,k,w,a=1,start=0,end=T){
  g.beginPath();g.arc(x,y,r,start,end);g.lineWidth=w;g.strokeStyle=k;g.globalAlpha=a;g.stroke()
 }
 function glint(x,y,s,k){
  flare(x,y,s*5,k,.8);dot(x,y,s*.43,wh,.97)
  for(let a of [0,Math.PI/2]){let u=cos(a)*s,v=sin(a)*s;line([[x-u*4,y-v*4],[x+v*.15,y-u*.15],[x+u*4,y+v*4],[x-v*.15,y+u*.15]],k,.2,.69,true)}
 }
 function crystal(x,y,h,s,angle=0){
  g.save();g.translate(x,y);g.rotate(angle)
  let up=[0,-h],l=[-s,-h+s*1.7],f=[s*.32,-h+s*2.55],b=[s,-h+s*1.32]
  let D0=[-.76*s,0],D1=[s*.4,0],D2=[s*.71,0]
  let grad=g.createLinearGradient(-s,0,s,0)
  for(let [a,k] of [[0,A],[.27,C],[.49,B],[.66,A],[.85,C],[1,wh]])grad.addColorStop(a,k)
  line([D0,l,up,b,D2],grad,1,.58,true);line([l,up,f],wh,1,.93,true);line([up,b,f],B,1,.67,true)
  for(let p of [[D0,l,up,b,D2],[l,f,b],[f,D1],[l,D1,b]])line(p,B,Math.max(1,s*.039),.85)
  if(r()<.51)glint(...up,s*.21,wh)
  g.restore()
 }
 function rose(x,y,s){
  g.save();g.translate(x,y);g.rotate(r()*T)
  for(let j=35;j>=0;j--){
   g.rotate(2.4);let R=s*(.13+.87*j/35)
   g.beginPath();g.moveTo(-R*.61,0);g.bezierCurveTo(-R,-.75*R,-R*.083,-R*1.24,.58*-R*-1,-R*.75);g.bezierCurveTo(.98*R,-R*.56,.5*R,.47*R,-R*.61,0)
   let grad=g.createRadialGradient(0,0,.11*R,0,0,R);grad.addColorStop(0,'#160416');grad.addColorStop(.63,'#670623');grad.addColorStop(.903,j%3?'#d41c48':'#f35673');grad.addColorStop(1,'#ffb994')
   g.fillStyle=grad;g.globalAlpha=.92;g.fill();g.strokeStyle='#ff8f82';g.globalAlpha=.75;g.lineWidth=1;g.stroke()
  }g.restore()
 }
 for(let [id,x0,y0,w,h] of [[0,0,0,1536,1152],[1,0,1152,2048,896],[2,1536,0,648,1152],[3,2048,1152,1024,400]]){
  g.save();g.translate(x0,y0);g.beginPath();g.rect(0,0,w,h);g.clip()
  g.globalCompositeOperation='lighter'
  let wing=id===1,ring=id===3,X=w*.5,Y=h*.5,scale=ring?.46:1
  flare(X,h*.83,h*1.2,A,.115)
  for(let j=0;j<w*h/430;j++){
   let x=w*r(),y=h*r(),d=r()**14
   dot(x,y,.28+d*1.47,j%4?B:A,.17+.66*r());if(r()<.009)glint(x,y,1+r()*3,A)
  }
  if([1,2,8,12,17].includes(i)||ring&&![6,13,4,9,14,10].includes(i)){
   let N=ring?2:wing?7:1
   for(let j=0;j<N;j++){
    let x=w*(j+.5)/N,y=h*(wing?.39+.21*r():.5),s=Math.min(h*.48,w/N*.47)
    g.save();g.translate(x,y)
    let n=i===17?12:i===2?8:48
    for(let k=0;k<19;k++){
     let d=s*(.1+k*.069)
     if(k%4===0)circle(0,0,d,B,1.54,.79)
     g.rotate(i===2?.0:r()*.12)
     for(let f=0;f<n;f++){
      let z=Math.tan(Math.PI/n)*d
      g.rotate(T/n)
      if(r()<.77)line([[d,-z*.93],[d,z*.93]],(k+f)%4?A:B,k%6===0?4:1,.24+r()*.65)
      if(r()<.36)line([[d,z],[d+s*.13,z*(1+.13*s/d)]],B,1,.71)
     }
    }
    for(let j=0;j<176;j++){g.rotate(r()*T);let v=s*(.16+r()*1.17);line([[v,0],[v*(1+r()*.31),0]],j%3?A:B,r()*2,r()*.85)}
    flare(0,0,s*.86,B,.42);glint(0,0,s*.044,B);g.restore()
   }
   if(wing||i===12||i===8)for(let j=0;j<58;j++){
    let x=j*w/57,y=r()*h*.4
    line([[x,y],[x,h-y]],j%4?A:B,j%7?1:6,j%3?.36:.86);glint(x,y,r()*4,B)
   }
  }else if(i===6||i===13){
   if(ring){
    for(let j=0;j<2;j++){
     g.save();g.translate(256+j*512,200)
     for(let k=0;k<4;k++){
      let w=238-k*8,h=175-k*8
      line([[-w,-h],[w,-h],[w,h],[-w,h],[-w,-h]],k%2?A:B,k===1?4:1,.76)
     }
     for(let d of [-1,1]){
      for(let n=0;n<19;n++){dot((n-9)*22,140*d,4,B);flare((n-9)*22,140*d,17,A,.74)}
      for(let n=0;n<11;n++)dot(205*d,(n-5)*22,4,B)
     }
     g.globalCompositeOperation='source-over';dot(0,0,119,'#080111');for(let k=0;k<24;k++){g.rotate(T/24);line([[0,0],[115,-15],[119,0],[115,15]],k%2?'#fc345a':'#19a9e6',1,.74,true)}
     for(let k=0;k<5;k++){let rx=185-k*26,ry=121-k*17;line([[-rx,0],[0,ry],[rx,0],[0,-ry],[-rx,0]],k%2?wh:B,3,.95)}
     dot(0,0,43,'#47091f');line([[-42,0],[0,-40],[42,0],[0,40],[-42,0]],'#ffdf78',7);glint(0,0,7,wh);g.restore()
    }
   }else{
    for(let j=0;j<(wing?14:9);j++){
     let x=(j+.5)*w/(wing?14:9),y=(wing?.25+r()*.64:r()*.53)*h
     for(let k of [-21,0,21])line([[x+k,0],[x+k,h]],B,1+k===1?3:1,.25)
     for(let yy=0;yy<y;yy+=17)dot(x,yy,r()*2.7+.9,B,.77)
     glint(x,y,7,B)
    }
    g.globalCompositeOperation='source-over'
    for(let j=0;j<(wing?104:65);j++){
     let x=r()*w,u=Math.abs(x-X)/X, y=h*(1-r()**2*(wing?.29+.19*sin(x*.005)**2:.34+.76*u*u))
     if(i===6&&r()<.44){g.save();g.translate(x,y);g.rotate(r()*T);let tint=r()>.5?'#2ec197':'#248896',d=13+r()*17,l=45+r()*40
       const q=g.createLinearGradient(-d,0,d,0);q.addColorStop(0,'#050e24');q.addColorStop(.45,tint);q.addColorStop(.52,'#133141');q.addColorStop(1,'#246772')
       g.beginPath();g.moveTo(0,-l);g.bezierCurveTo(d,-l*.73,1.7*d,.24*l,0,l);g.bezierCurveTo(-1.59*d,.23*l,-.98*d,-l*.42,0,-l);g.fillStyle=q;g.globalAlpha=.91;g.fill()
       line([[0,-l],[0,l]],'#adffe5',1,.68)
       for(let n=-2;n<=3;n++)for(let e of [-1,1]){let a=.195*l*n;line([[0,a],[e*d*.62,a-l*.16]],'#8af7cd',.86,.72)}
       g.restore()}
     else rose(x,y,14+r()**2*99)
    }
    g.globalCompositeOperation='lighter'
    for(let j=0;j<200;j++){let x=w*r(),y=h*(1-r()**2);flare(x,y,r()*41+8,r()>.5?A:'#ff2897',.35+r()*.49)}
   }
  }else if(i===10||wing&&[2,3].includes(i)){
   let N=wing?43:26
   for(let j=0;j<N;j++){
    let x=w*r()
    crystal(x,h*1.06,h*(.17+r()*.67),9+r()*31,(r()-.5)*.32)
   }
   if(id===0)for(let k=-6;k<=6;k++)crystal(X,h,h*(.81-Math.abs(k)*.071),29,k*.132)
  }else if([4,9].includes(i)){
   for(let j=0;j<70;j++) {
    g.save();g.translate(X,Y);g.rotate(r()*T);let x=h*(.19+r()*.37),a=h*.079,b=h*r()*.14
    line([[x,-a],[x+b,a],[x+1.37*b,-a*.54]],j%2?A:C,r()*3,.21+r()*.32,j%5===0);g.restore()
   }
   for(let k=0;k<(ring?2:wing?7:1);k++){
    let x=ring?256+k*512:wing?(k+.5)*w/7:X,y=wing?h*(.27+.45*r()):Y,s=ring?132:wing?113:Math.min(X,Y)*.73
    for(let j=0;j<53;j++){
     let a=r()*T,rr=s*(.67+r()*.42)
     circle(x,y,rr,j%5?A:B,j%7?1.44:7,r()*.81,a,a+r()*2)
    }
    for(let j=0;j<17;j++){let a=T*j/17;line([[x+s*.11*cos(a),y+s*.11*sin(a)],[x+s*.89*cos(a+.1),y+s*.89*sin(a+.1)]],B,1,.7)}
    flare(x,y,s*.79,A,.89);glint(x,y,s*.092,wh)
   }
   for(let j=0;j<(wing?42:20);j++){
    let x=(j+.5)*w/(wing?42:20);line([[x,0],[x,h]],A,j%6?1.4:6,.49)
    for(let y=0;y<h;y+=11)if(r()<.65)line([[x-4,y],[x+2,y]],B,1,.54)
   }
  }else if(i===14||i===3){
   let y=i===14?Y:h*1.06,rad=i===14?h*.316:h*.75
   if(ring){rad=132;y=200}
   flare(X,y,rad*1.6,A,.91);circle(X,y,rad,B,9)
   for(let j=0;j<430;j++){let a=r()*T
    circle(X,y,rad+r()**4*rad*.12,j%4?A:B,r()*4,r()*.29,a,a+r()*.75)
   }
   g.globalCompositeOperation='source-over';dot(X,y,rad,'#020309')
   if(i===3){
    g.save();g.beginPath();g.arc(X,y,rad,0,T);g.clip();g.globalCompositeOperation='lighter'
    flare(X,y-rad,rad*.98,A,.97)
    for(let q=0;q<1275;q++){let x=w*r(),v=h*r(),a=r()
     for(let k=0;k<45;k++){dot(x,v,1+r()**3*9,q%4?B:C,r()*.26);x+=r()*3.7;v+=sin(a*7+x*.041)+r()*5-2.5}
    }g.restore()
   }
   g.globalCompositeOperation='lighter';glint(X,y-rad,13,wh);flare(X,y-rad,155,B)
  }else if(i===5||i===7||i===15||i===16){
   for(let k=0;k<290;k++){
    let a=r(),v=h*(.28+.68*a),f=sin(k*.041)
    let p=[]
    for(let x=0;x<w;x+=6){
     let y=i===7?v+6*sin(x*.037+k*.23)+r()*7:h*(.66+.185*sin(.0036*x+f*.52)+f*.116+.045*sin(x*.011+f))
     p.push([x,y])
    }
    line(p,k%11?A:B,r()*2,r()*(i===7?.49:.218))
   }
   if(i===15)for(let j=0;j<317;j++)flare(r()*w,r()*h,28+r()*218,j%2?A:C,r()*.149)
   if(i===16)for(let j=0;j<(wing?6:1);j++){
    g.save();g.translate(wing?(j+.5)*w/6:X,wing?(r()*.5+.21)*h:.33*h);g.scale(wing?.54:1,wing?.54:1)
    line([[-226,-57],[210,-172],[95,92],[9,15],[210,-172],[-77,-6],[-226,-57]],wh,4)
    line([[-77,-6],[-72,119],[9,15]],B,4);g.restore()
   }
   if(i===5)for(let j=0;j<1189;j++){
    let x=r()*w,y=r()*h,s=1+r()**8*41;flare(x,y,s,B,.56+r()*.42)
    if(r()<.061)glint(x,y,s*.123,wh)
   }
  }else{
   for(let j=0;j<96;j++){
    let x=w*r(),y=h*(.22+r()*.68),d=6+r()*23
    for(let v=y;v<h;v+=11)for(let k=0;k<d;k+=6)if(r()<.53){g.globalAlpha=r();g.fillStyle=j%3?A:B;g.fillRect(x+k,v,3,6)}
    line([[x,y],[x+d,y],[x+d,h]],C,2);glint(x,y,4,A)
   }
  }
  g.restore()
 }
 return c.toDataURL('image/jpeg',.975).split(',')[1]
}
;(async()=>{
fs.mkdirSync('图形',{recursive:true})
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
try{const pg=await browser.newPage()
for(let i=1;i<=17;i++){if(process.argv.includes('rose')&&i!==6&&i!==13)continue;const buf=await pg.evaluate(draw,i);fs.writeFileSync('图形/'+i+'.jpg',Buffer.from(buf,'base64'));console.log(i,buf.length)}}finally{await browser.close()}
})()

