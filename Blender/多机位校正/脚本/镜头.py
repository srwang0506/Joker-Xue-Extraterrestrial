import bpy,os,sys
from pathlib import Path
from mathutils import Vector as V
W=Path(__file__).resolve().parent;sc=bpy.context.scene
def at(name,p,q,f,ap=0):
 def w(u):return V((u[0],-u[2],u[1]))
 n='D'+name
 if n in bpy.data.objects:return bpy.data.objects[n]
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);cg.objects.link(o);o.location=w(p);o.rotation_euler=(w(q)-w(p)).to_track_quat('-Z','Y').to_euler()
 d.lens=f;d.sensor_width=36;d.clip_start=.035;d.clip_end=900;d.passepartout_alpha=1
 if ap:d.dof.use_dof=True;d.dof.focus_distance=(w(q)-w(p)).length;d.dof.aperture_fstop=ap;d.dof.aperture_blades=9
 return o
if '10  /  精修取景' not in bpy.data.collections:
 cg=bpy.data.collections.new('10  /  精修取景');sc.collection.children.link(cg)
 at('01  /  主舞台',(-2.5,2.54,62),(0,13.75,0),27)
 at('02  /  舰桥仰视',(-13,3,29),(0,18.6,-.7),26)
 at('03  /  主阵列与屏幕',(-13,14.7,11),(-18.9,14.2,1.4),48,2.8)
 at('04  /  主轴',(0,7.5,83),(0,12.4,0),24)
 at('05  /  西侧看台',(-34,16,73),(0,10.5,6),23)
 at('06  /  台上视点',(14.5,1.35,9.8),(2,1.48,2.9),33,3.5)
 at('07  /  前排',(5.7,.13,21),(0,5,0),30,3.5)
 at('08  /  旋转台',(-8.6,1.3,16.4),(0,3.65,1),35,3.2)
 at('09  /  金属与织物',(41.6,19.49,6.63),(39.95,19.81,3.75),69,3)
 at('10  /  两翼背面',(-32.1,10.6,-5.2),(-29,10,0),43,3.4)
 at('11  /  舰底中枢',(-3,13,10),(1,20.78,0),26,4.5)
 at('12  /  马匹全身',(1.208,1.916,10.579),(-.117,1.37,7.19),37,3.5)
 at('13  /  鞍具和眼睛',(1.122,2.124,8.457),(.448,1.798,7.19),43,5.6)
 at('14  /  地灯',(7.42,1.015,13.2),(6.414,.336,11.69),45,4)
 at('15  /  返听',(6.39,.773,9.44),(7.306,.181,10.593),50,4)
 at('16  /  液压台侧面',(12.6,2.14,58.6),(0,.72,56),34)
 at('17  /  主舞台与台唇',(-6.3,1.86,35),(0,12.62,0),20)
 at('18  /  转台全身',(3.2,2.5,22.4),(0,6.12,1),29)
 at('19  /  中柱与斜撑',(-.83,2.66,14.5),(3.8,2.33,7),47,3)
 at('20  /  转台与主舰',(2.3,1.72,37.3),(0,13.1,0),23)
 at('21  /  中轴正视',(0,2.24,61.7),(0,14.95,.2),25)
 at('22  /  欲望之塔',(-7.5,2.88,26.2),(0,5.35,1),37)
 at('23  /  侧台斜视',(-34,6.2,32),(0,9.24,.2),24.5)
 at('24  /  主舰桁架',(7.8,15.12,12.4),(5.1,21.62,7.6),37,4.2)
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
  rr.filepath=str(W/'../对照'/(label+'.png'));print('STILL',rr.filepath,flush=True)
  bpy.ops.render.render(write_still=True)

