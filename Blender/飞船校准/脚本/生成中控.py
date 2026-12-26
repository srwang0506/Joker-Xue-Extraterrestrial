from pathlib import Path
import csv
W=Path(__file__).resolve().parent
src=(W/'../../近景精修/脚本/中控台.py').read_text()
views=[
 ('红云飞船','F12',146),('夜侧地球','F06',157),('舱门开启','F07',180),('释雾','F04',193),
 ('主看台 · 放射','F01',205),('平台离舱','F09',209),('右上 · 银边','F02',216),('合屏','F05',228),
 ('首道分缝','F05',246),('七列开启','F05',264),('仰看内盘','F04',270),('紫白光轨','F06',324),
 ('落台减速','F08',372),('粉白阵列','F01',390),('青蓝肋灯','F03',407),('彩色放射','F03',460),
 ('暗场回收','F04',520),('舱口归位','F07',538),('金雨','F10',9975),('回航银纹','F02',10140),
 ('全场 · 夜','F11',10132),('红色片尾','F01',10261)]
rows=list(csv.reader((W/'../参考/新机位/七机位时间索引.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
points=[(int(r[2]),r[3]) for r in rows]
src=src.replace('presets=[','points='+repr(points)+'\nfocus='+repr(views)+'\npresets=focus+[').replace('in presets:','in presets[len(focus):]:').replace('至 33','至 47').replace('待机 林影','待机 林影 红云母舰 夜侧地球 紫白隧道 银色光道 疏星 棱晶 粉白阵列 彩色放射 青色矩阵 跃迁核心 红云竖幕 金雨 返航舷窗 谢幕').replace('近景精修   /   主舰与分屏','照明和屏幕细节').replace("bl_idname='TWW_PT_live';bl_order=1","bl_idname='TWW_PT_live';bl_order=2;bl_options={'DEFAULT_CLOSED'}").replace("bl_idname='TWW_PT_shots';bl_order=2","bl_idname='TWW_PT_shots';bl_order=2;bl_options={'DEFAULT_CLOSED'}")
panel="""class TWW_OT_point(Operator):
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
  b=L.box()
  b.label(text='舱门结构及俯仰幅度为估算',icon='INFO')
  p=b.row(align=True);prop(p,c,55,False);prop(p,c,7,False)
  col=b.column(align=True);col.enabled=bool(d['07 机构手动接管'])
  for no in (56,11,8):prop(col,c,no)
  if col.enabled:b.label(text='吊盘通过时，滑门自动让位')
  for no in (59,58,57):prop(b,c,no)
  b.operator('tww.reset',text='恢复节目跟随')
"""
src=src.replace('reg=(TWW_OT_goto',panel+'reg=(TWW_OT_point,TWW_PT_flight,TWW_OT_goto').replace("for key in d.keys():","""for k in ['55 舱门推演','56 舱门开度','57 画面运动','58 舱口光雾','59 灯箱俯仰']:
   d[k]=d.id_properties_ui(k).as_dict()['default']
  c.scene.use_preview_range=False
  for key in d.keys():""").replace("if frame:c.scene.frame_set(frame)","""if frame:
  if c.scene.use_preview_range and not c.scene.frame_preview_start<=frame<=c.scene.frame_preview_end:c.scene.use_preview_range=False
  c.scene.frame_set(frame)""")
(W/'中控台.py').write_text(src)
print(len(points),len(views))

import json
shots=json.loads((W/'标定.json').read_text())
add=[('现场 · '+j['title'],'G%02d'%(k+1),j['t']) for k,j in enumerate(shots)]
src=src.replace('presets=focus+[','angles='+repr(add)+'\npresets=focus+angles+[').replace('in presets[len(focus):]:','in presets[len(focus)+len(angles):]:')
inset="""  L.label(text='七个实拍角度  ·  近似视线')
  g=L.grid_flow(row_major=True,columns=2,even_columns=True,align=True)
  for label,key,t in angles:
   op=g.operator('tww.goto',text=key+' '+label.split('· ')[-1]);op.key=key;op.frame=1+round(24*t)
"""
src=src.replace('  b=L.box()\n  b.label(text=\'舱门结构',inset+'  b=L.box()\n  b.label(text=\'舱门结构')
(W/'中控台.py').write_text(src)
