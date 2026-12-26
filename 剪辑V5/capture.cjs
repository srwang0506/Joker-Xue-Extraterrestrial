const fs=require('fs'),path=require('path'),{chromium}=require('playwright')
process.chdir(__dirname+'/build')
;(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']})
try{
 const page=await b.newPage({viewport:{width:1920,height:1080}})
 const errors=[]
 page.on('pageerror',e=>{errors.push(e.message);console.error(e)})
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,260));console.log(m.text().slice(0,500))})
 await page.goto(require('url').pathToFileURL(path.resolve('film.html')).href,{timeout:120000})
 await page.waitForFunction(()=>window.ready||window.failure,undefined,{timeout:85000})
 if(await page.evaluate(()=>window.failure))throw Error('load')
 const plan=await page.evaluate(()=>window.plan)
 fs.writeFileSync('cuts.json',JSON.stringify(plan))
 fs.mkdirSync('shots',{recursive:true});fs.mkdirSync('proofs',{recursive:true})
 if(process.argv.includes('--proof')){
  for(let i=0;i<plan.length;i++)for(let [start,name,end] of plan[i]){
   let f=Math.floor((start+end)/2)
   let s=await page.evaluate(([i,f])=>window.preview(i,f),[i,f])
   fs.writeFileSync('proofs/'+String(i+1).padStart(2,'0')+'_'+String(f).padStart(3,'0')+'_'+name+'.jpg',Buffer.from(s.split(',')[1],'base64'))
   if(errors.length)throw Error(errors[0])
  }
  console.log('Previews ready')
  return
 }
 let from=+(process.env.FROM||1),to=+(process.env.TO||55)
 for(let i=from-1;i<to;i++){
  let stem='shots/'+String(i+1).padStart(2,'0')
  if(fs.existsSync(stem+'.json')&&fs.existsSync(stem+'.h264')&&JSON.parse(fs.readFileSync(stem+'.json')).size===fs.statSync(stem+'.h264').size)continue
  const start=Date.now()
  let m=await page.evaluate(i=>window.renderSection(i),i)
  if(errors.length)throw Error(errors[0])
  let fd=fs.openSync(stem+'.part','w')
  try{
   for(let a=0;a<m.size;a+=2**20){
    let s=await page.evaluate(a=>window.readChunk(a,a+2**20),a)
    fs.writeSync(fd,Buffer.from(s,'base64'))
   }
  }finally{fs.closeSync(fd)}
  if(fs.statSync(stem+'.part').size!==m.size)throw Error('write')
  fs.renameSync(stem+'.part',stem+'.h264')
  fs.writeFileSync(stem+'.json',JSON.stringify(m))
  await page.evaluate(()=>window.payload=null)
  console.log(i+1,'frames',m.end,'fps',Math.round(m.count*1000/(Date.now()-start)),new Date().toISOString())
 }
}finally{await b.close()}
})().catch(err=>{console.error(err);process.exit(1)})
