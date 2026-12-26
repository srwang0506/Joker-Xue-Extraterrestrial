// 巡演海报「天外来物」描线。坐标为海口返场图 (280,1140) 局部 520 × 480。
export const glyph=[
'M135 42H246 M126 94H251L191 58V109L126 173 M207 122L261 173',
'M300 21V83H263L300 21 M300 52H341V95L299 140V95H362 M370 22V183 M379 96H411L435 120H402Z',
'M135 214H254L199 185V333 M163 227V248L147 264H180L163 248 M232 227V248L216 264H249L232 248 M186 278H213L151 342H122Z M226 295L285 353',
'M277 244V207L330 244Z M317 189V336L282 300H339 M370 233V189L343 217H414V304L366 352 M382 234H426L382 277H340Z',
'M60 364L73 385 M55 393H71V428L59 449 M71 428L82 448H140 M100 367L83 403L100 436 M118 367L101 403L118 436 M137 367L120 403L137 436 M150 378H213V416L190 442H150Z M169 396H197L169 427Z M224 365L240 385 M224 381L240 401 M240 410L226 449 M250 390V374H299V390 M274 359V374 M258 390H290 M252 401H296 M274 390V427 M252 410V427H296V414H261 M245 448L274 433L305 448 M314 416V374H333V433H314 M396 384H344V368H388V401H344 M353 429H388V411H344V446H395 M471 400H406L447 366L493 404 M407 417H486 M446 417L412 446H483Z'
]
export const themes=['巡演字标','星际航道','降落舱门','湛蓝星球','炽红断层','细雪','金色剧场','水面','心电波','火星地表','棱镜','霓虹都市','光柱','蔷薇','日蚀','星云','纸飞机','万花筒','暗幕','返航']
function rand(seed){return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)}
export function artwork(i){
 const w=1536,h=864,c=document.createElement('canvas');c.width=w;c.height=h
 const g=c.getContext('2d'),a=rand(i+43009),pi=Math.PI,cos=Math.cos,sin=Math.sin
 const color=['#cceeff','#70baff','#adbdd0','#6199d9','#ff290d','#c6dfff','#ffb356','#6fa4cc','#bbfffb','#ff6028','#bc77ff','#ec5a98','#80feff','#ed345d','#ffd28d','#b073eb','#9ab7ff','#f94445','#030306','#fff2d4'][i]
 const line=(d,k=color,b=2)=>{g.strokeStyle=k;g.lineWidth=b;g.stroke(new Path2D(d))}
 const dot=(x,y,r,s)=>{g.fillStyle=s;g.beginPath();g.arc(x,y,r,0,2*pi);g.fill()}
 const glow=(x,y,r,s,f=1)=>{let m=g.createRadialGradient(x,y,0,x,y,r);m.addColorStop(0,s);m.addColorStop(1,s+'00');g.globalAlpha=f;g.fillStyle=m;g.fillRect(x-r,y-r,2*r,2*r);g.globalAlpha=1}
 g.fillStyle='#000107';g.fillRect(0,0,w,h)
 if(i===18)return c
 g.globalCompositeOperation='lighter'
 glow(768,465,680,color,.18)
 for(let j=0;j<3200;j++){let x=w*a(),y=h*a(),f=a()**6;dot(x,y,f*1.5+.25,color+(f>.9?'aa':'60'));if(j%87===0)glow(x,y,8+a()*13,color,.4)}
 if(i===0||i===19){
  for(let k=0;k<5;k++){g.globalAlpha=.2;g.beginPath();g.ellipse(768,432,645-k*24,412-k*14,-.23,0,2*pi);g.lineWidth=1;g.strokeStyle=color;g.stroke()}
  g.globalAlpha=1;g.save();g.translate(352,50);g.scale(1.6,1.6);g.shadowColor=color;g.shadowBlur=20
  for(let glyphLine of glyph)line(glyphLine,'#edfaff',2.8)
  for(let xy of [[191,58],[191,94],[251,94],[300,52],[341,95],[199,185],[199,214],[254,214],[163,248],[232,248],[199,278],[317,234],[317,300],[370,217],[414,234],[414,304],[274,374],[274,433],[333,374],[314,433],[388,429],[447,366]])dot(...xy,4.4,'#ffffff')
  g.restore()
 }else if(i===1||i===2||i===10||i===17){
  g.translate(w/2,h/2)
  for(let k=0;k<38;k++){
    let r=29*1.105**k,n=i===1?65:i===2?8:i===10?3:12
    g.save();g.rotate(pi/n+(i===2?0:k*.025));g.globalAlpha=.22+.55*a()
    for(let j=0;j<n;j++){
     let x=r*cos(pi/n),y=r*sin(pi/n)
     if(a()>.19)line('M'+x+' '+(-y*.95)+'V'+y*.95,k%6===0?'#fff4ea':color,k%7===0?5:1.5)
     if(k%4===1)line('M'+x+' '+y+'L'+x*1.21+' '+y*1.21,color,2)
     if(i===17&&k%3===0)glow(x,0,51,k%2===0?'#ff9944':'#fe2731',.48)
     g.rotate(2*pi/n)
    }
    g.restore()
  }
  for(let j=0;j<(i===1?870:35);j++){g.rotate(a()*6.29);let x=30+a()*800;g.globalAlpha=a()*.75;line('M'+x+' 0h'+(x*a()*.36),color,.5+a()*3)}
  glow(0,0,i===2?52:125,'#e4faff',.91)
 }else if([3,9,14].includes(i)){
  let y=i===14?439:1030,r=i===14?244:816
  glow(768,y,r*1.6,color,.7)
  for(let j=0;j<74;j++){g.globalAlpha=.025+.11*(j/74);g.strokeStyle=color;g.lineWidth=2;g.beginPath();g.arc(768,y,r+76*(1-j/74)**3,0,pi*2);g.stroke()}
  g.globalCompositeOperation='source-over';g.globalAlpha=1;dot(768,y,r,'#02040c')
  g.save();g.beginPath();g.arc(768,y,r,0,2*pi);g.clip();g.globalCompositeOperation='lighter'
  if(i!==14){
   glow(684,332,680,color,.62)
   for(let k=0;k<450;k++){
    let x=a()*w,yy=205+h*a()
    for(let u=0;u<60;u++){g.globalAlpha=a()*.102;dot(x,yy,1+a()**3*14,k%3?color:'#e1ffff');x+=3*a();yy+=(a()-.51)*8}
   }
  }
  g.restore();g.globalAlpha=1;g.globalCompositeOperation='lighter';glow(652,y-r+7,102,'#fffdeb',1)
 }else if([4,5,7,8,15,16].includes(i)){
  for(let k=0;k<190;k++){
   g.beginPath()
   for(let x=0;x<=w;x+=6){
    let y=443+sin(x*.008+k*.024)*112+cos(k*.04+x*.019)*55+(k-100)*1.48
    if(i===7)y=270+k*3+8*sin(x*.028+k*.16)+a()*8
    if(i===8)y=432+(k-96)*.41+sin(x*.061+k*.013)*245*Math.exp(-((x-765)**2)/34010)
    if(i===4)y+=80*sin(Math.floor(x/58))+(a()-.5)*46
    if(i===5||i===16)y+=197
    g.lineTo(x,y)
   }
   g.globalAlpha=k%23?.14:.7;g.strokeStyle=k%23?color:'#eaffff';g.lineWidth=k%23?1:2.4;g.stroke()
  }
  if(i===5||i===15)for(let k=0;k<380;k++)glow(w*a(),h*a(),i===5?a()**3*19+4:a()*158,k%2?color:'#8fcaff',i===5?.8:.097)
  if(i===16){g.globalAlpha=1;line('M560 329L897 201L778 418L705 339L897 201L672 317Z M672 317L705 339L667 401Z','#ffffff',5)}
 }else if(i===13){
  g.translate(768,432)
  for(let k=0;k<260;k++){g.rotate(.093);g.beginPath();let r=k*2.47;g.ellipse(r*.6,0,r*.66,r*.39,.22,0,2*pi);g.strokeStyle=k%6?'#f638681c':'#ffc8ce88';g.lineWidth=1+k/81;g.stroke()}
 }else{
  for(let j=0;j<86;j++){
   let x=(j+.5)*w/86,y=a()*(i===11?666:186),size=9+8*a()
   g.fillStyle=j%5?color:'#ffe6c7';g.globalAlpha=.1+a()*.57;g.fillRect(x,y,size,i===12?610*a():h)
   if(i===11)for(let y2=y+9;y2<h;y2+=13)if(a()>.64)g.fillRect(x+3,y2,size*.56,3)
   if(j%4===1)glow(x,y,62,color,.67)
  }
  if(i===6)for(let k=0;k<9;k++){
    let x=101+167*k;g.lineWidth=11;g.strokeStyle='#ffce79';g.beginPath();g.arc(x,269,76,Math.PI,2*pi);g.stroke()
    for(let j=0;j<16;j++){dot(x+76*cos(j*.21),269-76*sin(j*.21),4,'#fffdd2');dot(x-76,276+j*32,5,'#ffe9ab')}
  }
 }
 return c
}

