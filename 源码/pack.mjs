import fs from 'node:fs'
import {gzipSync} from 'node:zlib'
import {makeBuilder} from './kit.mjs'
import {buildStage} from './stage.mjs'
import {cams,house} from './house.mjs'
const b=makeBuilder(),{T,root}=b
buildStage(b)
if(!process.env.SHELL_ONLY)(await import('./props.mjs')).buildProps(b)
let lamps=house(b)
root.updateMatrixWorld(true)
const groups=[],meshes=[],mats=[],ids=new Map(),names=new Set()
let total=0
const fd=fs.openSync('scene.bin.tmp','w')
root.traverse(g=>{
 if(!g.isGroup)return
 if(!g.name||names.has(g.name))throw Error('Group id required: '+g.name)
 names.add(g.name)
 groups.push({name:g.name,parent:g.parent?.name||null,p:g.position.toArray(),r:g.rotation.toArray().slice(0,3),s:g.scale.toArray()})
 const sets=new Map()
 for(let o of g.children)if(o.isMesh){
   let m=o.material
   if(!ids.has(m)){ids.set(m,mats.length);mats.push(m.userData)}
   let k=ids.get(m);if(!sets.has(k))sets.set(k,[])
   sets.get(k).push(o)
 }
 for(let [mat,objs] of sets.entries()){
  const count=objs.reduce((n,o)=>n+(o.geometry.index||o.geometry.attributes.position).count,0)
  const data=new Float32Array(count*8)
  let offset=0;const point=new T.Vector3(),normal=new T.Vector3(),N=new T.Matrix3()
  for(let o of objs){
    if(!o.geometry.attributes.normal)o.geometry.computeVertexNormals()
    const {index,attributes:{position:p,normal:n,uv}}=o.geometry;N.getNormalMatrix(o.matrix)
    const mirror=o.matrix.determinant()<0
    for(let i=0;i<(index||p).count;i++){
      let j=mirror?i+1-i%3+1-i%3:i
      if(index)j=index.getX(j)
      point.fromBufferAttribute(p,j).applyMatrix4(o.matrix)
      normal.fromBufferAttribute(n,j).applyNormalMatrix(N)
      data.set([point.x,point.y,point.z,normal.x,normal.y,normal.z,uv?.getX(j)||0,uv?.getY(j)||0],offset)
      offset+=8
    }
  }
  if(!data.every(Number.isFinite)||count%3!==0)throw Error(g.name)
  fs.writeSync(fd,Buffer.from(data.buffer))
  meshes.push({group:g.name,mat,start:total,count})
  total+=count
 }
})
fs.closeSync(fd)
const out={groups,meshes,mats,lamps,cams}
fs.writeFileSync('scene.json.tmp',JSON.stringify(out))
fs.renameSync('scene.bin.tmp','scene.bin')
fs.renameSync('scene.json.tmp','scene.json')
console.log(groups.length,'groups',meshes.length,'meshes',total/3,'triangles',mats.length,'mats',lamps.length,'lamps')
fs.writeFileSync('scene.gz',gzipSync(fs.readFileSync('scene.bin'),{level:3}))

