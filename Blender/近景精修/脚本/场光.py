# Optical response of the rig, controlled spill from LED and audience variance.
import bpy,math
from mathutils import Vector as V
D=bpy.data;S=bpy.context.scene;O=D.objects
desk=next(o for o in S.objects if '01 灯光亮度' in o)
bus=next(o for o in S.objects if '调度轨' in o.name)
track=next(o for o in S.objects if '补充轨' in o.name and '天光' in o)
g=D.collections.new('41  /  面光反射与侧逆光');S.collection.children.link(g)
def ctl(name,v,desc):
 desk[name]=float(v);desk.id_properties_ui(name).update(min=0.,max=(1. if name.startswith('54 ') else 2.),default=float(v),description=desc);desk.update_tag()
ctl('52 联动反光',1,'按屏幕和时间段改变环壁及台面的间接光')
ctl('53 近景轮廓',1,'控制灯具、台沿和机柜侧边的掠射光')
ctl('54 灯海层次',1,'减弱重复的观众灯棒，按席位分散亮度，0 可关闭变化')
def var(f,nn,ob,key):
 v=f.driver.variables.new();v.name=nn;v.type='SINGLE_PROP';v.targets[0].id=ob;v.targets[0].data_path='["'+key+'"]'
def drive(o,key,expression,refs,index=-1):
 f=o.driver_add(key,index) if index!=-1 else o.driver_add(key)
 f.driver.type='SCRIPTED'
 for nn,pr in refs.items():
  d=desk if pr in desk else bus if pr in bus else track
  assert pr in d,pr
  var(f,nn,d,pr)
 f.driver.expression=expression
 return f
def xyz(p):return V((p[0],-p[2],p[1]))
def strip(name,p,q,power,col,width,depth,rim=False,cue='1'):
 l=D.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=width;l.size_y=depth;l.color=col
 refs={'a':'01 灯光亮度','day':'天光','p':'power','gain':'53 近景轮廓' if rim else '52 联动反光','s':'02 画面亮度','art':'环幕','show':'49 现场分屏'}
 raw=f'{power}*gain*a*(.12+.88*p)*({cue})'+('' if rim else '*s')
 drive(l,'energy',raw,refs)
 o=O.new(name,l);g.objects.link(o);o.location=xyz(p);o.rotation_euler=(xyz(q)-xyz(p)).to_track_quat('-Z','Y').to_euler()
 return o
# Main light sources are overhead. Low broad kickers are set beyond the picture frame.
for d in (-1,1):
 strip('翼屏  /  型材反射',(d*39,8.92,9.2),(d*46.1,11.,3.),837,(.36,.65,1.),1.2,10,True)
 strip('舷边  /  长条柔光',(d*18.6,29.8,29),(d*9,27.5,22),2380,(.7,.81,1),6.9,.46,True)
 strip('延伸台  /  侧边反射',(d*8.4,2.7,44),(d*3.8,-.1,44),884,(.32,.48,1),.54,15,True)
 strip('舱底  /  光幕反馈',(d*18,12,4.9),(d*6,23,3),7600,(.052,.235,1.),9,4,False,'(1-.96*day)*(.18+.82*(art==8 and show))')
 strip('舱底  /  琥珀返照',(d*14.4,16,15),(d*15.5,24.2,11.6),6420,(1.,.268,.041),3.8,3.3,False,'(art==8 and show)')
 strip('翼后  /  色彩反射',(d*28,6.5,.21),(d*22,2.4,8),5300,(.127,.195,1),10,1.1,False,'(1-.85*day)*(.14+.86*(art==8 and show))')
 strip('翼前  /  侧面返照',(d*31.2,4.8,2.4),(d*21.8,9.6,6.4),10600,(1.,.15,.034),12,1.13,False,'(art==0 or art==2) and show')
 strip('台口  /  涂层切光',(d*4.8,3.1,64.2),(0,-.64,58.5),686,(.42,.66,1),.58,4.5,True)
strip('舷边  /  斜向切光',(-5.1,27.78,32.1),(4.21,28.1,24.6),1050,(.52,.68,1),8,.95,True)
strip('舷边  /  画面反弹',(7.14,24.66,31.2),(5.12,28.19,24.58),2575,(1.,.285,.06),5,1,False,'(art==8 and show)')
# Cool off house lights after sunset. The front key follows the time-of-show falling light.
for l in D.lights:
 if l.name.startswith(('舞群面光','屋顶天光','冷逆光','轮廓 · 外沿')):
  raw=l.energy
  drive(l,'energy',f'{raw}*(.44+.56*d)',{'d':'天光'})
 if l.name.startswith(('舷侧  /  冷光','舷侧  /  内弧','舱底反光','马台  /  定点光','旋转台  /','台口染色','追光  /','屏幕溢光')) and l.animation_data:
  for f in l.animation_data.drivers:
   if f.data_path!='energy':continue
   var(f,'sun',track,'天光');var(f,'ribbon',track,'环幕')
   factor='.48+.52*sun' if l.name.startswith(('舷侧','舱底')) else '(.29 if ribbon==8 else .84)' if l.name.startswith(('旋转台','马台')) else '(.54 if ribbon==8 else .89)'
   f.driver.expression='('+f.driver.expression+')*('+factor+')'
# Alternate amber and blue pools in the radiating battens. Keep a single shared mesh per circuit.
bars=sorted([o for o in S.objects if o.name.startswith('放射 ·')],key=lambda o:o.name)
barsrc=D.materials['肋灯 | 底部径向']
for k,hue in enumerate([(.045,.305,1.),(1,.34,.045),(.09,.144,1.)]):
 mat=barsrc.copy();mat.name='光肋  /  '+['蓝晶','琥珀','靛蓝'][k]
 for f in mat.node_tree.animation_data.drivers:
  var(f,'ribbon',track,'环幕');var(f,'show',desk,'49 现场分屏')
  if 'inputs[0]' in f.data_path:
   f.driver.expression=str(hue[f.array_index])+' if ribbon==8 and show else ('+f.driver.expression+')'
  if 'inputs[1]' in f.data_path:
   f.driver.expression='('+f.driver.expression+')*(.69 if ribbon==8 else .86)'
 for i,o in enumerate(bars):
  if i%3!=k:continue
  for slot in o.material_slots:
   if slot.material==barsrc:slot.link='OBJECT';slot.material=mat
def tint(m,hue,strength):
 for f in m.node_tree.animation_data.drivers:
  if 'inputs[0]' not in f.data_path or f.array_index not in (0,1,2):continue
  var(f,'ribbon',track,'环幕');var(f,'show',desk,'49 现场分屏')
  f.driver.expression='('+f.driver.expression+')*('+str(hue[f.array_index])+' if ribbon==8 and show else 1)'
for m in D.materials:
 if not m.node_tree or not m.node_tree.animation_data:continue
 if m.name.startswith(('光区 ','顶边  /  菲涅耳','翼屏  /  主色透镜','翼屏  /  副色透镜','侧塔 |')):
  tint(m,(.22,.62,1.) if ('右' in m.name or m.name.endswith('a')) else (.42,.17,.95),1)
 if m.name.startswith('灯海  /  灵敏度'):
  tint(m,(.19,.47,1.),1)
  t=m.node_tree;em=t.nodes['发光'];val=em.inputs[1].links[0].from_socket
  rng=t.nodes.new('ShaderNodeObjectInfo');rng.location=(-644,-960)
  ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(-443,-933)
  r=ramp.color_ramp;r.interpolation='EASE';r.elements[0].color=(.023,.023,.023,1);r.elements[1].color=(1.,1.,1.,1)
  for x,p in [(.35,.057),(.72,.25),(.93,.68)]:r.elements.new(x).color=(p,p,p,1)
  t.links.new(rng.outputs['Random'],ramp.inputs[0])
  v=t.nodes.new('ShaderNodeValue');v.location=(-198,-1222);drive(v.outputs[0],'default_value','min(g,1)',{'g':'54 灯海层次'})
  a=t.nodes.new('ShaderNodeMixRGB');a.location=(-59,-788);a.inputs[1].default_value=(.48,.48,.48,1);t.links.new(v.outputs[0],a.inputs[0]);t.links.new(ramp.outputs[0],a.inputs[2])
  d=t.nodes.new('ShaderNodeMath');d.operation='MULTIPLY';d.location=(220,-669);d.inputs[1].default_value=2.01;t.links.new(a.outputs[0],d.inputs[0])
  mm=t.nodes.new('ShaderNodeMath');mm.operation='MULTIPLY';mm.location=(496,-424);t.links.new(val,mm.inputs[0]);t.links.new(d.outputs[0],mm.inputs[1]);t.links.new(mm.outputs[0],em.inputs[1])
 # Give the front row a narrower geometric beam footprint and softer ambient haze during the ballad.
 if m.name.startswith('光区 '):
  for f in m.node_tree.animation_data.drivers:
   if '*g*p*b' in f.driver.expression:
    var(f,'ribbon',track,'环幕')
    f.driver.expression='('+f.driver.expression+')*(1.44 if ribbon==8 else 1.08)'
for o in S.objects:
 if '外补  /  吊点' in o.name:o.location.z+=.32
for n in S.compositing_node_group.nodes:
 if n.type=='GLARE':
  n.inputs['Strength'].default_value=.59;n.inputs['Threshold'].default_value=1.07;n.inputs['Size'].default_value=.56
S.cycles.samples=80;S.cycles.preview_samples=12
print('SPILL',len(g.objects),len(bars))

