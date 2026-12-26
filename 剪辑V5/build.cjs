const fs=require('fs'),es=require('esbuild'),path=require('path')
process.chdir(__dirname)
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),source='../源码/',img=(p,t='jpeg')=>'data:image/'+t+';base64,'+fs.readFileSync(p).toString('base64')
const P={model:read(source+'scene.json'),bake:read('build/tracks.json'),samples:read(source+'samples.json'),line:read(source+'timeline.json'),geom:fs.readFileSync(source+'scene.gz').toString('base64'),side:{},art:[]}
for(let i=0;i<20;i++)P.art.push(img(source+'art/'+String(i).padStart(2,'0')+'.jpg'))
for(let i=0;i<14;i++)P.art.push(img('../Blender/多机位校正/脚本/画幅/'+i+'.jpg'))
for(let i=34;i<48;i++)P.art.push(img('../Blender/飞船校准/脚本/画幅/'+i+'.jpg'))
for(let i of [36,37,38,39,40,41,42,45]){P.side[i]=P.art.length;P.art.push(img('../Blender/飞船校准/脚本/转播/'+i+'.png','png'))}
const bundle=es.buildSync({bundle:true,write:false,nodePaths:[...(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean),path.resolve('../源码/node_modules')],entryPoints:['movie.mjs'],format:'iife',minify:true}).outputFiles[0].text
fs.writeFileSync('build/film.html','<!DOCTYPE html><html lang=zh-CN><meta charset=utf-8><title>天外来物</title><body style="margin:0;background:black"><canvas id="view"></canvas><script>const P_ALL='+JSON.stringify(P)+';\n'+bundle.replace(/<[/]script/ig,'<\\/script')+'</script></body></html>')
