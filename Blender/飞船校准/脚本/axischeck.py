from mathutils import Vector as V
import bpy
sc=bpy.context.scene
O=bpy.data.objects
def axescheck(frame):
 sc.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 forks={o['臂号']:o for o in sc.objects if '臂号' in o};heads={o['灯位']:o for o in sc.objects if '灯位' in o}
 targets={o['落点']:o for o in sc.objects if '落点' in o}
 assert len(heads)==len(forks)==len(targets)==72
 delta=tilt=off=0
 for b in range(6,12):
  beam=next(o for o in sc.objects if o.name.startswith('光区 %02d  /'%(b+1))).evaluated_get(dg)
  me=beam.data
  for j,key in enumerate(sorted([k for k,o in heads.items() if o['灯区']==b])):
   tip=beam.matrix_world@(sum((me.vertices[98*j+84+x].co for x in range(14)),V((0,0,0)))/14)
   m=heads[key].matrix_world
   axis=m.to_3x3()@V((0,0,1));ex=m.to_3x3()@V((1,0,0))
   mid=beam.matrix_world@(sum((me.vertices[98*j+x].co for x in range(14)),V((0,0,0)))/14)
   d=(tip-mid).normalized();delta=max(delta,(axis-d).length)
   tilt=max(tilt,abs(1-abs(ex.dot(forks[key].matrix_world.to_3x3()@V((1,0,0))))))
   off=max(off,(mid+d*.24-m@V((0,0,.24))).length)
 print('TRACK ERR',frame,delta,tilt,off,flush=True)
 assert off<.0001 and tilt<.01
for f in [1,5862,10113,55117,106929,125671,166726,246696]:axescheck(f)

