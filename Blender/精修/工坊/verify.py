import bpy,json,os
from pathlib import Path
W=Path(__file__).resolve().parent
D=bpy.data;s=bpy.context.scene
assert s.frame_current==108673 and s.frame_end==246696 and len(s.timeline_markers)==55
assert s['机位数']==47 and s.camera.name.startswith('D21')
assert len([o for o in s.objects if '屏幕编号' in o])==33
assert all(i.packed_file for i in D.images if i.source=='FILE')
print('CHECK open',s.name,s.camera.name,s.frame_current,s['调度提示数'],len(D.images),flush=True)
def runfile(f):
 p=W/f;exec(compile(p.read_text(),str(p),'exec'),globals())
def validity():
 bad=[];count=0
 for seq in [D.objects,D.lights,D.node_groups,D.shape_keys,[m.node_tree for m in D.materials if m.node_tree]]:
  for o in seq:
   if o.animation_data:
    for f in o.animation_data.drivers:
     count+=1
     if not f.driver.is_valid or not f.is_valid or not f.driver.is_simple_expression:bad.append((o.id_data.name,f.data_path,f.driver.expression))
 print('CHECK drivers',count,'bad',len(bad),bad[:6],flush=True)
 assert not bad
runfile('axischeck.py')
validity()
runfile('中控台.py')
ctx=bpy.context
assert TWW_PT_board.poll(ctx)
for label,key,t in presets:
 assert bpy.ops.tww.goto(key=key,frame=1+round(t*24))=={'FINISHED'}
 assert s.frame_current==1+round(t*24) and s.camera.name.startswith(key)
assert bpy.ops.tww.goto(frame=1)=={'FINISHED'}
assert bpy.ops.tww.goto(step=1)=={'FINISHED'} and s.frame_current==601
desk=controller(ctx)
assert bpy.ops.tww.inspect()=={'FINISHED'}
ctx.view_layer.update()
assert desk['40 检视灯']>.1
assert all(o.hide_render for o in s.objects if o.name.startswith('光区 '))
desk['07 机构手动接管']=True
for n,v in [('09 灯塔升起',.62),('10 木马升起',.7),('11 降落舱下降',.81),('12 台板升起',.74),('29 右翼画面',13)]:desk[n]=v
desk.update_tag();ctx.view_layer.update();s.frame_set(6481)
for name,expect in [('tower0',-12*.38),('carousel',-16*.3),('pod',19.9*.19),('lift0',.74*2.5)]:
 assert abs(D.objects[name].location.y-expect)<.002,(name,D.objects[name].location.y)
assert bpy.ops.tww.reset()=={'FINISHED'}
ctx.view_layer.update()
assert not desk['07 机构手动接管'] and desk['40 检视灯']==0 and desk['29 右翼画面']==-1
scenes=json.loads(D.texts['timeline.json'].as_string());cues=scenes['cues']
assert len(cues)==s['调度提示数']
bus=next(o for o in s.objects if '调度轨' in o.name)
for j,q in enumerate(cues):
 f=1+round(q['t']*24)
 s.frame_set(f)
 if int(round(bus['art']))!=q['art']:raise AssertionError(j)
for v in ('tower','carousel','pod','lift'):
 print('ACT',v,max(q[v] for q in cues))
validity()
print('CHECK OK',len(presets),'presets',len(cues),'cues',len(s.timeline_markers),'markers',flush=True)

