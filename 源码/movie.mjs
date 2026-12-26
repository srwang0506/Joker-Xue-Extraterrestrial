import {setup,smooth,pad,locate,clamp} from './engine.mjs'
import {cuts} from './cuts.mjs'
const P=window.data=P_ALL
const {total,cues,shows}=P.line
const canvas=document.querySelector('#view')
const out=document.createElement('canvas');out.width=1920;out.height=1080
const ctx=out.getContext('2d',{alpha:false})
const edges=shows.map(s=>Math.round(s.start*14400/total)).concat(14400)
const names=shows.map((s,i)=>{
 let c=document.createElement('canvas');c.width=1200;c.height=184
 const g=c.getContext('2d');g.shadowBlur=7;g.shadowColor='#000'
 g.fillStyle='#85f4f5';g.fillRect(74,53,4,86);g.font='600 20px Menlo';g.fillText('BEIJING  /  '+pad(i+1)+'    +    '+pad(shows.length),96,68)
 g.fillStyle='#f6faff';g.font='600 45px "PingFang SC",sans-serif';g.fillText(s.title,94,131)
 return c
})
const grad=ctx.createLinearGradient(0,826,0,1080);grad.addColorStop(0,'#02041000');grad.addColorStop(1,'#01030cde')
function paint(E,i,fr,n,full){
 let s=shows[i],rel=fr/(n-1),t=s.start+(s.duration-1/24)*rel
 const q=E.sample(t)
 let list=cuts[i],j=Math.min(list.length-1,Math.floor(rel*list.length)),v=rel*list.length-j
 E.angle(list[j],v*.61+smooth(v)*.39,(i+j)%2?1:-1,true)
 E.render(q,full/24*1.21,q.phase*.092)
 ctx.drawImage(canvas,0,0)
 const alpha=smooth((fr+1)/6)*smooth((Math.min(n-1,86)-fr)/10)
 if(alpha>0){
  ctx.globalAlpha=alpha;ctx.fillStyle=grad;ctx.fillRect(0,826,1920,254);ctx.drawImage(names[i],0,852+Math.round(6*(1-alpha)));ctx.globalAlpha=1
 }
 const shade=1-Math.min(smooth(full/11),smooth((14399-full)/20))
 if(shade>0){ctx.fillStyle='rgba(0,0,0,'+shade+')';ctx.fillRect(0,0,1920,1080)}
 return q.idx
}
setup(canvas,P).then(E=>{
 window.E=E;E.resize(1920,1080)
 if(cuts.length!==shows.length||cuts.flat().some(id=>!P.model.cams.find(c=>c.id===id)))throw Error('edit')
 E.angle('hero');E.render(E.sample(324));window.ready=true
 window.renderChapter=async i=>{
 const start=edges[i],end=edges[i+1],n=end-start,frames=[],ids=new Set()
 let err=null
 const enc=new VideoEncoder({output(c){let d=new Uint8Array(c.byteLength);c.copyTo(d);frames.push(d)},error:e=>err=e})
 enc.configure({codec:'avc1.64002a',width:1920,height:1080,framerate:24,bitrate:12500000,latencyMode:'realtime',avc:{format:'annexb'}})
 for(let fr=0;fr<n;fr++){
   ids.add(paint(E,i,fr,n,start+fr))
   let f=new VideoFrame(out,{timestamp:Math.round(fr*1e6/24)})
   enc.encode(f,{keyFrame:fr%48===0});f.close()
   if(enc.encodeQueueSize>=7)await enc.flush()
   if(err)throw err
 }
 await enc.flush();enc.close()
 let count=cues.filter(q=>q.t>=shows[i].start&&q.t<shows[i].start+shows[i].duration).length
 if(frames.length!==n||count!==ids.size)throw Error('timeline mismatch '+[i,n,frames.length,count,ids.size])
 window.payload=new Blob(frames)
 return {first:start,end,size:window.payload.size,count:n,cues:count,shots:cuts[i]}
 }
 window.readChunk=(a,b)=>new Promise((ok,bad)=>{let r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=bad;r.readAsDataURL(window.payload.slice(a,b))})
})
