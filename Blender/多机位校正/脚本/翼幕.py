# Measured in projection. Seven visible panels across the front plus seven on a return.
wing=collection('29  /  前列、回折与透景幕')
panels={int(o['屏幕编号']):o for o in sc.objects if '屏幕编号' in o}
P=O['wall0'];P.location=(0,9.6,-17.86);P.scale.x=21.5/24
# Blackout backing retracts on the VCR. Front mesh still receives the screen feed.
for o in P.children:
 if '屏幕编号' not in o:
  for prop in ('hide_render','hide_viewport'):drive(o,prop,'op*auto*tr>.01 and m<0 and z<0',{'op':(track,'开口'),'tr':'46 中央透光','auto':'49 现场分屏','m':'06 画面指定','z':'27 中央母屏画面'})
s=Part()
s.block(rubber,(0,4.11,-18.11),(21.98,8.64,.09))
for x in np.linspace(-10.69,10.69,7):
 for dx in [-.37,.37]:
  s.rod(iron,(x+dx,.12,-18.4),(x+dx,21.24,-18.4),.072,10)
 for i in range(17):
  dx=.37*(1-2*(i%2));s.rod(alloy,(x+dx,i*1.24,-18.37),(x-dx,(i+1)*1.24,-18.37),.037,7)
 for j in range(5):
  s.block(iron,(x,10.42+j*1.65,-18.12),(.86,1.61,.155))
for y in [.56,8.42,9.25,18.82,19.54]:
 s.block(iron,(0,y,-18.36),(22.6,.21,.61))
for x in np.linspace(-10.7,10.7,82):
 s.rod(cab,(x,8.08,-18.0),(x,18.82,-18.0),.013,6)
for d in [-1,1]:
 s.block(iron,(d*14.77,-.22,-13.3),(8.5,.395,10.9))
 s.block(iron,(d*5.29,-.22,-13.3),(10.62,.395,10.9))
 for x in np.linspace(9.68,18,4):
  for y in [19.39,20.11]:s.rod(alloy,(d*x,y,-19.14),(d*x,y,-10.8),.085,10)
  for i in range(9):
   z=-19.14+i*.93;y=19.39+.72*(i%2)
   s.rod(iron,(d*x,y,z),(d*x,39.5-y,z+.93),.052,9)
obj('回廊  /  七列后架、暗挡、拉索与吊轨',s.mesh('回廊'),wing,root)
# Clip old stationary service cassettes that protrude into the new return. Keep the upper girders.
import bmesh
for o in O['stageGrid'].children:
 if o.type!='MESH':continue
 me=o.data;bm=bmesh.new();bm.from_mesh(me)
 # Remove old fixed backlights and return masking. Vertex coordinates are stage-local metres.
 rm=[v for v in bm.verts if ((abs(v.co.x)<18.00 and v.co.y<19.79 and v.co.z<-.5) or (19.51<abs(v.co.x)<46.92 and .15<v.co.y<18.85 and -4.25<v.co.z<2.2 and abs(v.co.z+3.95)>.47))]
 if rm:bmesh.ops.delete(bm,geom=rm,context='VERTS');bm.to_mesh(me);me.update()
 bm.free()
for i in range(1,29):
 o=O['wall'+str(i)];j=(i-1)%14;sign=-1 if i<=14 else 1
 inner=j<7;idx=j%7
 if inner:
  dx,dz=1.104,2.354;x=10.926+dx*(j+.5);z=-17.72+dz*(j+.5);width=math.hypot(dx,dz)
 else:
  dx,dz=3.069,.385;x=19.75+dx*(idx+.5);z=-1.175+dz*(idx+.5);width=math.hypot(dx,dz)
 base=math.atan2(dz,dx)
 o.location=(sign*x,9.6,z)
 o.scale.x=(width-.052)/(2.622 if j<4 else 2.672)
 o['列别']='侧向回折' if inner else '正面七扇'
 o['铰轴序号']=idx+1
 f=relink(o,'rotation_euler',[('cal',track,'翼控'),('angle',track,'铰链'),('ret',desk,'48 两翼内折'),('ena',desk,'49 现场分屏')])
 fold='m*u+(1-m)*(v+(angle-v)*cal*ena)'
 expr=('(.396*ret)*(' if inner else '1.048*(')+fold+')'
 f.driver.expression=str(-sign)+'*('+str(round(base,6))+'+'+expr+')'
 wash=O['洗墙  /  第 %02d 组'%i];wash.location=(sign*x,0,z);wash.rotation_euler.y=-sign*base
 # recessed feed truss above moving leaf
 rail=Part()
 for side in [-1,1]:
  rail.block(iron,(0,19.35,side*.35),(width,.13,.108))
  rail.rod(alloy,(0,18.81,side*.35),(0,19.61,side*.35),.072,10)
 rail.block(iron,(0,19.07,0),(.79,.31,.89))
 rail.rod(alloy,(0,18.74,0),(0,19.14,0),.179,16)
 obj('回转 · %02d  /  固定轨座'%i,rail.mesh('轨座'),wing,root,wash.location,-sign*base)
for sign in [-1,1]:
 wall=O['wall29' if sign<0 else 'wall30'];wall.scale=(15.26/12,24.14/21.3,1)
 wall.location=(55.91*sign,10.38,3.67);wall.rotation_euler.y=-sign*.115
 s=Part()
 for d in [-1,1]:
  s.block(iron,(7.73*d,0,-1.85),(.181,24.38,3.97))
  s.block(rubber,(0,d*12.158,-1.86),(15.34,.172,3.85))
  s.block(alloy,(7.657*d,0,.085),(.066,24.17,.131))
  for j in range(16):
   y=-11.45+j*1.51;s.block(iron,(7.575*d,y,-.47),(.284,.19,.8));s.rod(bright,(7.577*d,y,-.23),(7.577*d,y,-.046),.054,8)
 for x in [-6.9,0,6.9]:s.block(iron,(x,0,-.497),(.157,24.46,.422))
 s.block(rubber,(0,-12.573,-1.955),(15.61,1.17,4.5))
 obj('侧屏 · 遮檐和落地裙幕',s.mesh('侧边架'),wing,root,wall.location,wall.rotation_euler.y)
# Separate UV set for the new split mapping. Preserve original title screens and animated fades.
for i,o in list(panels.items())+[(int(q['转播来源']),q) for q in sc.objects if '转播来源' in q and q.type=='MESH' and q.data.uv_layers.get('画幅')]:
 me=o.data;uv=me.uv_layers['画幅'];A=np.empty((len(me.loops),2),'f');uv.uv.foreach_get('vector',A.ravel())
 if 1<=i<=28:
  j=(i-1)%14
  for l in me.loops:
   v=me.vertices[l.vertex_index].co
   x=(v.x>0)==(i>14)
   u=(j%7+int(x))/7;h=(v.y+9)/18
   a,b,w,H=(2184,0,888,1152) if j<7 else (0,1152,2048,896)
   A[l.index]=((a+4+(w-8)*u)/3072,1-(b+4+(H-8)*(1-h))/2048)
 if i>=31:
  # One ornament per structural bay. UV wrap occurs at mesh seams only.
  for f in me.polygons:
   ii=list(f.loop_indices);aa=np.array([math.atan2(me.vertices[me.loops[k].vertex_index].co.x,me.vertices[me.loops[k].vertex_index].co.z) for k in ii])
   aa=np.unwrap(aa)*16/tau
   if i==32:aa+=.5
   u=aa-math.floor(aa.mean());A[ii,0]=(2052+1016*u)/3072
 data=me.uv_layers.new(name='现场分区');data.uv.foreach_set('vector',A.ravel());me.uv_layers.active=uv;uv.active_render=True
 for name,value in [('透景幕',float(i==0)),('主舷',float(i>=31)),('投影面',float(1<=i<=28))]:
  ch=me.attributes.new(name,'FLOAT','POINT');ch.data.foreach_set('value',np.full(len(me.vertices),value,'f'))

