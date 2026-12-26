# Model the revealed dark rows as an articulated return on the two edges of a shallow centre cassette.
# Each group is still one independent cue channel; there is no interpolated scaling at runtime.
folds=collection('31  /  主翼屏 · 回折边与联轴节')
ratio=.674
s=Part();w0=(1-ratio)/2
s.block(iron,(.5,0,-.064),(.99,17.99,.106))
for j in range(18):
 y=j-8.5
 s.block(rubber,(.5,y,-.129),(.707,.922,.067))
 s.block(alloy,(.5,y-.49,-.123),(.99,.02,.04))
 for side in [0,1]:
  s.block(iron,(.035+.93*side,y,-.118),(.066,.983,.086))
  for yy in [-.36,.36]:s.rod(bright,(.036+.925*side,y+yy,-.156),(.036+.925*side,y+yy,-.169),.021,6)
 if j%2==0:
  s.block(iron,(.01,y+.5,-.131),(.179,.44,.086))
  s.rod(alloy,(.024,y+.235,-.15),(.024,y+.765,-.15),.052,9)
  s.block(cab,(.516,y+.5,-.191),(.476,.15,.07))
frame=s.mesh('翼屏 · 折边机箱')
for i in range(1,29):
 if (i-1)%14<7:continue
 parent=O['wall'+str(i)];scalex=parent.scale.x
 front=panels[i];orig=front.data.copy();maxx=max(v.co.x for v in orig.vertices);w=maxx*2*scalex
 a0=parent.rotation_euler.y;sign=-1 if i<15 else 1
 # Close each edge into the rear cavity, so the picture remains legible from both sides.
 f=next(f for f in parent.animation_data.drivers if f.data_path=='rotation_euler')
 f.driver.expression=f.driver.expression.replace('1.048*(','.24*(')
 parent.scale.x*=ratio
 layers0={uv.name:np.array([v.vector[:] for v in uv.uv],dtype='f') for uv in orig.uv_layers}
 def crop(me,lo,hi):
  # Blender copies may share a UV buffer. Explicitly allocate each new loop array.
  while len(me.uv_layers):me.uv_layers.remove(me.uv_layers[-1])
  for key,uv in layers0.items():
   a=uv[:,0].min();b=uv[:,0].max();left=next(uv[l.index,0] for l in me.loops if me.vertices[l.vertex_index].co.x<0)
   z=uv.copy();z[:,0]=a+(b-a)*(lo if left==a else 1-hi)+(hi-lo)*(uv[:,0]-a)
   layer=me.uv_layers.new(name=key,do_init=False)
   layer.uv.foreach_set("vector",z.ravel())
  me.uv_layers.active=me.uv_layers['画幅'];me.uv_layers['画幅'].active_render=True;me.update()
 crop(front.data,w0,1-w0)
 for d in (-1,1):
  label='%02d · %s'%(i,'左' if d<0 else '右')
  p=obj('铰接  /  '+label,None,folds,root,parent.location)
  p.empty_display_size=.09
  c=p.constraints.new('COPY_ROTATION');c.name='随主铰轴';c.target=parent;c.owner_space='LOCAL';c.target_space='LOCAL'
  hinge=obj('折轴  /  '+label,None,folds,p,(d*w*ratio*.5,0,-.028))
  hinge.empty_display_size=.054
  drive(hinge,'rotation_euler',str(d*1.573)+'*min(1,1.4*(m*u+(1-m)*(v+(a-v)*k*e)))',{'m':'07 机构手动接管','u':'08 翼屏开度','v':'wall','a':(track,'铰链'),'k':(track,'翼控'),'e':'49 现场分屏'},1)
  back=obj('箱体  /  '+label,frame,folds,hinge,(0,0,.028));back.scale.x=d*w*w0
  o=front.copy();folds.objects.link(o);o.data=orig.copy();o.parent=hinge
  o.location=(d*w*(w0/2+.0005),0,.028)
  o.scale.x=scalex*(w0-.0015);o.name='折边光栅  /  '+label
  del o['屏幕编号'];o['从属于翼屏']=i
  crop(o.data,0,w0) if d<0 else crop(o.data,1-w0,1)
 D.meshes.remove(orig)
print('HINGES',len(folds.objects))
