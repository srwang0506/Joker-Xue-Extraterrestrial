from pathlib import Path
p=Path(__file__).resolve().parent
src=(p/'../../精修/工坊/中控台.py').read_text()
buttons="""presets=[
 ('开场云海','B01',174),('主舰亮相','B02',206),('七列折翼','B03',462),('舱体下降','B04',261),
 ('屏间灯墙','B05',463),('接驳口','B06',547),('跑道转播','B07',6552),('舷边铆件','B08',4460),
 ('暮云和蓝光','B09',6550),('组曲环屏','B10',4460),('碎晶全景','B09',339),('收尾竖屏','B01',10237),
"""
src=src.replace('presets=[\n',buttons).replace("d['07 机构手动接管']=False;", "d['49 现场分屏']=True;d['跑道转播屏']=True;d['07 机构手动接管']=False;")
src=src.replace("class TWW_PT_gain(TV,Panel):", """class TWW_OT_view(Operator):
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
 bl_label='北京场   /   主舰与分屏';bl_idname='TWW_PT_live';bl_order=1
 def draw(self,c):
  L=self.layout
  r=L.row(align=True)
  r.operator('tww.view',text='结构',icon='SHADING_SOLID').state='SOLID'
  r.operator('tww.view',text='灯光预览',icon='SHADING_RENDERED').state='RENDERED'
  r=L.row(align=True);prop(r,c,49,False)
  r.prop(controller(c),'["跑道转播屏"]',text='跑道屏')
  for n in (43,44,47,45,48,46,42):prop(L,c,n)
  if not controller(c)['49 现场分屏']:L.label(text='正在使用旧版画面调度',icon='INFO')
  if any(controller(c)[k]>=0 for k in controller(c).keys() if k[:2] in ('27','28','29','30','31','32')):
   L.label(text='有单区画面指定',icon='INFO')
class TWW_PT_gain(TV,Panel):""")
src=src.replace('TWW_PT_board,TWW_PT_shots,','TWW_PT_board,TWW_OT_view,TWW_PT_live,TWW_PT_shots,').replace('0 至 19 指定画面','0 至 33 指定画面').replace('万花筒 暗幕 返航\'.split()', "万花筒 暗幕 返航 冷舱 赤霞 点火 银镜 星屑 青格 彩棱 暮云 金红 粉白 深海 返航光墙 待机 林影'.split()")
src=src.replace('局部检查  ·  切换机位和时间','对照机位与时间').replace("bl_order=1\n def draw(self,c):\n  g=","bl_order=2\n def draw(self,c):\n  g=")
(p/'中控台.py').write_text(src)
