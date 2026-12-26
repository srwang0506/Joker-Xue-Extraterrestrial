import fs from 'node:fs'
const read=file=>JSON.parse(fs.readFileSync(file))
const shows=read('ref/show.json'),observed=read('samples.json'),total=shows.at(-1).start+shows.at(-1).duration
const sequences=[
'0','0','1 2 4','4 3 2 1','2 10 1','10 13 15','15 3','2 14','3 9 4','2 8','2 12 4','12 4 13','1 7','5 7','7 3 5','2 11 1',
'6','5','6','15','4','6','7','17','12','6','13','13','15','12','7','8 17 10 1','2','5 16','7','7 15 5',
'2','8 11 10','12 3 8','15 4 14','6 11','11','15 11 16','18','8 2','11 6','14','14 7','5 3','15','11 7 16','4','11 1','1 3 2 15','15 19']
const palettes=['a1cee8 effcff','386cff 98f9ff','8ebce8 ffffff','269cff 83ffea','f52623 ff8546','a2d5ff fcffff','ff8b39 fff4b8','1688fc 8dd5fd','08e5ff ff4ab5','ff732a fbbba1','a45eff 26dcff','f851ad 6176ff','22ecff 618fff','ff1f62 ffc8a3','ff8536 ecf4fc','962cfb 52adff','78b5ff fff9e9','f81b71 94fffb','153484 9edbff','ffe2a6 73bdff']
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),round=x=>+x.toFixed(3)
const cues=[]
for(const [i,s] of shows.entries()){
 const id=s.id,list=sequences[i].split(' ').map(Number),talk=/Talk|等候|互动/.test(s.title),intro=/VCR|视频|回顾/.test(s.title)
 const photos=observed.filter(p=>p[0]>=s.start&&p[0]<s.start+s.duration)
 const fast=[4,5,6,9,10,11,12,32,38,39,40,45,46,54].includes(id)
 const n=Math.max(2,Math.round(s.duration/(talk?31:fast?11:17)))
 for(let k=0;k<n;k++){
   const x=k/n,t=Math.round(s.start+x*s.duration),art=list[Math.min(list.length-1,Math.floor(x*list.length))],colors=palettes[art].split(' ')
   const local=photos.filter(p=>p[0]>=t-2 && p[0]<t+s.duration/n)
   const mean=j=>(local.length?local:photos).reduce((v,f)=>v+f[j],0)/((local.length||photos.length)||1)
   const tint=(h,w)=>'#'+[1,2,3].map(j=>Math.round(parseInt(h.slice(j*2-2,j*2),16)*(1-w)+mean(j)*w).toString(16).padStart(2,'0')).join('')
   const w=clamp(mean(5)*.89,0,.79)
   let a=tint(colors[0],w),b=tint(colors[1],w*.4)
   const power=round(id===44?.09:(talk?.32:intro?.49:.78)*(.53+.89*mean(4)+(k%4)*.049))
   const rate=talk?.1:round((fast?.66:.21)+.14*Math.sin(i+k))
   const pattern=talk?0:[1,4,2,7,3,5,1,6][(k+id*2)%8]
   const fx=id===18?1:[4,11,12,30,40,54].includes(id)&&x>.55?3:[32,46,55].includes(id)?4:[21,27,28].includes(id)?5:talk?0:2
   const tower=(id===11&&x>.17)||(id===12&&x<.91)?1:0,carousel=+(id>=17&&id<=36)
   const pod=id===4?clamp(x*4.4):id===5&&x<.06?1:id===54?clamp(1-x*1.43):0
   let lift=([8,30,31,32,38,40,46].includes(id)?clamp(Math.sin(x*Math.PI)*1.7):0)
   const wall=clamp((tower?.61:carousel?.32:fast?.37:0)+(intro?0:Math.sin(k*.59+id)*.35))
   const fade=Math.min(k===0?(id===17||id===37?7:2.8):fast?1.81:4.6,s.duration/n-.55)
   cues.push({t,fade:round(fade),a,b,power,art,pattern,rate,fx,density:fx?round(.45+.17*(k%4)):0,wall:round(wall),tower,carousel,pod:round(pod),lift:round(lift)})
 }
}
if(cues.some((q,i)=>q.t<0||!q.a.match(/^#[0-9a-f]{6}$/)||q.t+q.fade>(cues[i+1]?.t??total)+.06))throw Error('timeline invalid')
fs.writeFileSync('timeline.json',JSON.stringify({total,shows,cues}))
console.log(shows.length,cues.length,total,observed.length)

