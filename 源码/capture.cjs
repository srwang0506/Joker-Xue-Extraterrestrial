const {chromium}=require('playwright'),path=require('path'),fs=require('fs')
;(async()=>{
process.chdir(__dirname)
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']})
try{
const page=await browser.newPage({viewport:{width:1920,height:1080}})
page.on('pageerror',err=>console.error(err))
page.on('console',msg=>console.log(msg.text().slice(0,1200)))
await page.goto(require('url').pathToFileURL(path.resolve('movie.html')).href)
await page.waitForFunction(()=>window.ready,undefined,{timeout:60000})
console.log('ready')
if(process.argv[2]==='test'){
 for(let [id,t] of Object.entries({hero:308,rail:2560,west:3538,carousel:4436,horse:4905,top:5210,center:8036,ship:4793,led:10213,tower:2710,drums:6890,piano:2567})){
 const url=await page.evaluate(([id,t])=>{E.angle(id);E.render(E.sample(t));return document.querySelector('canvas').toDataURL('image/jpeg',.95)},[id,t])
 fs.writeFileSync('refwork/'+id+'.jpg',Buffer.from(url.split(',')[1],'base64'))
 }
}else await eval('(async()=>{'+fs.readFileSync('export.txt','utf8')+'})()')
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
