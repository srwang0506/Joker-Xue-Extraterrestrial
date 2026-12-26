# Primary lamps are fixed to the outer truss. Open the lowest race at each of the 24 axes.
import bmesh
rail=next(o for o in sc.objects if o.name.startswith('舰 · 光闸 · 三道回转轨'))
me=rail.data;bm=bmesh.new();bm.from_mesh(me)
def intersects(v):
 x,y,z=v.co;r=math.hypot(x,y)
 return r>6.8 and abs(r*sin((math.atan2(x,y)+pi/24)%(pi/12)-pi/24))<.344
bmesh.ops.delete(bm,geom=[v for v in bm.verts if intersects(v)],context='VERTS')
bm.to_mesh(me);bm.free();me.update()
# Raise the top anchor only. A cable's bottom stays at the platform clevis.
wires=O['podCables'];dy=(26.-19.9)*(KY-1);wires.location.y+=dy
for f in wires.animation_data.drivers:
 if f.data_path=='scale':f.driver.expression=f.driver.expression.replace('25.68',str(25.68+dy))
channel('退台',[(0,1),(6363,1),(6393,0),(6847,0),(6872,1)])
channel('透射',[(0,.0),(182,.0),(189,.09),(194,.34),(209,.38),(220,.65),(230,.7),(239,.12),(283,.33),(340,.75),(365,.33),(410,.26),(459,.67),(496,.72),(500,.05),(541,.6),(552,1),(4376,1),(4383,.55),(4590,.52),(4667,1),(6460,.74),(6465,.33),(6785,.88),(6830,1)])
for o in sc.objects:
 if not o.animation_data:continue
 for f in o.animation_data.drivers:
  vs={v.name:v.targets[0].data_path for v in f.driver.variables}
  if f.data_path in ('hide_render','hide_viewport') and vs.get('v')=='["pod"]':
   var(f,'cue',track,'舱控');var(f,'pv',track,'舱位');var(f,'enabled',desk,'49 现场分屏')
   f.driver.expression='(u if m else v+(pv-v)*cue*enabled)<.001'
  if vs.get('v')=='["carousel"]' and f.data_path in ('location','hide_render','hide_viewport'):
   var(f,'drop',track,'退台');var(f,'enabled',desk,'49 现场分屏')
   s='(u if m else v*(1-enabled*(1-drop)))'
   f.driver.expression='-16*(1-'+s+')' if f.data_path=='location' else s+'<.001'
for m in D.materials:
 if not m.name.startswith(('光区 ','灯带 ','灯海  /')) or not m.node_tree or not m.node_tree.animation_data:continue
 use=m.name.startswith('光区 ')
 for f in m.node_tree.animation_data.drivers:
  if use and '*g*p*b' in f.driver.expression:
   mul(f,'vignette',vignette='透射')
  if use and 'inputs[0]' in f.data_path and f.driver.expression=='c':
   var(f,'ov',track,'染色');var(f,'cc',track,'通道'+str(f.array_index));f.driver.expression='(1-ov)*c+ov*cc'
# Vertical slits and inboard main panels have a passive, dark grey finish.
for m in cards:
 t=m.node_tree
 for n in t.nodes:
  if n.type=='BSDF_PRINCIPLED':
   n.inputs['Base Color'].default_value=(.016,.018,.022,1)
   n.inputs['Specular IOR Level'].default_value=.218;n.inputs['Roughness'].default_value=.63
  if n.type=='TEX_IMAGE':tex=n
 t.nodes.active=tex
# These grades prevent a white or orange reflection flooding the ship during an otherwise blue pulse.
for l in D.lights:
 if not l.animation_data:continue
 for f in l.animation_data.drivers:
  if f.data_path=='color' and f.array_index in (0,1,2) and not l.name.startswith(('检视','木马')):
   var(f,'ov',track,'染色');var(f,'cc',track,'通道'+str(f.array_index))
   f.driver.expression='('+f.driver.expression+')*(1-ov)+ov*cc'
# Do not carry pyrotechnics across shots with a documented dark stage.
for o in sc.objects:
 if o.name.startswith('粒子 ') and o.animation_data:
  for f in o.animation_data.drivers:
   if f.data_path in ('hide_render','hide_viewport'):
    var(f,'t3',bus,'clock');var(f,'live',desk,'49 现场分屏')
    f.driver.expression='('+f.driver.expression+') or (live and t3<500)'

