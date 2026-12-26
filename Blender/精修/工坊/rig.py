# Proscenium engineering / linked sound system, screen hardware, motorised lighting
gr=collection('14  /  线阵与吊挂');gwing=collection('15  /  翼屏与布线');gy=collection('16  /  面光与洗墙')
for o in list(O['lighting'].children):
 if o.type=='MESH':drop(o)
for o in list(O['lightsticks'].children):
 if o.type=='MESH':drop(o)
# Remove the old fixed aperture surface on the washlight row only.
for o in list(O['stageGrid'].children):
 if o.name.split('/')[-1].strip() in ('006','008'):drop(o)
def loc(p,a,x,y,z):return (p[0]+x*cos(a)+z*sin(a),p[1]+y,p[2]+z*cos(a)-x*sin(a))
def tube(s,m,x,y,z1,z2,r,n=12,r2=None):s.rod(m,(x,y,z1),(x,y,z2),r,n,r2)
# Ribbed, powder-coated waveguide and acoustic grille, mesh perforation in object space.
grill=coating('列阵  /  冲孔钢网','2e343d',.47,.48)
def grille():
 t=grill.node_tree;p=t.nodes.get('Principled BSDF');l=t.links.new
 co=node(t,'TexCoord',-1330,139);sep=node(t,'SeparateXYZ',-1130,120);l(co.outputs['Object'],sep.inputs[0])
 cb=node(t,'CombineXYZ',-948,131);l(sep.outputs[0],cb.inputs[0]);l(sep.outputs[1],cb.inputs[1])
 vo=node(t,'TexVoronoi',-755,120);vo.voronoi_dimensions='2D';vo.inputs['Scale'].default_value=106;vo.inputs['Randomness'].default_value=0;l(cb.outputs[0],vo.inputs['Vector'])
 m=node(t,'ValToRGB',-537,108);l(vo.outputs[0],m.inputs[0]);r=m.color_ramp
 r.elements[0].position=.27;r.elements[0].color=(.0007,.001,.0012,1)
 r.elements[1].position=.38;r.elements[1].color=(.045,.055,.077,1);l(m.outputs[0],p.inputs['Base Color'])
 b=node(t,'Bump',-214,-140);b.inputs['Distance'].default_value=.0016;b.inputs['Strength'].default_value=.54;l(m.outputs[0],b.inputs['Height']);l(b.outputs[0],p.inputs['Normal'])
grille()
s=Part()
s.block(iron,(0,0,-.042),(1.34,.461,.87));s.block(rubber,(0,0,.403),(1.254,.413,.042))
for j in [-1,1]:
 s.block(alloy,(j*.65,0,.409),(.047,.449,.06));s.block(iron,(j*.358,0,.436),(.538,.37,.056))
 for k in [-1,1]:
  s.block(alloy,(0,k*.214,.424),(1.25,.021,.032))
  s.block(iron,(j*.682,0,k*.321),(.05,.43,.129))
  s.block(alloy,(j*.702,0,k*.321),(.02,.408,.065))
  for y in [-.162,.162]:s.rod(bright,(j*.714,y,k*.321),(j*.738,y,k*.321),.021,8)
  tube(s,bright,j*.65,k*.166,.437,.445,.009,6)
 s.block(grill,(j*.36,0,.469),(.51,.366,.011))
 s.block(rubber,(j*.678,0,.019),(.041,.24,.311))
 s.rod(alloy,(j*.727,-.116,-.044),(j*.727,.116,-.044),.021,12)
 for y in [-.1,.1]:s.rod(iron,(j*.674,y,-.044),(j*.735,y,-.044),.029)
for j in range(-2,3):s.block(grill,(j*.041,0,.44),(.035,.372,.042))
s.block(iron,(0,-.111,.474),(.106,.036,.012))
for x,v in zip([-.025,0,.025],[.011,.022,.014]):s.block(bright,(x,-.111,.485),(.013,v,.006))
s.block(rubber,(0,.01,-.48),(.4,.178,.045))
for x in [-.12,.12]:tube(s,alloy,x,0,-.521,-.49,.046)
cabinet=s.mesh('双低频线阵  /  机箱及销钉')
for sign in [-1,1]:
 for inner in [True,False]:
  a=-sign*(.129 if inner else .268)
  x=sign*(18.75 if inner else 47.86)
  p=(x,18.08,3.58 if inner else 4.66);name=('左' if sign<0 else '右')+('主扩' if inner else '外补')
  group=obj(name+'  /  吊点',None,gr,root,p,a);group.empty_display_size=.16
  # pivot around the front pin for a progressively curved vertical array
  y=z=0.;s=Part();signal=[];last=None
  for j in range(16):
   tilt=radians(1+j*.43+max(j-7,0)**2*.343)
   R=Matrix.Rotation(tilt,3,'X')
   co=V((0,y,z))+R@V((0,-.249,-.422))
   o=inst(name+'  /  柜 %02d'%(j+1),cabinet,gr,group,co,r=.005);o.rotation_euler.x=tilt
   q=co+R@V((.12,0,-.515))
   if last is not None:signal.append([last,last+V((.06,-.12,-.19)),q+V((0,.085,-.143)),q])
   last=q
   for d in [-1,1]:
    s.block(alloy,co+R@V((.691*d,-.238,.344)),(.027,.125,.066),R)
    s.block(alloy,co+R@V((.691*d,-.222,-.315)),(.027,.121,.067),R)
   y-=.493*cos(tilt);z-=.493*sin(tilt)
  for side in [-1,1]:
   s.block(iron,(side*.59,.124,-.442),(.174,.21,1.21))
   for side2 in [-1,1]:
    s.block(alloy,(0,.144,-.44+side2*.475),(1.35,.158,.112))
    s.block(bright,(side*.59,.247,-.44+side2*.475),(.194,.05,.17))
    s.rod(iron,(side*.59,.257,-.44+side2*.475),(side*.56,2.64,-p[2]+2.39+side2*.46),.027)
    s.rod(alloy,(side*.59,.26,-.44+side2*.475),(side*.586,.41,-.44+side2*.475-.054),.057)
  s.block(iron,(0,2.64,-p[2]+2.39),(1.86,.23,2.02))
  s.block(alloy,(0,2.96,-p[2]+2.07),(1.89,.22,1.85))
  inst(name+'  /  吊梁及连杆',s.mesh(name+'吊挂'),gr,group,r=.007)
  signal.append([(.12,-.22,-.948),(.18,.24,-1.4),(.23,1.47,-1.42),(.24,2.82,-p[2]+1.72)])
  curve(name+'  /  跳接线束',signal,.016,cab,gr,group)
# Refine the LED chassis and give the rear module its own harness, breakers and retaining latches.
def module():
 s=Part()
 for d in [-1,1]:
  s.block(iron,(d*1.165,0,-.433),(.11,1.926,.077))
  for y in [-.846,0,.846]:
   s.block(iron,(d*.607,y,-.475),(1.116,.076,.088))
   s.block(alloy,(d*1.16,y,-.534),(.15,.154,.062))
   tube(s,bright,d*1.16,y,-.587,-.561,.033,6)
  for y in [-.613,.611]:
   s.block(alloy,(d*.65,y,-.451),(.431,.119,.078))
   s.block(iron,(d*.65,y,-.502),(.38,.075,.049))
  for y in [-.32,.32]:
   tube(s,alloy,d*.128,y,-.717,-.64,.051)
   tube(s,rubber,d*.128,y,-.739,-.711,.038)
  s.block(bright,(d*.227,0,-.666),(.03,.746,.034))
 s.block(ice,(.055,.202,-.675),(.017,.017,.01));s.block(dot,(.103,.202,-.675),(.017,.017,.01))
 s.block(alloy,(-.099,-.214,-.67),(.178,.064,.011))
 for j in range(8):s.block(iron,(-.163+j*.016,-.214,-.679),(.003+(j%4)*.002,.047,.004))
 return s.mesh('柜体  /  横梁、锁扣、电源和跳线')
unit=module()
h=Part()
for d in [-1,1]:
 for j in range(18):
  y=j-8.5
  h.block(iron,(d*1.301,y,-.094),(.036,.998,.173))
  h.block(bright,(d*1.317,y,-.125),(.02,.046,.12))
  h.block(iron,(d*1.289,y,-.008),(.032,.999,.014))
  h.block(rubber,(d*.66,y-.499,-.0005),(1.307,.006,.012))
 for x in [.28,.397,.498,.58]:h.rod(alloy,(x*d,-8.94,-.452),(x*d,8.94,-.452),.012,8)
for j in [-1,1]:
 for delta,r,material in [(.088,.284,iron),(.116,.304,bright),(.147,.326,iron)]:
  h.rod(material,(0,j*(9+delta),-.04),(0,j*(9+delta+.026),-.04),r,24)
 for i in range(10):
  a=tau*i/10;h.rod(bright,(.295*cos(a),j*9.16,-.04+.295*sin(a)),(.295*cos(a),j*9.201,-.04+.295*sin(a)),.014,6)
frame=h.mesh('开合叶  /  齿圈、压条和侧板')
for i in range(1,29):
 par=O['wall'+str(i)]
 obj('叶 %02d  /  边框'%i,frame,gwing,par).scale.x=1.019 if (i-1)%14>=4 else 1
 lines=[]
 for j in range(9):
  y=j*2-8
  obj('叶 %02d  /  机箱 %02d'%(i,j+1),unit,gwing,par,(0,y,0))
  if j>=8:continue
  for d in [-1,1]:
   lines.append([(d*.128,y+.32,-.727),(d*.164,y+.41,-.804),(d*.345,y+.69,-.797),(d*.347,y+1.19,-.794),(d*.17,y+1.57,-.773),(d*.128,y+1.68,-.727)])
 curve('叶 %02d  /  电力与数据'%i,lines,.019,cab,gwing,par,rounds=0)
# Complete emitters above and behind wing panels.
gyA=glow('翼屏  /  主色透镜','b3e6ff',7.8,'a',{'w':'wall'},'.09+w')
gyB=glow('翼屏  /  副色透镜','ffe6ee',6.5,'b',{'w':'wall'},'.09+w')
s=Part()
for j in range(12):
 y=1.04+1.532*j
 tube(s,iron,0,y,-1.675,-1.539,.254,20)
 tube(s,bright,0,y,-1.54,-1.525,.242,24)
 tube(s,rubber,0,y,-1.523,-1.505,.222,24)
 for k in range(7):
  x=.133*sin(tau*k/6) if k else 0;dy=.133*cos(tau*k/6) if k else 0
  tube(s,alloy,x,y+dy,-1.505,-1.489,.062,12,.064)
  tube(s,gyB if j%3==0 else gyA,x,y+dy,-1.488,-1.474,.054,12,.044)
 for d in [-1,1]:
  s.block(iron,(d*.247,y,-1.709),(.05,.174,.31))
  s.block(gyA if j%3 else gyB,(d*.296,y+.35,-1.672),(.041,.714,.016))
wash=s.mesh('背光  /  七眼镜组与线灯')
s=Part()
for d in [-1,1]:
 s.block(iron,(d*.29,-.128,-.311),(.086,.451,.181));s.rod(alloy,(d*.32,0,-.325),(d*.372,0,-.325),.102,16)
 s.rod(iron,(d*.372,0,-.325),(d*.385,0,-.325),.069,16)
 s.rod(bright,(d*.385,0,-.325),(d*.395,0,-.325),.033,6)
 s.block(iron,(d*.257,-.48,-.63),(.122,.126,.79))
 for j in range(3):
  s.block(alloy,(d*.257,-.544,-.43-.176*j),(.145,.016,.071))
s.block(iron,(0,-.376,-.31),(.71,.174,.416))
for z,z2,r1,r2,m in [(-.613,-.433,.169,.24,iron),(-.435,-.149,.243,.226,iron),(-.15,-.086,.229,.241,alloy),(-.086,-.031,.238,.232,iron),(-.031,-.022,.206,.189,bright),(-.023,-.014,.184,.177,rubber)]:
 tube(s,m,0,0,z,z2,r1,32,r2)
for j in range(6):tube(s,rubber,0,0,-.439+j*.038,-.427+j*.038,.251-j*.002,28)
for i in range(10):tube(s,bright,.219*sin(i*tau/10),.219*cos(i*tau/10),-.035,-.022,.008,6)
head=s.mesh('顶边  /  追光筒与俯仰轴')
for i,ent in enumerate([e for e in catalog['groups'] if e['name'].startswith('wall') and 0<int(e['name'][4:])<=28]):
 loc0=ent['p'];a=ent['r'][1]
 obj('洗墙  /  第 %02d 组'%(i+1),wash,gy,root,(loc0[0],0,loc0[2]),a)
def moved(p,b):
 x,y,z=p
 if b>=6:return V((x+(math.copysign(.48,x) if b in [8,9] and z>51 else 0),y+.21,z))
 if b>=4:return V((x,19.88,4.031))
 return V(p)
mapping=[]
for b in range(4,12):
 lamps=[q['p'] for q in catalog['lamps'] if q['bank']==b]
 ob=next(o for o in sc.objects if o.name.startswith('光区 %02d  /'%(b+1)))
 n=len(ob.data.vertices)//len(lamps);assert n==98
 shift=np.array([moved(p,b)-V(p) for p in lamps],dtype='f').repeat(n,axis=0).ravel()
 for shape in [ob.data.vertices]+[k.data for k in ob.data.shape_keys.key_blocks]:
  arr=np.empty(len(shift),dtype='f');shape.foreach_get('co',arr);arr+=shift;shape.foreach_set('co',arr)
 ob.data.update()
 if b in [4,5]:
  s=Part();ap=glow('顶边  /  菲涅耳 %d'%b,'d8f3ff',24,'a' if b==4 else 'b',{'g':'bank'+str(b)},'g')
  tube(s,ap,0,0,-.018,-.003,.172,32,.155)
  for r in [.127,.095,.057]:tube(s,ap,0,0,-.003,0,r,32)
  glass=s.mesh('顶边  /  透镜')
  for j,p in enumerate(lamps):
   xyz=moved(p,b)
   ob=inst('顶边  /  %d · %02d'%(b,j+1),head,gy,root,xyz,r=.004)
   obj('发光面',glass,gy,ob)
 for p in lamps:mapping.append((world(p),world(moved(p,b))))
for ob in sc.objects:
 if ob.type=='LIGHT' and ob.data.type=='SPOT':
  for p,q in mapping:
   if (ob.location-p).length<.015:ob.location=q;break
print('RIG',len(gr.objects),len(gy.objects),flush=True)

