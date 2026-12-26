import bpy,math
from mathutils import Vector as V
from math import sin,cos,pi,tau
D=bpy.data;sc=bpy.context.scene;O=D.objects
def capture(tag,label,p,t,lens,ap=0):
 n=tag+'  /  '+label
 if n in O:return O[n]
 d=D.cameras.new(n);o=O.new(n,d);cg.objects.link(o)
 w=lambda q:V((q[0],-q[2],q[1]))
 z=w(t)-w(p);o.location=w(p);o.rotation_euler=z.to_track_quat('-Z','Y').to_euler()
 d.clip_start=.012;d.clip_end=920;d.passepartout_alpha=1;d.display_size=.25
 d.lens=lens;d.sensor_width=36
 if ap:
  d.dof.use_dof=True;d.dof.focus_distance=z.length;d.dof.aperture_fstop=ap;d.dof.aperture_blades=9
 return o
def orbit(a,r,h):return (sin(a)*r,h,cos(a)*r-1.4)
cg=D.collections.get('40  /  实体结构 · 近景与台下视角')
if cg is None:
 cg=D.collections.new('40  /  实体结构 · 近景与台下视角');sc.collection.children.link(cg)
capture('M01','斜视舷沿',orbit(.094,30.8,29.66),orbit(.272,26.47,28.22),49,5.0)
capture('M02','像素与腰灯',orbit(.18,28.27,28.66),orbit(.215,26.55,28.25),53,6.3)
capture('M03','折页与模组',(30.75,11.88,2.18),(30.3,11.52,.187),60,6.3)
capture('M04','内场第一排',(-4.2,1.41,48),(0,16.6,-2),21.6)
capture('M05','下层灯盘',(9.55,3.5,21.9),(2,23.8,1.23),21.1)
capture('M06','延伸台前沿',(-8.21,.63,65.13),(-1.78,-.22,59.1),36,6.3)
capture('M07','侧屏与灯桥',(39,16.05,18.7),(47.9,16.46,3.12),38,6)
capture('M08','边缘与板缝',(-5.64,1.07,21.1),(-3.46,.15,18.67),50,5.6)
capture('M09','主看台 · 组曲',(-16,4.28,86),(0,14.96,.36),27.6)
capture('M10','内圈悬臂',(-8.7,14.52,10.62),(0,22.51,5),34,6.3)

capture('M11','腰灯侧视',orbit(.211,28.79,28.96),orbit(.183,26.52,28.27),53,7.1)
capture('M12','模组和遮光檐',(30.01,10.95,.684),(29.92,10.88,.101),66,8.5)
capture('M13','升降舱与内环',(-4.61,9.3,11.8),(-.3,17,0),37,7.1)
capture('M14','现场竖向画幅',(40.4,11.68,43.6),(31,11.3,0),26)
from pathlib import Path
import os;W=Path(__file__).resolve().parent
def cam(id):return next(ob for ob in sc.objects if ob.type=='CAMERA' and ob.name.startswith(id+'  /'))
if os.environ.get('PLATES'):
 rr=sc.render;rr.resolution_percentage=100;rr.image_settings.file_format='PNG';rr.image_settings.color_depth='8'
 sc.cycles.device='CPU'
 if os.environ.get('METAL'):
  pref=bpy.context.preferences.addons['cycles'].preferences
  pref.compute_device_type='METAL';pref.refresh_devices()
  if any(d.type=='METAL' for d in pref.devices):
   for d in pref.devices:d.use=(d.type=='METAL')
   sc.cycles.device='GPU'
 for record in os.environ['PLATES'].split(','):
  label,c,seconds,w,n=record.split('/')
  sc.frame_set(int(float(seconds)*24)+1);sc.camera=cam(c);rr.resolution_x=int(w);rr.resolution_y=round(int(w)*9/16);sc.cycles.samples=int(n);sc.cycles.adaptive_min_samples=min(int(n),4)
  rr.filepath=str(W/'../对比'/(label+'.png'));print('STILL',rr.filepath,flush=True)
  bpy.ops.render.render(write_still=True)

