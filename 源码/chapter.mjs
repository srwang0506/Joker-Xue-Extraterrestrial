import fs from 'node:fs'
import {cuts} from './cuts.mjs'
const {total,shows,cues}=JSON.parse(fs.readFileSync('timeline.json'))
const edges=shows.map(s=>Math.round(s.start*14400/total)).concat(14400)
let a=[';FFMETADATA1'],b=['\uFEFF序号\t节目\t原场起点\t原场终点\t成片开始 (HH:MM:SS:FF)\t成片结束 (HH:MM:SS:FF)\t入点帧\t出点帧（不含）'],c=['\uFEFF序号\t时间\t所属段\t主色\t辅色\t亮度\t灯型\t屏幕\t特效\t升降\t屏翼\t欲望塔\t木马\t吊舱']
const pad=n=>String(n).padStart(2,'0')
const hh=n=>[Math.floor(n/3600),Math.floor(n/60)%60,Math.floor(n)%60].map(pad).join(':')
let shots=[]
for(let [i,s] of shows.entries()){
 const start=edges[i],end=edges[i+1]
 a.push('[CHAPTER]','TIMEBASE=1/24','START='+start,'END='+end,'title='+pad(i+1)+' '+s.title)
 b.push([pad(i+1),s.title,hh(s.start),hh(s.start+s.duration),...[start,end].map(n=>hh(n/24)+':'+pad(n%24)),start,end].join('\t'))
 shots.push(cuts[i].map((id,j)=>({id,at:Math.round((end-start-1)*(j+.5)/cuts[i].length)})))
}
for(const [i,q] of cues.entries())c.push([i+1,hh(q.t),shows.filter(s=>s.start<=q.t).at(-1).title,q.a,q.b,q.power,q.pattern,q.art,q.fx,q.lift,q.wall,q.tower,q.carousel,q.pod].join('\t'))
fs.mkdirSync('movie/chapters',{recursive:true})
fs.writeFileSync('movie/chapters/chapters.ffmetadata',a.join('\n')+'\n')
fs.writeFileSync('movie/chapters/十分钟版章节表.tsv',b.join('\n')+'\n')
fs.writeFileSync('movie/chapters/全场灯光表.tsv',c.join('\n')+'\n')
fs.writeFileSync('movie/shotid.json',JSON.stringify(shots))
