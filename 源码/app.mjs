import {setup,locate,clamp,banks,effects,patterns,newBank,pad,clock} from './engine.mjs'
import {themes,glyph} from './art.mjs'
import {cuts} from './cuts.mjs'
const P=P_ALL
const $=id=>document.getElementById(id),all=s=>[...document.querySelectorAll(s)],on=(id,fn)=>$(id).onclick=fn,mark=(id,v)=>$(id).classList.toggle('on',!!v)
const {shows,total,cues}=P.line,{cams}=P.model,original=structuredClone(cues)
const tabNames=['灯光','屏幕','机械','特效','场景','编排']
const screens=['中央','左翼','右翼','左竖屏','右竖屏','飞船环']
const fill=(el,text)=>el.textContent=text,html=(el,text)=>el.innerHTML=text,copy=x=>structuredClone(x)
const btn=(id,name)=>'<button id="'+id+'">'+name+'</button>'
const opt=(names,val)=>names.map((s,i)=>'<option value="'+i+'" '+(i==val?'selected':'')+'>'+s+'</option>').join('')
const list=(data,fn)=>data.map(fn).join('')
const block=(v,key='h3')=>'<'+key+'>'+v+'</'+key+'>'
const row=(s,ctl)=>'<label><span>'+s+'</span>'+ctl+'</label>'
const ctrl=(key,label,min=0,max=1,step=.01)=>row(label,'<input type=range data-id="'+key+'" min="'+min+'" max="'+max+'" step="'+step+'"><output></output>')
const choose=(key,label,opts)=>row(label,'<select data-id="'+key+'">'+opt(opts,-1)+'</select>')
const color=(key,label)=>row(label,'<input type=color data-id="'+key+'">')
const grid=(v,n=2)=>'<div class="grid'+n+'">'+v+'</div>'
const pages=shows.map((s,i)=>({...s,end:s.start+s.duration}))
const limit=t=>clamp(t,0,total-1/24)
let E,t=315,playing=false,tab=0,bank=0,zone=0,idx=-1,show=-1,draft,held=false,modified=false,scenes=Array(8).fill(null),history=[],redo=[],camId='hero',auto=false,loop=false,scope=false,dirty=true,refresh=true,tip=0,clip,recStart,external,drawctx,syncing=false
const getcue=()=>locate(cues,t),getshow=()=>locate(shows,t,'start')
const save=(url,name)=>{let a=document.createElement('a');a.download=name;a.href=url;a.click()}
function download(blob,name){const url=URL.createObjectURL(blob);save(url,name);setTimeout(()=>URL.revokeObjectURL(url),12000)}
function say(s){clearTimeout(tip);fill($('toast'),s);$('toast').classList.add('show');tip=setTimeout(()=>$('toast').classList.remove('show'),2200)}
const timecode=v=>clock(v)+':'+pad(Math.floor(v*24+.0001)%24)
const state=()=>({format:'extraterrestrial-1',total,shows,cues,scenes})
function remember(){history.push(copy(cues));if(history.length>40)history.shift();redo=[]}
function touched(){
 dirty=true;modified=true;fill($('status'),held?'手动保持中':'预览修改 · 可写入提示')
}
function activeCue(c){
 let d=copy(c)
 d.banks??=banks.map(newBank);d.routes??=screens.map(()=>-1)
 return d
}
function adopt(){draft=activeCue(cues[idx]);modified=false;fill($('status'),'跟随编排');sync()}
function seek(v,stop=false){if(stop)play(false);t=limit(v);dirty=true;tick(true)}
function play(v){playing=v;fill($('play'),v?'Ⅱ':'▶');fill($('live'),v?'播放中':'暂停');$('live').classList.toggle('active',v);dirty=true}
function timeSpan(){let s=pages[getshow()];return scope?[s.start,s.duration]:[0,total]}
function modeHold(v){held=v;mark('hold',held);fill($('hold'),held?'退出保持':'手动保持');if(v)fill($('status'),'手动保持中');else adopt();dirty=true}
function snapshot(){
 const n=copy(draft);n.manual=true
 return n
}
function storeCue(insert){
 const n=insert?Math.floor(t*24+.00001)/24:cues[idx].t
 let at=locate(cues,n),exists=Math.abs(cues[at].t-n)<.001
 if(insert&&exists){say('此帧已有提示，可点「写入提示」');return}
 if(insert&&cues.length>=2048){say('已达 2048 条提示');return}
 remember()
 const x=snapshot();x.t=n;x.fade=Math.max(0,Math.min(x.fade,(cues[at+1]?.t??total)-n-.042))
 if(insert){x.added=true;x.fade=0;cues[at].fade=Math.max(0,Math.min(cues[at].fade,n-cues[at].t-.042));cues.splice(at+1,0,x);t=n}
 else{x.added=!!cues[at].added;cues[at]=x}
 rewrite(insert?'已在当前帧插入提示':'已写入当前提示')
}
function rewrite(msg){
 held=false;mark('hold',false);fill($('hold'),'手动保持')
 E.anchor();idx=-1;dirty=refresh=true;tick(true);panel();say(msg)
 fill($('status'),'编排已更新 · 请导出保存')
}
function swap(a,b){if(!a.length)return;b.push(copy(cues));cues.splice(0,cues.length,...a.pop());rewrite('已更新编排')}
function walk(delta,bySong=false){const i=bySong?getshow():getcue(),ls=bySong?shows:cues
 const next=ls[clamp(i+delta,0,ls.length-1)];seek(bySong?next.start:next.t)}
function changeCam(id,manual=true){
 camId=id;$('camera').value=id;E.angle(id);dirty=true
 if(manual){auto=false;mark('auto',false)}
}
function toggleWide(){if(clip){say('结束录制后可切换全景');return}document.body.classList.toggle('big');resize()}
function resize(){
 if(!E||clip)return
 const w=$('viewport').clientWidth,h=$('viewport').clientHeight,r=Math.min(w/16,h/9),d=Math.min(1.55,window.devicePixelRatio||1,1920/(16*r))
 let cw=Math.floor(r*16),ch=Math.floor(r*9)
 $('view').style.width=cw+'px';$('view').style.height=ch+'px'
 E.resize(Math.round(cw*d/2)*2,Math.round(ch*d/2)*2);dirty=refresh=true
}
function initQueue(){
 html($('queue'),list(pages,(s,i)=>'<button data-song="'+i+'" title="'+s.title+'"><span>'+pad(i+1)+'</span><b>'+s.title+'</b><time>'+clock(s.duration).slice(-5)+'</time></button>'))
 all('[data-song]').forEach((b,i)=>b.onclick=()=>{seek(shows[i].start,true);$('list').classList.remove('open')})
 $('search').oninput=()=>all('[data-song]').forEach((el,i)=>el.style.display=(pad(i+1)+shows[i].title).toLowerCase().includes($('search').value.trim().toLowerCase())?'':'none')
}
function initBanks(){
 html($('faders'),list(banks,(n,i)=>'<div class="strip" data-b="'+i+'"><span>'+n+'</span><output></output><input type="range" min=0 max=2 step=.01 title="'+n+'"><div><button title="静音">M</button><button title="独亮">S</button></div></div>'))
 all('.strip').forEach((el,i)=>{
   let input=el.querySelector('input'),[m,s]=el.querySelectorAll('button')
   el.onpointerdown=()=>{if(bank!==i){bank=i;syncFaders();if(tab===0)panel()}}
   input.oninput=()=>{draft.banks[i].gain=+input.value;touched();syncFaders()}
   input.ondblclick=()=>{draft.banks[i].gain=1;touched();syncFaders()}
   m.onclick=()=>{draft.banks[i].mute=!draft.banks[i].mute;touched();syncFaders()}
   s.onclick=()=>{E.desk.solo=E.desk.solo===i?-1:i;dirty=true;syncFaders()}
 })
 on('clear',()=>{draft.banks=banks.map(newBank);E.desk.solo=-1;touched();sync()})
}
function syncFaders(){
 if(!draft)return
 fill($('selected'),'CH '+pad(bank+1)+'   '+banks[bank])
 all('.strip').forEach((el,i)=>{
    const b=draft.banks[i]
    el.classList.toggle('active',bank===i)
    el.querySelector('input').value=b.gain;fill(el.querySelector('output'),Math.round(b.gain*100)+'%')
    const [m,s]=el.querySelectorAll('button')
    m.classList.toggle('danger',!!b.mute);s.classList.toggle('on',E.desk.solo===i)
 })
}
function binding(key){
 let [mode,name]=key.split('.')
 return name?[mode==='d'?E.desk:draft.banks[bank],name]:[draft,key]
}
function present(el){
 if(el.type!=='range')return
 let isAngle=el.dataset.id==='x.pan'||el.dataset.id==='x.tilt'
 el.nextElementSibling.textContent=isAngle?el.value+'°':el.dataset.id==='fade'?el.value+'s':Math.round(+el.value*100)+'%'
}
function sync(){
 if(!draft)return
 syncing=true
 for(let el of all('[data-id]')){
  let [q,k]=binding(el.dataset.id);el.value=q[k]|| (el.type==='color'?'#ffffff':0);present(el)
 }
 all('[data-art]').forEach(e=>e.classList.toggle('on',+e.dataset.art===(draft.routes[zone]===-1?draft.art:draft.routes[zone])))
 all('[data-index]').forEach(e=>e.classList.toggle('on',+e.dataset.index===idx))
 if($('bankLabel'))fill($('bankLabel'),'CH '+pad(bank+1)+' · '+banks[bank])
 if($('mirror'))mark('mirror',E.desk.mirror)
 $('undo').disabled=!history.length;$('redo').disabled=!redo.length
 if($('remove'))$('remove').disabled=!cues[idx].added
 syncFaders();syncing=false
}
function panel(){
 all('#tabs button').forEach((b,i)=>b.classList.toggle('on',tab===i))
 const title=s=>block(s),p=s=>block(s,'p'),hr='<hr>'
 const tools=$('tools')
 if(tab===0){
  html(tools,title('总控')+ctrl('d.master','总亮度',0,1.5)+ctrl('power','灯光',0,1.6)+choose('pattern','灯型',patterns)+ctrl('rate','扫光速度')+grid(color('a','主色')+color('b','辅色'))+hr+'<h3 id="bankLabel"></h3>'+ctrl('x.pan','水平',-55,55,1)+ctrl('x.tilt','俯仰',-45,45,1)+ctrl('x.width','束宽',.08,3)+color('x.color','覆盖灯色')+grid(btn('uncolor','跟随灯色')+btn('resetBank','复位此路'))+hr+ctrl('d.follow','测光混合')+p('选择下方灯组可单独瞄准。M 关闭该路，S 只看该路。双击推杆回到 100%。'))
  on('uncolor',()=>{draft.banks[bank].color='';sync();touched()})
  on('resetBank',()=>{draft.banks[bank]=newBank();sync();touched()})
 }else if(tab===1){
  html(tools,title('屏幕区域')+grid(list(screens,(s,i)=>btn('z'+i,s)),3)+hr+ctrl('d.LED','屏幕亮度',0,2)+choose('art','主画面',themes)+grid(btn('unlink','本区跟随')+btn('allSync','全部跟随'))+title('独立画面 · '+screens[zone])+grid(list(themes,(s,i)=>'<button class="thumb" data-art="'+i+'"><img src="'+P.art[i]+'">'+s+'</button>'),3))
  screens.forEach((_,i)=>{mark('z'+i,zone===i);on('z'+i,()=>{zone=i;panel()})})
  all('[data-art]').forEach(el=>el.onclick=()=>{draft.routes[zone]=+el.dataset.art;touched();sync()})
  on('unlink',()=>{draft.routes[zone]=-1;touched();sync()})
  on('allSync',()=>{draft.routes.fill(-1);touched();sync()})
 }else if(tab===2){
  html(tools,title('舞台机械')+ctrl('wall','屏翼开合')+ctrl('lift','升降台')+ctrl('pod','吊舱降下')+ctrl('tower','欲望塔')+ctrl('carousel','旋转木马')+p('吊舱、欲望塔和旋转木马共用中央区域。手动升起一种道具时会收回另外两种。')+hr+title('检查机位')+grid(['under','pod','tower','carousel','horse','wing','drums','piano'].map(id=>btn(id,cams.find(c=>c.id===id).name)).join('')))
  for(let c of cams)if($(c.id)&&['under','pod','tower','carousel','horse','wing','drums','piano'].includes(c.id))on(c.id,()=>changeCam(c.id))
 }else if(tab===3){
  html(tools,title('空气与粒子')+choose('fx','粒子',effects)+ctrl('density','密度')+ctrl('d.haze','光束',0,2.5)+ctrl('d.bloom','光晕',0,2)+ctrl('d.crowd','灯海',0,2)+hr+btn('mirror','台面反射')+p('播放时可查看动态效果。关闭反射可减轻显卡负担。'))
  on('mirror',()=>{E.desk.mirror=!E.desk.mirror;sync();dirty=true})
 }else if(tab===4){
  html(tools,title('场景记忆')+p('点空位存入当前画面。点已有场景调用并保持，点右侧菜单可改名、覆盖或删除。场景和已写入的提示一起导出。')+list(scenes,(s,i)=>'<div class="slot"><button id="sc'+i+'"></button><button id="more'+i+'">···</button></div>'))
  let saveAt=i=>{scenes[i]={name:scenes[i]?.name||pages[show].title,patch:snapshot(),camId};panel();say('已存入场景 '+pad(i+1))}
  scenes.forEach((s,i)=>{
   fill($('sc'+i),pad(i+1)+'　'+(s?s.name:'＋ 保存当前画面'))
   on('sc'+i,()=>{if(!s)return saveAt(i);draft=copy(s.patch);changeCam(s.camId);modeHold(true);sync();touched();say('已调用 '+s.name)})
   on('more'+i,()=>{if(!s)return saveAt(i);let name=prompt('输入名称，或输入「覆盖」「删除」',s.name);if(!name)return;if(name==='覆盖')return saveAt(i);if(name==='删除')scenes[i]=null;else s.name=name.slice(0,35);panel()})
  })
 }else{
  html(tools,title('提示 · '+pages[show].title)+ctrl('fade','渐变时间',0,15,.1)+grid(btn('prevQ','上一提示')+btn('nextQ','下一提示'))+hr+list(cues,(v,i)=>v.t>=pages[show].start&&v.t<pages[show].end?'<button class="cue" data-index="'+i+'"><i style="background:'+v.a+'"></i>'+timecode(v.t)+'　'+patterns[v.pattern]+'　'+themes[v.art]+'</button>':'')+hr+grid(btn('remove','删除新增提示')+btn('restore','恢复本段')))
  on('prevQ',()=>walk(-1));on('nextQ',()=>walk(1))
  all('[data-index]').forEach(el=>el.onclick=()=>seek(cues[+el.dataset.index].t,true))
  on('remove',()=>{if(cues[idx].added){remember();cues.splice(idx,1);rewrite('已删除新增提示')}})
  on('restore',()=>{remember();let s=pages[show],test=c=>c.t>=s.start&&c.t<s.end;cues.splice(cues.findIndex(test),cues.filter(test).length,...copy(original.filter(test)));rewrite('已恢复本段')})
 }
 for(let el of all('[data-id]')){
  el.oninput=()=>{
    if(syncing)return
    let [q,k]=binding(el.dataset.id);q[k]=el.type==='color'?el.value:+el.value;present(el)
    if(q===E.desk){dirty=true;return}
    if(['pod','carousel','tower'].includes(k)&&q[k]>0)for(let prop of ['pod','carousel','tower'])if(prop!==k)draft[prop]=0
    touched()
    if(el.tagName==='SELECT'||tab===2)sync()
  }
 }
 sync()
}
function paintTrack(){
 const c=$('track'),[first,len]=timeSpan(),w=c.width=Math.round(c.clientWidth*2),h=c.height=Math.round(c.clientHeight*2),g=c.getContext('2d')
 g.fillStyle='#1a202a';g.fillRect(0,0,w,h)
 const pos=v=>(v-first)*w/len
 for(let [i,q] of cues.entries()){
  let x=pos(q.t),right=pos(cues[i+1]?.t??total)
  if(right<0||x>w)continue
  g.fillStyle=q.a;g.globalAlpha=.29;g.fillRect(x,0,Math.max(1,right-x),h)
  g.globalAlpha=.8;let y=q.power*h*.5;g.fillRect(x,h-y,Math.max(1,right-x-1),y)
 }
 g.globalAlpha=1;g.font='20px Menlo, monospace';g.textBaseline='top'
 const rows=scope?cues:shows
 for(let [i,s] of rows.entries()){
  const t=scope?s.t:s.start
  if(t<first||t>=first+len)continue
  const x=pos(t),right=pos(scope?(rows[i+1]?.t??total):(s.start+s.duration))
  g.fillStyle='#081018';g.fillRect(x,0,2.5,h)
  if(right-x>37){g.fillStyle='#f2f6fc';g.fillText(scope?String(i+1):pad(i+1),x+6,7)}
 }
 refresh=false
}
function tick(force=false){
 const a=getshow(),q=getcue()
 let js=a!==show,jq=q!==idx
 if(js){
   show=a;fill($('now'),pad(a+1)+'　'+shows[a].title)
   all('[data-song]').forEach((e,i)=>{e.classList.toggle('on',i===a);if(i===a&&$('search').value==='')e.scrollIntoView({block:'nearest'})})
   if(scope)refresh=true
 }
 if(jq){
   idx=q;fill($('cueid'),'Q '+String(idx+1).padStart(3,'0'))
   if(!held)adopt()
   else sync()
   if(js&&tab===5)panel()
 }
 if(auto){
   let s=pages[a],j=Math.min(cuts[a].length-1,Math.floor((t-s.start)/s.duration*cuts[a].length))
   if(camId!==cuts[a][j]||force)changeCam(cuts[a][j],false)
 }
 if(refresh)paintTrack()
 const [start,len]=timeSpan()
 $('needle').style.left=100*(t-start)/len+'%'
 fill($('stamp'),timecode(t))
 if(document.activeElement!==$('frame'))$('frame').value=Math.floor(t*24+.0001)+1
}
function linkControls(){
 html($('camera'),list(cams,x=>'<option value="'+x.id+'">'+x.name+'</option>'))
 $('camera').onchange=()=>changeCam($('camera').value)
 E.controls.addEventListener('change',()=>dirty=true)
 E.controls.addEventListener('start',()=>{auto=false;mark('auto',false)})
 on('from',()=>{modeHold(false);$('search').value='';$('search').oninput();seek(0);auto=true;mark('auto',true);changeCam(cuts[0][0],false);play(true);$('list').classList.remove('open')})
 on('play',()=>{if(!playing&&t>=total-1/24)seek(0);play(!playing)});on('next',()=>walk(1,true));on('prev',()=>walk(-1,true))
 on('auto',()=>{auto=!auto;mark('auto',auto);tick(true)})
 on('hold',()=>modeHold(!held));on('take',()=>storeCue(false));on('insert',()=>storeCue(true))
 on('go',()=>{if(idx===cues.length-1)seek(0);else walk(1);play(true)})
 on('black',()=>{E.desk.black=!E.desk.black;mark('black',E.desk.black);dirty=true})
 on('loop',()=>{loop=!loop;mark('loop',loop)})
 on('scale',()=>{scope=!scope;fill($('scale'),scope?'本段':'全场');mark('scale',scope);refresh=true;dirty=true})
 for(let [id,k] of [['back',-1],['forth',1]])on(id,()=>seek((Math.floor(t*24+.00001)+k)/24,true))
 $('frame').onchange=()=>{const v=clamp(Math.floor(+$('frame').value||1),1,total*24);$('frame').value=v;seek((v-1)/24,true)}
 $('frame').onkeydown=e=>{if(e.key==='Enter')e.target.blur()}
 on('undo',()=>swap(history,redo));on('redo',()=>swap(redo,history))
 on('save',()=>{download(new Blob([JSON.stringify(state())],{type:'application/json'}),'天外来物_编排.json');say(modified?'已导出编排，未写入的试调未包含':'编排与场景已导出')})
 on('load',()=>$('file').click())
 $('file').onchange=async()=>{
   try{
    const f=$('file').files[0];if(!f)return
    if(f.size>14000000)throw Error('过大')
    const v=JSON.parse(await f.text())
    if(v.total!==total||!Array.isArray(v.cues)||v.cues.length>2048||!shows.every(s=>v.cues.some(u=>u.t===s.start)))throw Error('时间线不匹配')
    const hex=h=>typeof h==='string'&&/^#[0-9a-f]{6}$/i.test(h)
    const valid=q=>q&&Object.entries({fade:15,art:19,rate:1,density:1,wall:1,tower:1,carousel:1,lift:1,pod:1,power:1.6,pattern:7,fx:5}).every(([k,b])=>Number.isFinite(q[k])&&q[k]>=0&&q[k]<=b)&&[q.art,q.pattern,q.fx].every(Number.isInteger)&&hex(q.a)&&hex(q.b)&&
     (!q.routes||Array.isArray(q.routes)&&q.routes.length===6&&q.routes.every(n=>Number.isInteger(n)&&n>=-1&&n<20))&&
     (!q.banks||Array.isArray(q.banks)&&q.banks.length===12&&q.banks.every(b=>b&&b.width>=.08&&b.width<=3&&b.gain>=0&&b.gain<=2&&[b.width,b.pan,b.tilt,b.gain].every(Number.isFinite)&&(!b.color||hex(b.color))))
    if(!v.cues.every((q,i)=>valid(q)&&Number.isFinite(q.t)&&q.t>=0&&q.t<total&&(!i||q.t>v.cues[i-1].t)))throw Error('提示参数无效')
    if(v.scenes&&(!Array.isArray(v.scenes)||v.scenes.length!==8||!v.scenes.every(x=>x===null||valid(x.patch)&&cams.some(c=>c.id===x.camId))))throw Error('场景机位无效')
    remember();cues.splice(0,cues.length,...v.cues);if(v.scenes)scenes=v.scenes;rewrite('已载入编排')
   }catch(e){say('无法导入，请选择本项目导出的 JSON')}
   $('file').value=''
 }
 on('screen',()=>{const c=$('view');c.toBlob(b=>download(b,'天外来物_F'+Math.floor(t*24+1)+'.png'))})
 on('big',toggleWide);on('leave',toggleWide)
 on('showlist',()=>{$('editor').classList.remove('open');$('list').classList.toggle('open')})
 on('settings',()=>{$('list').classList.remove('open');$('editor').classList.toggle('open')})
 $('viewport').addEventListener('pointerdown',()=>{$('list').classList.remove('open');$('editor').classList.remove('open')})
 $('view').ondblclick=e=>{
   let r=$('view').getBoundingClientRect(),which=E.pick((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2)
   if(which==null)return
   if(document.body.classList.contains('big'))toggleWide()
   zone=which;tab=1;panel();$('editor').classList.add('open');$('tools').scrollTop=0
   say('已选中'+screens[zone])
 }
 on('pop',()=>{
   if(external&&!external.closed){external.close();external=null;return}
   external=window.open('','stageMonitor','width=1100,height=620')
   if(!external)return say('请允许该文件打开独立窗口')
   external.document.title='天外来物 · 独立监看'
   external.document.body.style='margin:0;background:black;display:grid;place-items:center;height:100vh;overflow:hidden'
   const c=external.document.createElement('canvas');c.style='width:min(100vw,177.77vh);height:auto'
   external.document.body.replaceChildren(c);drawctx=c.getContext('2d');dirty=true
   external.ondblclick=()=>external.document.documentElement.requestFullscreen()
 })
 on('rec',()=>{
   if(clip){clip.stop();return}
   try{
    const stream=$('view').captureStream(24),chunks=[]
    let type=['video/mp4;codecs=avc1.42001f','video/webm;codecs=vp9','video/webm'].find(v=>MediaRecorder.isTypeSupported(v))
    clip=new MediaRecorder(stream,{mimeType:type,videoBitsPerSecond:9200000})
    clip.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)}
    clip.onstop=()=>{stream.getTracks().forEach(track=>track.stop());download(new Blob(chunks,{type}),'天外来物_监看.'+(type.startsWith('video/mp4')?'mp4':'webm'));clip=null;mark('rec',false);fill($('rec'),'录制');resize()}
    clip.start(1000);recStart=performance.now();play(true);mark('rec',true);fill($('rec'),'停止')
   }catch{clip=null;say('浏览器不支持录制，请用桌面 Chrome')}
 })
 const seekbar=$('seek')
 let heldSpan=null
 const pick=e=>{
  let box=seekbar.getBoundingClientRect(),x=clamp((e.clientX-box.left)/box.width),[from,len]=heldSpan||timeSpan()
  let at=Math.min(from+x*len,from+len-1/24)
  const hint=$('timehint');hint.style.display='block';hint.style.left=clamp(x*box.width,0,box.width-206)+'px'
  fill(hint,clock(at)+'　'+shows[locate(shows,at,'start')].title)
  if(heldSpan)seek(at)
 }
 seekbar.onpointerdown=e=>{heldSpan=timeSpan();seekbar.setPointerCapture(e.pointerId);pick(e)}
 seekbar.onpointermove=pick
 seekbar.onpointerup=seekbar.onpointercancel=()=>heldSpan=null
 seekbar.onpointerleave=()=>$('timehint').style.display='none'
 window.addEventListener('keydown',e=>{
   if(e.key==='Escape'){$('list').classList.remove('open');$('editor').classList.remove('open');if(document.body.classList.contains('big'))toggleWide()}
   if(e.target.matches('input:not([type=range]),select'))return
   if((e.ctrlKey||e.metaKey)&&e.code==='KeyZ'){e.preventDefault();$(e.shiftKey?'redo':'undo').click();return}
   if(e.ctrlKey||e.metaKey||e.altKey)return
   let action={Space:'play',KeyV:'big',KeyP:'screen',ArrowUp:'prev',ArrowDown:'next',Comma:'back',Period:'forth'}[e.code]
   if(action){e.preventDefault();$(action).click()}
   if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();walk(e.key==='ArrowLeft'?-1:1)}
 })
}
async function init(){
 html($('mark'),list(glyph,p=>'<path d="'+p+'"></path>'))
 html($('tabs'),list(tabNames,(n,i)=>btn('tab'+i,n)));tabNames.forEach((_,i)=>on('tab'+i,()=>{tab=i;panel();$('tools').scrollTop=0}))
 E=await setup($('view'),P)
 initQueue();initBanks();linkControls();changeCam('hero');resize();tick();panel()
 new ResizeObserver(resize).observe($('viewport'))
 let previous=performance.now()
 function frame(ms){
   let dt=(ms-previous)/1000;previous=ms
   if(playing){
    const cur=pages[show];t+=Math.min(dt,.35)*parseFloat($('speed').value)
    if(loop&&t>=cur.end)t=cur.start+(t-cur.end)%cur.duration
    if(t>=total){t=total-1/24;play(false);if(clip?.state==='recording')clip.stop()}
   }
   if(playing||dirty||refresh){
    tick()
    const q=E.sample(t,modified||held?draft:null)
    E.render(q);dirty=false
    if(external&&!external.closed&&drawctx){
     const c=drawctx.canvas;if(c.width!==$('view').width||c.height!==$('view').height){c.width=$('view').width;c.height=$('view').height}
     drawctx.drawImage($('view'),0,0)
    }
   }
   if(clip&&clip.state==='recording'&&ms-recStart>300000)clip.stop()
   requestAnimationFrame(frame)
 }
 frame(previous);$('spinner').hidden=true
}
init().catch(e=>{console.error(e);fill($('spinner'),'请在支持 WebGL 2 的浏览器中打开并启用图形加速')})

