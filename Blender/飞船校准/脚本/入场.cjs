const {chromium}=require('playwright'),fs=require('fs');
function card(id){
let c=document.createElement("canvas"),g=c.getContext('2d');c.width=3072;c.height=2048;
let seed=id*583833+1407;function r(){return (seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296}
let {PI,cos,sin,abs,pow,sqrt,exp,min,max,floor}=Math,T=2*PI;
let pick=a=>a[floor(a.length*r())], ice=['#fffffc','#bbe3ff','#a1caff','#b5baff','#ccd9f7','#d2f4fc','#dcbbfa'], neon=['#22b8fd','#697eff','#ff87ca','#00eeff','#bc74ff','#5969fa','#8285ff','#ff6d6e','#eae9ff'];
function grad(x,y,u,v,...cs){let q=g.createLinearGradient(x,y,u,v);cs.forEach((s,i)=>q.addColorStop(i/(cs.length-1),s));return q}
function rect(x,y,w,h,col,a=1){g.globalAlpha=min(1,a);g.fillStyle=col;g.fillRect(x,y,w,h)}
function poly(v,col,a=1,l=0){g.globalAlpha=min(1,a);g.beginPath();for(let p of v)g.lineTo(...p);if(l){g.strokeStyle=col;g.lineWidth=l;g.stroke()}else{g.closePath();g.fillStyle=col;g.fill()}}
function spot(x,y,d,col,a=1){g.globalAlpha=min(1,a);g.beginPath();g.arc(x,y,d,0,T);g.fillStyle=col;g.fill()}
function glow(x,y,d,col,a=1){let p=g.createRadialGradient(x,y,0,x,y,d);p.addColorStop(0,col);p.addColorStop(.31,col+'70');p.addColorStop(1,col+'00');rect(x-d,y-d,2*d,2*d,p,a)}
let bright=id==41,colors=bright?neon:ice;
function gem(x,y,s,angle,lit){
 g.save();g.translate(x,y);g.rotate(angle);g.scale(1,.46+r()*.7);
 let pts=[],N=4+floor(r()*3),col=pick(colors),mid=[(.5-r())*s*.43,(.5-r())*s*.3];
 for(let i=0;i<N;i++){let a=(i+r()*.35)*T/N,d=s*(.45+r()*.72);pts.push([d*cos(a),d*sin(a)])}
 for(let i=0;i<N;i++){let a=pts[i],b=pts[(i+1)%N],cold=pick(colors),v=r();
 let fill=v>.77?['#fffdf4',col,cold]:v>.5?['#8a94b2','#080913',cold]:v>.17?['#020311','#21263a','#85869c']:['#0a0713','#0c0f1f','#172638'];
 poly([mid,a,b],grad(...a,...b,...fill),lit);poly([mid,a,b],col,r()**2*lit*.82,.6+r()**3*2.8);
 if(r()>.7)poly([a,[b[0]*.6+a[0]*.4,b[1]*.6+a[1]*.4],[a[0]*.93,a[1]*.93]],'#ffeff5',lit*.85)}
 if(r()>.64)glow(...pts[0],s*.46,col,.39*lit);g.restore()
}
function vortex(w,h){
 let x=w*.49,y=h*.46
 glow(x,y,w*.52,bright?'#401399':'#232044',.52)
 for(let j=0;j<530;j++){
 let a=r()*T,d=r()**.68*h*.85,z=r()**3.5,sz=(2+z*53)*(.28+d/h);
 gem(x+d*cos(a),y+d*sin(a),sz,a+r()*1.8,r()*.68)
 }
 for(let k=0;k<4;k++){
 g.save();g.translate(x,y);g.scale(k%2?-1:1,k>1?-1:1)
 for(let j=0;j<5;j++){
 let d=h*(.095+.14*j),l=d*(1.09+.25*sin(j*2)),a=d*.17,v=d*.72,
 col=colors[j%colors.length],cc=colors[(j+3)%colors.length],A=[a,d*.59],B=[l*.9,d*.02],C=[l*.72,v],D=[d*.09,d*.82],E=[l*.51,d*.43]
 poly([A,B,E],grad(...A,...B,'#101323',col,'#fff9fd','#2d3340'),.88)
 poly([C,E,B],grad(...B,...C,'#fcfaff','#537997','#110b1a'),.72)
 poly([D,E,C],grad(...E,...D,'#101121','#242037',cc),.79)
 poly([A,B,C],col,.86,2.4);poly([E,C],cc,.92,1.6)}
 g.restore()}
 for(let j=0;j<52;j++){let a=r()*T,d=(.17+r()*.59)*h;gem(x+d*cos(a),y+d*sin(a),21+r()**2*150,a+r()*.76,.68+r()*.32)}
}
function warp(w,h){
 let hot=id==36||id==41
 let c=bright?'#2624af':hot?'#4d3486':'#233258'
 rect(0,0,w,h,grad(0,0,0,h,'#03060f','#0e1426','#080816','#161629','#04040a'))
 glow(50,h*.52,h*.85,c,.75)
 for(let i=0;i<590;i++){
 let s=(r()-.5)*1.06+.02, u=r()**.77, X=u*w,Y=h*.51+s*(.33*w+X),L=min((X+w*.3),r()**.68*w*.64+46),B=Y-s*L,
 H=(i<123?3+r()**5*83:.6+r()**4*6)*(.35+u),color=pick(colors),a=i<123?.06+r()**2*.48:.09+r()**3*.82
 poly([[X-L,B],[X-L*.4,Y-s*L*.4-H*.78],[X,Y-H],[X,Y+H],[X-L*.4,Y-s*L*.4+H*.35]],grad(X-L,B,X,Y,color+'00',color+'48',color,color+'00'),a)
 if(i%11==0)poly([[X-L,B],[X,Y],[X-6,Y-5]],color,.22+r()*.43)
 }
 for(let i=0;i<45;i++){let X=w*r();gem(X,h*r(),2+r()**3*(bright?47:13),r()*T,r()*.38)}
}
function glitter(w,h,n){
 glow(w*.49,h*.48,h*.79,'#323e7a',.32)
 for(let i=0;i<n;i++){
 let X=r()*w,Y=r()*h,s=r()**6*min(w,h)*.112+1,cc=pick(colors)
 if(i%3===0){spot(X,Y,s*.21,cc,.18+r()*.4);glow(X,Y,s*1.57,cc,.35)}
 else gem(X,Y,s,r()*T,.3+r()*.75)
 if(i%31===0){glow(X,Y,s*3.8+6,cc,.58);for(let p=0;p<2;p++){let v=s*(1+p),dx=p?v:0,dy=p?0:v;poly([[X-dx,Y-dy],[X+dx,Y+dy]],'#faeaff',.87,1.63)}}
}
}
function port(w,h){
 // The side feed is a separate, originally drawn view of the stadium and rig.
 let f=id==42||id==36||id==37
 rect(0,0,w,h,grad(0,0,0,h,...(f?['#b3d1fb','#52699e','#0b1732','#01050b']:['#091639','#1d3170','#07183b','#010208'])))
 if(f){
 for(let j=0;j<3;j++){
 let y=h*(.28+j*.095)
 poly([[0,y-90],[w*.46,y],[w,y-108],[w,y-67],[w*.46,y+45],[0,y-53]],'#1a1d29')
 for(let t=0;t<88;t++){let x=t*w/88,Y=y-abs(x-w*.46)*.3;poly([[x,Y],[x+8,Y+21],[x+19,Y]],'#7983a1',.73,3)}}
 }
 for(let j=0;j<24;j++){let x=w*r(),cx=r()*w,cc=pick(colors)
 poly([[x,h*.57],[cx-w*.17,h*.13],[cx+w*.1,h*.12]],grad(x,h*.57,cx,h*.12,cc,cc+'00'),.092)}
 for(let i=0;i<16;i++){let x=w*.17+i*w*.043,z=h*.49;rect(x,z,w*.032,h*.121,'#020610');rect(x+1,z+4,3,h*.091,pick(colors),.68)}
 for(let j=0;j<5;j++){g.save();g.translate(w*.5,h*.43+j*9);g.scale(1,.19);spot(0,0,w*.181-j*7,j%2?'#252c3b':'#a79efd',.93);g.restore()}
 for(let j=0;j<5600;j++){let x=r()*w,Y=r();spot(x,h*(.62+.38*Y),.49+r()*(1.2+Y*2.3),pick(colors),.08+r()**2*.9)}
 poly([[w*.46,h*.63],[w*.61,h*.63],[w*.53,h*.85],[0,h*.88],[0,h*.79],[w*.43,h*.77]],'#111729')
 poly([[0,h*.79],[w*.43,h*.77],[w*.46,h*.63]],'#989ded',.75,2.5)
}
for(let [k,x,y,w,h] of [['centre',0,0,1536,1152],['wing',0,1152,2048,896],['portrait',1536,0,648,1152],['throat',2184,0,888,1152],['band',2048,1152,1024,400]]){
 g.save();g.translate(x,y);g.beginPath();g.rect(0,0,w,h);g.clip();rect(0,0,w,h,'#050609')
 if(k=='band'){
  for(let i=0;i<35;i++)rect(0,h*i/35,w,2,'#214466',.23)
  if(id!=43)for(let i=0;i<9;i++)rect(0,96+i*2.5,w,1,'#41619f',.2)
 }else if(k=='portrait'){if(id!=43)port(w,h)}
 else if(id==43){
  if(k=='wing'){
  g.save();g.beginPath();g.rect(0,h*.17,w,h*.66);g.clip();glow(w*.52,h*.49,h*.29,'#4263bd',.78);
  for(let j=0;j<600;j++){let a=r()*T,d=r()**.6,cc=pick(['#d52965','#fdb2aa','#6931d0','#8b9fff','#00ddff'])
  glow(w*.5+cos(a)*d*h*.22,h*.52+sin(a)*d*h*.23,h*.008+r()**2*80,cc,.23)}
  gem(w*.5,h*.52,105,.75,.96);g.restore()}
 }else if(id==40||id==42){
  if(k=='wing')for(let j=0;j<7;j++)for(let l=0;l<5;l++){let X=(j+.5)*w/7,Y=(l+.5)*h/5,cc=id==40?'#ff83aa':'#65f8ff';
   if(id==42&&(j+l)%3==1)continue;glow(X,Y,h*.122,cc,.78);for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)spot(X+8*a,Y+7*b,3.3,'#fcfeff')
   poly([[X-29,Y],[X+29,Y]],cc,.95,1.8)}
 }else if(id==38||id==39)glitter(w,h,id==38?87:490)
 else if(k=='centre')vortex(w,h)
 else warp(w,h)
 g.restore()
}
return c.toDataURL('image/jpeg',.977).split(',')[1]}
;(async()=>{process.chdir(__dirname);fs.mkdirSync('画幅',{recursive:true});const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
try{const p=await b.newPage();for(let i=36;i<=43;i++){fs.writeFileSync('画幅/'+i+'.jpg',Buffer.from(await p.evaluate(card,i),'base64'));console.log(i)}}finally{await b.close()}})()
