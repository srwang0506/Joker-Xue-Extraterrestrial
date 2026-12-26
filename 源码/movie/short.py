"""Short chapter reel. Stream-copy the first two seconds of each piece."""
from assemble import base,meta,chapters,ff
import subprocess as sp, os, shutil, json
names=chapters(meta.read_text())
frames=0
notes=[';FFMETADATA1']
index=base/'chapters'/'quick.ffmetadata'
paths=[]
for i,(a,b,name) in enumerate(names,1):
  path=base/'shots'/f'{i:02d}.h264'
  n=min(48,int(b-a))
  notes.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={frames}',f'END={frames+n}',f'title={name}'])
  frames+=n;paths.append((path,n))
index.write_text('\n'.join(notes)+'\n')
temp=base/'quick.partial.mp4'
dest=base/'55段舞美速览.mp4'
cmd=[ff,'-nostdin','-v','error','-xerror','-r','24','-f','h264','-i','pipe:0','-f','ffmetadata','-i',str(index),'-map','0:v:0','-map_chapters','1','-c:v','copy','-an','-bsf:v','setts=pts=N:dts=N:duration=1','-video_track_timescale','12288','-movie_timescale','24000','-metadata','title=天外来物 · 北京场舞美速览','-movflags','+faststart','-y',str(temp)]
with sp.Popen(cmd,stdin=sp.PIPE) as proc:
  for path,n in paths:
    with sp.Popen([ff,'-nostdin','-v','error','-xerror','-f','h264','-r','24','-i',str(path),'-frames:v',str(n),'-c','copy','-f','h264','pipe:1'],stdout=sp.PIPE) as pick:
        shutil.copyfileobj(pick.stdout,proc.stdin,2**18)
        assert pick.wait()==0
  proc.stdin.close()
  assert proc.wait()==0
md=sp.check_output([ff,'-v','error','-i',str(temp),'-f','ffmetadata','-'],text=True)
assert chapters(md)==chapters(index.read_text())
stats=sp.check_output([ff,'-v','error','-xerror','-nostats','-progress','pipe:1','-i',str(temp),'-map','0:v:0','-c','copy','-f','null','-'],text=True)
assert f'frame={frames}\n' in stats
print(frames,frames/24,'seconds',dest)
temp.replace(dest)

