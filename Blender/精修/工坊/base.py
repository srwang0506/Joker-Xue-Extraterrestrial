# Blender 5.x / all model units in metres. Keep existing Y-up stage parenting.
import bpy,sys,math,random,json,os,time,mathutils
from mathutils import Vector as V,Matrix
from math import pi,sin,cos,tau,sqrt,radians
from pathlib import Path
import numpy as np
W=Path(__file__).resolve().parent
D=bpy.data;sc=bpy.context.scene;O=D.objects
desk=next(o for o in sc.objects if '自定义属性' in o.name)
mix=next(o for o in sc.objects if '测光与灯区' in o.name)
bus=next(o for o in sc.objects if '调度轨' in o.name)
root=O['lighting'].parent
catalog=json.loads((W/'../../../源码/scene.json').read_text())
def collection(label,parent=None):
 c=D.collections.new(label);(parent or sc.collection).children.link(c);return c
def obj(n,dat,grp,parent=None,p=(0,0,0),ang=0):
 ob=O.new(n,dat);grp.objects.link(ob)
 if parent:ob.parent=parent
 ob.location=p;ob.rotation_euler[1]=ang;return ob
def drop(o):O.remove(o,do_unlink=True)
def ctrl(n,v,lo,hi,desc):
 desk[n]=float(v);desk.id_properties_ui(n).update(min=float(lo),max=float(hi),default=float(v),description=desc);desk.update_tag()
def drive(ob,prop,formula,links,idx=-1):
 fc=ob.driver_add(prop,idx) if idx!=-1 else ob.driver_add(prop)
 d=fc.driver;d.type='SCRIPTED'
 for name,key in links.items():
  var=d.variables.new();var.name=name;var.type='SINGLE_PROP'
  tar=var.targets[0]
  if isinstance(key,tuple):
   tar.id,key=key
  elif key in desk:tar.id=desk
  elif key in mix:tar.id=mix
  else:tar.id=bus;assert key in bus,key
  tar.data_path='["'+key+'"]'
 d.expression=formula;return fc
def node(t,typ,x,y):
 n=t.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
def mathop(t,op,a,b,x,y):
 n=node(t,'Math',x,y);n.operation=op
 for s,k in zip(n.inputs,[a,b]):
  if isinstance(k,(float,int)):s.default_value=k
  else:t.links.new(k,s)
 return n.outputs[0]
def rgb(h):
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])
def coating(label,h,m,r,bump=0):
 mat=D.materials.new(label);mat.use_nodes=True;mat.diffuse_color=(*rgb(h),1);mat.metallic=m;mat.roughness=r
 t=mat.node_tree;p=t.nodes.get('Principled BSDF')
 for k,v in {'Base Color':mat.diffuse_color,'Metallic':m,'Roughness':r}.items():p.inputs[k].default_value=v
 if bump:
  tc=node(t,'TexCoord',-990,40);n=node(t,'TexNoise',-754,40);n.inputs['Scale'].default_value=183;n.inputs['Detail'].default_value=2.6;t.links.new(tc.outputs['Object'],n.inputs[0])
  n2=node(t,'Bump',-296,0);n2.inputs['Strength'].default_value=.27;n2.inputs['Distance'].default_value=bump
  t.links.new(n.outputs[0],n2.inputs['Height']);t.links.new(n2.outputs[0],p.inputs['Normal'])
  rem=node(t,'MapRange',-510,-210);rem.inputs[3].default_value=r*.71;rem.inputs[4].default_value=r*1.23
  t.links.new(n.outputs[0],rem.inputs[0]);t.links.new(rem.outputs[0],p.inputs['Roughness'])
 return mat
def glow(label,h,g,colour=None,extras=None,formula='1'):
 m=D.materials.new(label);m.use_nodes=True;m.diffuse_color=(*rgb(h),1);m.cycles.emission_sampling='NONE'
 t=m.node_tree;t.nodes.clear();em=node(t,'Emission',-120,0);out=node(t,'OutputMaterial',122,0)
 t.links.new(em.outputs[0],out.inputs[0]);em.inputs[0].default_value=m.diffuse_color
 if colour:
  for j in range(3):drive(em.inputs[0],'default_value','.018+.982*c',{'c':colour+str(j)},j)
  drive(em.inputs[1],'default_value',f'{g:.5f}*a*p*({formula})',dict({'a':'01 灯光亮度','p':'power'},**(extras or {})))
 else:em.inputs[1].default_value=g
 return m
def bevel(o,r,seg=2):
 b=o.modifiers.new('加工圆角  /  %.1f mm'%(r*1000),'BEVEL');b.width=r;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=.65;b.harden_normals=True
 w=o.modifiers.new('平面加权法线','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=50
def curve(name,lines,r,mat,grp,par,p=(0,0,0),ang=0,rounds=1):
 cv=D.curves.new(name,'CURVE');cv.dimensions='3D';cv.resolution_u=3;cv.bevel_depth=r;cv.bevel_resolution=rounds;cv.materials.append(mat)
 for line in lines:
  sp=cv.splines.new('BEZIER');sp.bezier_points.add(len(line)-1)
  for bp,pt in zip(sp.bezier_points,line):
   bp.co=pt;bp.handle_left_type=bp.handle_right_type='AUTO'
 return obj(name,cv,grp,par,p,ang)
class Part:
 def __init__(s):
  s.v=[];s.f=[];s.i=[];s.m=[];s.smooth=[]
 def start(s,m):
  if m not in s.m:s.m.append(m)
  s.matidx=s.m.index(m)
 def face(s,ii,smooth=False):
  s.f.append(tuple(ii));s.i.append(s.matidx);s.smooth.append(smooth)
 def block(s,m,p,d,R=None):
  s.start(m);k=len(s.v)
  for a,b,c in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
   off=(a*d[0]*.5,b*d[1]*.5,c*d[2]*.5)
   if R is not None:off=R@V(off)
   s.v.append(tuple(u+v for u,v in zip(p,off)))
  for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):s.face([k+j for j in f])
 def rod(s,m,a,b,r,n=10,r2=None,smooth=True):
  s.start(m);k=len(s.v);a=V(a);b=V(b)
  v=(b-a).normalized();e=v.orthogonal().normalized();u=v.cross(e)
  for x,rad in ((a,r),(b,r if r2 is None else r2)):
   for j in range(n):s.v.append(x+(e*cos(j*tau/n)+u*sin(j*tau/n))*rad)
  for j in range(n):s.face((k+j,k+(j+1)%n,k+(j+1)%n+n,k+j+n),smooth)
  s.face(range(k+n-1,k-1,-1));s.face(range(k+n,k+2*n))
 def mesh(s,n):
  me=D.meshes.new(n);me.from_pydata(s.v,[],s.f);me.update()
  for m in s.m:me.materials.append(m)
  me.polygons.foreach_set('material_index',np.asarray(s.i,dtype='i'));me.polygons.foreach_set('use_smooth',np.asarray(s.smooth,dtype=bool))
  return me
def inst(n,me,grp,par,p=(0,0,0),ang=0,r=0):
 ob=obj(n,me,grp,par,p,ang)
 if r:bevel(ob,r)
 return ob
def world(p):return V((p[0],-p[2],p[1]))
iron=coating('压铸  /  石墨黑','161922',.56,.43,.00062)
alloy=coating('型材  /  喷砂铝','566072',.82,.31,.00036)
bright=coating('销轴  /  镀锌','9ba2aa',.86,.245)
rubber=coating('止震  /  哑黑胶','090b10',.03,.72)
cab=coating('线材  /  橡胶护套','14161d',.07,.35)
warm=coating('机械  /  警示标识','eb9a25',.35,.345)
dot=glow('状态  /  信号接入','66ffad',1.55)
ice=glow('电源  /  在位','5da7ff',1.16)

