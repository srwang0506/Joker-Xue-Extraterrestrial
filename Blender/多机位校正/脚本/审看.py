cg=collection('30  /  观众席参照机位')
def eye(tag,desc,p,q,lens):
 n=tag+'  /  '+desc;d=D.cameras.new(n);o=obj(n,d,cg,None,world(p))
 o.rotation_euler=(world(q)-world(p)).to_track_quat('-Z','Y').to_euler()
 d.lens=lens;d.sensor_width=36;d.clip_start=.06;d.clip_end=840;d.passepartout_alpha=1;d.display_size=.52
 return o
ea=eye('B01','右侧高台 · 开场',(48,20.1,108),(8,10.2,1),26.5)
eb=eye('B02','内场中轴 · 着舰',(0,1.28,85),(0,14.9,0),29.2)
eye('B03','侧向七扇 · 翼屏',(61,14.1,66),(23,12.35,1),24)
eye('B04','舱底 · 外环与副盘',(-14.56,1.25,25),(0,23.7,0),24)
eye('B05','侧塔 · 屏间灯桥',(35,8.9,18),(44.8,10.14,3.17),40)
eye('B06','前排仰视 · 接驳口',(3.1,6.24,7.36),(0,20,-2),20.8)
eye('B07','看台远端 · 转播塔',(18.4,9.65,130.6),(0,3.5,0),25.8)
eye('B08','环壁 · 腰线透镜',(16.6,27.89,29.4),(11.62,27.85,21),52)
eye('B09','全宽 · 看台中区',(0,12.4,109),(0,11.8,1),26.7)
eye('B10','正中偏左 · 灯肋',(-9,2.4,56),(0,18.5,1),21.3)
sc.camera=eb;sc.frame_set(1+24*206)
sc['机位数']=len([o for o in sc.objects if o.type=='CAMERA']);sc['开场预览帧']=sc.frame_current
sc['建模说明']='北京 7 月 14 日分段时间轴，7 月 12 至 20 日现场预览图交叉校准。舞台尺寸、屏幕特效、灯位、运动时间均为视觉重建。无人物、音轨或演唱会视频。'
sc.render.filepath='//多机位校正/对照/审看_';sc.render.engine='CYCLES'
sc.cycles.preview_samples=12;sc.cycles.samples=64;sc.cycles.use_denoising=True
for c in sc.collection.children:
 if c.name[:2].isdigit():c.color_tag='COLOR_%02d'%(1+int(c.name[:2])%8)
for screen in D.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.camera=sc.camera;sp.overlay.show_overlays=False
   sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=13.
   sp.region_3d.view_distance=85.;sp.region_3d.view_rotation=sc.camera.matrix_world.to_quaternion()
   sp.region_3d.view_location=(0,0,14.9);sp.region_3d.view_camera_offset=(0,0)
   sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='MATERIAL'
   sp.region_3d.view_perspective='CAMERA'
   sp.clip_end=1000
bpy.context.view_layer.update()
for im in D.images:
 if im.source=='FILE':assert im.packed_file,im.name
for key,file in [('使用说明',W/'../使用说明.txt'),('舞台侧栏.py',W/'中控台.py')]:
 tx=next(t for t in D.texts if key in t.name);tx.clear();tx.write(file.read_text());tx.cursor_set(0);tx.use_module=False
for name in ['v3.py','放映.py','翼幕.py','折页.py','飞行与台口.py','照明.py','复核.py','遮幕.py','v3ship.py','v3pylon.py','v3relay.py','v3hanging.py','v3stands.py','审看.py']:
 if not (W/name).exists():continue
 tx=D.texts.new('V3  /  '+name);tx.write((W/name).read_text())
dest=Path(os.getenv('V3_PATH',str(W/'../临时/校正试装.blend'))).resolve()
assert dest!=Path(bpy.data.filepath).resolve() and dest.suffix=='.blend'
assert not dest.exists() or dest.parent==(W/'../临时').resolve(),dest
bpy.context.preferences.filepaths.save_version=0
print('FINISHED',len(sc.objects),len(D.materials),len(D.images),sc.camera.name,sc.frame_current,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
