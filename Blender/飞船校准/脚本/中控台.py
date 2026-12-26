"""只注册本次 Blender 会话的舞台工具栏。关闭程序后不驻留。"""
import bpy, json
from bpy.types import Panel,Operator,Menu
from bpy.props import StringProperty, IntProperty
points=[(4513, '外屏启亮'), (4633, '白光与舱口'), (4777, '白光与舱口'), (4921, '平台显露'), (5041, '平台显露'), (5185, '平台显露'), (5329, '平台显露'), (5473, '放射白线'), (5617, '两翼熄暗'), (5761, '两翼熄暗'), (5905, '分缝出现'), (6049, '分缝出现'), (6193, '分缝出现'), (6337, '竖列碎光'), (6481, '竖列碎光'), (6625, '竖列碎光'), (6769, '竖列碎光'), (6913, '碎光变密'), (7057, '碎光变密'), (7201, '碎光变密'), (7345, '碎光变密'), (7489, '碎光变密'), (7633, '第二轮光线'), (7777, '第二轮光线'), (7921, '第二轮光线'), (8065, '第二轮光线'), (8209, '第二轮光线'), (8353, '第二轮光线'), (8497, '低亮过渡'), (8641, '低亮过渡'), (8785, '低亮过渡'), (8929, '低亮过渡'), (9073, '低亮过渡'), (9217, '矩阵前压暗'), (9361, '白色灯阵'), (9505, '白色灯阵'), (9625, '青蓝轮廓'), (9769, '青蓝轮廓'), (9913, '青蓝轮廓'), (10057, '冷色点阵'), (10201, '冷色点阵'), (10345, '冷色点阵'), (10489, '冷色点阵'), (10609, '冷色点阵'), (10753, '竖灯再亮'), (10897, '彩色放射'), (11041, '彩色放射'), (11185, '彩色放射'), (11329, '彩色放射'), (11473, '彩色放射'), (11593, '彩色放射'), (11737, '台边粉光'), (11881, '转场'), (12025, '转场')]
focus=[('红云飞船', 'F12', 146), ('夜侧地球', 'F06', 157), ('舱门开启', 'F07', 180), ('释雾', 'F04', 193), ('主看台 · 放射', 'F01', 205), ('平台离舱', 'F09', 209), ('右上 · 银边', 'F02', 216), ('合屏', 'F05', 228), ('首道分缝', 'F05', 246), ('七列开启', 'F05', 264), ('仰看内盘', 'F04', 270), ('紫白光轨', 'F06', 324), ('落台减速', 'F08', 372), ('粉白阵列', 'F01', 390), ('青蓝肋灯', 'F03', 407), ('彩色放射', 'F03', 460), ('暗场回收', 'F04', 520), ('舱口归位', 'F07', 538), ('金雨', 'F10', 9975), ('回航银纹', 'F02', 10140), ('全场 · 夜', 'F11', 10132), ('红色片尾', 'F01', 10261)]
angles=[('现场 · 714 左高', 'G01', 205), ('现场 · 713 前场', 'G02', 203), ('现场 · 717 左内场', 'G03', 203), ('现场 · 717 右高', 'G04', 205), ('现场 · 720 左侧', 'G05', 247), ('现场 · 720 右低', 'G06', 210), ('现场 · 720 左低', 'G07', 203)]
presets=focus+angles+[
 ('主舰全景','M09',4460),('腰梁和检修门','M01',4460),
 ('灯具正面','M02',4460),('双筒侧视','M11',4460),
 ('屏体接缝','M03',174),('面罩微距','M12',174),
 ('两翼顶架','M07',462),('侧屏与短台','M14',462),
 ('伸台前沿','M06',660),('地板板缝','M08',6500),
 ('仰视内盘','M05',4460),('悬臂','M10',4460),
 ('舱体下降','M13',270),('内场台口','M04',206),
 ('开场云海','B01',174),('主舰亮相','B02',206),('七列折翼','B03',462),('舱体下降','B04',261),
 ('屏间灯墙','B05',463),('接驳口','B06',547),('跑道转播','B07',6552),('舷边铆件','B08',4460),
 ('暮云和蓝光','B09',6550),('组曲环屏','B10',4460),('碎晶全景','B09',339),('收尾竖屏','B01',10237),
 ('主舞台','D21',4528),('开场飞船','D04',270),('塔与环幕','D01',2510),('侧看台','D05',4528),
 ('主舰底部','D11',270),('灯桥','D24',4528),('木马全景','D18',4528),('马身雕花','D12',4455+8/24),
 ('马头特写','D13',4455+8/24),('斜塔灯箱','D19',2570),('地面摇头灯','D14',270),('返听音箱','D15',4455+8/24),
 ('吊挂线阵','D03',270),('翼屏后盖','D10',270),('剪叉机构','D16',1800),('台上反打','17',270),
 ('钢琴','18',6873),('鼓组','19',6873)]
def controller(c):
 return c.scene.objects.get(c.scene.get('当前总控',''))
def prop(row,c,num,slider=True):
 ob=controller(c)
 name=next((k for k in ob.keys() if k.startswith('%02d '%num)),None)
 if name:row.prop(ob,'["'+name+'"]',text=name[3:],slider=slider)
def fit(a):
 sp=a.spaces.active
 r=next((r for r in a.regions if r.type=='UI'),None)
 strip=(r.width/a.width if a.width and sp.show_region_ui and r and r.width>4 else 0)
 f=max(.31,min(.922, .91-strip,1.57*a.height/max(1,a.width)))
 sp.region_3d.view_camera_zoom=100*(f**.5-.70710678)
 sp.region_3d.view_camera_offset=(min(.27,strip*.213/f),0.)
def go(c,key,frame=0):
 ob=next((o for o in c.scene.objects if o.type=='CAMERA' and o.name.split('  /')[0]==key),None)
 if ob is None:return False
 c.scene.camera=ob
 if frame:
  if c.scene.use_preview_range and not c.scene.frame_preview_start<=frame<=c.scene.frame_preview_end:c.scene.use_preview_range=False
  c.scene.frame_set(frame)
 for area in c.screen.areas if c.screen else []:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.camera=ob;sp.region_3d.view_perspective='CAMERA'
   fit(area)
   area.tag_redraw()
 return True
class TWW_OT_goto(Operator):
 bl_idname='tww.goto';bl_label='跳至机位或节目';bl_options={'REGISTER','UNDO'}
 key:StringProperty(default='');frame:IntProperty(default=0);step:IntProperty(default=0)
 def execute(self,c):
  if self.key:return {'FINISHED'} if go(c,self.key,self.frame) else {'CANCELLED'}
  if self.step:
   fs=sorted(m.frame for m in c.scene.timeline_markers)
   pos=c.scene.frame_current
   f=next((j for j in fs if j>pos),fs[-1]) if self.step>0 else next((j for j in reversed(fs) if j<pos),fs[0])
  else:f=max(self.frame,1)
  c.scene.frame_set(f);return {'FINISHED'}
class TWW_OT_inspect(Operator):
 bl_idname='tww.inspect';bl_label='开关检视灯';bl_options={'REGISTER','UNDO'}
 def execute(self,c):
  d=controller(c);d['40 检视灯']=0. if d['40 检视灯']>.01 else .92;d.update_tag();return {'FINISHED'}
class TWW_OT_reset(Operator):
 bl_idname='tww.reset';bl_label='恢复节目自动调度';bl_options={'REGISTER','UNDO'}
 def execute(self,c):
  d=controller(c)
  d['49 现场分屏']=True;d['跑道转播屏']=True;d['07 机构手动接管']=False;d['40 检视灯']=0.
  for k in ['55 舱门推演','56 舱门开度','57 画面运动','58 舱口光雾','59 灯箱俯仰']:
   d[k]=d.id_properties_ui(k).as_dict()['default']
  c.scene.use_preview_range=False
  for key in d.keys():
   if key[:2].isdigit() and int(key[:2]) in (6,27,28,29,30,31,32):d[key]=-1
  d.update_tag()
  return {'FINISHED'}
class TWW_MT_songs(Menu):
 bl_idname='TWW_MT_songs';bl_label='选择节目'
 def draw(self,c):
  r=self.layout.row()
  for j,m in enumerate(sorted(c.scene.timeline_markers,key=lambda x:x.frame)):
   if j%19==0:col=r.column()
   col.operator('tww.goto',text=m.name).frame=m.frame
class TWW_MT_cameras(Menu):
 bl_idname='TWW_MT_cameras';bl_label='全部机位'
 def draw(self,c):
  r=self.layout.row()
  for j,o in enumerate(sorted((o for o in c.scene.objects if o.type=='CAMERA'),key=lambda x:x.name)):
   if j%16==0:col=r.column()
   col.operator('tww.goto',text=o.name).key=o.name.split('  /')[0]
class TV:
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='舞台'
 @classmethod
 def poll(cls,c):return c.scene.get('精修版本') is not None and controller(c) is not None
class TWW_PT_board(TV,Panel):
 bl_label='天外来物     /     舞台中控';bl_idname='TWW_PT_board';bl_order=0
 def draw(self,c):
  L=self.layout;s=c.scene;b=controller(c);f=s.frame_current
  active=max((m for m in s.timeline_markers if m.frame<=f),key=lambda m:m.frame,default=None)
  L.label(text=(active.name if active else '场前')+'   ·   '+bpy.utils.smpte_from_frame(f-1,fps=24),icon='TIME')
  r=L.row(align=True);r.operator('tww.goto',text='',icon='PREV_KEYFRAME').step=-1;r.menu('TWW_MT_songs',text='节目定位');r.operator('tww.goto',text='',icon='NEXT_KEYFRAME').step=1
  r=L.row(align=True);r.prop(s,'frame_current',text='帧');r.operator('screen.animation_play',text='',icon='PAUSE' if c.screen and c.screen.is_animation_playing else 'PLAY')
  L.menu('TWW_MT_cameras',text=s.camera.name if s.camera else '机位',icon='CAMERA_DATA')
  r=L.row(align=True);r.operator('tww.inspect',text='恢复演出' if b['40 检视灯']>.01 else '开检视灯',depress=b['40 检视灯']>.01);r.operator('tww.reset',text='恢复跟随')
  if c.space_data and c.space_data.type=='VIEW_3D':
   r=L.row(align=True)
   for m,label in [('SOLID','结构'),('RENDERED','演出灯光')]:
    r.prop_enum(c.space_data.shading,'type',m,text=label)
  if b['07 机构手动接管'] or b['06 画面指定']>=0:L.label(text='当前有手动接管',icon='INFO')
class TWW_PT_shots(TV,Panel):
 bl_label='对照机位与时间';bl_idname='TWW_PT_shots';bl_order=2;bl_options={'DEFAULT_CLOSED'}
 def draw(self,c):
  g=self.layout.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
  for label,key,t in presets[len(focus)+len(angles):]:
   op=g.operator('tww.goto',text=label);op.key=key;op.frame=round(24*t)+1
class TWW_OT_view(Operator):
 bl_idname='tww.view';bl_label='切换模型与实际灯光'
 state:StringProperty(default='SOLID')
 def execute(self,c):
  for a in c.screen.areas:
   if a.type=='VIEW_3D':
    sp=a.spaces.active
    sp.shading.type=self.state
    sp.overlay.show_overlays=False
    if self.state=='SOLID':
     sp.shading.light='STUDIO';sp.shading.color_type='MATERIAL'
    elif self.state=='RENDERED':
     sp.shading.use_scene_lights_render=True;sp.shading.use_scene_world_render=True
  return {'FINISHED'}
class TWW_PT_live(TV,Panel):
 bl_label='照明和屏幕细节';bl_idname='TWW_PT_live';bl_order=2;bl_options={'DEFAULT_CLOSED'}
 def draw(self,c):
  L=self.layout
  r=L.row(align=True)
  r.operator('tww.view',text='结构',icon='SHADING_SOLID').state='SOLID'
  r.operator('tww.view',text='灯光预览',icon='SHADING_RENDERED').state='RENDERED'
  r=L.row(align=True);prop(r,c,49,False)
  r.prop(controller(c),'["跑道转播屏"]',text='跑道屏')
  for n in (43,44,47,45,48,46,42):prop(L,c,n)
  L.label(text='近景材质与照明',icon='SHADING_RENDERED')
  for n in (50,51,52,53,54):prop(L,c,n)
  if not controller(c)['49 现场分屏']:L.label(text='正在使用旧版画面调度',icon='INFO')
  if any(controller(c)[k]>=0 for k in controller(c).keys() if k[:2] in ('27','28','29','30','31','32')):
   L.label(text='有单区画面指定',icon='INFO')
class TWW_PT_gain(TV,Panel):
 bl_label='总控与氛围';bl_idname='TWW_PT_gain';bl_order=2
 def draw(self,c):
  for num in (1,2,3,4,5,25,26,33,34,35,36,37,38,39,41):prop(self.layout,c,num)
class TWW_PT_motion(TV,Panel):
 bl_label='舞台机械';bl_idname='TWW_PT_motion';bl_order=3;bl_options={'DEFAULT_CLOSED'}
 def draw(self,c):
  L=self.layout;prop(L,c,7,False);col=L.column();col.enabled=controller(c)['07 机构手动接管']
  for n in range(8,13):prop(col,c,n)
  if col.enabled:L.label(text='中央机构请分别升起，避免重叠',icon='INFO')
class TWW_PT_led(TV,Panel):
 bl_label='六区屏幕';bl_idname='TWW_PT_led';bl_order=4;bl_options={'DEFAULT_CLOSED'}
 def draw(self,c):
  L=self.layout;L.label(text='−1 跟随节目   ·   0 至 47 指定画面')
  for n in [6,27,28,29,30,31,32]:prop(L,c,n,False)
  g=L.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
  for j,name in enumerate('巡演字标 航道 舱门 星球 断层 细雪 花园 水面 心电波 火星 棱镜 霓虹 光柱 蔷薇 日蚀 星云 纸飞机 万花筒 暗幕 返航 冷舱 赤霞 点火 银镜 星屑 青格 彩棱 暮云 金红 粉白 深海 返航光墙 待机 林影 红云母舰 夜侧地球 紫白隧道 银色光道 疏星 棱晶 粉白阵列 彩色放射 青色矩阵 跃迁核心 红云竖幕 金雨 返航舷窗 谢幕'.split()):g.label(text='%02d  %s'%(j,name))
class TWW_PT_banks(TV,Panel):
 bl_label='十二灯区';bl_idname='TWW_PT_banks';bl_order=5;bl_options={'DEFAULT_CLOSED'}
 def draw(self,c):
  for n in range(13,25):prop(self.layout,c,n)
class TWW_OT_point(Operator):
 bl_idname='tww.point';bl_label='逐帧与实拍采样点'
 how:IntProperty(default=0)
 def execute(self,c):
  s=c.scene;f=s.frame_current
  if self.how==2:f=next((k for k,_ in points if k>f),points[-1][0])
  elif self.how==-2:f=next((k for k,_ in points[::-1] if k<f),points[0][0])
  elif self.how==3:
   s.use_preview_range=not s.use_preview_range
   if s.use_preview_range:s.frame_preview_start=4201;s.frame_preview_end=12961;f=max(4201,min(12961,f))
  else:f+=self.how
  s.frame_set(max(1,min(s.frame_end,f)))
  return {'FINISHED'}
class TWW_PT_flight(TV,Panel):
 bl_label='V5   /   飞船与七机位对照';bl_idname='TWW_PT_flight';bl_order=1
 def draw(self,c):
  L=self.layout;s=c.scene;f=s.frame_current;d=controller(c)
  r=L.row(align=True)
  for k,txt in [('SOLID','结构'),('RENDERED','灯光预览')]:r.operator('tww.view',text=txt).state=k
  if points[0][0]<=f<=points[-1][0]:
   idx=min(range(len(points)),key=lambda k:abs(points[k][0]-f));t,name=points[idx]
   L.label(text=f'{idx+1:02} / 54  ·  {name}  ·  F {t}  ({f-t:+d})')
  else:L.label(text='开场对照  ·  03:08 至 08:21')
  r=L.row(align=True)
  for k,txt in [(-2,'上个点'),(-1,'−1 帧'),(1,'+1 帧'),(2,'下个点')]:r.operator('tww.point',text=txt).how=k
  L.operator('tww.point',text='取消循环范围' if s.use_preview_range else '限定开场循环  ·  02:55 至 09:00',depress=s.use_preview_range).how=3
  g=L.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
  for label,key,t in focus:
   op=g.operator('tww.goto',text=label);op.key=key;op.frame=round(24*t)+1
  L.label(text='七个实拍角度  ·  近似视线')
  g=L.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
  for label,key,t in angles:
   op=g.operator('tww.goto',text=key+' '+label.split('· ')[-1]);op.key=key;op.frame=1+round(24*t)
  b=L.box()
  b.label(text='舱门结构及俯仰幅度为估算',icon='INFO')
  p=b.row(align=True);prop(p,c,55,False);prop(p,c,7,False)
  col=b.column(align=True);col.enabled=bool(d['07 机构手动接管'])
  for no in (56,11,8):prop(col,c,no)
  if col.enabled:b.label(text='吊盘通过时，滑门自动让位')
  for no in (59,58,57):prop(b,c,no)
  b.operator('tww.reset',text='恢复节目跟随')
reg=(TWW_OT_point,TWW_PT_flight,TWW_OT_goto,TWW_OT_inspect,TWW_OT_reset,TWW_MT_songs,TWW_MT_cameras,TWW_PT_board,TWW_OT_view,TWW_PT_live,TWW_PT_shots,TWW_PT_gain,TWW_PT_motion,TWW_PT_led,TWW_PT_banks)
for cls in reg:
 old=getattr(bpy.types,cls.__name__,None)
 if old:bpy.utils.unregister_class(old)
 bpy.utils.register_class(cls)
if not bpy.app.background:
 def ui():
  for a in bpy.context.screen.areas:
   if a.type=='VIEW_3D':
    a.spaces.active.show_region_ui=True;a.tag_redraw()
  return None
 def category():
  for a in bpy.context.screen.areas:
   if a.type!='VIEW_3D':continue
   for r in a.regions:
    if r.type=='UI':
     with bpy.context.temp_override(area=a,region=r):
      try:r.active_panel_category='舞台'
      except Exception:pass
   fit(a);a.tag_redraw()
  return None
 bpy.app.timers.register(ui,first_interval=.32)
 bpy.app.timers.register(category,first_interval=1.68)
print('TWW BOARD',len(reg),flush=True)
