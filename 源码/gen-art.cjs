const fs=require('fs'),esbuild=require('esbuild'),{chromium}=require('playwright')
;(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
try{
const pg=await browser.newPage()
const code=esbuild.buildSync({entryPoints:['art.mjs'],bundle:true,write:false,globalName:"VFX"}).outputFiles[0].text
await pg.addScriptTag({content:code})
fs.mkdirSync('art',{recursive:true})
for(let i=0;i<20;i++){
 const data=await pg.evaluate(i=>VFX.artwork(i).toDataURL('image/jpeg',.93),i)
 fs.writeFileSync('art/'+String(i).padStart(2,'0')+'.jpg',Buffer.from(data.split(',')[1],'base64'))
}
}finally{await browser.close()}
})()
