"""Build a 24 fps edit and bake the evaluated V5 control tracks for each selected frame.
Run in Blender with 天外来物_飞船校准版.blend open. No changes to the project."""
import bpy,math,json,ast
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
out=here/'build';out.mkdir(exist_ok=True)
s=bpy.context.scene;O=bpy.data.objects
assert s['飞船版本']=='5.0'
timeline=json.loads(bpy.data.texts['timeline.json'].as_string())
episodes=timeline['shows']
edges=[round(i['start']*14400/10279) for i in episodes]+[14400]
edits={1:82,2:62,3:430,4:912,7:168,13:231,52:98,53:149,54:602,55:200}
sizes=[edits.get(i+1,b-a) for i,(a,b) in enumerate(zip(edges,edges[1:]))]
assert sum(sizes)==14400, (sum(sizes),sizes)
speed={3:[(120,132),(202,155),(272,176),(414,186.7)],4:[(153,213),(222,238),(324,264),(475,326),(621,381),(730,440)],5:[(88,541)],54:[(205,10015),(355,10107)]}
cue=[]
for label in ['同步  /  鸟巢场补充轨','航时  /  北京场 · 24 帧校正']:
 for c in O[label].animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  cue.append((c.data_path[2:-2],c))
def stamp(n):
 return f'{n//86400:02d}:{n//1440%60:02d}:{n//24%60:02d}:{n%24:02d}'
frames=[];names=['t']+[k for k,c in cue]
tsv=['序号\t节目\t开始时码\t结束时码\t入点帧\t出点帧（不含）\t原场入点秒\t原场时长秒']
tags=[';FFMETADATA1']
for chapter,n in zip(episodes,sizes):
 i=chapter['id'];begin=chapter['start'];end=begin+chapter['duration']
 pairs=[(0,begin)]+speed.get(i,[])+[(n,end)]
 first=len(frames)
 for (a,t0),(b,t1) in zip(pairs,pairs[1:]):
  for r in range(a,b):
   f=1+min(end*24-1,round((t0+(t1-t0)*((r-a)/(b-a)))*24))
   frames.append([round((f-1)/24,6)]+[round(c.evaluate(f),5) for k,c in cue])
 title=chapter['title']
 tags.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={first}',f'END={first+n}',f'title={i:02d} {title}'])
 tsv.append(f'{i:02d}\t{title}\t{stamp(first)}\t{stamp(first+n)}\t{first}\t{first+n}\t{begin}\t{end-begin}')
(out/'chapters.ffmeta').write_text('\n'.join(tags)+'\n')
(here/'十分钟版章节表.tsv').write_text('\n'.join(tsv)+'\n',encoding='utf-8-sig')
panels=[];wash=[]
def vec(v):return [round(x,7) for x in v]
def tr(o):return [vec(o.location),vec(o.rotation_euler),vec(o.scale)]
for obj in s.objects:
 i=obj.get('屏幕编号',obj.get('从属于翼屏',-1))
 if not 0<=i<=30:continue
 mesh=obj.data
 assert len(mesh.vertices)==4,(i,len(mesh.vertices))
 local=[vec((obj.matrix_local@mesh.vertices[l.vertex_index].co)) for l in mesh.loops]
 def uv(name):return [vec(a.vector) for a in mesh.uv_layers[name].uv]
 panels.append(dict(id=i,hinge=tr(obj.parent) if '从属于翼屏' in obj else None,pos=local,uv=uv('UVMap'),live=uv('现场分区'),same=uv('同向分区'),ray=uv('光轨分区'),pivot=vec(mesh.attributes['平缓推近'].data[0].vector),focus=vec(mesh.attributes['光轨消点'].data[0].vector)))
for i in range(1,29):wash.append(tr(O[f'洗墙  /  第 {i:02d} 组']))
walls=[tr(O['wall'+str(i)]) for i in range(31)]
cams=[]
for l in (here/'../Blender/飞船校准/脚本/相机.py').read_text().splitlines():
 if l.startswith("camera('F"):
  key,label,p,t,lens=ast.literal_eval(l[6:])
  cams.append(dict(id=key,name=label,p=p,target=t,fov=math.degrees(2*math.atan(36/2*9/16/lens))))
assert len(panels)==59 and len(cams)==12
print('angles',walls[1],walls[8],panels[-1],flush=True)
(out/'tracks.json').write_text(json.dumps(dict(fields=names,frames=frames,sizes=sizes,panels=panels,walls=walls,wash=wash,cams=cams,ret=O[s['当前总控']]['48 两翼内折']),ensure_ascii=False,separators=(',',':')))
print('baked',len(frames),len(panels),len(names),len(sizes))
