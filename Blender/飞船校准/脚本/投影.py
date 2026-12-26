# All fourteen cards are separate packed textures. Motion is computed in native panel space.
titles='红云母舰 夜侧地球 紫白隧道 银色光道 疏星 棱晶 粉白阵列 彩色放射 青色矩阵 跃迁核心 红云竖幕 金雨 返航舷窗 谢幕'.split()
panels={o['屏幕编号']:o for o in S.objects if '屏幕编号' in o}
meshes=set()
for ob in S.objects:
 i=ob.get('屏幕编号',ob.get('从属于翼屏',ob.get('转播来源',-1)))
 if i<0 or ob.type!='MESH' or ob.data in meshes:continue
 me=ob.data;old=me.uv_layers.get('现场分区')
 if not old:continue
 meshes.add(me)
 a=np.empty((len(me.loops),2),'f');old.uv.foreach_get('vector',a.ravel())
 wing=1<=i<=28 and (i-1)%14>=7;fold=1<=i<=28 and not wing
 centre= i==0;side=i in (29,30)
 x,y,w,h=(0,0,1536,1152) if centre else (0,1152,2048,896) if wing else (2184,0,888,1152) if fold else (1536,0,648,1152) if side else (2048,1152,1024,400)
 pivot=np.array([(x+w*.5)/3072,1-(y+h*.5)/2048])
 b=a.copy()
 if i<15 and i>0:b[:,0]=pivot[0]*2-b[:,0]
 if i==29:a[:,0]=pivot[0]*2-a[:,0];b=a.copy()
 for name,z in [('同向分区',b),('光轨分区',a)]:
  uv=me.uv_layers.new(name=name,do_init=False);uv.uv.foreach_set('vector',z.ravel())
 # Focus of expansion is on the inner edge of the left and right panels.
 for name,anchor in [('平缓推近',pivot),('光轨消点',np.array([(x+10)/3072,pivot[1]]) if wing or fold else pivot)]:
  ch=me.attributes.new(name,'FLOAT_VECTOR','POINT')
  ch.data.foreach_set('vector',np.tile([*anchor,0.],len(me.vertices)).astype('f'))
 me.uv_layers.active=me.uv_layers['画幅'];me.uv_layers['画幅'].active_render=True;me.update()
print('ATLAS',len(meshes),flush=True)
# Build two laps with a crossfaded, subframe-continuous perspective advance. No wrap between neighbouring panels.
def addnode(t,kind,x,y):
 n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
def connect(t,n,p,q):
 i=n.inputs[p]
 if type(q) in (float,int):i.default_value=q
 else:t.links.new(q,i)
def vec(t,op,a,b,x,y):
 n=addnode(t,'VectorMath',x,y);n.operation=op;connect(t,n,0,a);connect(t,n,3 if op=='SCALE' else 1,b);return n.outputs[0]
def num(t,expr,refs,x,y):
 n=addnode(t,'Value',x,y);drive(n.outputs[0],'default_value',expr,refs);return n.outputs[0]
def scalar(t,op,a,b,x,y):
 n=addnode(t,'Math',x,y);n.operation=op;connect(t,n,0,a);connect(t,n,1,b);return n.outputs[0]
template=next(m for m in D.materials if m.name.startswith('现场 · 23 '))
feed=[]
for j,title in enumerate(titles,34):
 material=template.copy();material.name=f'现场 · {j:02}  /  {title}'
 fpath=W/'画幅'/f'{j}.jpg';im=D.images.load(str(fpath));im.name=f'校正画幅 · {j:02} {title}';im.pack();im.filepath=f'//飞船校准/脚本/画幅/{j}.jpg'
 t=material.node_tree;L=t.links.new
 source=next(n for n in t.nodes if n.type=='TEX_IMAGE');source.image=im
 for f in t.animation_data.drivers:
  if f.data_path.startswith('nodes["Value.001"]'):f.driver.expression='0'
  if f.data_path.startswith('nodes["Value"]'):
   exp0={34:1.28,35:1.64,36:1.92,37:1.9,38:1.56,39:1.71,40:2.4,41:2.28,42:1.65,43:1.22,44:1.23,45:1.79,46:1.64,47:1.22}[j]
   f.driver.expression='g*(.72+2.96*p)*'+str(exp0)
 # Retain the metal cabinet shader, aperture mask and the V4 pixel module.
 streak=j in (36,37,41)
 uv=addnode(t,'UVMap',-2860,920);uv.uv_map='同向分区' if j in (34,35,43) else '光轨分区'
 match=addnode(t,'Attribute',-2860,703);match.attribute_name='光轨消点' if streak else '平缓推近'
 pivot=match.outputs['Vector'];offs=vec(t,'SUBTRACT',pivot,uv.outputs[0],-2610,780)
 t0={34:132,35:155,36:192.3,37:209.42,38:243.12,39:259,40:388,41:450.25,42:400,43:153.75,44:9866,45:9951.5,46:10101,47:10248}[j]
 speed=.34 if j==37 else .235 if streak else .029 if j in (34,35) else .065 if j in (44,45,46) else .12
 amount=.447 if streak else .044 if j in (34,35) else .033 if j in (40,42,47) else .13 if j in (44,45,46) else .205
 formula=f'(((frame-1)/24-{t0})*{speed})'
 motion={'d':'57 画面运动'}
 prev=list(source.outputs[0].links)
 images=[]
 for ii in (0,1):
  y=1160-ii*423
  a=num(t,f'{amount}*d*({formula}+{ii*.5}-floor({formula}+{ii*.5}))',motion,-2690,y+206)
  v=vec(t,'SCALE',offs,a,-2380,y)
  if j in (44,45,46):
   # Translate the symbol field down without bleeding through to the ring.
   k=addnode(t,'CombineXYZ',-2170,y+185);q=scalar(t,'MULTIPLY',a,.1515,-2390,y+189);L(q,k.inputs[1]);v=vec(t,'ADD',v,k.outputs[0],-1975,y)
  v=vec(t,'ADD',uv.outputs[0],v,-1760,y)
  tex=source if not ii else addnode(t,'TexImage',-1490,y)
  tex.location=(-1490,y);tex.image=im;tex.extension='EXTEND';L(v,tex.inputs[0]);images.append(tex)
 val=num(t,f'.5+.5*cos(6.28318530718*{formula})',{},-1501,1365)
 mix=addnode(t,'MixRGB',-1070,980);mix.label='双层连续推近';L(val,mix.inputs[0])
 for ii,n in enumerate(images):L(n.outputs[0],mix.inputs[ii+1])
 for dest in prev:
  target=dest.to_socket;L(mix.outputs[0],target)
 t.nodes.active=source;feed.append(material)
for ng in D.node_groups:
 if not ng.name.startswith('节目换屏'):continue
 select=ng.nodes['Index Switch'];count=len(select.index_switch_items);assert count==115
 for j,m in enumerate(feed):
  select.index_switch_items.new();select.inputs[count+j+1].default_value=m
 fc=next(f for f in ng.animation_data.drivers if 'Index Switch' in f.data_path)
 key='舷面' if '双环' in ng.name else '主面' if '中央母屏' in ng.name else '转播' if '竖屏' in ng.name else '翼面'
 dep(fc,'v5',sync,key);fc.driver.expression=fc.driver.expression.replace('else 101+live','else 81+v5 if use and v5>=0 else 101+live')
 print('ROUTE',ng.name,key,fc.driver.expression)
for key in desk.keys():
 if key[:2].isdigit() and int(key[:2]) in (6,27,28,29,30,31,32):desk.id_properties_ui(key).update(max=47,soft_max=47)
desk.update_tag()
S['现场分屏表']+=' / '+' / '.join(str(j)+' '+v for j,v in enumerate(titles,34))
# A short circuit at the belt moves independently from the top and bottom screens.
chan('腰闪',[(0,1),(149,.35),(157,.2),(170,1),(173,.21),(177,.9),(181,.08),(185,.53),(188,.07),(192,.21),(194,1),(201,.78),(204,.1),(207,.93),(210,.06),(215,.65),(228,.14),(240,.31),(258,.8),(265,.28),(290,.77),(320,.4),(346,.86),(353,.2),(397,.46),(418,.61),(444,.45),(453,1),(539,1),(9860,1),(9948,.68),(9951,1),(10103,1)]+[(10106+t*5,v) for t in range(31) for v in ([.04] if t%2==0 else [1.])]+[(10274,.68)])
for mat in D.materials:
 if not mat.name.startswith('舷缘 | '):continue
 if not mat.node_tree or not mat.node_tree.animation_data:continue
 for f in mat.node_tree.animation_data.drivers:
  if 'inputs[1]' not in f.data_path:continue
  if any(x in mat.name for x in ['反光碗','透镜']):
   dep(f,'pulse',sync,'腰闪');dep(f,'v5zone',sync,'影区');dep(f,'show5',desk,'49 现场分屏')
   f.driver.expression='('+f.driver.expression+')*(1+show5*v5zone*(2.2*pulse-1))'
  if '立筋' in mat.name:
   dep(f,'v5zone',sync,'影区');dep(f,'show5',desk,'49 现场分屏');f.driver.expression='('+f.driver.expression+')*(1+.73*show5*v5zone)'
bpy.context.view_layer.update()
