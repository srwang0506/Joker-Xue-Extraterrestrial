# Finalise the native setup. Never modify the source file.
D=bpy.data;sc=bpy.context.scene
sc.name='天外来物  /  鸟巢舞台 · 精修'
sc.camera=cam('D21');sc.frame_set(108673)
sc['精修版本']='2.0';sc['机位数']=len([o for o in sc.objects if o.type=='CAMERA'])
sc['开场预览帧']=sc.frame_current
sc['分区画幅']=17;sc['跟随地灯']=72
sc['建模说明']='舞台结构和设备为纯舞美重建。灯位、装饰、设备、转台机械及尺寸依据资料推定。'
sc.render.engine='CYCLES';sc.render.resolution_percentage=100;sc.render.resolution_x=2560;sc.render.resolution_y=1440
sc.render.filepath='//精修/静帧/天外来物_';sc.render.image_settings.file_format='PNG'
sc.render.fps=24;sc.render.use_persistent_data=False
sc.cycles.samples=48;sc.cycles.preview_samples=10
sc.cycles.device='CPU'
sc.render.image_settings.color_depth='16';sc.render.image_settings.color_mode='RGB'
sc.cycles.use_preview_denoising=True
sc.cycles.preview_denoising_start_sample=1
sc.tool_settings.use_keyframe_insert_auto=False
bpy.ops.object.select_all(action='DESELECT');desk.select_set(True);bpy.context.view_layer.objects.active=desk
desk.show_name=False;desk.show_in_front=False
for c in sc.collection.children:
 num=c.name.split('  /')[0]
 if num.isdigit():c.color_tag='COLOR_%02d'%(1+int(num)%8)
for o in sc.objects:
 if o.type=='CAMERA':
  o.data.passepartout_alpha=1;o.data.display_size=.51
 if o.name.startswith(('光区 ','局部散射','霭  /')):o.hide_select=True
for objview in sc.objects:
 if '屏幕编号' in objview:
  me=objview.data
  me.uv_layers['画幅'].active_render=True
  me.uv_layers.active=me.uv_layers['画幅']
for n in ['birdNest','lightsticks','stageGrid','lighting','carousel','piano','drums','pod','shipHull','spire','stageTurntable','stageDeck']:
 O[n].empty_display_size=.145
for s in D.screens:
 for a in s.areas:
  sp=a.spaces.active
  if a.type=='VIEW_3D':
   sp.use_local_camera=False;sp.camera=sc.camera
   sp.overlay.show_overlays=False;sp.show_gizmo=False
   sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='TEXTURE'
   sp.shading.background_type='VIEWPORT';sp.shading.background_color=(.01,.012,.02)
   sp.shading.show_object_outline=False;sp.shading.show_specular_highlight=True
   sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
   sp.shading.curvature_ridge_factor=1.3;sp.shading.curvature_valley_factor=1.55
   sp.shading.cavity_ridge_factor=.58;sp.shading.cavity_valley_factor=1.45
   sp.shading.show_shadows=True;sp.shading.shadow_intensity=.42
   sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_distance=61.7;sp.region_3d.view_location=(0,-.2,14.95)
   sp.region_3d.view_rotation=sc.camera.matrix_world.to_quaternion();sp.region_3d.view_camera_offset=(0,0);sp.region_3d.view_camera_zoom=21.
   sp.clip_start=.012;sp.clip_end=1300
  elif a.type=='PROPERTIES':
   try:sp.context='OBJECT'
   except:pass
guide=next(t for t in D.texts if '使用说明' in t.name)
guide.clear();guide.write((W/'说明.txt').read_text());guide.cursor_set(0)
script=D.texts.new('01  /  舞台侧栏.py');script.write((W/'中控台.py').read_text());script.use_module=False;script.cursor_set(0)
for s in D.screens:
 for a in s.areas:
  if a.type=='TEXT_EDITOR':a.spaces.active.text=guide
for m in D.images:
 if m.source=='FILE':assert m.packed_file,m.name
for n in range(1,18):
 old=D.images.get('%02d.jpg'%n)
 if old and old.users<=1:old.use_fake_user=False
bpy.context.view_layer.update()
assert sc['机位数']==47 and len(sc.timeline_markers)==55
assert all(o.data.type in {'PERSP','ORTHO','PANO','CUSTOM'} for o in sc.objects if o.type=='CAMERA')
print('FINAL',len(sc.objects),len(D.meshes),len(D.materials),len(D.images),sc.frame_current,sc.camera.name,flush=True)
dest=Path(os.environ.get('STAGE_OUT',str(W/'../../天外来物_舞台精修.blend'))).resolve()
assert dest!=Path(bpy.data.filepath).resolve()
assert dest.suffix=='.blend'
if dest.exists():assert os.environ.get('STAGE_WIP')=='1'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('SAVED STAGE',str(dest),dest.stat().st_size,flush=True)

