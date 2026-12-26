import {setup,smooth,pad,clamp} from './build/lighting.mjs'
import {cuts as base} from '../源码/cuts.mjs'
const P=P_ALL, {shows,cues}=P.line,{fields,frames,sizes}=P.bake
const edges=[0];for(let n of sizes)edges.push(edges.at(-1)+n)
const chosen={
 1:['F02'],2:['F01'],
 3:[[0,'F06'],[117,'F12'],[198,'F08'],[272,'F07']],
 4:[[0,'F04'],[69,'F01'],[153,'F03'],[222,'F05'],[324,'F06'],[407,'F09'],[478,'F08'],[550,'F01'],[621,'pit'],[730,'F12'],[823,'F03']],
 5:[[0,'F04'],[86,'center'],[171,'east'],[260,'wing'],[345,'F01']],
 7:['high','F03'],13:['hero','arch','west'],
 8:['follow','west','F01'],9:['east','center','ship','F06'],
 16:['F12','pit','F08'],17:['under'],27:['carousel'],31:['arch'],
 32:['rail','under','west','F01','F12'],38:['west','drums','piano','F08'],
 39:['wide','F03','wing','rail'],40:['pit','center','under','F01'],41:['east','F08','hero'],
 43:['F03','piano','west','follow','F11'],44:['arch'],48:['east','center','F10','pit'],
 49:['rail','F06','high','F08'],51:['wide','pit','east','F03'],
 52:['F12'],53:['F06','wing'],
 54:[[0,'F10'],[87,'F02'],[165,'pit'],[245,'F06'],[350,'ship'],[425,'F01'],[517,'F03']],
 55:[[0,'F12'],[89,'F10'],[148,'led']]
}
const cuts=base.map((arr,i)=>{
 let row=chosen[i+1]||arr
 if(Array.isArray(row[0]))return row
 return row.map((key,j)=>[Math.round(j*sizes[i]/row.length),key])
})
const canvas=document.querySelector('#view'),out=document.createElement('canvas')
out.width=1920;out.height=1080
const ctx=out.getContext('2d',{alpha:false})
const grad=ctx.createLinearGradient(0,798,0,1080)
grad.addColorStop(0,'rgba(2,4,12,0)');grad.addColorStop(1,'rgba(0,3,9,.78)')
const title=(i,fr,n)=>{
 let opening=i<2,last=i===54
 const f=opening?edg(i)+fr:fr
 function edg(i){return i===1?82:0}
 let show=opening?144:Math.min(n,99)
 let opacity=smooth(f/12)*smooth((show-f)/16)
 if(opacity<=0)return
 ctx.save();ctx.globalAlpha=opacity;ctx.fillStyle=grad;ctx.fillRect(0,798,1920,282)
 ctx.translate(88,934+(1-opacity)*7)
 ctx.shadowColor='#0008';ctx.shadowBlur=9
 ctx.fillStyle='#d5efe8'
 ctx.font='500 17px Menlo';ctx.letterSpacing='2.5px'
 ctx.fillText(opening?'EXTRATERRESTRIAL    /    BEIJING   2024':('BEIJING    /    '+pad(i+1)+'   OF   55'),1,-5)
 ctx.fillStyle='#f8f9fd';ctx.letterSpacing=opening?'6px':'1px'
 ctx.font='600 '+(opening?60:45)+'px "PingFang SC",sans-serif'
 ctx.fillText(opening?'天外来物':shows[i].title,0,opening?70:57)
 if(opening){ctx.font='400 21px "PingFang SC",sans-serif';ctx.fillStyle='#e4edf5';ctx.letterSpacing='4px';ctx.fillText('舞台预演',300,65)}
 ctx.restore()
}
function draw(E,i,fr){
 const full=edges[i]+fr, row=frames[full],state={}
 for(let k=0;k<fields.length;k++)state[fields[k]]=row[k]
 const q=E.sample(state.t),n=sizes[i],list=cuts[i]
 let j=list.findLastIndex(([start])=>start<=fr)
 const [start,key]=list[j],len=(list[j+1]?.[0]||n)-start
 let v=(fr-start)/Math.max(1,len-1)
 E.cam.near=({F02:43,F06:56,F12:23,high:27,wide:26,top:44}[key]||.09)
 E.angle(key,.55*v+.45*smooth(v),(i+j)%2===0?-1:1,true)
 E.render(q,full/24*1.04,q.phase*.078,state)
 ctx.drawImage(canvas,0,0)
 title(i,fr,n)
 const shade=1-Math.min(smooth(full/19),smooth((14399-full)/32))
 if(shade>0){ctx.fillStyle='rgba(0,0,0,'+shade+')';ctx.fillRect(0,0,1920,1080)}
 return q.idx
}
setup(canvas,P).then(E=>{
 E.resize(1920,1080)
 for(let [i,m] of cuts.entries())if(m.some(([f,n])=>!P.model.cams.some(c=>c.id===n)||f>=sizes[i]))throw Error('edit '+i)
 window.preview=(i,f)=>{draw(E,i,f);return out.toDataURL('image/jpeg',.91)}
 window.plan=cuts.map((list,i)=>list.map(([start,name],j)=>[start,name,list[j+1]?.[0]||sizes[i]]))
 window.renderSection=async i=>{
  const n=sizes[i],ids=new Set(),chunks=[]
  let err=null
  const enc=new VideoEncoder({output(c){let data=new Uint8Array(c.byteLength);c.copyTo(data);chunks.push(data)},error:e=>err=e})
  enc.configure({codec:'avc1.64002a',width:1920,height:1080,framerate:24,bitrate:10200000,latencyMode:'realtime',avc:{format:'annexb'}})
  for(let fr=0;fr<n;fr++){
   ids.add(draw(E,i,fr))
   let f=new VideoFrame(out,{timestamp:Math.round(fr*1e6/24)})
   enc.encode(f,{keyFrame:fr%48===0||cuts[i].some(c=>c[0]===fr)});f.close()
   if(enc.encodeQueueSize>=7)await enc.flush()
   if(err)throw err
  }
  await enc.flush();enc.close()
  if(chunks.length!==n)throw Error('mismatch')
  window.payload=new Blob(chunks)
  return {first:edges[i],end:edges[i+1],size:window.payload.size,count:n,cues:[...ids],shots:window.plan[i]}
 }
 window.readChunk=(a,b)=>new Promise((ok,bad)=>{let r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=bad;r.readAsDataURL(window.payload.slice(a,b))})
 window.ready=true
}).catch(e=>{console.error(e.stack);window.failure=e.message})
