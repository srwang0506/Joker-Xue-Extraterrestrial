# Silent portrait stills of the stage itself, never footage of the performers.
import bpy,math
from pathlib import Path
from mathutils import Vector
here=Path(__file__).parent;S=bpy.context.scene
(here/'转播').mkdir(exist_ok=True)
def frameidx(j,sec,p,t,f):
 d=bpy.data.cameras.new('临时转播');o=bpy.data.objects.new('转播',d);S.collection.objects.link(o);o.location=p
 o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();d.lens=f;d.sensor_width=36;d.clip_start=.03;d.clip_end=1000
 S.frame_set(round(sec*24)+1);S.camera=o
 rr=S.render;rr.resolution_percentage=100;rr.resolution_x=540;rr.resolution_y=960
 rr.image_settings.file_format='PNG';rr.image_settings.color_depth='8'
 S.cycles.device='CPU';S.cycles.samples=5;S.cycles.adaptive_min_samples=3
 rr.filepath=str(here/'转播'/f'{j}.png');bpy.ops.render.render(write_still=True)
for item in [(36,205,(-8,-38,2),(0,0,17),32),(37,217,(1,-14,3),(0,1.4,16.3),29),(38,251,(-1,-13,7),(0,0,14),32),(39,270,(9,-23,4),(0,.2,15),39),(40,389,(6,-73,5),(0,0,14),56),(41,465,(-12,-50,5),(0,0,16),44),(42,406,(-1,-63,2),(0,0,17),48),(45,10022,(9,-68,6),(0,0,13),56)]:
 frameidx(*item)
