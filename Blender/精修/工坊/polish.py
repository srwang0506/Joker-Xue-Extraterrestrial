# Additional reflected light at the end of the thrust, camera inspection and local protection.
ctrl('40 检视灯',0.,0,1,'打亮检修区和背面五金，暂时收起光束、粒子与雾场。设回 0 即可复原')
ctrl('41 画面运动',1.,0,1,'主屏与两翼独立微移，依照时钟连续采样。原片头、片尾与环屏不移动')
for d in [-1,1]:
 fixture('伸台底框  /  检修轮廓',(d*7.4,1.69,56),(d*2.5,-.4,56),390,(.38,.54,.95),2.3,.54)
 fixture('伸台  /  冷侧光',(d*8.8,4.1,60),(d*3.5,1.6,56.5),420,(.55,.66,.91),3.65,1.4)
 fixture('斜塔  /  切边',(d*11.5,8.7,9.2),(d*2.6,3,6.4),470,(.66,.77,1.),1.1,3.6)
 fixture('台唇  /  返听反光',(d*19.6,1.04,14.13),(d*14.65,.35,11.32),194,(.7,.83,1),1.,.25)
 for k,(p,q,g,w,h) in enumerate([((d*16,10.2,21),(0,3,2),12360,8,9),((d*8.7,13.4,9.7),(d*3.88,22,1),7200,7,6),((d*21,7.76,22),(d*26,8,1),11700,12,8),((d*37,11.3,-6.48),(d*38,6,0),4290,9,4),((d*10,5.7,57),(0,-1,56),2800,5,5)]):
  fixture('检视  /  '+str(k),p,q,g,(.93,.95,1) if d<0 else (1,.9,.79),w,h,'40 检视灯')
for ob in list(sc.objects):
 if not ob.name.startswith(('光区 ','粒子 ','霭  /')):continue
 for pr in ('hide_render','hide_viewport'):
  fc=next((f for f in ob.animation_data.drivers if f.data_path==pr),None) if ob.animation_data else None
  if fc:
   v=fc.driver.variables.new();v.name='inspect';v.type='SINGLE_PROP';v.targets[0].id=desk;v.targets[0].data_path='["40 检视灯"]'
   fc.driver.expression='('+fc.driver.expression+') or inspect>0.01'
  else:drive(ob,pr,'inspect>0.01',{'inspect':'40 检视灯'})
# UV positions move inside their own protected atlas rectangles. The title image retains the original frame.
for ob in sc.objects:
 if '屏幕编号' not in ob:continue
 idx=ob['屏幕编号'];me=ob.data
 if idx==0:centre=(.25,.71875,0)
 elif idx<29:centre=(1/3,.21875,0)
 elif idx<31:centre=(.60546875,.71875,0)
 else:centre=(0,0,0)
 ca=me.attributes.new('变焦中心','FLOAT_VECTOR','POINT');ca.data.foreach_set('vector',np.tile(np.array(centre,dtype='f'),len(me.vertices)))
for m in D.materials:
 if not m.name.startswith(('LED ','换屏 ')):continue
 t=m.node_tree;L=t.links.new
 orig=next(n for n in t.nodes if n.type=='UVMAP' and n.uv_map=='画幅')
 links=list(orig.outputs[0].links)
 if not links:continue
 orig.location=(-1980,175)
 atr=node(t,'Attribute',-1975,-55);atr.attribute_name='变焦中心'
 center=node(t,'VectorMath',-1725,150);center.operation='SUBTRACT';L(atr.outputs['Vector'],center.inputs[0]);L(orig.outputs[0],center.inputs[1])
 cmp=node(t,'VectorMath',-1722,-69);cmp.operation='LENGTH';L(atr.outputs['Vector'],cmp.inputs[0])
 mult=node(t,'Value',-1535,-260);drive(mult.outputs[0],'default_value','d*(.054+.051*sin(.29*t))',{'d':'41 画面运动','t':'clock'})
 sel=mathop(t,'MULTIPLY',mult.outputs[0],cmp.outputs[1],-1508,-53)
 scale=node(t,'VectorMath',-1334,150);scale.operation='SCALE';L(center.outputs[0],scale.inputs[0]);L(sel,scale.inputs['Scale'])
 add=node(t,'VectorMath',-1122,160);add.operation='ADD';L(orig.outputs[0],add.inputs[0]);L(scale.outputs[0],add.inputs[1])
 for link in links:L(add.outputs[0],link.to_socket)
# Neutral focal detail without global shutter bloom.
for ob in sc.objects:
 if ob.type=='CAMERA':ob.data.passepartout_alpha=1
 if ob.type=='LIGHT':ob.hide_set(False)
for tag in ('piano','drums'):
 for ob in list(O[tag].children):
  if ob.type!='MESH':continue
  if ob.data.materials[0].name.startswith(('合金','涂层')) and len(ob.data.polygons)<5400:bevel(ob,.0016,2)
sc.cycles.samples=64;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.032;sc.cycles.adaptive_min_samples=8
sc.cycles.preview_samples=12;sc.cycles.preview_adaptive_threshold=.12
sc.render.image_settings.color_depth='16';sc.render.image_settings.color_mode='RGB'

