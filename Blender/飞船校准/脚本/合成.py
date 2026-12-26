from pathlib import Path
import bpy,os
W=Path(__file__).resolve().parent;S=bpy.context.scene;D=bpy.data
assert S['精修版本']=='4.0'
output=Path(os.environ.get('TWW_V5_OUT',str(W/'../../天外来物_飞船校准版.blend'))).resolve()
assert output!=Path(D.filepath).resolve() and output.suffix=='.blend' and not output.exists()
def apply(name):
 f=W/(name+'.py')
 scope={} if name in ('v5shape','v5wings') else globals()
 scope['__file__']=str(f)
 exec(compile(f.read_text(),str(f),'exec'),scope)
 tx=D.texts.new('V5  /  '+f.name);tx.write(f.read_text());tx.cursor_set(0)
 bpy.context.view_layer.update()
for task in ['v5shape','v5wings','时序','舱体','投影','补光','相机','看台']:apply(task)
for key,file in [('使用说明',W/'../使用说明.txt'),('舞台侧栏.py',W/'中控台.py'),('七机位时间索引',W/'../参考/新机位/七机位时间索引.tsv'),('现场核对依据',W/'../参考/新机位/现场核对.md')]:
 tx=next((x for x in D.texts if key in x.name),None) or D.texts.new(key)
 tx.clear();tx.write(file.read_text(encoding='utf-8-sig'));tx.cursor_set(0);tx.use_module=False
S.name='天外来物　/　北京 · 飞船校准'
S['精修版本']='5.0';S['飞船版本']='5.0';S['机位数']=len([o for o in S.objects if o.type=='CAMERA'])
S['校正机位数']=7;S['实拍取点数']=54;S['开场预览帧']=4921
S.camera=cam('F01');S.frame_set(4921);bpy.context.view_layer.update()
S.render.filepath='//飞船校准/单帧/北京_';S.render.resolution_percentage=75;S.render.image_settings.color_depth='16'
S.render.image_settings.file_format='PNG';S.render.use_persistent_data=False
S.cycles.preview_samples=10;S.cycles.use_preview_denoising=True
for group in [rig,cg]:group.color_tag='COLOR_05'
for a in (a for scr in D.screens for a in scr.areas if a.type=='VIEW_3D'):
 sp=a.spaces.active;sp.use_local_camera=False;sp.camera=S.camera;sp.overlay.show_overlays=False
 sp.region_3d.view_rotation=S.camera.matrix_world.to_quaternion()
 sp.region_3d.view_camera_offset=(0.,0.);sp.region_3d.view_camera_zoom=12.
 sp.region_3d.view_perspective='CAMERA';sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='MATERIAL'
for i in D.images:
 if i.source=='FILE':assert i.packed_file,i.name
print('V5 BUILD',len(S.objects),len(D.meshes),len(D.materials),len(D.images),S['机位数'],S.camera.name,S.frame_current,flush=True)
assert S['机位数']==90 and len(S.timeline_markers)==55
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
print('SAVED',output.name,output.stat().st_size,flush=True)
