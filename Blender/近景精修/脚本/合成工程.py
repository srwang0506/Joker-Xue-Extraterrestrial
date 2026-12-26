"""Read the intact V3 model, run the V4 passes and write a separate blend."""
import bpy,os
from pathlib import Path
D=bpy.data;S=bpy.context.scene
W=Path(__file__).resolve().parent
assert S['精修版本']=='3.0' and '近景版本' not in S
out=Path(os.environ.get('STAGE_V4',str(W/'../../天外来物_近景精修版.blend'))).resolve()
assert out.suffix=='.blend' and not out.exists(),out
assert out!=Path(D.filepath).resolve()
def apply(name):
 file=W/(name+'.py')
 src=file.read_text()
 exec(compile(src,str(file),'exec'),dict(__file__=str(file),__name__='__main__'))
 tx=D.texts.new('V4  /  '+file.name);tx.write(src);tx.cursor_set(0)
 bpy.context.view_layer.update()
for name in ['v4rim','v4rig','屏体','场光','v4deck','机位']:apply(name)
for key,file in [('使用说明',W/'../使用说明.txt'),('舞台侧栏.py',W/'中控台.py')]:
 tx=next(t for t in D.texts if key in t.name);tx.clear();tx.write(file.read_text());tx.cursor_set(0);tx.use_module=False
S.name='天外来物　/　北京 · 近景精修'
S['近景版本']='4.0';S['精修版本']='4.0';S['机位数']=len([o for o in S.objects if o.type=='CAMERA'])
assert S['机位数']==71
S['开场预览帧']=107041;S.camera=next(o for o in S.objects if o.type=='CAMERA' and o.name.startswith('M09  /'))
S.frame_set(107041);bpy.context.view_layer.update()
S.render.filepath='//近景精修/单帧/天外来物_'
S.render.resolution_percentage=75;S.render.image_settings.color_depth='16'
for col in S.collection.children:
 if col.name[:2].isdigit() and int(col.name[:2])>=39:col.color_tag='COLOR_%02d'%(int(col.name[:2])%8+1)
for area in (a for screen in D.screens for a in screen.areas if a.type=='VIEW_3D'):
 sp=area.spaces.active;sp.use_local_camera=False;sp.camera=S.camera;sp.overlay.show_overlays=False
 sp.region_3d.view_rotation=S.camera.matrix_world.to_quaternion()
 sp.region_3d.view_camera_offset=(0.,0.);sp.region_3d.view_camera_zoom=12.
 sp.region_3d.view_perspective='CAMERA';sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='MATERIAL'
for im in D.images:
 if im.source=='FILE':assert im.packed_file,im.name
for t in (n for n in D.node_groups if '发光面  /  点阵' in n.name):
 assert t.outputs if hasattr(t,'outputs') else len(t.nodes)>50
print('V4 ASSEMBLY',len(S.objects),len(D.meshes),len(D.materials),len(D.images),S.camera.name,S.frame_current)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('V4 SAVED',out.stat().st_size,flush=True)

