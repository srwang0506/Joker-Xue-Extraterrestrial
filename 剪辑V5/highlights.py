"""Cut a 36 second, silent trailer from the delivery master using exact frame numbers."""
from pathlib import Path
import csv,subprocess as sp,os
w=Path(__file__).resolve().parent
ff=os.environ.get('FF','ffmpeg')
rows=list(csv.reader((w/'十分钟版章节表.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'))[1:]
# Each tuple holds one-based chapter, zero-based offset, frame count.
parts=[[1,0,62],[3,303,112],[4,0,60],[4,83,68],[4,224,82],[11,266,51],[18,5,50],[19,24,32],[32,300,36],[38,83,32],[38,143,33],[39,135,36],[49,0,50],[54,0,66],[54,370,42],[55,148,52]]
r=[]
for id,first,n in parts:
 t=int(rows[id-1][4])+first
 assert t+n<=int(rows[id-1][5])
 r.append(f'between(n,{t},{t+n-1})')
assert sum(n for _,_,n in parts)==864
src=w.parent/'天外来物_飞船校准版_10分钟.mp4'
dest=w.parent/'天外来物_飞船校准版_36秒预览.mp4'
pending=w/'build/trailer.partial.mp4'
flt="select='"+'+'.join(r)+"',settb=expr=1/24,setpts=N,scale=1280:720:flags=lanczos,format=yuv420p"
sp.run([ff,'-nostdin','-v','error','-xerror','-y','-threads','4','-i',str(src),'-map','0:v:0','-map_chapters','-1','-map_metadata','-1','-vf',flt,'-an','-c:v','libx264','-b:v','4200k','-maxrate','6300k','-bufsize','8400k','-r','24','-fps_mode','cfr','-bf','0','-bsf:v','setts=pts=N:dts=N:duration=1','-video_track_timescale','12288','-movie_timescale','24000','-preset','fast','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart','-metadata','title=天外来物 · 北京场舞台预演 | 36 秒','-g','48',str(pending)],check=True)
md=sp.run([ff,'-nostdin','-hide_banner','-xerror','-i',str(pending),'-progress','pipe:1','-f','null','-'],text=True,capture_output=True,check=True)
assert 'frame=864\n' in md.stdout and 'Duration: 00:00:36.00' in md.stderr and 'Audio:' not in md.stderr
if dest.exists():raise FileExistsError(dest)
pending.replace(dest);print(dest.name,dest.stat().st_size)
