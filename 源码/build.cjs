const fs=require('fs'),esbuild=require('esbuild')
process.chdir(__dirname)
const movie=!!process.env.MOVIE
const read=f=>fs.readFileSync(f,'utf8'),json=f=>JSON.parse(read(f)),base=f=>fs.readFileSync(f).toString('base64')
const data={line:json('timeline.json'),samples:json('samples.json'),model:json('scene.json'),geom:base('scene.gz'),art:Array.from({length:20},(_,i)=>'data:image/jpeg;base64,'+base('art/'+String(i).padStart(2,'0')+'.jpg'))}
const script=esbuild.buildSync({entryPoints:[movie?'movie.mjs':'app.mjs'],write:false,format:'iife',minify:true,bundle:true}).outputFiles[0].text
const head=movie?'<style>body{margin:0;background:black}</style><canvas id="view"></canvas>':read('ui.html')+'<style>'+read('ui.css')+'</style>'
const html='<!DOCTYPE html><html lang=zh-CN><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1"><title>天外来物 · 舞美控制台</title><body>'+head+'<script>const P_ALL='+JSON.stringify(data)+';\n'+script.replaceAll('</script','<\\/script')+'</script></body></html>'
fs.writeFileSync(movie?'movie.html':'天外来物中控台.html',html)
console.log(html.length,'bytes',data.model.meshes.length,'meshes')
