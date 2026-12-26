# Cabinet-space UVs independent of the six-zone content and cue switches.
# The calibration tile is generated from an analytic LED package cross-section.
import bpy, math, numpy as np
from math import pi, tau, atan2, sqrt
D=bpy.data;S=bpy.context.scene
desk=next(o for o in S.objects if '01 灯光亮度' in o)
desk['50 模组拼缝']=.86;desk.id_properties_ui('50 模组拼缝').update(min=0.,max=1.,default=.86,description='远近屏体上箱体的接缝与分区反差')
desk['51 灯珠光学']=1.;desk.id_properties_ui('51 灯珠光学').update(min=0.,max=1.,default=1.,description='近距离 RGB 发光芯和遮光罩的表面凹凸，远景自动衰减')
desk.update_tag()
objects=[o for o in S.objects if any(k in o for k in ['屏幕编号','从属于翼屏','转播来源'])]
assert len(objects)==63,len(objects)
for o in objects:
 i=int(o.get('屏幕编号',o.get('从属于翼屏',o.get('转播来源',0))))
 me=o.data
 if '像素箱体' in me.uv_layers:continue
 coords=np.zeros((len(me.loops),2),'f')
 if i>=31:
  heights=[v.co.y for v in me.vertices]
  lo=min(heights);span=max(heights)-lo
  # Render each chamfer as a bank of ten tiles. The sloping rows have different depths.
  for poly in me.polygons:
   li=list(poly.loop_indices);p=[me.vertices[me.loops[l].vertex_index].co for l in li]
   az=np.unwrap([atan2(a.x,a.z) for a in p]);az=az*32/tau
   az=az-math.floor(float(az.mean()))
   coords[li,0]=az*10
   coords[li,1]=[(a.y-lo)*(6 if i==31 else 4)/span for a in p]
 else:
  # Clamshell sub-panels have their own small chassis, independent of rotation.
  if i==0:wh=(43,36)
  elif i<29:wh=(1 if '从属于翼屏' in o else 4 if (i-1)%14>6 else 5,36)
  elif '转播来源' in o:wh=(12,18)
  else:wh=(30,48)
  pts=np.asarray([me.vertices[l.vertex_index].co[:2] for l in me.loops])
  coords[:]=(pts-pts.min(axis=0))/(pts.max(axis=0)-pts.min(axis=0))*wh
 active=me.uv_layers.active.name
 uv=me.uv_layers.new(name='像素箱体',do_init=False);uv.uv.foreach_set('vector',coords.ravel());me.uv_layers.active=me.uv_layers[active];me.update()
# Photometric approximation. Each pixel has a tinted epoxy dome, three dies, a stepped black matrix and a sun visor.
n=256
gx,gy=np.meshgrid((np.arange(n)+.5)/n-.5,(np.arange(n)+.5)/n-.5)
def tile(name,channels):
 im=D.images.new(name,width=n,height=n,alpha=False,float_buffer=False);im.colorspace_settings.name='Non-Color'
 data=np.ones((n,n,4),'f');data[:,:,:3]=np.stack(channels,axis=-1)
 im.pixels.foreach_set(np.clip(data,0,1).ravel());im.file_format='PNG';im.update();im.pack();return im
sat=lambda x:np.clip(x,0,1)
rr=np.hypot(gx,gy)
chip=lambda a,b:np.exp(-((gx-a)**2+(gy-b)**2)/.0061)
diffuse=np.exp(-(rr/.25)**3.8)
core=diffuse*.57+.079*np.exp(-rr**2/.122)
dyes=[chip(-.102,.047),chip(.099,.047),chip(0,-.123)]
colour=tile('发光模组 | 三芯和散射窗',[(core+v*.52)/1.142 for v in dyes])
q=(abs(gx)**5+abs(gy)**5)**.2
dome=sat(1-(rr/.316)**2)**.48
edge=sat((.359-q)*57)
louvre=sat((.059-abs(gy-.403))*76)*sat((.49-abs(gx))*29)
h=.095+.22*edge+.52*dome+.86*louvre
metal=.69-.46*dome-.13*edge+.05*louvre
shroud=tile('发光模组 | 遮光檐和胶体', [h,metal,.28+.46*edge+.25*dome])
# Replace rather than multiply a second fine grid. The new group handles both LED feed and reflection in one place.
ng=next(t for t in D.node_groups if t.name.startswith('发光面  /  点阵'))
ng.nodes.clear()
ng.interface.new_socket(name='画面',in_out='INPUT',socket_type='NodeSocketColor')
for name,typ in [('晶片','Color'),('面罩法线','Vector'),('光泽粗糙度','Float'),('黑位','Color')]:
 ng.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocket'+typ)
def N(t,x,y,txt=None):
 a=ng.nodes.new(t if t.startswith('Node') else 'ShaderNode'+t);a.location=x,y
 if txt:a.label=txt
 return a
L=ng.links.new
def con(v,p):
 if isinstance(v,(float,int,tuple)):p.default_value=v
 else:L(v,p)
def m(code,a,b,x,y):
 node=N('Math',x,y);node.operation=code;con(a,node.inputs[0]);con(b,node.inputs[1]);return node.outputs[0]
def src(name,x,y):
 node=N('Value',x,y,name);d=node.outputs[0].driver_add('default_value').driver;v=d.variables.new();v.name='g';v.type='SINGLE_PROP';v.targets[0].id=desk;v.targets[0].data_path='["'+name+'"]';d.expression='g';return node.outputs[0]
def vm(code,a,b,x,y):
 nd=N('VectorMath',x,y);nd.operation=code;con(a,nd.inputs[0])
 if b is not None:con(b,nd.inputs['Scale'] if code=='SCALE' else nd.inputs[1])
 return nd.outputs[0]
def mix(a,b,t,x,y):
 nd=N('MixRGB',x,y);nd.blend_type='MIX';con(a,nd.inputs[1]);con(b,nd.inputs[2]);con(t,nd.inputs[0]);return nd.outputs[0]
def fade(a,b,x,y):
 rem=N('MapRange',x,y);rem.interpolation_type='SMOOTHERSTEP';rem.clamp=True
 for slot,v in zip(rem.inputs,[dist,a,b,1.,0.]):con(v,slot)
 return rem.outputs[0]
def tex(im,u,x,y):
 nd=N('TexImage',x,y);nd.image=im;nd.interpolation='Linear';nd.extension='REPEAT';L(u,nd.inputs[0]);return nd.outputs[0]
out=N('NodeGroupOutput',1780,200)
srcfeed=N('NodeGroupInput',95,912)
uv=N('UVMap',-1800,95,'模组坐标');uv.uv_map='像素箱体';u=uv.outputs[0]
dist=N('CameraData',-1750,-751).outputs['View Distance']
phys=src('51 灯珠光学',-1368,-1161);slope=src('33 屏幕点距',-1367,-1004)
pixgain=m('MULTIPLY',m('MULTIPLY',fade(1.72,6.45,-1360,-697),phys,-1131,-727),slope,-923,-723)
cabgain=m('MULTIPLY',src('50 模组拼缝',-1261,-1538),fade(10,58,-1557,-1451),-974,-1470)
xy=vm('SCALE',u,56,-1577,209)
light=tex(colour,xy,-1063,353);bump=tex(shroud,xy,-1063,-197)
rad=N('SeparateXYZ',-733,-191);L(bump,rad.inputs[0])
# Camera-distance blending of package-level radiance preserves mean screen brightness.
rgb=vm('SCALE',light,4.70,-550,436)
filt=mix((1.,1.,1.,1.),rgb,pixgain,-247,433)
# One fine module slot at each half-tile and a stronger cabinet split.
def line(uv,cutoff,x,y):
 frac=vm('FRACTION',uv,None,x,y);middle=vm('SUBTRACT',frac,(.5,.5,0.),x+182,y)
 vect=vm('ABSOLUTE',middle,None,x+374,y);sep=N('SeparateXYZ',x+546,y);L(vect,sep.inputs[0])
 widest=m('MAXIMUM',sep.outputs[0],sep.outputs[1],x+731,y)
 return m('GREATER_THAN',widest,.5-cutoff,x+931,y)
edge=line(u,.0039,-1519,1371)
small=line(vm('SCALE',u,2,-1708,1073),.0033,-1520,1073)
j=m('MAXIMUM',m('MULTIPLY',small,.46,-311,1210),edge,-85,1321)
level=m('MULTIPLY',j,cabgain,135,1270)
mask=m('SUBTRACT',1.,level,322,1256);L(mask,out.inputs['光效'])
# Subtle panel-to-panel tolerance follows a physical cabinet and cannot drift with the artwork.
index=vm('FLOOR',u,None,-125,1596)
noise=N('TexWhiteNoise',119,1568);L(index,noise.inputs[0])
var=m('ADD',.957,m('MULTIPLY',noise.outputs[0],.086,338,1607),565,1544)
srcled=vm('MULTIPLY',srcfeed.outputs[0],filt,365,868)
L(vm('SCALE',srcled,var,721,845),out.inputs['晶片'])
b=N('Bump',752,-201,'灌封胶弧面与遮光檐')
b.inputs['Distance'].default_value=.00158
L(m('MULTIPLY',pixgain,.79,311,-412),b.inputs['Strength']);L(rad.outputs[0],b.inputs['Height'])
seam=N('Bump',1105,-205,'机箱接合');seam.inputs['Distance'].default_value=.00169;seam.inputs['Strength'].default_value=.63
L(mask,seam.inputs['Height']);L(b.outputs[0],seam.inputs['Normal']);L(seam.outputs[0],out.inputs['面罩法线'])
rough=m('ADD',.52,m('MULTIPLY',m('SUBTRACT',rad.outputs[1],.52,55,-639),pixgain,293,-661),548,-633)
L(rough,out.inputs['光泽粗糙度'])
base=m('ADD',.007,m('MULTIPLY',rad.outputs[2],.014,304,-895),520,-877)
L(vm('SCALE',(.74,.82,.98),m('MULTIPLY',base,mask,770,-835),1031,-827),out.inputs['黑位'])
bound=0
for ma in D.materials:
 if not ma.node_tree:continue
 t=ma.node_tree
 old=next((a for a in t.nodes if a.type=='GROUP' and a.node_tree==ng),None)
 if not old:continue
 led=t.nodes.get('发光');assert led and led.inputs[0].is_linked,ma.name
 feed=led.inputs[0].links[0].from_socket;t.links.new(feed,old.inputs['画面']);t.links.new(old.outputs['晶片'],led.inputs[0])
 old.width=218;old.location=(-265,-630)
 p=next((a for a in t.nodes if a.type=='BSDF_PRINCIPLED'),None)
 if p is None:
  p=t.nodes.new('ShaderNodeBsdfPrincipled');p.location=(331,-309);p.inputs['Specular IOR Level'].default_value=.23
  add=t.nodes.new('ShaderNodeAddShader');add.location=(692,93)
  dest=next(a for a in t.nodes if a.type=='OUTPUT_MATERIAL');dest.location=(962,94)
  t.links.new(p.outputs[0],add.inputs[0]);t.links.new(led.outputs[0],add.inputs[1]);t.links.new(add.outputs[0],dest.inputs['Surface'])
 for k,label in [('Base Color','黑位'),('Normal','面罩法线'),('Roughness','光泽粗糙度')]:t.links.new(old.outputs[label],p.inputs[k])
 bound+=1
print('PIXEL OPTICS',len(objects),bound,flush=True)
assert bound>=100

