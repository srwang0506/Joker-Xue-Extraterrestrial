"""只注册本次 Blender 会话的舞台工具栏。关闭程序后不驻留。"""
import bpy, json
from bpy.types import Panel,Operator,Menu
from bpy.props import StringProperty, IntProperty
presets=[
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
 if frame:c.scene.frame_set(frame)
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
 bl_label='对照机位与时间';bl_idname='TWW_PT_shots';bl_order=2
 def draw(self,c):
  g=self.layout.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
  for label,key,t in presets:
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
 bl_label='近景精修   /   主舰与分屏';bl_idname='TWW_PT_live';bl_order=1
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
  L=self.layout;L.label(text='−1 跟随节目   ·   0 至 33 指定画面')
  for n in [6,27,28,29,30,31,32]:prop(L,c,n,False)
  g=L.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
  for j,name in enumerate('巡演字标 航道 舱门 星球 断层 细雪 花园 水面 心电波 火星 棱镜 霓虹 光柱 蔷薇 日蚀 星云 纸飞机 万花筒 暗幕 返航 冷舱 赤霞 点火 银镜 星屑 青格 彩棱 暮云 金红 粉白 深海 返航光墙 待机 林影'.split()):g.label(text='%02d  %s'%(j,name))
class TWW_PT_banks(TV,Panel):
 bl_label='十二灯区';bl_idname='TWW_PT_banks';bl_order=5;bl_options={'DEFAULT_CLOSED'}
 def draw(self,c):
  for n in range(13,25):prop(self.layout,c,n)
reg=(TWW_OT_goto,TWW_OT_inspect,TWW_OT_reset,TWW_MT_songs,TWW_MT_cameras,TWW_PT_board,TWW_OT_view,TWW_PT_live,TWW_PT_shots,TWW_PT_gain,TWW_PT_motion,TWW_PT_led,TWW_PT_banks)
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
