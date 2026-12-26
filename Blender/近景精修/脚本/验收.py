import bpy,json,os
from pathlib import Path
W=Path(__file__).resolve().parent
D=bpy.data;s=bpy.context.scene
assert s.frame_current==107041 and s.frame_end==246696 and len(s.timeline_markers)==55
assert s['机位数']==71 and s.camera.name.startswith('M09')
assert len([o for o in s.objects if '屏幕编号' in o])==33
assert all(i.packed_file for i in D.images if i.source=='FILE')
print('CHECK open',s.name,s.camera.name,s.frame_current,s['调度提示数'],len(D.images),flush=True)
def runfile(f):
 p=W/f;exec(compile(p.read_text(),str(p),'exec'),globals())
def validity():
 bad=[];count=0
 for seq in [D.objects,D.lights,D.node_groups,D.shape_keys,[s.world.node_tree],[m.node_tree for m in D.materials if m.node_tree]]:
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

# New programme paths and all three pieces of each articulated face.
panels={o['屏幕编号']:o for o in s.objects if '屏幕编号' in o}
assert len([x for x in s.objects if '转播来源' in x])==2
assert len([x for x in s.objects if '从属于翼屏' in x])==28
for i in range(1,29):
 if (i-1)%14<7:continue
 group=[panels[i]]+[o for o in s.objects if o.get('从属于翼屏')==i]
 for name in ['画幅','现场分区']:
  flat=[(min(l.vector.x for l in o.data.uv_layers[name].uv),max(l.vector.x for l in o.data.uv_layers[name].uv)) for o in group]
  flat.sort()
  for a,b in zip(flat,flat[1:]):assert abs(a[1]-b[0])<.000001 and a[1]-a[0]>.001,(i,flat)
  assert flat[-1][1]-flat[0][0]>.045
def index(label):
 ng=next(n for n in D.node_groups if n.name.startswith('节目换屏') and label in n.name)
 return ng.nodes['Index Switch'].inputs[0].default_value
def second(t):s.frame_set(round(24*t)+1);ctx.view_layer.update()
for t,k in [(130,1),(174,2),(206,3),(270,4),(460,6),(4460,8),(6550,7),(10250,11)]:
 second(t)
 assert index('中央母屏')==101+k,(t,index('中央母屏'),k)
 print('LIVE',t,index('主舰双环'),index('中央母屏'),round(D.objects['wall9'].rotation_euler.y,3),round(D.objects['pod'].location.y,2),round(D.objects['carousel'].location.y,2))
 if t==6550:assert D.objects['carousel'].location.y< -15.8
 if t==4460:assert D.objects['carousel'].location.y>-.02
 if t==270:assert 7<D.objects['pod'].location.y<14.5
desk['29 右翼画面']=32;desk['06 画面指定']=23;desk['跑道转播屏']=False;desk.update_tag();second(4460)
assert index('右翼')==113 and index('左翼')==104 and index('主舰双环')==104
assert all(o.hide_render for o in s.objects if '转播来源' in o)
bpy.ops.tww.reset();second(4460)
assert index('右翼')==109 and not any(o.hide_render for o in s.objects if '转播来源' in o)
second(206);desk['49 现场分屏']=False;desk.update_tag();ctx.view_layer.update();assert index('左翼')<101
desk['07 机构手动接管']=True;desk['08 翼屏开度']=1.;desk.update_tag();second(174)
assert max(o.rotation_euler.y for o in s.objects if o.name.startswith('折轴  /'))>1.5
assert abs(D.objects['wall9'].rotation_euler.y-.364796)<.001
bpy.ops.tww.reset();second(206);validity()
print('V4 OK',len(s.objects),len(D.images),sum(o.type=='CAMERA' for o in s.objects),len(list(desk.keys())),flush=True)
assert len([o for o in s.objects if o.type=='MESH' and o.data.uv_layers.get('像素箱体')])==63
assert len([m for m in D.materials if m.node_tree and any(n.type=='GROUP' and n.inputs.get('画面') and n.outputs.get('晶片') for n in m.node_tree.nodes)])==115
assert len([im for im in D.images if im.name.startswith('发光模组 |') and im.packed_file])==2
for val in (0.,1.):
 for name in ['50 模组拼缝','51 灯珠光学','52 联动反光','53 近景轮廓','54 灯海层次']:desk[name]=val
 desk.update_tag();second(4460)
 a=[o.data.energy for o in D.collections['41  /  面光反射与侧逆光'].objects]
 assert (max(a)==0) if not val else (max(a)>0)
 assert set(round(f.default_value,3) for g in D.node_groups if g.name.startswith('发光面  /  点阵') for n in g.nodes if n.type=='VALUE' and n.label.startswith(('50 ','51 ')) for f in n.outputs)=={val}
 assert abs(D.objects['右外补  /  吊点'].location.z-4.98)<.02
 validity()
print('OPTICS OK | V4 checked')
