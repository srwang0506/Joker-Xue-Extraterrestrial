# Lighting plot. The visible rays and volume are independently dimmable.
gl=collection('18  /  色温、轮廓与空气')
ctrl('34 场内薄雾',.67,0,2,'独立控制筒内单次散射，预览时可关闭')
ctrl('35 结构补光',1.,0,3,'给舰体、屏幕后方和落地设备的结构光')
ctrl('36 木马追光',1.,0,3,'跟随转台出场，冷暖追光分别给马身和浮雕分层')
ctrl('37 天幕散射',.82,0,2,'独立控制主舰底部的反射补光')
ctrl('38 内场灯棒',.72,0,2,'灯海局部亮度校正')
for name,v in {'02 画面亮度':.68,'03 空中光束':.93,'04 雾光':.72,'25 观众灯海':.72,'05 粒子特效':.64}.items():desk[name]=v
desk.update_tag()
for ob in list(sc.objects):
 if ob.name.startswith('局部散射'):drop(ob)
# Soften and slim the scanned shafts without changing their origin or animation.
for j in range(12):
 ob=next(o for o in sc.objects if o.name.startswith('光区 %02d  /'%(j+1)))
 me=ob.data
 # Apply linear edits to every absolute key so the moving tips stay aligned.
 for shape in [me.vertices]+[k.data for k in me.shape_keys.key_blocks]:
  arr=np.empty(len(shape)*3,dtype='f');shape.foreach_get('co',arr);x=arr.reshape((-1,7,14,3))
  mid=x.mean(axis=2,keepdims=True);scale=np.array([1,.85,.72,.56,.49,.47,.46] if j<6 else [.94,.77,.65,.59,.54,.48,.44],dtype='f')[None,:,None,None]
  x[:]=mid+scale*(x-mid)
  shape.foreach_set('co',arr)
 if j in [2,3]:
  uv=me.uv_layers.active.uv;arr=np.empty(len(uv)*2,dtype='f');uv.foreach_get('vector',arr)
  a=arr.reshape((-1,6,14,4,2));a[:,0,:,:,0]=0.;a[:,1,:,:2,0]=0.
  uv.foreach_set('vector',arr)
 me.update()
 for m in me.materials:
  t=m.node_tree
  for n in t.nodes:
   if n.type=='MATH' and n.operation=='POWER':n.inputs[1].default_value=6.2
   if n.type=='TEX_NOISE':n.inputs['Scale'].default_value=.31;n.inputs['Detail'].default_value=3.2
   if n.type=='MAP_RANGE':n.inputs[3].default_value=.44;n.inputs[4].default_value=1.43
  for f in t.animation_data.drivers:
   if '.66*g*p*b' in f.driver.expression:
    gain=[.46,.46,.41,.41,.28,.28,.36,.36,.183,.183,.18,.18][j]
    f.driver.expression=f.driver.expression.replace('.66*g*p*b',str(gain)+'*g*p*b')
# Dial down global studio lighting. Control the instrument spill and specular response separately.
for o in list(sc.objects):
 if o.type!='LIGHT':continue
 d=o.data
 if d.type=='SUN':d.energy*=.23;continue
 if d.type=='SPOT':factor=.52 if d.energy>10000 else .38
 elif o.name.startswith('屏幕'):factor=.24
 elif o.name.startswith('台口'):factor=.44
 elif o.name.startswith('舞群'):factor=.42
 elif o.name.startswith('舱底'):factor=1.19
 elif o.name.startswith('轮廓'):factor=.64
 else:factor=.75
 if d.animation_data and any(fc.data_path=='energy' for fc in d.animation_data.drivers):
  for f in d.animation_data.drivers:
   if f.data_path=='energy':f.driver.expression='('+f.driver.expression+')*'+str(factor)
 else:d.energy*=factor
def fixture(name,p,q,power,col,w,h=None,ctrl='35 结构补光',spot=0,blend=.6,car=False):
 m=D.lights.new(name,'SPOT' if spot else 'AREA')
 m.energy=power
 if spot:m.spot_size=radians(spot);m.spot_blend=blend;m.shadow_soft_size=w
 else:m.shape='RECTANGLE';m.size=w;m.size_y=h or w
 if type(col)==str:
  for i in range(3):drive(m,'color','b*.94+.06',{'b':col+str(i)},i)
 else:m.color=col
 params={'a':'01 灯光亮度','p':'power','k':ctrl}
 extra=''
 if car:
  extra='*(c if s else v)';params.update({'c':'10 木马升起','s':'07 机构手动接管','v':'carousel'})
 drive(m,'energy',str(power)+'*a*k*(.24+.76*p)'+extra,params)
 o=obj(name,m,gl,None,world(p));o.rotation_euler=(world(q)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
for side in [-1,1]:
 fixture('舷侧  /  冷光', (side*21,14,16),(side*10,22,2),5000,(.54,.66,1),13,1.4,'37 天幕散射')
 fixture('舷侧  /  内弧反光',(side*6,9.8,4),(side*1,21,-1.4),3200,'a',4.6,.64,'37 天幕散射')
 fixture('主扩  /  棱线',(side*25,12.6,9.7),(side*17,13,1.1),1030,(.63,.71,1.),1.7,6.9)
 fixture('主扩  /  反光',(side*11,18.7,6.7),(side*19,14.3,2.2),820,'b',1.4,7.3)
 fixture('副屏  /  切边',(side*53.5,9.7,11),(side*47,12,4),720,(.72,.67,1.),1.6,6.4)
 for xx in (25.4,34.2,42):
  fixture('屏后维护灯',(side*xx,12.35,-6.45),(side*xx,10.5,.02),446,(.75,.84,1),4.03,.42)
  fixture('灯桥  /  反光',(side*xx,21.91,7.56),(side*xx,19.72,3),490,'a',3,1)
 fixture('旋转台  /  绒布侧光',(side*7.5,6.7,5.4),(0,4.1,1),1024,(1,.68,.465),.69,5,'36 木马追光',car=True)
 fixture('旋转台  /  边缘光',(side*4.3,4,-6.25),(side*2.6,1.5,2),1350,(.46,.59,1.),2,3,'36 木马追光',car=True)
 fixture('台唇  /  切光',(side*34,4.4,15),(side*18,0,10),920,'a',1.3,.31)
for j in range(14):
 a=tau*j/14
 fixture('马台  /  定点光 %02d'%(j+1),(6.9*sin(a),16.42,1+6.9*cos(a)),(5.69*sin(a),.74,1+5.69*cos(a)),7450,(.74,.82,1.) if j%3 else (1,.86,.65),.063,ctrl='36 木马追光',spot=8.9,blend=.48,car=True)
# Homogeneous single scattering inside a single bounded atmosphere, no shell-like billboards.
gas=D.materials.new('低空  /  冷色雾场');gas.use_nodes=True;t=gas.node_tree;t.nodes.clear()
output=node(t,'OutputMaterial',289,65);vol=node(t,'VolumeScatter',12,66)
vol.inputs['Anisotropy'].default_value=.26;vol.inputs[0].default_value=(.67,.73,.91,1)
drive(vol.inputs['Density'],'default_value','.0028*g*d',{'g':'04 雾光','d':'34 场内薄雾'})
t.links.new(vol.outputs[0],output.inputs['Volume'])
s=Part();s.block(gas,(0,13.94,6.6),(126,33.7,43.6));hvol=obj('霭  /  单次散射',s.mesh('体积边界'),gl,root);hvol.display_type='WIRE';hvol.hide_select=True
for prop in ('hide_render','hide_viewport'):drive(hvol,prop,'f*g<.0001',{'f':'04 雾光','g':'34 场内薄雾'})
for j in range(5):
 m=D.materials['灯海  /  灵敏度 '+str(j+1)]
 t=m.node_tree;em=t.nodes['发光'];val=em.inputs[1].links[0].from_socket
 gn=node(t,'Value',-123,-462);drive(gn.outputs[0],'default_value','d',{'d':'38 内场灯棒'})
 t.links.new(mathop(t,'MULTIPLY',val,gn.outputs[0],116,-318),em.inputs[1])
# More realistic fireworks: thinner points, a longer taper. Remaining particles retain the cue animation.
for o in sc.objects:
 if o.name.startswith('粒子 03'):
  for v in o.data.vertices:v.co.x*=.35;v.co.z*=.35;v.co.y*=.83
for o in sc.objects:
 if o.name.startswith('粒子 02'):
  for v in o.data.vertices:v.co*=.64
sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.133
sc.cycles.max_bounces=4;sc.cycles.glossy_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.volume_bounces=0
sc.cycles.sample_clamp_direct=34;sc.cycles.sample_clamp_indirect=5.
sc.cycles.min_transparent_bounces=8;sc.cycles.transparent_max_bounces=48
sc.view_settings.exposure=-.53
sc.view_settings.look='AgX - Medium High Contrast'
tree=sc.compositing_node_group;g=next(n for n in tree.nodes if n.type=='GLARE')
for k,v in {'Threshold':1.16,'Strength':.51,'Size':.62}.items():g.inputs[k].default_value=v

