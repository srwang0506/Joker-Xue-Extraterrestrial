# Bowl and the parterre: numbered bays, a service spine, walkways, seats, remote control sticks.
hallgrp=collection('17  /  国家体育场 · 观众区')
rng=random.Random(177);U=rng.uniform
cloth=coating('场馆  /  吸音内衬','070810',.06,.87)
chair=coating('席位  /  暗红聚丙烯','35141d',.09,.53)
metalchair=coating('席位  /  黑烤漆脚架','262632',.54,.41)
aisle=glow('场馆  /  疏散引导','94afc9',.36)
aisleg=glow('场馆  /  安全门','53e3bd',.78)
roofrim=glow('场馆  /  檐口冷光','6980a2',.144)
def bowl(a,r,y):return V(((66+r)*sin(a),y,38+(82+r)*cos(a)))
def bridge(g,m,a,b,w,h):
 angle=(b-a).to_track_quat('X','Y').to_matrix()
 g.block(m,(a+b)*.5,((b-a).length,h,w),angle)
# Low-tessellation geometry close to the floor. Make the points editable and instance a shared seat/rod.
def scatter(name,points,angles,proto):
 me=D.meshes.new(name+' · 锚点');me.from_pydata(points,[],[]);me.update()
 att=me.attributes.new('姿态','FLOAT_VECTOR','POINT');att.data.foreach_set('vector',np.asarray(angles,dtype='f').ravel())
 ob=obj(name,me,hallgrp,root)
 ob.display_type='WIRE' if '光棒' in name else 'SOLID'
 template=obj(name+' · 母件',proto,hallgrp,root);template.hide_render=True;template.hide_set(True);template.hide_select=True
 ng=D.node_groups.new(name,'GeometryNodeTree');ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 def gn(id,x,y):n=ng.nodes.new(id);n.location=(x,y);return n
 l=ng.links.new;inp=gn('NodeGroupInput',-500,140);out=gn('NodeGroupOutput',300,140)
 inf=gn('GeometryNodeObjectInfo',-478,-30);inf.inputs['Object'].default_value=template;inf.inputs['As Instance'].default_value=True
 attn=gn('GeometryNodeInputNamedAttribute',-480,-310);attn.data_type='FLOAT_VECTOR';attn.inputs['Name'].default_value='姿态'
 rot=gn('FunctionNodeEulerToRotation',-223,-260);l(attn.outputs['Attribute'],rot.inputs[0])
 instn=gn('GeometryNodeInstanceOnPoints',-12,151)
 l(inp.outputs[0],instn.inputs['Points']);l(rot.outputs[0],instn.inputs['Rotation']);l(inf.outputs['Geometry'],instn.inputs['Instance']);l(instn.outputs['Instances'],out.inputs[0])
 md=ob.modifiers.new('保持为实例','NODES');md.node_group=ng
 return ob
trav=Part()
# Service ribbons separate the three tiers. Each is backed by a continuous soffit.
for t,(r,y) in enumerate([(0,-.7),(15.3,9.3),(30,21)]):
 for j in range(168):
  a=tau*j/168;b=tau*(j+1)/168
  for rad,dy,h,m in [(r-.19,-.64,1.35,cloth),(r-.265,.061,.083,alloy),(r-.27,-.31,.033,roofrim),(r-.28,-1.24,.062,iron),(r-.3,.949,.048,alloy),(r-.28,.566,.028,iron)]:
   bridge(trav,m,bowl(a,rad,y+dy),bowl(b,rad,y+dy),.059,h)
  trav.rod(iron,bowl(a,r-.29,y),bowl(a,r-.29,y+.952),.034,6)
  if j%4==0:
   bridge(trav,aisleg,bowl(a,r-.31,y-.69),bowl(a+.006,r-.31,y-.69),.05,.15)
   for k in range(0,19,2):bridge(trav,aisle,bowl(a,r+k*.716,y+k*(.455+t*.09)+.05),bowl(a+.003,r+k*.716,y+k*(.455+t*.09)+.05),.049,.033)
  if t:
   bridge(trav,cloth,bowl(a,r-.08,y-1.481),bowl(b,r-.08,y-1.481),1.62,.53)
obj('三级看台  /  防护栏与引导照明',trav.mesh('看台边界'),hallgrp,root)
# Layered saddle roof. Reference stadium has a deep service volume behind the inner opening.
q=Part()
for j in range(132):
 a=tau*j/132;b=tau*(j+1)/132
 def cap(a,r,d):return bowl(a,r,39+7*sin(a)**2+2.5*(45-r)/33+d)
 for r in [12,19,28,36,45]:
  q.rod(iron,cap(a,r,-.08),cap(b,r,-.08),.185,7)
  q.rod(alloy,cap(a,r,-1.4),cap(b,r,-1.4),.132,6)
  q.rod(iron,cap(a,r,-1.4),cap(b,r,-.08),.089,6)
  if r==45:continue
  s={12:19,19:28,28:36,36:45}[r]
  q.start(cloth);k=len(q.v);q.v.extend([cap(a,r,.29),cap(b,r,.29),cap(b,s,.29),cap(a,s,.29)]);q.face((k,k+1,k+2,k+3))
 q.rod(iron,cap(a,12,-1.28),cap(b,45,-1.39),.191,8)
 q.rod(roofrim,cap(a,11.88,-.39),cap(b,11.88,-.39),.056,6)
 if j%3==0:
  q.rod(iron,cap(a,12,-1.31),cap(a,12,-2.41),.072,7)
  q.block(iron,cap(a,12,-2.53),(1.44,.365,.57),Matrix.Rotation(a,3,'Y'))
  for d in range(-2,3):q.rod(aisle,cap(a+.0028*d,12,-2.7),cap(a+.0028*d,12,-2.74),.073,8)
obj('内檐  /  腹杆、顶膜与灯桥',q.mesh('鞍形顶棚'),hallgrp,root)
p=Part();p.block(chair,(0,.426,0),(.433,.053,.361));p.block(chair,(0,.639,.182),(.436,.36,.052),Matrix.Rotation(.139,3,'X'));p.block(rubber,(0,.829,.208),(.42,.037,.043))
for x in [-.164,.164]:
 p.block(metalchair,(x,.213,-.04),(.023,.423,.042));p.block(metalchair,(x,.407,.089),(.021,.365,.03),Matrix.Rotation(.575,3,'X'))
seat=p.mesh('折叠席')
sp=[];sa=[];sticks=[([],[]) for _ in range(5)]
def seatplace(pos,a,level):
 sp.append(pos);sa.append((0,a,0))
 if rng.random()>(.827 if level else .91):return
 matid=rng.choices(range(5),weights=[24,30,25,14,7])[0]
 sticks[matid][0].append((pos[0]+U(-.19,.19),pos[1]+U(1.20,1.88),pos[2]+U(-.17,.17)))
 sticks[matid][1].append((U(-.55,.49),U(-.56,.56),U(-.64,.7)))
for i in range(104):
 z=14.55+i*.917
 if z%18<2.4:continue
 for j in range(176):
  x=(j-87.5)*.679
  if abs(x)<5.85 and z<64 or abs(abs(x)-43)<6.2 and z<39.5 or abs(x)%15>13.3 or (x/63)**2+((z-38)/79)**2>.951:continue
  seatplace((x,-2.81,z),0,False)
for t,(r,y) in enumerate([(0,-.7),(15.3,9.3),(30,21)]):
 for k in range(19):
  for j in range(42):
   if 14<=j<=27:continue
   count=17+3*t+int(k/7)
   for i in range(count):
    a=(j+.101+.867*(i+.5)/count)*tau/42
    pt=bowl(a,r+k*.716+.359,y+k*(.455+t*.09)+.04)
    seatplace(pt,a,True)
print('SEATS',len(sp),[len(x[0]) for x in sticks],flush=True)
scatter('内场及看台  /  折叠座椅',sp,sa,seat)
for j,(pts,angs) in enumerate(sticks):
 orig=next(m for m in D.materials if m.name.startswith('灯带 %03d'%(86+j%4)))
 m=orig.copy();m.name='灯海  /  灵敏度 '+str(j+1);t=m.node_tree;em=t.nodes['发光']
 # Clip highlights on the darker bands while leaving rare bright pinpoints.
 val=em.inputs[1].links[0].from_socket
 gain=[1.7,.29,.79,.56,2.93][j]
 fac=mathop(t,'MULTIPLY',val,gain,12,-148);t.links.new(fac,em.inputs[1])
 g=Part();r=.029+.0035*j;h=.265+.023*j
 g.rod(iron,(0,-.145,0),(0,-.002,0),.026,6)
 g.rod(bright,(0,-.012,0),(0,.015,0),r+.002,6)
 g.rod(m,(0,.016,0),(0,h,0),r,7,r*.89)
 g.rod(m,(0,h,0),(0,h+.015,0),r*.89,7,r*.47)
 ob=scatter('光棒  /  回路 %02d'%(j+1),pts,angs,g.mesh('导光棒 %02d'%j));ob.display_type='SOLID'

