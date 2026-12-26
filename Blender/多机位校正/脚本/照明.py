# Day approach for the July stadium. Additional cool skylight and warm upper stand bounce.
for m in D.materials:
 if not m.name.startswith(('侧塔 |','舰体 |','翼屏  /  主色透镜','翼屏  /  副色透镜','顶边  /  菲涅耳')) or not m.node_tree or not m.node_tree.animation_data:continue
 for f in m.node_tree.animation_data.drivers:
  if 'inputs[1]' in f.data_path:
   if '侧塔' in m.name:mul(f,'h*e',h='桥灯',e='45 屏间灯架')
   elif '翼屏' in m.name or '顶边' in m.name:mul(f,'h',h='桥灯')
   elif any(k in m.name for k in ('叶片','折面','变焦透镜','辅助灯珠')):mul(f,'h*e',h='盘灯',e='44 舱底灯箱')
   else:mul(f,'h*e',h='舷灯',e='43 舷缘灯带')
  elif 'inputs[0]' in f.data_path and 0<=f.array_index<3:
   var(f,'over',track,'染色');var(f,'ch',track,'通道'+str(f.array_index))
   f.driver.expression='('+f.driver.expression+')*(1-over)+over*ch'
for ob in sc.objects:
 if ob.name.startswith('光区 '):
  for m in ob.data.materials:
   for f in m.node_tree.animation_data.drivers:
    if '*g*p*b' in f.driver.expression:
     mul(f,'(1-.29*day)*(.54+.46*cue)',day='天光',cue='桥灯')
 if ob.name.startswith('追光  /') and ob.data.animation_data:
  for f in ob.data.animation_data.drivers:
   if f.data_path=='energy':mul(f,'.07+.93*cue',cue='桥灯')
def light(nm,typ,p,q,col,power,area=0):
 l=D.lights.new(nm,typ);l.color=col
 ob=obj(nm,l,cabinet,None,world(p));ob.rotation_euler=(world(q)-world(p)).to_track_quat('-Z','Y').to_euler()
 if typ=='SUN':l.angle=.53
 else:l.shape='DISK';l.size=area
 drive(l,'energy',str(power)+'*day*g',{'day':(track,'天光'),'g':'42 自然天光'})
light('薄暮  /  南侧天井','SUN',(-44,62,56),(0,0,0),(1,.907,.834),2.85)
light('薄暮  /  内场漫反射','AREA',(0,26,56),(0,11,0),(.72,.849,1),95500,60)
light('薄暮  /  上层看台','AREA',(1,14,-27),(0,19,-69),(1,.756,.618),63100,37)
light('薄暮  /  舰底反光','AREA',(-4,8,6),(0,24,3),(.63,.78,1),11220,19)
sky=sc.world.node_tree.nodes.get('Background')
for j in range(3):
 base=sky.inputs[0].default_value[j];drive(sky.inputs[0],'default_value',str(base)+'+day*g*'+str([.33,.455,.644][j]),{'day':(track,'天光'),'g':'42 自然天光'},j)
drive(sky.inputs['Strength'],'default_value','.133+day*g*1.34',{'day':(track,'天光'),'g':'42 自然天光'})
for j in range(5):
 m=D.materials['灯海  /  灵敏度 '+str(j+1)]
 t=m.node_tree;em=t.nodes['发光'];val=em.inputs[1].links[0].from_socket
 gn=node(t,'Value',78,-678);drive(gn.outputs[0],'default_value','1-.89*day*g/ max(1,g)',{'day':(track,'天光'),'g':'42 自然天光'})
 t.links.new(mathop(t,'MULTIPLY',val,gn.outputs[0],340,-267),em.inputs[1])

