# Executed in the time-track namespace. Use metres around world (0,1.4,0).
import bmesh
ns={}
exec((W/'../../精修/工坊/ship.py').read_text().split('def mounting_shell(')[0],ns)
Part=ns['Part'];Q=ns['Q'];X=ns['X'];Y=ns['Y'];Z=ns['Z']
def material(n):return D.materials['舰体 | '+n]
dark,steel,paint,rim,seal,nickel,black=[material(n) for n in ('石墨电泳钢','喷砂钢','设备烤漆','铝镁板','耐候密封垫','镍铬','遮光百叶')]
ns.update(steel=steel,nickel=nickel,black=black)
def emit(n,c,v,refs):
 m=D.materials.new('舱底 / '+n);m.use_nodes=True;m.diffuse_color=(*c,1)
 t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1)
 o=t.nodes.new('ShaderNodeOutputMaterial');o.location=(280,0);t.links.new(e.outputs[0],o.inputs[0])
 drive(e.inputs[1],'default_value',v,refs)
 return m
act='07 机构手动接管';enable='49 现场分屏';door='55 舱门推演'
pair=put('接驳井  /  盘心',None,rig);pair.location=(0,1.4,0)
white=emit('关节白光',(.43,.715,1.),'(.03+1.64*b+5.7*h)*a*e',{'b':'盘灯','h':'出舱光','a':'01 灯光亮度','e':'44 舱底灯箱'})
cyan=emit('分段导轨',(.11,.56,1.),'(.057+3.2*b+4.4*h)*a*e',{'b':'盘灯','h':'出舱光','a':'01 灯光亮度','e':'44 舱底灯箱'})
amber=emit('舱锁', (1.,.18,.028),'(.03+2.2*b)*a*e',{'b':'盘灯','a':'01 灯光亮度','e':'44 舱底灯箱'})
def optional(o):
 for k in ('hide_render','hide_viewport'):drive(o,k,'not use',{'use':door})
# Three staggered leaves per side pass below the dark outer race.
shell=Part()
shell.revolve([(2.056,17.476),(2.122,17.435),(2.724,17.435),(2.814,17.506),(2.814,17.79),(2.745,17.838),(2.685,17.476)], [nickel,rim,steel,dark,steel,dark],160)
for r,b,h,z,ma in [(2.154,.028,.02,17.414,white),(2.24,.036,.023,17.415,black),(2.658,.024,.021,17.41,cyan),(2.701,.033,.023,17.42,steel)]:
 shell.revolve([(r,z+h),(r,z),(r+b,z),(r+b,z+h)],ma,160)
for j in range(48):
 a=j*tau/48;sn,cs=sin(a),cos(a);u=Vec((-sn,cs,0));v=Vec((cs,sn,0))
 p=u*2.437+Z*17.404
 shell.box(p,(.275,.249,.072),paint,.016,a);shell.box(p-Z*.034,(.218,.115,.043),black,.01,a)
 for h in [-1,1]:shell.screw(p+h*v*.11-Z*.036,-Z,.012,nickel)
 for h in [-1,0,1]:shell.box(p+h*v*.056-Z*.06,(.028,.073,.018),amber if j%4==0 else white,.003,a)
 # Outside ribs are broken to leave both side pockets free.
 if abs(cs)<.58:shell.box(u*2.739+Z*17.694,(.097,.093,.4),dark,.017,a)
for sg in (-1,1):
 for q in (2.08,2.16):
  shell.bar((-2.56,sg*q,17.68),(2.56,sg*q,17.68),.051,.057,steel,.012)
 for j in (-1,1):
  shell.box((2.41*j,2.119*sg,17.662),(.29,.251,.321),dark,.029)
  shell.rod((2.41*j,2.119*sg,17.48),(2.41*j,2.119*sg,17.53),.075,rim,24)
o=put('舱口  /  环形滑道和门锁',shell.build('滑道与定位爪'),rig,pair);optional(o)
gvars={'m':act,'p':'11 降落舱下降','manual':'56 舱门开度','a':'门片','d':'舱位','b':'pod','e':enable}
exp='max(manual if m else a*e,min(1,(p if m else d if e else b)*11.5))'
for j in range(3):
 a=Part();x0=.007+j*.689;z=17.503+.102*j
 a.box((x0+.339,0,z),(.68,4.129,.079),dark,.014)
 for k in range(-5,6):
  y=k*.365
  a.box((x0+.34,y,z-.042),(.619,.354,.012),paint,.005)
  for q in [-1,1]:a.screw((x0+.34+q*.282,y+.136,z-.049),-Z,.012)
  for i in range(5):a.box((x0+.26,y+i*.034-.106,z-.049),(.34,.016,.005),black)
  a.box((x0+.523,y-.026,z-.05),(.039,.23,.006),steel)
 a.box((x0+.055,0,z-.042),(.018,3.935,.012),white if j==0 else rim)
 for r in (.714,1.495,1.845):
  if r<x0:continue
  end=min(x0+.67,r);hi=math.acos((x0+.01)/r);lo=math.acos(end/r)
  for sgn in (-1,1):
   a.cable([(r*cos(A),sgn*r*sin(A),z-.052) for A in np.linspace(lo,hi,33)],.012,cyan if r>1.8 else nickel,8)
 me=a.build('伸缩弧纹门片')
 for sgn in (-1,1):
  side='左' if sgn<0 else '右';o=put(f'舱门  /  {side}{j+1}',me,rig,pair)
  o.rotation_euler.z=pi if sgn<0 else 0
  drive(o,'location',str(sgn*(2.079-j*.685))+'*'+exp,gvars,0)
  optional(o);o['净空起点']=x0
# Remove the fixed suspension blocks from the shared lamp mesh. Keep the optics and face gaskets.
leaves=sorted([o for o in O if o.name.startswith('舰 · 北京 · 八段切角灯箱')],key=lambda o:o.name)
assert len(leaves)==8
me=leaves[0].data;bm=bmesh.new();bm.from_mesh(me)
todo=[v for v in bm.verts if abs(v.co.z-20.094)<.06 and any(abs(v.co.y-y)<.123 for y in (3.16,5.15,7.10))]
# Delete only the attachment islands stacked above the top lattice.
todo+=[v for v in bm.verts if any(abs(v.co.y-y)<.14 for y in (3.16,5.15,7.10)) and abs(v.co.x)<.5 and v.co.z>18.77+.107*(v.co.y-2.305)+.41 and abs(abs(v.co.x)-.296)<.134]
discard=set(todo)
while todo:
 v=todo.pop()
 for e in v.link_edges:
  u=e.other_vert(v)
  if u not in discard:discard.add(u);todo.append(u)
assert len(discard)<len(me.vertices)*.36,(len(discard),len(me.vertices))
bmesh.ops.delete(bm,geom=list(discard),context='VERTS');bm.to_mesh(me);bm.free();me.update()
# True radial hinge, paired telescope and independent end bearings. The hoop itself never spins.
ph=Vec((0,7.88,19.91));pvars={'m':act,'q':'内盘','p':'11 降落舱下降','e':enable,'u':'56 舱门开度','amp':'59 灯箱俯仰'}
angle='.177*amp*(max(u,min(1,p*9)) if m else q*e)'
guide=Part()
for sign in (-1,1):
 guide.box((sign*.65,7.88,20.11),(.283,.367,.67),paint,.035)
 guide.rod((sign*.51,7.88,19.91),(sign*.879,7.88,19.91),.132,rim,24)
 guide.rod((sign*.878,7.88,19.91),(sign*.91,7.88,19.91),.088,nickel,16)
 for r in (3.36,5.84):
  guide.box((sign*.291,r,20.107),(.314,.34,.161),dark,.025)
  guide.rod((sign*.291,r,20.13),(sign*.291,r,19.816 if r<5 else 19.836),.089,rim,16)
outer=guide.build('转轴和吊架')
sleeve=Part()
for sign in (-1,1):
 sleeve.rod((sign*.291,0,0),(sign*.291,0,-1),.047,nickel,12)
 sleeve.rod((sign*.291,0,-.03),(sign*.291,0,-.53),.066,dark,12)
 sleeve.rod((sign*.291,0,-.48),(sign*.291,0,-.55),.078,rim,12)
shaft=sleeve.build('拉杆')
for j,o in enumerate(leaves):
 hub=put(f'灯箱铰座  /  {j+1:02}',outer,rig,o.parent);hub.matrix_basis=o.matrix_basis
 hinge=put(f'内盘俯仰  /  {j+1:02}',None,rig,hub);hinge.location=ph
 o.parent=hinge;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix.Translation(-ph)
 drive(hinge,'rotation_euler',angle,pvars,0)
 for r in (3.36,5.84):
  a=put(f'内盘推杆  /  {j+1:02} · {r}',shaft,rig,hub)
  a.location=(0,r,20.025)
  base=18.77+.107*(r-2.305)+.463
  T='('+angle+')';D0=ph.y-r
  # Intersection of the vertical guide with the tilted top of the moving blade.
  drive(a,'scale',f'.1155+{D0:.6f}*tan({T})+{(ph.z-base):.6f}/cos({T})',pvars,2)
# Blue perimeter, pale inner laminate, occasional white bursts along the central axis.
for key,special,boost in [('折面边光',(.11,.68,1),3.3),('折面导光板',(.065,.39,.86),2.63),('折面内板',(.028,.135,.36),2.2)]:
 m=material(key)
 for f in m.node_tree.animation_data.drivers:
  dep(f,'v5',sync,'内盘');dep(f,'flash',sync,'出舱光');dep(f,'state',desk,enable)
  raw=f.driver.expression
  if 'inputs[0]' in f.data_path:f.driver.expression='('+raw+')*(1-v5*state)+v5*state*('+str(special[f.array_index])+'+.32*flash)'
  else:f.driver.expression='('+raw+')*(1+state*(v5*'+str(boost)+'+flash*4.9))'
# Thin forward diffusion in a bounded noise field. No volumetric world.
fog=D.materials.new('舱口 / 向下释雾');fog.use_nodes=True;t=fog.node_tree;t.nodes.clear()
def node5(b,x,y):
 n=t.nodes.new('ShaderNode'+b);n.location=(x,y);return n
L=t.links.new
def field(op,a,b,x,y):
 n=node5('Math',x,y);n.operation=op
 for inp,val in zip(n.inputs,(a,b)):
  if isinstance(val,(float,int)):inp.default_value=val
  else:L(val,inp)
 return n.outputs[0]
coord=node5('TexCoord',-1230,0);grad=node5('VectorMath',-981,32);grad.operation='DISTANCE';grad.inputs[1].default_value=(.5,.5,.5);L(coord.outputs['Generated'],grad.inputs[0])
shell=field('MAXIMUM',field('SUBTRACT',1,field('MULTIPLY',grad.outputs['Value'],2,-795,0),-624,0),0,-451,0)
noise=node5('TexNoise',-972,-250);noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=4.35;noise.inputs['Detail'].default_value=3.5;noise.inputs['Distortion'].default_value=.82
drive(noise.inputs['W'],'default_value','t*.239',{'t':'clock'});L(coord.outputs['Generated'],noise.inputs['Vector'])
layer=field('MULTIPLY',shell,field('MAXIMUM',0,field('SUBTRACT',noise.outputs['Fac'],.37,-592,-238),-396,-207),-174,-99)
gain=node5('Value',-221,-302);drive(gain.outputs[0],'default_value','2.35*p*a*e',{'p':'烟口','a':'58 舱口光雾','e':enable})
vol=node5('VolumeScatter',241,-58);vol.inputs['Color'].default_value=(.85,.919,1.,1.);vol.inputs['Anisotropy'].default_value=.17
L(field('MULTIPLY',layer,gain.outputs[0],14,-98),vol.inputs['Density']);L(vol.outputs[0],node5('OutputMaterial',468,-56).inputs['Volume'])
blob=Part();blob.box((0,0,0),(8.55,8.55,10.66),fog);mo=put('出舱  /  局部雾流',blob.build('舱雾'),rig,pair)
mo.display_type='WIRE';drive(mo,'location','14.55-2.52*x',{'x':'烟口'},2)
for prop in ('hide_render','hide_viewport'):drive(mo,prop,'p*a*e<.0001',{'p':'烟口','a':'58 舱口光雾','e':enable})
for j in range(4):
 a=tau*(j+.5)/4;d=D.lights.new(f'气闸逆光 {j+1}','SPOT');o=put(d.name,d,rig,pair);o.location=(2.86*cos(a),2.86*sin(a),17.35)
 o.rotation_euler=(Vec((cos(a)*.29,sin(a)*.29,9))-o.location).to_track_quat('-Z','Y').to_euler()
 d.spot_size=.52;d.spot_blend=.72;d.shadow_soft_size=.12;d.color=(.56,.76,1.)
 drive(d,'energy','8100*x*a*e*g',{'x':'出舱光','a':'58 舱口光雾','g':'01 灯光亮度','e':enable})
print('MECHANICS',len(rig.objects),len(discard),flush=True)
