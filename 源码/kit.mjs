import * as T from 'three'
export function makeBuilder(){
 const root=new T.Group(),mats=new Map(),geos=new Map(),zero=[0,0,0]
 root.name='ROOT'
 const geo=(k,f)=>{if(!geos.has(k))geos.set(k,f());return geos.get(k)}
 function mat(s){
   if(s?.isMaterial)return s
   let [color,m=.42,r=.42,glow=0,channel='']=Array.isArray(s)?s:[s]
   const key=[color,m,r,glow,channel].join('/')
   if(!mats.has(key)){
    const a=new T.MeshStandardMaterial({color,metalness:m,roughness:r,emissive:glow?color:0,emissiveIntensity:glow,side:T.DoubleSide})
    a.name=key;a.userData={color,m,r,glow,channel};mats.set(key,a)
   }
   return mats.get(key)
 }
 function group(id,p=zero,parent=root){const g=new T.Group();g.name=id;g.position.fromArray(p);parent.add(g);return g}
 function mesh(g,s,geometry,p=zero,rot=zero,scale=[1,1,1]){
    const obj=new T.Mesh(geometry,mat(s));obj.position.fromArray(p);obj.rotation.set(...rot);obj.scale.fromArray(scale);g.add(obj);return obj
 }
 const box=(g,s,p,size,rot)=>mesh(g,s,geo('b',()=>new T.BoxGeometry()),p,rot,size)
 const rod=(g,s,a,b,r,n=8,rEnd=r)=>{
   let x=new T.Vector3(...a),y=new T.Vector3(...b),d=y.clone().sub(x),q=rEnd/r
   const obj=mesh(g,s,geo('c/'+n+'/'+q,()=>new T.CylinderGeometry(q,1,1,n)),x.lerp(y,.5).toArray(),zero,[r,d.length(),r])
   if(d.lengthSq()>0)obj.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize())
   return obj
 }
 const ball=(g,s,p,size,n=12)=>mesh(g,s,geo('s'+n,()=>new T.SphereGeometry(1,n,Math.max(4,Math.floor(n/2)))),p,zero,typeof size==='number'?[size,size,size]:size)
 const ring=(g,s,p,R,r,rot=zero,n=48)=>mesh(g,s,geo(['t',R,r,n].join('/'),()=>new T.TorusGeometry(R,r,6,n)),p,rot)
 return {T,root,mat,group,box,rod,ball,mesh,ring,mats}
}

