"""Read the actual H.264 output and check luminance, timing, and frame-to-frame motion."""
from pathlib import Path
import os, subprocess as sp, json, statistics, time,sys
root=Path(__file__).resolve().parent/'build'
ff=os.environ.get('FF','ffmpeg')
def analyse(src):
 cmd=[ff,'-nostdin','-v','error','-xerror','-threads','3','-i',str(src),'-filter_threads','1','-map','0:v:0','-vf','scale=80:45:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
 black=[];similar=[];flat=[];n=0;previous=None
 with sp.Popen(cmd,stdout=sp.PIPE) as proc:
  while True:
   pixels=proc.stdout.read(80*45)
   if not pixels:break
   assert len(pixels)==3600
   bottom=min(pixels);top=max(pixels)
   if top<15:black.append(n)
   if top-bottom<20:flat.append(n)
   if pixels==previous:similar.append(n)
   previous=pixels;n+=1
  assert proc.wait()==0
 return dict(n=n,black=black,still=similar,flat=flat)
if __name__=='__main__':
 if '--master' in sys.argv:
  q=analyse(root.parent.parent/'天外来物_飞船校准版_10分钟.mp4');assert q['n']==14400
  print(str(q)[:900]);(root/'master.json').write_text(json.dumps(q))
  assert not any(12<=f<14388 for f in q['flat']) and len(q['still'])<6
  raise SystemExit()
 (root/'qa').mkdir(exist_ok=True)
 for i in range(1,56):
  s=root/'shots'/f'{i:02}.h264';m=s.with_suffix('.json')
  start=time.monotonic()
  while '--wait' in sys.argv and not m.exists() and time.monotonic()-start<240:time.sleep(.7)
  if not m.exists():break
  p=root/'qa'/m.name
  if p.exists() and p.stat().st_mtime>m.stat().st_mtime:continue
  q=analyse(s);q['size']=s.stat().st_size;data=json.loads(m.read_text());assert q['n']==data['count']
  print(i,q['n'],q['black'][:10],q['flat'][:10],q['still'][:10],flush=True)
  p.write_text(json.dumps(q))
