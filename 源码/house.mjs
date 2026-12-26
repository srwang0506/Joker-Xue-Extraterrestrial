import {panels,imagPanels,roofEmitters,wingEmitters,frontEmitters} from './stage.mjs'
const tau=2*Math.PI,{sin,cos}=Math
export const cams=[
 ['hero','主看台',[6,16,94],[0,13,2],41],['wide','全场',[0,35,133],[0,9,20],38],['center','正面',[0,10,68],[0,13.5,0],33],
 ['west','西看台',[-57,23,78],[0,11,6],43],['east','东看台',[56,25,82],[0,12,7],39],['top','航拍',[12,108,83],[0,2,22],49],
 ['rail','中轴低位',[.6,2.6,48],[0,11,-1],51],['pit','内场',[-21,3.2,40],[0,11,0],49],['ship','飞船外环',[24,19.6,31],[0,24,-1],32],
 ['under','舱底',[-5,5,16],[0,22,-1.4],59],['tower','欲望塔',[14,6.1,24],[0,4.7,0],34],
 ['carousel','旋转木马',[-11,5.2,20.5],[0,5.96,1],40],['horse','木马近景',[2.3,2.05,11],[.2,2.3,5],46],
 ['pod','升降舱',[-12,6.2,19],[0,8,0],43],['wing','屏翼',[29,8,23],[17,9,-4],44],
 ['runway','侧台',[51,4,41],[1,7,6],41],['back','场内反打',[.3,5,12],[0,12,100],61],
 ['piano','钢琴',[-20.36,3.1,5.64],[-24,.84,3.1],36],['drums','鼓组',[21.45,3.16,5.54],[24,.84,3.1],33],
 ['led','题字',[0,10,21],[0,9.7,-10],38],['high','北侧高位',[-46,42,105],[0,10,13],39],
 ['follow','行进',[14,5.8,56],[0,9,1],43],['arch','俯瞰场心',[-31,33,56],[0,5,10],52]
].map(([id,name,p,target,fov])=>({id,name,p,target,fov}))
export function house(b){
 const {T,root,mat,group,box,rod,mesh,ring}=b
 const hall=group('birdNest'),rack=group('lighting'),audience=group('lightsticks')
 const ink=[0x0d101b,.34,.57],rail=[0x394053,.54,.42],chrome=[0x7288a4,.63,.28],dim=[0x2d445c,.42,.64,.15],ice=[0xccecff,.23,.18,2,'white']
 const floor=box(hall,ink,[0,-3.06,32],[225,.48,296])
 const bowl=(a,r,h)=>[(66+r)*sin(a),h,38+(82+r)*cos(a)]
 let rng=5277;const random=()=>((rng=Math.imul(rng,1664525)+1013904223>>>0)/4294967296)
 const triangles=(g,m,v)=>{let a=new T.BufferGeometry();a.setAttribute('position',new T.Float32BufferAttribute(v,3));a.computeVertexNormals();mesh(g,m,a)}
 let leds=[[],[],[],[]],stone=[]
 const add=(a,x,y,z,l)=>{
   const r=.077,h=l
   let p=[x-r,y,z],q=[x+r,y,z],u=[x,y,z+r],top=[x+random()*.24-.12,y+h,z+.04]
   a.push(...p,...q,...top,...q,...u,...top,...u,...p,...top)
 }
 for(let tier=0;tier<3;tier++){
   let r=[0,15.3,30][tier],base=[-.7,9.3,21][tier]
   for(let row=0;row<19;row++){
     let d=r+row*.716,y=base+row*(.455+tier*.09)
     for(let i=0;i<134;i++){
      const a=i*tau/134,c=(i+1)*tau/134
      let p=bowl(a,d,y),q=bowl(c,d,y),u=bowl(a,d+.705,y+.09),v=bowl(c,d+.705,y+.09)
      stone.push(...p,...q,...v,...p,...v,...u,...p,...q,...bowl(c,d,y-.63),...p,...bowl(c,d,y-.63),...bowl(a,d,y-.63))
      if(row===0)rod(hall,dim,p,q,.093,4)
      if(i%4===0||i>48&&i<86)continue
      for(let k=0;k<4+tier;k++){
        const point=bowl(a+(c-a)*(k+.25+random()*.48)/(4+tier),d+.1,y+.84)
        if(random()<.81)add(leds[Math.floor(random()*4)],...point,.35+random()*.59)
      }
     }
   }
 }
 triangles(hall,ink,stone)
 for(let i=0;i<132;i++){
   let a=i*tau/132,h=39+7*sin(a)**2,point=bowl(a,45,h),tip=bowl(a,12,h+2.5)
   for(let j of [-1,1])rod(hall,rail,point,bowl(a+.32*j,45,-2),.38,5)
   rod(hall,rail,point,tip,.21,5)
   rod(hall,rail,point,bowl(a+.162,12,h+2.5),.16,4)
   rod(hall,dim,tip,bowl(a+tau/132,12,41.5+7*sin(a+tau/132)**2),.15,4)
 }
 for(let z=14;z<108;z+=.96)for(let x=-59;x<59;x+=.84){
    if((Math.abs(x)<5.7&&z<63)||(Math.abs(Math.abs(x)-43)<6.1&&z<39)||Math.abs(x)%15>13.52||z%18<2.6||(x/63)**2+((z-38)/79)**2>.96)continue
    add(leds[Math.floor(random()*4)],x+random()*.45,-1.48+random()*.45,z+random()*.5,.28+random()*.6)
 }
 for(let [i,v] of leds.entries())triangles(audience,[[0xb63243,0,.7,1.33,'crowd'],[0xff4743,0,.7,2.15,'crowd'],[0xff8476,0,.7,.84,'crowd'],[0xc3d8ff,0,.7,1.44,'crowd']][i],v)
 const lamps=[]
 for(let [list,base] of [[roofEmitters,0],[wingEmitters,4],[frontEmitters,6]]){
   list.forEach(({p,n},i)=>{
     let bank=base+(p[0]>0?1:0)+(base===0&&i>=32?2:base===6&&p[2]>12?Math.abs(p[0])<8?2:4:0)
     let dir=new T.Vector3(...n).normalize()
     let at=h=>new T.Vector3(...p).addScaledVector(dir,h).toArray()
     rod(rack,ink,at(-.22),at(.16),.248,9,.202)
     rod(rack,chrome,at(.15),at(.21),.207,9)
     rod(rack,ice,at(.213),at(.22),.157,10)
     lamps.push({p:at(.24),bank})
   })
 }
 for(let s of [-1,1]){
  for(let k=0;k<2;k++)for(let i=0;i<16;i++){
    const x=s*(k?48.63:17.7),y=18.2-i*.54,z=k?4.5:2.3
    box(rack,ink,[x,y,z],[1.26,.508,1.01],[i*.009,-s*.12,0])
    box(rack,rail,[x,y-.216,z+.524],[1.22,.021,.024])
  }
 }
 for(let {p,w,h,ry,zone} of [...panels,...imagPanels]){
   const g=root.getObjectByName('wall'+zone),g1=new T.PlaneGeometry(w,h)
   const u=g1.getAttribute('uv')
   for(let j=0;j<4;j++){
    let x=u.getX(j)
    if(zone>0&&zone<29)x=(x+(zone<=14?14-zone:zone-15))/14
    if(zone>=29)x=.315+.37*x
    u.setX(j,x)
   }
   const m=mat([0xffffff,.01,.4,1.2,'led'+zone]);m.userData.led=zone
   mesh(g,m,g1,[0,0,.006])
 }
 for(let j=0;j<2;j++){
   const z=31+j,geom=new T.CylinderGeometry(18.28,18.28,1.44,192,1,true)
   const u=geom.getAttribute('uv')
   for(let k=0;k<u.count;k++)u.setX(k,u.getX(k)*16)
   const m=mat([0xffffff,.01,.4,1.2,'led'+z]);m.userData.led=z
   mesh(root.getObjectByName('shipHull'),m,geom,[0,j?27.38:25.72,0])
 }
 return lamps
}
