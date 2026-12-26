# Surface reflection remains when an LED goes dark. Alpha on the centre is a separate light curtain.
cards=[]
captions='冷舱预告 赤霞云海 红色点火 银镜跃迁 星屑浮沉 青色格阵 彩色折光 暮云 金红菱格 粉白竖线 深海气泡 返航光墙 待机暗屏 林影'.split()
def attribute(t,label,x,y):
 n=node(t,'Attribute',x,y);n.attribute_name=label;return n.outputs['Fac']
def value(t,expr,links,x,y):
 n=node(t,'Value',x,y);drive(n.outputs[0],'default_value',expr,links);return n.outputs[0]
for i,title in enumerate(captions):
 m=next(m for m in D.materials if m.name.startswith('LED 01 ')).copy()
 m.name='现场 · %02d  /  %s'%(20+i,title)
 im=D.images.load(str(W/'画幅'/(str(i)+'.jpg')));im.name='北京分屏 · '+title
 im.pack();im.filepath='//多机位校正/脚本/画幅/'+str(i)+'.jpg'
 t=m.node_tree;L=t.links.new
 for n in t.nodes:
  if n.type=='UVMAP' and n.uv_map=='画幅':n.uv_map='现场分区'
  if n.type=='TEX_IMAGE':n.image=im;tex=n
 for f in t.animation_data.drivers:
  if 'sin' in f.driver.expression:
   f.driver.expression='d*(.048+.044*sin(%.3f*t))'%(.94 if i in (3,6) else .185) if i not in (0,1,2,5,8,9,11,12) else '0'
 # Attribute is set on meshes, never estimated from UV or ray direction.
 led=t.nodes['发光'];out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
 ac=attribute(t,'主舷',-475,-865);gain=value(t,'g-1',{'g':'47 舷幕亮度'},-495,-1070)
 g=mathop(t,'ADD',1,mathop(t,'MULTIPLY',ac,gain,-255,-878),-34,-771)
 bright=mathop(t,'MULTIPLY',g,led.inputs[1].links[0].from_socket,185,-482)
 L(bright,led.inputs[1])
 led.location=(424,165)
 ref=node(t,'BsdfPrincipled',399,-128);ref.inputs[0].default_value=(.029,.033,.046,1);ref.inputs['Roughness'].default_value=.531
 ref.inputs['Metallic'].default_value=.25
 add=node(t,'AddShader',710,158);L(led.outputs[0],add.inputs[0]);L(ref.outputs[0],add.inputs[1])
 trans=node(t,'BsdfTransparent',716,-41)
 mask=attribute(t,'透景幕',-228,-1214);op=value(t,'u*v*w',{'u':(track,'开口'),'v':'49 现场分屏','w':'46 中央透光'},6,-1321)
 v=mathop(t,'MULTIPLY',mask,op,211,-1223)
 inv=mathop(t,'SUBTRACT',1,mathop(t,'MULTIPLY',1.45,tex.outputs[0],202,-885),450,-875);light=mathop(t,'MAXIMUM',inv,0,693,-805)
 mixs=node(t,'MixShader',1078,157);L(mathop(t,'MULTIPLY',light,v,892,-487),mixs.inputs[0])
 L(add.outputs[0],mixs.inputs[1]);L(trans.outputs[0],mixs.inputs[2]);out.location=(1297,166);L(mixs.outputs[0],out.inputs[0])
 cards.append(m)
# Keep all original material indices. ID 20+ is mapped after the 81 existing crossfades.
for ng in D.node_groups:
 if not ng.name.startswith('节目换屏'):continue
 sw=ng.nodes['Index Switch'];offset=len(sw.index_switch_items)
 for j,ma in enumerate(cards):
  sw.index_switch_items.new();sw.inputs[offset+1+j].default_value=ma
 fc=next(f for f in ng.animation_data.drivers if 'Index Switch' in f.data_path)
 var(fc,'live',track,'环幕' if '双环' in ng.name else '分镜');var(fc,'use',desk,'49 现场分屏')
 fc.driver.expression='(z+%d if z>19 else z) if z>=0 else (manual+%d if manual>19 else manual) if manual>=0 else %d+live if use and live>=0 else auto'%(offset-20,offset-20,offset)
for key in list(desk.keys()):
 if key[:2].isdigit() and int(key[:2]) in [6,27,28,29,30,31,32]:
  desk.id_properties_ui(key).update(max=33,soft_max=33)
desk.update_tag()
sc['分区画幅']=31;sc['现场分屏表']=' / '.join('%02d %s'%(20+i,n) for i,n in enumerate(captions))
