# Each atlas contains central, wing, portrait and narrow-band images. Native UVs keep them optically separate.
import re
imgset={}
for j in range(1,18):
 im=D.images.load(str(W/'图形'/f'{j}.jpg'));im.pack();im.filepath='//图形/'+str(j)+'.jpg';im.name='分屏 · %02d  /  同步四画幅'%j
 imgset[j]=im
def packed_uv(ob):
 idx=ob['屏幕编号'];me=ob.data
 orig=me.uv_layers['UVMap'];a=np.empty(len(me.loops)*2,dtype='f');orig.uv.foreach_get('vector',a);a=a.reshape((-1,2))
 u=a[:,0].copy();v=a[:,1].copy()
 if idx==0:
  x,y,w,h=0,0,1536,1152;wu,hv=24.,18.
 elif idx<29:
  x,y,w,h=0,1152,2048,896
  if idx<=14:u=1-u
  wu,hv=37.41,18.
 elif idx<31:
  x,y,w,h=1536,0,648,1152;u=(u-.315)/.37
  if idx==29:u=1-u
  wu,hv=12.,21.3
 else:
  x,y,w,h=2048,1152,1024,400
  # Integer repeats are reset independently at polygon seams. No interpolation across an atlas boundary.
  u=u*2
  if idx==32:u+=.5
  for f in me.polygons:
   ii=list(f.loop_indices);u[ii]-=math.floor(float(np.mean(u[ii])))
  wu,hv=3.5893,1.44
 a[:,0]=(x+3+(w-6)*u)/3072;a[:,1]=1-(y+3+(h-6)*(1-v))/2048
 uv=me.uv_layers.new(name='画幅');uv.uv.foreach_set('vector',a.ravel());me.uv_layers.active=uv
 du=me.uv_layers.new(name='模组');a[:,0]=u*round(wu/.5);a[:,1]=v*round(hv/.5);du.uv.foreach_set('vector',a.ravel())
 me.uv_layers.active=me.uv_layers['画幅'];me.uv_layers['UVMap'].active_render=True
for o in list(sc.objects):
 if '屏幕编号' in o:packed_uv(o)
ctrl('33 屏幕点距',.74,0,1,'衰减远处像素栅格，保留近景箱体分缝')
def ledmask():
 tree=D.node_groups.new('发光面  /  点阵与拼缝','ShaderNodeTree')
 tree.interface.new_socket(name='光效',in_out='OUTPUT',socket_type='NodeSocketFloat')
 out=tree.nodes.new('NodeGroupOutput');out.location=(1300,80)
 def math2(op,a,b,x,y):return mathop(tree,op,a,b,x,y)
 L=tree.links.new
 uv=node(tree,'UVMap',-1580,141);uv.uv_map='模组'
 def radial(scale,x,y):
  v=node(tree,'VectorMath',x,y);v.operation='MULTIPLY_ADD';L(uv.outputs[0],v.inputs[0]);v.inputs[1].default_value=(scale,scale,0);v.inputs[2].default_value=(.5,.5,0)
  f=node(tree,'VectorMath',x+195,y);f.operation='FRACTION';L(v.outputs[0],f.inputs[0])
  m=node(tree,'VectorMath',x+385,y);m.operation='SUBTRACT';m.inputs[1].default_value=(.5,.5,0);L(f.outputs[0],m.inputs[0]);return m.outputs[0]
 rb=radial(1.,-1320,158);small=radial(64.,-1320,-115)
 parts=node(tree,'SeparateXYZ',-741,157);L(rb,parts.inputs[0])
 edges=[math2('ABSOLUTE',v,0,-566,348-j*155) for j,v in enumerate(parts.outputs[:2])]
 least=math2('MINIMUM',*edges,-370,243);edge=math2('LESS_THAN',least,.004,-188,221)
 le=node(tree,'VectorMath',-711,-138);le.operation='LENGTH';L(small,le.inputs[0])
 pixels=math2('GREATER_THAN',le.outputs[1],.39,-490,-103)
 d=node(tree,'CameraData',-701,-412)
 def level(key,lo,hi,strength,y):
  mp=node(tree,'MapRange',-258,y);mp.clamp=True;L(d.outputs['View Distance'],mp.inputs[0]);mp.inputs[1].default_value=lo;mp.inputs[2].default_value=hi;mp.inputs[3].default_value=strength;mp.inputs[4].default_value=0
  return math2('MULTIPLY',mp.outputs[0],key,126,y)
 dark=math2('ADD',level(pixels,.7,9,.87,-217),level(edge,15,59,.59,45),360,132)
 ctrlv=node(tree,'Value',318,-121);drive(ctrlv.outputs[0],'default_value','g',{'g':'33 屏幕点距'})
 val=math2('MULTIPLY',dark,ctrlv.outputs[0],605,93);v=math2('SUBTRACT',1.,val,808,123)
 L(math2('MAXIMUM',v,.046,1035,154),out.inputs[0]);return tree
mask=ledmask()
for m in D.materials:
 if not m.name.startswith(('LED ','换屏 ')):continue
 t=m.node_tree;L=t.links.new
 uv=node(t,'UVMap',-991,226);uv.uv_map='画幅'
 old=node(t,'UVMap',-988,-96);old.uv_map='UVMap'
 for tex in [n for n in t.nodes if n.type=='TEX_IMAGE']:
  n=int(Path(tex.image.filepath).stem)
  if n in imgset:
   tex.image=imgset[n];L(uv.outputs[0],tex.inputs[0])
  else:L(old.outputs[0],tex.inputs[0])
 em=t.nodes['发光'];maskg=node(t,'Group',-228,-460);maskg.node_tree=mask
 v=node(t,'Value',-223,-325);drive(v.outputs[0],'default_value','g*(.68+2.76*p)',{'g':'02 画面亮度','p':'power'})
 em.inputs[1].driver_remove('default_value')
 g=mathop(t,'MULTIPLY',v.outputs[0],maskg.outputs[0],16,-250)
 L(g,em.inputs[1])
for m in D.materials:
 if m.name.startswith("灯带 065"):
  em=m.node_tree.nodes.get('发光')
  fc=next(f for f in m.node_tree.animation_data.drivers if 'inputs[1]' in f.data_path);fc.driver.expression='('+fc.driver.expression+')*.32'
print('LED',len(imgset),len([ob for ob in sc.objects if '屏幕编号' in ob]),flush=True)

