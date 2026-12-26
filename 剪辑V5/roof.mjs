import * as T from 'three'
export function bowlDetail(rig){
 const {sin,cos,PI}=Math,rad=2*PI
 function statics(v,c){
  let geom=new T.BufferGeometry()
  geom.setAttribute('position',new T.Float32BufferAttribute(v,3))
  geom.setAttribute('color',new T.Float32BufferAttribute(c,3))
  const mat=new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true})
  const ob=new T.Mesh(geom,mat);rig.birdNest.add(ob)
  return mat
 }
 let v=[],c=[]
 function quad(a,b,d,e,r,g,h){v.push(...a,...b,...d,...d,...e,...a);for(let j=0;j<6;j++)c.push(r,g,h)}
 function xyz(a,x,y){return [(66+x)*sin(a),y,38+(82+x)*cos(a)]}
 function roof(a,k,j){return xyz(a,10+k*35,39.84+7*sin(a)**2-3.51*k-.5*sin(PI*k)*sin(2*PI*j)**2)}
 for(let i=0;i<132;i++){
   const r=i*rad/132
   for(let j=0;j<4;j++)for(let k=0;k<4;k++){
    const ff=(u,w)=>roof(r+rad/132*(j+u)/4,(k+w)/4,(j+u)/4)
    const l=(.87+.08*sin(17*r)+.033*sin(j*2.57+k*.31)+.051*cos(i*72))*(1-.127*k)
    quad(ff(0,0),ff(0,.99),ff(.997,.99),ff(.997,0),l,l*.974,l*.947)
   }
   for(let j=0;j<2;j++){
     let a=r+j*rad/264,b=a+rad/264
     let h=t=>39.84+7*sin(t)**2
     quad(xyz(a,10,h(a)),xyz(b,10,h(b)),xyz(b,10,h(b)-.6),xyz(a,10,h(a)-.6),.43,.52,.62)
     for(let k=0;k<6;k++){
      const canopy=(q,l)=>xyz(q,11+l*3.83,h(q)-.55+(31.2-h(q))*l/6)
      const shade=.645+.055*cos(j*.76+i*13.+k*.51)-.032*k
      quad(canopy(a,k),canopy(b,k),canopy(b,k+.987),canopy(a,k+.987),shade,shade*1.03,shade*1.07)
      let e=a+(b-a)*.049
      quad(canopy(a,k),canopy(e,k),canopy(e,k+1),canopy(a,k+1),.132,.143,.19)
     }
   }
 }
 const ceiling=statics(v,c)
 v=[];c=[]
 for(let z=0;z<3;z++)for(let j=0;j<19;j++){
  const d=[0,15.3,30][z]+j*.716
  const h=[-.7,9.3,21][z]+j*(.455+z*.09)
  for(let i=0;i<580;i++){
   if(i%16===0)continue
   let a=rad*i/580,b=a+.0094
   let l=.136+.19*(.5+.5*sin(i*37+j*59))
   if(i%16===1||i%16===15||j<1) l=.25
   quad(xyz(a,d,h+.018),xyz(b,d,h+.018),xyz(b,d+.493,h+.44),xyz(a,d+.493,h+.44),l,.023+l*.029,.026+l*.047)
  }
 }
 const seats=statics(v,c)
 return day=>{
  ceiling.color.setScalar(.015+.682*day)
  seats.color.setScalar(.042+.89*day)
 }
}
