from pathlib import Path
import bpy, json
W=Path(__file__).resolve().parent
S=bpy.context.scene
if not any(o.name.startswith('G01  /') for o in S.objects):exec((W/'看台.py').read_text())
r=S.render;r.resolution_percentage=100;r.resolution_x=576;r.resolution_y=324;r.image_settings.file_format='PNG';r.image_settings.color_depth='8'
S.cycles.device='CPU';S.cycles.samples=3;S.cycles.adaptive_min_samples=2;S.cycles.max_bounces=2;S.cycles.use_denoising=True;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=1;r.use_persistent_data=True
for i in (1,4,5,3,7,2,6):
 code=f'G{i:02}';o=next(o for o in S.objects if o.name.startswith(code+'  /'));dest=W.parent/'实渲'/(code+'.png')
 if dest.exists():continue
 S.camera=o;S.frame_set(o['拟合参考帧']);r.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
