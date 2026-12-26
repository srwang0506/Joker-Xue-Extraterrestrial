# Y points upwards in local stage space. Preserve the hatch seat as a datum.
hull=O['shipHull'];K=1.386;KY=1.255
hull.scale=(K,KY,K);hull.location.y=19.9*(1-KY)
hull['投影腰径估计']=38.344*K
for k in ['pod','podCables']:
 o=O[k];o.scale.x*=K;o.scale.z*=K
 f=relink(o,'location' if k=='pod' else 'scale',[('cue',track,'舱控'),('pv',track,'舱位'),('enabled',desk,'49 现场分屏')])
 f.driver.expression=f.driver.expression.replace('(m*u+(1-m)*v)','(m*u+(1-m)*(v+(pv-v)*cue*enabled))')
iris=O['petals'];iris.driver_remove('rotation_euler',1);iris.rotation_euler.y=0.
def moved(p,b):
 x,y,z=p
 if b<4:
  k=K*(1. if b<2 else 7.15/8.19)
  return V((x*k,19.9+(y-19.9)*KY,-1.4+(z+1.4)*k))
 else:return V((math.copysign(19.78+(abs(x)-19.51)*.792,x),y,z))
# Translate light origins by a constant offset through all shape keys.
for b in range(6):
 ob=next(o for o in sc.objects if o.name.startswith('光区 %02d  /'%(b+1)))
 mesh=ob.data;lamps=[e['p'] for e in catalog['lamps'] if e['bank']==b]
 offset=np.array([moved(p,b)-V(p) for p in lamps],dtype='f').repeat(98,axis=0)
 assert len(offset)==len(mesh.vertices)
 for shape in [mesh.vertices]+[k.data for k in mesh.shape_keys.key_blocks]:
  a=np.empty(offset.shape,dtype='f');shape.foreach_get('co',a.ravel());a+=offset
  shape.foreach_set('co',a.ravel())
 mesh.update()
for o in sc.objects:
 if o.type=='LIGHT' and o.name.startswith('追光  /  '):
  b=0 if '主舰外环' in o.name else 2 if '主舰内环' in o.name else 4 if '翼屏上沿' in o.name else -1
  if b>=0:o.location=world(moved((o.location.x,o.location.z,-o.location.y),b))
 if o.name.startswith(('顶边  /  4 ·','顶边  /  5 ·')):o.location=moved(o.location,4)
# Lens strips along the belly, broken at every lamp yoke. Do not merge the two circuits.
belly=collection('28  /  放射灯肋与舷沿分隔')
def lamp(name,drivekey,strength,colour):
 m=glow(name,'d6e1ff',strength)
 e=next(n for n in m.node_tree.nodes if n.type=='EMISSION')
 drive(e.inputs[1],'default_value',str(strength)+'*l*a*g*p',{'l':(track,drivekey),'a':'01 灯光亮度','g':('43 舷缘灯带' if drivekey=='舷灯' else '44 舱底灯箱'),'p':'power'})
 for j in range(3):
  drive(e.inputs[0],'default_value','c*(1-e)+b*e',{'c':colour+str(j),'e':(track,'染色'),'b':(track,'通道'+str(j))},j)
 return m
colour=[(0,(.4,.72,1)),(155,(.4,.72,1)),(169,(1,.08,.06)),(189,(1,.13,.11)),(193,(.60,.38,1)),(214,(.5,.23,1)),(229,(.17,.76,1)),(260,(.3,.63,1)),(344,(.41,.37,1)),(383,(.29,.61,1)),(386,(1,.53,.77)),(396,(1,.53,.77)),(399,(.06,.74,1)),(443,(.06,.74,1)),(451,(.39,.32,.95)),(478,(1,.18,.42)),(502,(1,.09,.035)),(541,(1,.25,.45)),(9866,(1,.1,.08)),(10277,(1,.095,.02))]
for j in range(3):channel('通道'+str(j),[(s,v[j]) for s,v in colour])
channel('染色',[(0,1),(567,1),(595,0),(9861,0),(9866,1)])
plate=lamp('肋灯 | 底部径向','盘灯',7.2,'b')
divider=lamp('肋灯 | 竖向折线','舷灯',4.6,'a')
s=Part()
for a,b in [(10.61,13.64),(15.04,16.55)]:
 for x in (-.133,.133):
  s.block(iron,(x,23.566,(a+b)/2),(.116,.098,b-a))
  for u in range(6):
   z=a+(u+.5)*(b-a)/6
   s.block(plate,(x,23.504,z),(.074,.034,(b-a)/6-.029))
bar=s.mesh('折角与外侧肋灯')
for i in range(32):obj('放射 · %02d'%(i+1),bar,belly,hull,ang=tau*i/32)
s=Part()
for r,y,r2,y2 in [(17.29,24.91,19.17,26.345),(19.14,26.754,18.347,28.189)]:
 for n in range(6):
  A=n/6;B=A+.161
  s.rod(divider,(0,y+A*(y2-y),r+A*(r2-r)),(0,y+B*(y2-y),r+B*(r2-r)),.039,8)
edge=s.mesh('双排斜边灯槽')
for i in range(32):obj('分隔 · %02d'%(i+1),edge,belly,hull,ang=tau*i/32)
# Fit the taller rim clear of the house truss. Deform only the upper hanging frame.
for o in O['stageGrid'].children:
 if o.type!='MESH':continue
 me=o.data;arr=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',arr.ravel());x,y,z=arr.T
 y[:]-=np.clip((y-21.6)*.49,0,2.55)*np.clip((25-abs(x))*.5,0,1)
 me.vertices.foreach_set('co',arr.ravel());me.update()
print('BEAMS',K,KY,flush=True)
