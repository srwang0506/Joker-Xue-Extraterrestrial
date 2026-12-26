chan("扫舷",[(0,0),(150,0),(156,1),(187,1),(193,.43),(218,.7),(226,.91),(236,1),(252,.49),(309,.79),(318,.21),(344,.94),(353,.98),(385,.65),(395,.74),(401,.8),(443,.92),(449,.24),(497,.41),(500,0),(9860,0),(9866,.93),(9953,.56),(10105,.13),(10106,.64),(10274,.51)]) 
# Lens chases follow physical waist positions, preserving low-level glints at rest.
mset={}
for obj in O:
 if not obj.name.startswith(('舰 · 北京 · 腰部','分隔 · ')):continue
 moving=obj.name.startswith('分隔')
 j=int(obj.name.split('·')[-1].strip())-1
 k=j%(32 if moving else 96)
 for slot in obj.material_slots:
  m=slot.material
  if not m or not any(s in m.name for s in ('透镜光芯','小透镜','立筋混光罩','立筋光芯')):continue
  phase=round(tau*k/(32 if moving else 96),4)
  key=m.name,phase
  # Keep one material per radial sector, reusing the geometry datablock.
  if key not in mset:
   new=m.copy();new.name=f'巡扫 {k+1:02} / '+m.name.split('|')[-1]
   for f in new.node_tree.animation_data.drivers:
    if 'inputs[1]' not in f.data_path:continue
    dep(f,'clock5',bus,'clock');dep(f,'trail',sync,'扫舷')
    if moving:damp=f'(.09+.91*min(1,1.4+1.35*cos({phase}*2.0-clock5*1.11)))'
    else:damp=f'(.05+54*pow(max(0,cos({phase}*3-clock5*1.7)),6))'
    f.driver.expression='('+f.driver.expression+')*(1+trail*show5*('+damp+'-1))'
    assert len(f.driver.expression)<255
   mset[key]=new
  slot.link='OBJECT';slot.material=mset[key]
print('CHASE',len(mset))
# A narrow lit fascia makes the unoccupied platform readable against the flying prisms.
face=Part()
trim=emit('悬台线灯',(.66,.86,1.),'(.13+1.6*b+.7*x)*e*g',{'b':'盘灯','x':'出舱光','e':'44 舱底灯箱','g':'01 灯光亮度'})
for z,r,deep,ma in [(.206,1.495,.072,dark),(.184,1.499,.017,nickel),(.246,1.499,.022,trim),(.075,1.451,.019,rim),(.007,1.25,.023,dark)]:
 face.revolve([(r-.022,z-deep/2),(r,z-deep/2),(r,z+deep/2),(r-.022,z+deep/2)],ma,144)
for j in range(36):
 a=tau*j/36;rr=Vec((-sin(a),cos(a),0))
 face.box(rr*1.506+Z*.207,(.024,.014,.119),paint,.002,a)
 if j%3==0:face.box(rr*1.51+Z*.212,(.067,.014,.031),trim,.003,a)
base=next(o for o in O if o.name.startswith('舰 · 平台 · 载盘'))
ed=base.copy();ed.data=face.build('悬吊盘边框');ed.name='升降平台  /  分段轮廓灯';rig.objects.link(ed)
# Delay the brightness response of the rim relative to the lens circuit.
for li in D.lights:
 if li.name.startswith('薄暮'):
  for f in li.animation_data.drivers:
   if f.data_path=='energy':
    f.driver.expression+='*'+str(.57 if '舰底' in li.name else .83 if '天井' in li.name else .59 if '上层' in li.name else .72)
# A mild fill grazing across the deck and the backs of the onstage towers.
for sign in (-1,1):
 l=D.lights.new('屏幕 / 翼面反射','AREA');l.shape='RECTANGLE';l.size=14;l.size_y=6
 o=put('折翼返照',l,rig);o.location=(sign*31,-2.24,8)
 o.rotation_euler=(Vec((sign*14,-6,.1))-o.location).to_track_quat('-Z','Y').to_euler()
 drive(l,'energy','4600*cue*g*e*a*(.12 if m==32 else 1)',{'cue':'影区','m':'翼面','g':'52 联动反光','e':'49 现场分屏','a':'02 画面亮度'})
 for jj in range(3):drive(l,'color','c',{'c':'通道'+str(jj)},jj)
# Relay screens switch among separate portrait renders of the assembled stage.
for j in (36,37,38,39,40,41,42,45):
 p=W/'转播'/f'{j}.png'
 im=D.images.load(str(p));im.name=f'现场替代画面 / 舞台竖幅 {j:02}';im.pack();im.filepath='//飞船校准/脚本/转播/'+p.name
 t=feed[j-34].node_tree;L=t.links.new
 uv=addnode(t,'UVMap',-2910,2050);uv.uv_map='光轨分区'
 sub=vec(t,'SUBTRACT',uv.outputs[0],uv.outputs[0],-2690,2020)
 n=sub.node; t.links.remove(n.inputs[1].links[0]);n.inputs[1].default_value=(.5,.4375,0)
 m=addnode(t,'VectorMath',-2480,2020);m.operation='MULTIPLY';L(sub,m.inputs[0]);m.inputs[1].default_value=(3072/648,2048/1152,1)
 image=addnode(t,'TexImage',-2240,2020);image.image=im;image.extension='CLIP';L(m.outputs[0],image.inputs[0])
 flag=addnode(t,'Attribute',-2260,1620);flag.attribute_name='转播区域'
 mix=addnode(t,'MixRGB',-1440,1960);mix.label='转播视频替代 · 内场画面'
 g=next(n for n in t.nodes if n.type=='GROUP' and n.inputs.get('画面'))
 value=scalar(t,'MULTIPLY',image.outputs[0],1,-1920,1550)
 t.nodes.remove(value.node)
 gainNode=addnode(t,'MixRGB',-1820,1960);gainNode.blend_type='MULTIPLY';gainNode.inputs[0].default_value=1.
 gainNode.inputs[2].default_value=(.39,.51,.64,1);L(image.outputs[0],gainNode.inputs[1])
 L(flag.outputs['Fac'],mix.inputs[0]);L(g.inputs['画面'].links[0].from_socket,mix.inputs[1]);L(gainNode.outputs[0],mix.inputs[2]);L(mix.outputs[0],g.inputs['画面'])
for o in S.objects:
 if o.get('屏幕编号',o.get('转播来源',-1)) not in (29,30) or o.type!='MESH':continue
 me=o.data
 if me.attributes.get('转播区域'):continue
 a=me.attributes.new('转播区域','FLOAT','POINT');a.data.foreach_set('value',np.ones(len(me.vertices),'f'));me.update()
bpy.context.view_layer.update()
