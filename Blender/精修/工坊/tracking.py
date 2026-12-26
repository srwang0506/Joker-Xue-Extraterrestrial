# The light cone is animated by shape keys. Solve its current aim using opposing rim points.
cgAim=collection('20  /  随动标靶 · 地灯')
forks={o['臂号']:o for o in sc.objects if '臂号' in o}
heads={o['灯位']:o for o in sc.objects if '灯位' in o}
assert len(forks)==len(heads)==72
for b in range(6,12):
 beam=next(o for o in sc.objects if o.name.startswith('光区 %02d  /'%(b+1)))
 mesh=beam.data
 group=[i for i,p in enumerate(catalog['lamps']) if p['bank']==b]
 # Each beam centre-line starts at the trunnion and passes through its lens along the settled axis.
 # Recompute all absolute shape-key offsets in that frame. Sweeps use relative deltas.
 pivots=np.asarray([heads[key].location[:] for key in group],dtype='f')
 shift=(pivots-np.array([moved(catalog['lamps'][key]['p'],b) for key in group],dtype='f'))
 u=np.array([0.,.018,.085,.264,.608,.838,1.],dtype='f')
 for shape in [mesh.vertices]+[k.data for k in mesh.shape_keys.key_blocks]:
  arr=np.empty(len(shape)*3,dtype='f');shape.foreach_get('co',arr)
  pts=arr.reshape((-1,7,14,3));pts+=(1-u[None,:,None,None])*shift[:,None,None,:]
  for k in range(len(group)):
   origin=pivots[k];dir=V(pts[k,-1].mean(axis=0)-origin).normalized()
   perp=dir.cross(V((1.,0,0))).normalized();up=dir.cross(perp)
   # Preserve original winding at the first two rings at all aims, avoid a twisted throat.
   for j in (0,1):
    q=pts[k,j].mean(axis=0);radius=np.linalg.norm(pts[k,j,0]-q)
    a0=V(pts[k,j,0]-q)
    e=(a0-dir*a0.dot(dir)).normalized();y=dir.cross(e)
    for z in range(14):pts[k,j,z]=q+np.array(e*cos(tau*z/14)+y*sin(tau*z/14))*radius
  shape.foreach_set('co',arr)
 mesh.update()
 for j,idx in enumerate(group):
  a=heads[idx];fork=forks[idx];points=[]
  for k in (0,7):
   v=obj('边界 %d.%d'%(idx,k),None,cgAim,beam);v.empty_display_size=.013;v.hide_select=True
   v.parent_type='VERTEX';v.parent_vertices[0]=98*j+84+k;points.append(v)
  t=obj('中心 %d'%idx,None,cgAim);t.hide_select=True;t.empty_display_size=.04;t['落点']=idx
  for k in range(2):
   c=t.constraints.new('COPY_LOCATION');c.target=points[k];c.influence=1. if k==0 else .5
  c=a.constraints.new('TRACK_TO');c.name='光心  /  跟随光轴';c.target=t;c.track_axis='TRACK_Z';c.up_axis='UP_Y'
  c=fork.constraints.new('LOCKED_TRACK');c.name='水平回转';c.target=t;c.track_axis='TRACK_Z';c.lock_axis='LOCK_Y'
  a['焦点编号']=idx
  # Physical spot samples also follow the beam bank, without aim decoupled from the head.
  p=world(moved(catalog['lamps'][idx]['p'],b))
  for ob in sc.objects:
   if ob.type=='LIGHT' and ob.data.type=='SPOT' and (ob.location-p).length<.015:
    for k in range(3):ob.driver_remove('rotation_euler',k)
    ob.parent=a;ob.location=(0,0,.251);ob.rotation_euler=(pi,0,0)
    break
bpy.context.view_layer.update()
print('TRACK ready',len(forks),flush=True)

