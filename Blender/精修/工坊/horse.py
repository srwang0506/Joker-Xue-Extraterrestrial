"""天外来物 · 回转木马，米制雕塑。加载旧版后由总装脚本执行。
使用原 carousel 的控制轨道。局部模型采用 Z 向上，马匹朝 +X。
位置依据原场景与首站照片，背面、涂装与雕饰为预演推定。
"""
import bpy, bmesh, math, numpy as np
from math import pi, sin, cos, exp, radians, sqrt
from mathutils import Vector as V, Matrix as M, Euler
from mathutils.bvhtree import BVHTree
D=bpy.data
S=bpy.context.scene
tau=pi*2; signs=(-1,1)
parent=D.objects['carousel']
desk=next(o for o in S.objects if '01 灯光亮度' in o)
bus=next(o for o in S.objects if 'carousel' in o and o.name.startswith('01  /'))
oldparts=[o for o in parent.children if o.type=='MESH' and o.name.startswith('carousel  /')]
prefix='12  /  '
def coll(name,ref):
    c=D.collections.new(prefix+name);ref.children.link(c);return c
C=coll('时光乐园 · 彩绘转台',S.collection)
H=coll('立体木雕 · 下层十二骑',C);A=coll('悬挂木马 · 六骑',C)
P=coll('实木转台 · 镶嵌饰板',C);T=coll('灯箱 · 减速轮与吊臂',C)
def link(o,pr,expr,sources):
    fc=o.driver_add(pr);d=fc.driver;d.type='SCRIPTED'
    for name,who,key in sources:
        var=d.variables.new();var.name=name;var.type='SINGLE_PROP'
        var.targets[0].id=who;var.targets[0].data_path='["'+key+'"]'
    d.expression=expr
def moving(o):
    for pr in ['hide_render','hide_viewport']:
        link(o,pr,'(u if m else v)<.001',[('m',desk,'07 机构手动接管'),('u',desk,'10 木马升起'),('v',bus,'carousel')])
def item(name,me,c,par=None,p=(0,0,0),rz=0,k=1):
    o=D.objects.new(prefix+name,me);c.objects.link(o);o.parent=par;o.location=p;o.rotation_euler.z=rz;o.scale=(k,k,k)
    if me is None:o.empty_display_size=.074
    else:moving(o)
    return o
axis=item('转台校正轴 · 高度继承现场调度',None,C,parent)
axis.rotation_euler.x=-pi/2
def paint(name,color,met=.14,rough=.3,emit=0,coat=.31,grain=.22):
    m=D.materials.new('漆木 · '+name);m.use_nodes=True
    rgb=tuple((((int(color[i:i+2],16)/255)+.055)/1.055)**2.4 for i in [0,2,4])
    nt=m.node_tree;n=nt.nodes;b=n.get('Principled BSDF');wire=nt.links.new
    m.diffuse_color=(*rgb,1);m.metallic=met;m.roughness=rough
    b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Metallic'].default_value=met
    b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.19
    if emit:
        b.inputs['Emission Color'].default_value=(*rgb,1)
        link(b.inputs['Emission Strength'],'default_value',str(emit)+'*g',[('g',desk,'01 灯光亮度')])
    if grain:
        tc=n.new('ShaderNodeTexCoord');tc.location=(-1100,130)
        scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-910,130)
        scale.inputs[1].default_value=(.49,1.7,2.31)
        nn=n.new('ShaderNodeTexNoise');nn.location=(-691,121)
        nn.inputs['Scale'].default_value=42 if met>.66 else 23
        nn.inputs['Detail'].default_value=3;nn.inputs['Roughness'].default_value=.51
        wire(tc.outputs['Object'],scale.inputs[0]);wire(scale.outputs[0],nn.inputs[0])
        ramp=n.new('ShaderNodeValToRGB');ramp.location=(-449,351)
        ramp.color_ramp.elements[0].color=tuple(x*(1-grain) for x in rgb)+(1,)
        ramp.color_ramp.elements[1].color=tuple(min(1,x*(1+.63*grain)) for x in rgb)+(1,)
        wire(nn.outputs[0],ramp.inputs[0]);wire(ramp.outputs[0],b.inputs['Base Color'])
        bump=n.new('ShaderNodeBump');bump.location=(-395,-31);bump.inputs['Strength'].default_value=grain*.64;bump.inputs['Distance'].default_value=.00068
        wire(nn.outputs[0],bump.inputs['Height']);wire(bump.outputs[0],b.inputs['Normal'])
    return m
fur=paint('象牙白 · 油彩','fff2d8',.045,.31,.046,.32,.199)
honey=paint('蜂蜜釉','d88242',.11,.32,.061,.37)
pearl=paint('银白陶釉','ebeafa',.066,.27,.057,.39)
ebon=paint('乌木','252037',.156,.31,.047)
iv=paint('雕花乳白','fae9c2',.12,.31,.084)
gold=paint('高光金箔','ffc564',.786,.248,.111,.24,.248)
ant=paint('做旧铜','a84e26',.71,.344,.052,.16,.47)
leaf=paint('浅金线','ffe2a4',.727,.248,.178,.31)
black=paint('曜黑','0f0913',.06,.198,.004,.46,.093)
leather=paint('栗色皮革','49212a',.155,.387,.049,.12,.48)
red=paint('珐琅猩红','bb0e2a',.19,.287,.124,.386)
blue=paint('孔雀蓝','0878a1',.24,.27,.114,.41)
green=paint('祖母绿','058976',.213,.278,.103,.38)
ruby=paint('红宝石','fc1c32',.294,.14,.174,.61)
navy=paint('午夜蓝','151a40',.24,.337,.083,.31)
cocoa=paint('勃艮第','75142a',.21,.347,.082,.36)
iron=paint('钢索与吊臂','343345',.69,.333,.031,.093)
lit=paint('乳白灯泡','ffe4b2',.057,.158,7.81,.38,0)
wax=paint('琥珀灯泡','ff9a39',.07,.207,3.68,.36,0)
opal=paint('蛋白石灯箱','ffb970',.118,.397,.814,.21)
def unit(v):
    a=V(v);return a.normalized() if a.length>1e-7 else V((0,0,1))
def cubic(points,d=3):
    pts=[np.array(q,float) for q in points]
    if d==1:return pts
    out=[]
    for i in range(len(pts)-1):
        a,b,c,e=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
        for j in range(d):
            t=j/d;out.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-e)+t*(3*b-a-3*c+e))))
    return out+[pts[-1]]
class Geo:
    def __init__(self):
        self.v=[];self.f=[];self.mi=[];self.mats=[];self.smooth=[]
    def surface(self,m,rows,close=True,caps=False,loop=False,smooth=True):
        base=len(self.v);n=len(rows[0]);count=len(rows);f0=len(self.f)
        for row in rows:self.v.extend(row)
        for i in range(count-1+int(loop)):
            a=base+n*i;b=base+n*((i+1)%count)
            for j in range(n-1+int(close)):
                h=(j+1)%n;self.f.append((a+j,a+h,b+h,b+j))
        if caps:
            self.f.append(tuple(reversed(range(base,base+n))))
            self.f.append(tuple(range(base+n*(count-1),base+n*count)))
        if m not in self.mats:self.mats.append(m)
        self.mi.extend([self.mats.index(m)]*(len(self.f)-f0))
        self.smooth.extend([smooth]*(len(self.f)-f0))
        if caps:self.smooth[-2:]=[False]*2
    def sweep(self,m,knots,n=12,d=3,ref=(0,1,0),caps=True,groove=0):
        a=cubic(knots,d);rows=[];normal=unit(ref)
        for j,v in enumerate(a):
            p=V(v[:3]);t=unit(a[min(j+1,len(a)-1)][:3]-a[max(0,j-1)][:3])
            b=t.cross(normal)
            if b.length<1e-5:b=t.orthogonal()
            b.normalize();normal=b.cross(t).normalized()
            r=max(.00014,v[3]);h=max(.00014,v[4]) if len(v)>4 else r
            row=[]
            for l in range(n):
                q=tau*l/n;f=1+groove*cos(7*q+j*.166)
                row.append(p+normal*(h*f*cos(q))+b*(r*f*sin(q)))
            rows.append(row)
        self.surface(m,rows,caps=caps)
    def thread(self,m,path,r,n=8,d=3,ref=(0,1,0)):self.sweep(m,[(*p,r) for p in path],n,d,ref)
    def lathe(self,m,p,prof,n=24,normal=(0,0,1),f=1,caps=True,smooth=True):
        p=V(p);normal=unit(normal);u=normal.orthogonal().normalized();v=normal.cross(u)
        dirs=[u*cos(j*tau/n)+v*(f*sin(j*tau/n)) for j in range(n)]
        self.surface(m,[[p+normal*z+d*r for d in dirs] for z,r in prof],caps=caps,smooth=smooth)
    def ring(self,m,p,R,r,n=36,h=8,normal=(0,0,1),ratio=1):
        p=V(p);normal=unit(normal);u=normal.orthogonal().normalized();v=normal.cross(u)
        rows=[]
        for i in range(h):
            a=tau*i/h;rad=R+r*cos(a)
            rows.append([p+normal*(r*sin(a))+(u*cos(j*tau/n)+v*(ratio*sin(j*tau/n)))*rad for j in range(n)])
        self.surface(m,rows,loop=True)
    def bead(self,m,p,size,n=12,rot=None):
        x,y,z=size if isinstance(size,(list,tuple)) else (size,)*3
        p=V(p);rot=Euler(rot).to_matrix() if rot else M.Identity(3)
        rows=[];a=n//2+1
        for i in range(a):
            t=-1.557+3.114*i/(a-1)
            rows.append([p+rot@V((x*cos(t)*cos(j*tau/n),y*cos(t)*sin(j*tau/n),z*sin(t))) for j in range(n)])
        self.surface(m,rows,caps=True)
    def block(self,m,p,size,rot=None):
        x,y,z=np.array(size)*.5;p=V(p);R=Euler(rot).to_matrix() if rot else M.Identity(3)
        self.surface(m,[[p+R@V((a*x,b*y,h*z)) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for h in signs],caps=True,smooth=False)
    def data(self,name,reorient=False):
        me=D.meshes.new(prefix+name);me.from_pydata(self.v,[],self.f)
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(self.mi,np.int32))
        me.polygons.foreach_set('use_smooth',np.array(self.smooth,bool))
        if reorient:
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
        me.update();return me

# An equine body is fused from sweeping muscles before detailing. The remesh
# volume is only used on the local prototype. All riding figures share its data.
def make_body():
    g=Geo()
    def profile(q,side=0,n=24):
        g.sweep(fur,[(x,side,z,r,h) for x,z,r,h in q],n,4)
    profile([(-.702,.074,.023,.029),(-.671,.07,.119,.121),(-.59,.073,.198,.176),(-.464,.065,.218,.19),(-.305,.037,.202,.178),(-.129,.018,.197,.184),(.032,.024,.208,.19),(.145,.048,.222,.185),(.25,.053,.218,.158),(.342,.003,.172,.142),(.422,-.016,.079,.093),(.436,.019,.024,.039)],0,32)
    # Arched topline and throat latch. Narrow throat and deep jowl are intentional.
    profile([(.115,.111,.149,.137),(.185,.219,.172,.145),(.218,.35,.161,.122),(.274,.473,.137,.105),(.343,.557,.123,.092),(.423,.611,.108,.083),(.512,.632,.102,.076),(.584,.616,.092,.069),(.618,.571,.069,.066)],0,30)
    profile([(.592,.682,.025,.021),(.599,.638,.069,.069),(.61,.554,.096,.088),(.634,.485,.082,.075),(.645,.416,.066,.055),(.642,.358,.054,.046),(.643,.319,.061,.055),(.63,.281,.056,.052),(.618,.254,.037,.041),(.602,.249,.012,.014)],0,28)
    profile([(.549,.608,.035,.03),(.556,.516,.055,.074),(.558,.466,.046,.067),(.57,.394,.026,.046),(.579,.325,.026,.041),(.57,.294,.027,.042),(.571,.278,.014,.02)])
    for s in signs:
        g.bead(fur,(.556,s*.051,.491),(.061,.033,.083),20,(0,.22,0))
        g.bead(fur,(.651,s*.066,.546),(.049,.027,.045),20,(0,.31,0))
        g.bead(fur,(.658,s*.042,.322),(.043,.021,.037),18,(0,.48,0))
        g.sweep(fur,[(.568,.052*s,.628,.034,.019),(.562,.067*s,.684,.042,.022),(.548,.085*s,.729,.037,.017),(.558,.092*s,.788,.005,.006)],16,4)
        # Neck and chest muscles, scapula and haunches.
        g.sweep(fur,[(.155,s*.075,.196,.085,.048),(.244,s*.091,.318,.099,.048),(.321,s*.085,.451,.069,.032),(.415,s*.069,.539,.046,.022),(.512,s*.051,.567,.022,.013)],14,4)
        g.sweep(fur,[(.172,s*.084,.253,.031,.029),(.244,s*.115,.192,.082,.049),(.345,s*.115,.067,.089,.069),(.331,s*.092,-.085,.094,.061)],16,4)
        g.bead(fur,(.247,s*.111,.004),(.128,.083,.159),20,(0,.347,0))
        g.bead(fur,(.324,s*.064,-.037),(.062,.079,.082),18)
        g.bead(fur,(-.498,s*.101,.018),(.164,.096,.211),22,(0,-.25,0))
        g.bead(fur,(-.546,s*.112,-.012),(.117,.079,.163),18,(0,-.24,0))
    # Shoulder to fetlock and croup to hock. The near foreleg is folded.
    legs=[
      ([-.117],[(.24,.044,.086,.073),(.275,-.058,.077,.067),(.335,-.124,.064,.058),(.427,-.115,.06,.051),(.527,-.104,.044,.037),(.574,-.121,.04,.034),(.599,-.154,.035,.033),(.586,-.203,.028,.026),(.535,-.291,.024,.022),(.497,-.351,.027,.024),(.494,-.386,.031,.03),(.514,-.421,.024,.023),(.538,-.44,.028,.029)]),
      ([.115],[(.238,.066,.092,.077),(.265,-.079,.083,.069),(.296,-.178,.058,.05),(.326,-.262,.043,.036),(.334,-.334,.038,.036),(.338,-.38,.033,.028),(.339,-.431,.023,.021),(.321,-.565,.022,.02),(.326,-.612,.029,.027),(.346,-.652,.025,.023),(.362,-.676,.03,.028)]),
      ([-.116],[(-.556,.105,.119,.081),(-.501,-.048,.133,.089),(-.44,-.13,.098,.081),(-.453,-.191,.071,.062),(-.539,-.267,.054,.046),(-.617,-.31,.038,.036),(-.644,-.337,.037,.035),(-.655,-.4,.028,.025),(-.672,-.531,.023,.02),(-.676,-.591,.029,.025),(-.66,-.628,.026,.023),(-.645,-.655,.028,.027)]),
      ([.113],[(-.53,.029,.109,.079),(-.431,-.092,.116,.078),(-.359,-.147,.082,.073),(-.351,-.201,.067,.056),(-.436,-.307,.045,.041),(-.476,-.363,.035,.032),(-.469,-.425,.027,.027),(-.414,-.559,.022,.021),(-.403,-.598,.03,.029),(-.376,-.629,.024,.023),(-.359,-.657,.028,.027)])]
    for y,q in legs:profile(q,y[0],18)
    me=g.data('骏马 · 肌肉体块',True)
    o=D.objects.new('局部雕刻',me);C.objects.link(o)
    bpy.context.view_layer.update()
    me.remesh_voxel_size=.0066;me.use_remesh_preserve_volume=True;me.remesh_voxel_adaptivity=0.
    with bpy.context.temp_override(active_object=o,object=o,selected_objects=[o],selected_editable_objects=[o]):
        result=bpy.ops.object.voxel_remesh()
    assert 'FINISHED' in result
    me=o.data;me.name=prefix+'阿拉伯马 · 连续雕塑体'
    # Smooth muscle junctions with local weights, retain narrow limbs and ears.
    n=len(me.vertices);coords=np.empty(3*n,'f');me.vertices.foreach_get('co',coords);co=coords.reshape(-1,3).astype('d')
    e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e)
    source=e.reshape(-1,2).ravel();target=e.reshape(-1,2)[:,::-1].ravel()
    denom=np.maximum(1,np.bincount(source,minlength=n))[:,None]
    x,y,z=co.T;fine=(z<-.225)|(x>.482)|(z>.639)
    for step in range(31):
        avg=np.stack([np.bincount(source,weights=a[target],minlength=n) for a in co.T],axis=1)/denom
        co+=(avg-co)*(np.where(fine,.47 if step<8 else .106,.694)[:,None])
    # Cut the nasal fossa, eye sockets and the hollow of the flank into both sides.
    x,y,z=co.T
    gauss=lambda h,v,dx,dz:np.exp(-((x-h)/dx)**2-((z-v)/dz)**2)
    y*=1.-.132*gauss(.666,.317,.029,.021)-.05*gauss(.652,.527,.025,.023)-.04*gauss(-.31,.031,.049,.12)
    me.vertices.foreach_set('co',co.ravel().astype('f'))
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    me.materials.clear();me.materials.append(fur);me.update()
    tree=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
    bpy.data.objects.remove(o,do_unlink=True)
    print('HORSE · 连续主雕',len(me.vertices),len(me.polygons),flush=True)
    return me,tree
skin,body=make_body()
def side_y(x,z,s,offset=.002):
    q=body.ray_cast((x,s*.45,z),(0,-s,0),.45)[0]
    return q.y+s*offset if q else s*.06
def surf(x,z,s,d=.002):return (x,side_y(x,z,s,d),z)
def crest(x):
    q=body.ray_cast((x,0,.94),(0,0,-1),1.48)[0]
    return q.z if q else .224
def horse_obj(me,name,par,c,colors):
    o=item(name,me,c,par)
    for slot in o.material_slots:
        if slot.material in colors:
            alt=colors[slot.material];slot.link='OBJECT';slot.material=alt
    return o
def hoof():
    g=Geo()
    for i,(x,y,z,t) in enumerate([(.535,-.117,-.438,-.474),(.363,.115,-.673,-.099),(-.645,-.116,-.652,.224),(-.359,.113,-.654,-.091)]):
        def foot(m,q):
            a=len(g.v);g.lathe(m,(0,0,0),q,24)
            for j in range(a,len(g.v)):
                v=g.v[j];v.x=v.x*1.12-.209*v.z
                g.v[j]=V((x,y,z))+M.Rotation(t,3,'Y')@v
        foot(black,[(-.059,.037),(-.056,.044),(-.051,.045),(-.015,.036),(-.005,.031),(.004,.028)])
        foot(ant,[(-.056,.044),(-.054,.045),(-.051,.045)])
        foot(gold,[(-.017,.035),(-.015,.037),(-.008,.035),(-.005,.032)])
    return g.data('四蹄 · 烤漆蹄铁')
feet=hoof()
# PARTIAL

mane=paint('鬃发 · 栗金','874528',.381,.293,.082,.49,.498)
frost=paint('鬃发 · 流银','b5bbc6',.396,.27,.097,.52)
umber=paint('鬃发 · 棕釉','592514',.328,.304,.066,.32)
hazel=paint('眼 · 虎珀','79381c',.201,.147,.051,.67,0)
inner=paint('耳窝 · 暖赭','db997a',.051,.432,.022,.17)
def locks():
    g=Geo()
    # Flowing crest, tufted curls and forelock. Keep the ears exposed.
    ridge=[(.089,.212,.022),(.124,.318,.047),(.157,.432,.061),(.218,.551,.069),(.307,.644,.077),(.407,.712,.073),(.496,.73,.062),(.571,.677,.051),(.618,.655,.036)]
    g.sweep(mane,[(x,0,z,r,r*1.223) for x,z,r in ridge],26,4,groove=.08)
    for i in range(19):
        x,z,r=cubic(ridge,3)[i+1];t=i/18
        d=unit(V((.139+.1*t,0,.29-.538*t)))
        dx,dz=-d.z,d.x
        for s in signs:
            q=[]
            for j in range(7):
                v=j/6;ang=(1-v)*1.81
                side=s*(.06*v+.04*v**2+r*1.037*cos(ang))
                strain=.025*cos(v*5)+.019*v
                xx=x+dx*(r*.901*sin(ang)-v*.019)+strain*d.x-.049*v**2
                zz=z+dz*(r*.879*sin(ang)-v*.015)+strain*d.z-.067*v**2
                q.append((xx,side,zz,(.007+.019*sin(v*pi)**.7)*(1-.41*v),.008+.017*sin(pi*v)))
            q[-1]=(*q[-1][:3],.0005,.0005)
            g.sweep(umber if i%4==0 else mane,q,10,2,ref=(d.x,0,d.z))
            if i%2==0:
                g.thread(gold,[(a-.003,b+s*.011,c+.0065) for a,b,c,r1,r2 in q[:-1]],.00176,5,2)
    for s in signs:
        for i in range(5):
            t=i/4
            g.sweep(mane if i%3 else ant,[(.572,s*(t*.04+.004),.685,.028),(.608+.007*i,s*(.027*t),.721-.029*t,.033),(.676,s*(t*.056),.69-.031*t,.031),(.71+.016*t,s*(.036*t),.636+.025*t,.024),(.744+.007*t,s*(.048*t),.621+.017*t,.012),(.754+.006*t,s*.053*t,.632+.02*t,.003)],10,3,ref=(0,1,0))
    # Undulating fluted tail with an elongated return stroke.
    plume=[(-.595,0,.181,.041),(-.693,-.004,.213,.057),(-.801,.013,.214,.089),(-.874,.032,.132,.102),(-.902,.033,.013,.099),(-.901,.008,-.167,.092),(-.948,-.033,-.275,.074),(-1.022,-.07,-.354,.044),(-1.084,-.081,-.34,.006)]
    g.sweep(mane,plume,36,5,groove=.088)
    for i in range(14):
        q=[];u=tau*i/14
        for j,(x,y,z,r) in enumerate(plume):
            a=u+.24*j;f=j/8
            shift=V((x,y,z))+V((.24*sin(a),cos(a),sin(a)) if j<3 else (-sin(a),cos(a),.28*sin(a)))*r*.963
            shift+=V((-.041*f*f*cos(2*u),-.027*f*f*sin(u),.077*f*f*cos(3*u)))
            q.append((*shift,max(.0007,r*(.304 if i%3 else .221))))
        g.sweep(mane if i%4 else umber,q,9,3)
        if i%2==0:g.thread(ant,[(x-.004,y-.014,z+.008) for x,y,z,r in q[1:-2]],.0022,5,2)
    g.lathe(ant,(-.704,-.006,.213),[(-.023,.073),(-.019,.079),(.014,.078),(.023,.069)],20,(1,0,.091))
    return g.data('鬃尾 · 双侧波纹与鎏金发箍')
hair=locks()
def harness():
    g=Geo()
    for s in signs:
        g.sweep(inner,[(.587,.077*s,.689,.006),(.578,.088*s,.716,.013),(.568,.094*s,.76,.002)],10,3)
        # Sculpted vitreous eyes, gold iris with dark pupil and pin catchlight.
        p=surf(.652,.521,s,.001)
        g.bead(black,p,(.025,.013,.021),20,(0,.148,0))
        g.bead(hazel,(.654,p[1]+s*.009,.52),(.016,.006,.016),18)
        g.bead(black,(.656,p[1]+s*.014,.522),(.01,.005,.013),16)
        g.bead(iv,(.663,p[1]+s*.017,.53),.004,10)
        for sign in signs:
            q=[]
            for j in range(12):
                t=j/11;x=.617+t*.064;z=.521+.022*sign*sin(t*pi)-.007*(t-.5)
                q.append((*surf(x,z,s,.003),.001+.0033*sin(t*pi)))
            g.sweep(black if sign>0 else ant,q,8,2)
        g.sweep(umber,[(*surf(x,z,s,.002),r) for x,z,r in [(.606,.537,.0007),(.63,.556,.003),(.649,.559,.004),(.669,.552,.0025),(.684,.543,.0008)]],7,3)
        # Painted nose, paired lip cuts and cheek.
        g.bead(leather,surf(.665,.32,s,.001),(.013,.004,.021),14,(0,.45,0))
        g.bead(black,surf(.667,.321,s,.003),(.009,.004,.015),14,(0,.45,0))
        line=[(.585,.337),(.599,.318),(.602,.306),(.599,.296),(.588,.282)]
        g.sweep(leather,[(*surf(x,z,s,.001),r) for (x,z),r in zip(line,[.001,.0025,.0034,.0031,.0005])],7,3)
        # Radial brow band, cheek strap, bit, buckle and two hanging reins.
        q=[(.562,.642),(.571,.606),(.56,.559),(.547,.519),(.536,.477),(.554,.43),(.57,.384),(.584,.353)]
        g.sweep(red,[(*surf(x,z,s,.008),.019,.0058) for x,z in q],12,3)
        for a in signs:
            g.thread(gold,[surf(x+.015*a,z,s,.012) for x,z in q],.002,6,3)
        for x,z in q[1:-1]:g.bead(gold,surf(x,z,s,.017),.0055,8)
        # Side rosette, inset polished roundels.
        p=V(surf(.568,.602,s,.035))
        for j,(r,y,m) in enumerate([(.049,0,navy),(.039,.008,gold),(.028,.014,leaf),(.016,.022,ruby)]):
            g.lathe(m,p+V((0,s*y,0)),[(-.009,r*.91),(-.006,r),(.003,r),(.008,r*.91)],22,(0,s,0))
        for i in range(10):
            a=i*tau/10;g.bead(leaf,p+V((.033*sin(a),.013*s,.033*cos(a))),.0036,7)
        g.ring(gold,surf(.573,.374,s,.019),.026,.005,24,7,(0,1,0))
        g.ring(ant,(.56,s*.095,.353),.023,.004,22,6,(0,1,0))
        g.sweep(leather,[(.576,s*.093,.362,.008,.004),(.517,s*.109,.298,.009,.005),(.397,s*.171,.213,.008,.004),(.221,s*.213,.172,.007,.004),(.088,s*.21,.225,.006,.004),(.023,s*.139,.289,.008,.004)],9,5)
        g.thread(gold,[(.577,s*.094,.36),(.517,s*.114,.299),(.397,s*.174,.214),(.221,s*.217,.173),(.088,s*.215,.225),(.023,s*.143,.29)],.00127,5,5)
    # Across the brow and bridge.
    for z,x0,x1,y,r in [(.596,.565,.697,.091,.0164),(.368,.58,.703,.061,.01)]:
        q=[]
        for i in range(-12,13):
            t=i*pi/24;axis=V((cos(t),sin(t),0));pivot=V((x0+.008,0,z-.016*cos(t)))
            h=body.ray_cast(pivot+axis*.24,-axis,.24)[0]
            q.append(tuple(h+axis*.011 if h else pivot+axis*y))
        g.sweep(red if z>.4 else leather,[(*p,.007,r) for p in q],12,1,(0,0,1))
        for k in signs:g.thread(gold,[(x,y,z+k*r*.87) for x,y,z in q],.00183,6,1)
        for i in range(-9,10,3):
            p=V(q[i+12]);p.x+=.005;g.bead(gold,p,.004,8)
    return g.data('眸光 · 额带 · 口衔与双缰')
tack=harness()

rose=paint('玫瑰 · 珊瑚红','d62a52',.128,.331,.097,.42)
petal=paint('玫瑰 · 瓷粉','ff91a0',.073,.29,.122,.41)
bud=paint('玫瑰 · 酒红心','860c33',.097,.29,.071,.39)
foliage=paint('枝蔓 · 墨绿','155744',.17,.356,.118,.37)
sage=paint('叶尖 · 碧玉','458d56',.164,.306,.124,.41)
def bouquet():
    g=Geo()
    for s in signs:
        def pt(x,z,d=.006):
            return V(surf(x,z,s,d))
        def frame(x,z,r):
            p=pt(x,z,.008);hit=body.ray_cast((x,s*.45,z),(0,-s,0),.45)
            n=hit[1].normalized() if hit[1] else V((0,s,0))
            if n.y*s<0:n.negate()
            n=(n*.64+V((0,s,0))*.36).normalized()
            u=V((0,0,1)).cross(n).normalized();v=n.cross(u)
            return lambda f,h,b:p+r*(f*u+h*v+b*n)
        # Gilded stems and projecting leaves.
        g.thread(foliage,[pt(x,z) for x,z in [(.054,.236),(.133,.226),(.202,.197),(.291,.14),(.351,.044),(.376,-.015)]],.008,8)
        for i,(x,z,theta,L) in enumerate([(.103,.144,-1.8,.054),(.156,.158,-.95,.061),(.181,.106,-1.34,.061),(.234,.09,-1.02,.053),(.204,.174,-1.65,.05),(.265,.151,.5,.041),(.239,.208,.47,.054),(.192,.232,1.47,.059),(.117,.252,2.55,.048),(.09,.19,-2.52,.063),(.329,.134,.89,.057),(.358,.091,.46,.047),(.335,.012,-1.73,.049),(.314,.03,-2.12,.046),(.052,.249,2,.038)]):
            q=frame(x,z,L);a=-theta if s>0 else theta
            def blade(t,j):
                w=.245*sin(pi*t)*j
                return q(t*cos(a)-w*sin(a),t*sin(a)+w*cos(a),.069+.101*(1-abs(j))*sin(pi*t)+.109*t*t)
            g.thread(foliage,[blade(-.27,0),blade(0,0),blade(.27,0)],.0021,5,2)
            g.surface(sage if i%3==2 else foliage,[[blade(t,j) for j in (-1,-.42,0,.42,1)] for t in (.009,.21,.54,.81,.995)],close=False)
            g.thread(sage,[blade(t,0) for t in (0,.22,.47,.75,.964)],.0014,5,1)
        # Small carved peonies and roses, layered and curled toward the rim.
        for j,(x,z,r) in enumerate([(.075,.259,.029),(.132,.202,.056),(.203,.166,.031),(.282,.106,.058),(.305,.19,.026),(.367,.012,.039),(.094,.095,.026)]):
            q=frame(x,z,r)
            g.bead(bud,q(0,0,.035),(.82*r,.334*r,.8*r),11)
            for k,(n,r0,r1,h,m) in enumerate([(7,.44,1.,.426,rose),(6,.318,.761,.551,petal),(5,.21,.54,.607,bud),(4,.062,.393,.718,rose)]):
                for l in range(n):
                    a=l*tau/n+k*.462+j*.19
                    rows=[]
                    for u in (.014,.385,.74,.97,1):
                        row=[]
                        for v in (-1,-.619,-.271,.122,.548,1):
                            t=a+v*4.39/n+.365*u;rad=(r0*(1-u)+r1*u)*(1-.155*v*v)
                            top=(h+.076*cos(3*v+l*.53)-.117*v*v)*u+.101*sin(pi*u)-.078*max(0,u-.891)*8
                            row.append(q(rad*cos(t),rad*sin(t),top))
                        rows.append(row)
                    g.surface(m,rows,close=False)
            g.bead(rose,q(0,0,.621),r*.151,9)
    return g.data('花冠 · 立雕玫瑰与叶脉')
flower=bouquet()
def saddlery():
    g=Geo()
    velvet=gold
    for s in signs:
        # Padded saddlecloth draped on the actual rib cage.
        def cloth(u,v,d=.009):
            x=-.57+.648*u+(.028-.047*u)*v
            h=.086-.168*u-.053*sin(pi*u)
            z=(1-v)*h+v*(.191-.047*u+.006*cos(2*pi*u))
            return V(surf(x,z,s,d))
        g.surface(velvet,[[cloth(i/32,j/12) for i in range(33)] for j in range(13)],close=False)
        for v,r,m in [(0,.009,navy),(.074,.0033,leather),(.866,.0039,red),(.966,.009,cocoa)]:
            g.thread(m,[cloth(i/25,v,.017) for i in range(26)],r,8,1)
        for u in (0,.234,.513,.732,.989):
            g.thread(navy,[cloth(u,j/9,.018) for j in range(10)],.0049,7,1)
        for i in range(5):
            u=.047+.161*i
            for k in range(2):
                path=[]
                for j in range(17):
                    t=j/16;a=t*2.15*pi
                    x=u+.065+.083*(1-t*.793)*cos(a)+.018*k
                    path.append(cloth(max(.007,x),.266+.347*k+.171*(1-.659*t)*sin(a),.022))
                g.thread(cocoa if k==0 else navy,path,.0027,6,1)
                g.bead(leaf,path[-1],.0058,7)
        for j in range(27):g.bead(leaf,cloth((j+.64)/28,.088,.024),.0036,7)
        for i in [3,7,11,15,19,23,26]:
            q=cloth(i/28,.013,.015)
            g.lathe(ant,q,[(-.034,.008),(-.029,.009),(-.013,.0025),(-.009,.005),(-.003,.004)],8)
            g.bead(red,q+V((0,0,-.01)),.0045,7)
        # Brass-trimmed harness straps, billet, roller buckle and two-sided stirrups.
        strap=[surf(x,z,s,.027) for x,z in [(.05,.18),(.041,.088),(.034,-.013),(.045,-.109),(.069,-.148)]]
        strap.extend([(.079,s*.066,-.186),(.086,0,-.195)])
        g.sweep(leather,[(*p,.021,.006) for p in strap],12,3)
        for sh in signs:g.thread(leaf,[(x+.014*sh,y+s*.005,z) for x,y,z in strap],.0022,6,3)
        g.block(gold,(.034,s*.218,.017),(.049,.019,.039));g.block(leather,(.034,s*.228,.017),(.037,.004,.023))
        g.thread(leaf,[(.034,s*.233,.038),(.034,s*.233,.014)],.0021)
        # Concave knee roll and saddle skirt inset in enamel.
        g.sweep(red,[(-.357,s*.111,.221,.035,.024),(-.294,s*.159,.171,.066,.035),(-.204,s*.183,.128,.092,.039),(-.108,s*.183,.107,.118,.048),(-.019,s*.163,.16,.094,.039),(.027,s*.116,.213,.042,.031)],20,4)
        g.thread(leather,[(-.349,s*.138,.222),(-.295,s*.185,.138),(-.231,s*.217,.074),(-.118,s*.226,.006),(-.027,s*.205,.058),(.041,s*.167,.176)],.009,9,5)
        g.thread(gold,[(-.349,s*.144,.228),(-.295,s*.193,.145),(-.231,s*.224,.081),(-.118,s*.234,.013),(-.027,s*.211,.065),(.041,s*.172,.182)],.003,7,5)
        g.bead(gold,(-.11,s*.233,.124),(.022,.009,.021),12)
        g.bead(ruby,(-.11,s*.24,.124),(.012,.006,.013),12)
        g.sweep(leather,[(-.169,s*.171,.181,.011,.004),(-.169,s*.234,.092,.012,.003),(-.157,s*.236,-.044,.012,.004),(-.166,s*.218,-.131,.01,.003)],9,4)
        q=[(-.168,s*.218,-.132),(-.203,s*.229,-.171),(-.211,s*.229,-.215),(-.168,s*.229,-.224),(-.124,s*.229,-.215),(-.132,s*.229,-.17),(-.168,s*.218,-.132)]
        g.thread(gold,q,.006,9,4)
        g.block(ant,(-.168,s*.23,-.224),(.081,.046,.008))
        # Raised saddle cantle on each rear quarter.
        for j,m in enumerate([cocoa,gold,red]):
            y=.007*j;h=.033*j
            g.sweep(m,[(-.642,s*(.075+y),.163+h,.023,.016),(-.531,s*(.15+y),.132+h,.024,.021),(-.412,s*(.173+y),.114+h,.021,.02),(-.31,s*(.126+y),.191+h,.016,.018)],10,4)
    g.sweep(leather,[(-.439,0,.25,.024,.128),(-.354,0,.258,.052,.174),(-.169,0,.251,.046,.189),(.011,0,.262,.061,.172),(.123,0,.292,.035,.133)],24,4)
    g.sweep(cocoa,[(-.383,0,.386,.016,.116),(-.343,0,.358,.038,.152),(-.291,0,.299,.047,.186),(-.179,0,.273,.038,.166),(-.076,0,.267,.041,.154),(.011,0,.289,.052,.158),(.061,0,.349,.038,.123),(.086,0,.357,.021,.078)],24,4)
    g.thread(gold,[(-.39,-.118,.388),(-.404,-.069,.4),(-.412,0,.406),(-.404,.069,.4),(-.39,.118,.388)],.008)
    return g.data('马鞍 · 绣毯与双蹬')
saddle=saddlery()

def at(t,r,z=0):return (sin(t)*r,-cos(t)*r,z)
def model(name,g,c=P,p=(0,0,0),a=0,par=axis):
    return item(name,g.data(name) if isinstance(g,Geo) else g,c,par,p,a)
def bracket(g,m,pos,radius=.063,n=14,v=(0,-1,0),bulb=lit):
    # Socket, Bakelite isolator, faceted backing rim, turned pear-shaped glass.
    r=radius
    g.lathe(m,pos,[(r*z,r*w) for z,w in ((-.255,1.19),(-.186,1.28),(-.092,1.292),(.014,1.14),(.033,1.06))],n,v)
    g.lathe(ebon,pos,[(.006*r,.932*r),(.094*r,.915*r),(.122*r,.798*r)],n,v)
    g.lathe(bulb,pos,[(z*r,w*r) for z,w in ((.091,.714),(.273,.799),(.531,.817),(.788,.69),(.981,.489),(1.082,.275),(1.11,.071))],n,v)
def relief(g,m,corners,d=.036,bevel=.014):
    cx,cy,cz=np.mean(np.asarray(corners),axis=0);span=max(.12,max(abs(x-cx) for x,y,z in corners))
    q=[]
    for y,k in [(0,0),(-d+bevel,0),(-d+.28*bevel,.315),(-d,.841)]:
        q.append([(x+(cx-x)*k*bevel/span,t+y,z+(cz-z)*k*bevel/span) for x,t,z in corners])
    g.surface(m,q,caps=True)
def kite(g,m,x,y,z,w,h,th=.023):
    relief(g,m,[(x+w,y,z),(x,y,z+h),(x-w,y,z),(x,y,z-h)],th,min(.009,th*.39))
def star(g,m,x,y,z,r,a=0,tips=8):
    def edge(i):
        q=pi*i/tips+a;d=r*(.44 if i%2 else 1)
        return (x+d*cos(q),y,z+d*sin(q))
    relief(g,m,[edge(i) for i in range(tips*2)],.029,.0094)
def platter():
    g=Geo()
    # Engineered dark drum and three steps of hand-turned gilt mouldings.
    def turn(m,pp,n=192):g.lathe(m,(0,0,0),pp,n)
    turn(iron,[(.009,7.335),(.037,7.426),(.296,7.423),(.351,7.369),(.381,7.225)])
    turn(cocoa,[(.063,7.422),(.078,7.456),(.098,7.467),(.261,7.467),(.289,7.449),(.307,7.416)])
    turn(ebon,[(.379,7.36),(.39,7.348),(.394,7.329)])
    for z in (.058,.296):g.ring(leaf,(0,0,z),7.461,.025,192,10)
    g.ring(gold,(0,0,.369),7.391,.023,192,10)
    g.ring(gold,(0,0,.39),7.299,.009,192,8)
    g.ring(brasswood,(0,0,.391),7.194,.008,192,8)
    for j in range(48):
        a=tau*j/48
        rows=[]
        for r in (3.73,5.35,7.157):
            rows.append([at(a+k*tau/192,r,.397) for k in range(5)])
        g.surface(cocoa if j%2 else cherry,rows,close=False)
        g.thread(ant,[at(a,3.993,.397),at(a,7.162,.397)],.0034,6,1,(0,0,1))
        g.ring(ant,at(a+tau/96,7.056,.403),.053,.006,16,6)
        g.bead(gold,at(a+tau/96,7.056,.403),(.029,.029,.009),8)
    for r in (4.204,4.278,5.397,6.873):g.ring(gold,(0,0,.399),r,.0051,160,6)
    # Central cabinet. Octagon apothem 3.495 m, outer fluted columns on all joints.
    turn(ebon,[(.398,3.797),(.477,3.953),(.59,3.94),(.642,3.824)])
    turn(ant,[(.598,3.929),(.625,3.961),(.703,3.955),(.729,3.912),(.777,3.867)])
    turn(cocoa,[(.738,3.778),(1.5,3.778)],8)
    turn(navy,[(1.435,3.824),(1.472,3.872),(1.518,3.906),(1.615,3.904),(1.698,3.783),(1.751,3.749)])
    turn(brasswood,[(1.68,3.761),(1.738,3.803),(1.822,3.759),(1.853,3.774),(1.903,3.804),(1.936,3.782)])
    turn(navy,[(1.86,3.776),(8.996,3.776)],8)
    turn(ebon,[(8.85,3.802),(8.91,3.989),(9.131,4.004),(9.198,3.978),(9.224,3.881)])
    turn(cocoa,[(9.202,3.869),(11.513,3.869)],128)
    turn(inkwood,[(11.417,3.864),(11.496,3.958),(11.612,3.96),(11.73,3.843),(11.848,3.745),(12.013,3.379)])
    for z,r,k,m in [(.552,3.946,.019,gold),(.624,3.953,.019,leaf),(.772,3.857,.022,gold),(1.466,3.885,.018,gold),(1.656,3.846,.023,leaf),(1.786,3.794,.019,gold),(1.896,3.808,.021,leaf),(8.938,3.991,.028,gold),(9.142,4.014,.026,leaf),(9.243,3.878,.025,gold),(11.413,3.874,.028,gold),(11.641,3.946,.024,leaf),(11.836,3.758,.031,gold)]:
        g.ring(m,(0,0,z),r,k,136,9)
    model('转台 · 直径 15 米 · 分瓣镶木与套圈',g,P)
    # Repeat one eighth of the real lamp circuit geometry by linked object data.
    g=Geo()
    for z,r,count,b in [(.176,7.471,28,.063),(1.568,3.903,13,.052),(9.046,4.011,13,.069),(11.546,3.966,15,.051)]:
        for j in range(count):
            a=tau*(j+.5)/(count*8)
            bracket(g,gold,at(a,r,z),b,12,at(a,1),lit if j%5 else wax)
    data=g.data('环形铆接灯带 · 四层')
    for j in range(8):model('追光灯珠 · 区段 %02d'%(j+1),data,T,a=tau*j/8)
cherry=paint('樱桃木拼花','8f4128',.175,.375,.064,.29,.61)
inkwood=paint('墨色车木','242135',.322,.31,.057,.27,.41)
brasswood=paint('花梨木 · 压金','b26b34',.542,.357,.067,.186,.37)
platter()
def seatpost():
    g=Geo()
    g.lathe(ant,(0,0,0),[(.403,.342),(.409,.372),(.419,.375),(.437,.372),(.446,.339),(.451,.294),(.459,.164),(.492,.105),(.537,.069),(.562,.058)],64)
    g.ring(leaf,(0,0,.447),.314,.0052,56,7)
    for j in range(8):
        a=j*tau/8
        g.lathe(gold,at(a,.275,.448),[(0,.016),(.006,.015),(.009,.011)],6)
    g.lathe(brasswood,(0,0,.53),[(0,.056),(.023,.064),(.048,.059),(.065,.046),(.172,.036),(.465,.032)],24)
    g.ring(gold,(0,0,.585),.057,.008,32,8)
    return g.data('转台 · 螺栓底盘与马杆')
stud=seatpost()
def rider(idx,t,z,r,k,air=False):
    c=A if air else H
    tag=('悬挂' if air else '骑乘')+' %02d'%(idx+1)
    root=item(tag+' · 独立坐标',None,c,axis,at(t,r,z),t,k)
    root.rotation_euler.y=.056*sin(idx*1.6)+(-.064 if air else .003)
    coat=[fur,fur,pearl,honey,fur,pearl,fur,fur,honey,pearl,fur,fur][idx]
    ren=[blue,red,red,green,red,blue,green,red,blue,red,blue,green][idx]
    mah=[mane,mane,frost,umber,mane,ant,frost,mane,umber,ant,mane,mane][idx]
    palette={fur:coat,red:ren,mane:mah}
    for name,me in [('主雕',skin),('缰绳与眼',tack),('花束',flower),('贴金木鞍',saddle),('鬃尾',hair),('四蹄',feet)]:
        horse_obj(me,tag+' · '+name,root,c,palette)
    if not air:
        model(tag+' · 轴座',stud,c,at(t,r),t)
        g=Geo()
        g.lathe(gold,(0,0,0),[(.71,.035),(.871,.037),(.899,.043),(.927,.042),(.959,.035),(z-.138,.027)],22)
        g.lathe(ant,(0,0,z-.187),[(0,.038),(.009,.057),(.022,.067),(.037,.077)],20)
        model(tag+' · 伸缩套管',g,c,at(t,r),t)
    return root
for i in range(12):
    t=tau*i/12;k=1.034+.048*sin(i*3.83)
    rider(i,t,.609+.746*k+.102*sin(2.54*i),6.19,k)
def gib():
    g=Geo()
    g.block(iron,(0,-5.474,11.624),(.293,3.668,.26))
    for s in signs:
        g.thread(ant,[(s*.157,-3.732,11.603),(s*.153,-7.282,11.603)],.019,9,1)
        g.thread(ant,[(s*.108,-3.858,10.386),(s*.108,-5.207,11.532)],.051,12,1)
        g.block(inkwood,(s*.149,-4.143,11.627),(.048,.41,.28))
        for j in range(4):
            g.lathe(leaf,(s*.163,-3.99-j*.087,11.585),[(0,.019),(.031,.016)],6,(s,0,0))
    g.lathe(iron,(0,-7.023,11.45),[(-.172,.094),(-.106,.189),(-.061,.205),(.072,.207),(.126,.147)],24)
    for z in (11.386,11.472):g.ring(gold,(0,-7.023,z),.205,.009,24)
    for i in range(12):bracket(g,ant,(0,-4.309-i*.221,11.48),.041,10,(0,0,-1),wax)
    return g.data('吊臂 · 底灯和轴承收线筒')
arm=gib()
for i,z in enumerate([6.44,7.89,5.07,7.64,8.82,5.78]):
    t=tau*(i+.333)/6;r=7.023;k=1.161
    root=rider(i,t,z,r,k,True);model('吊臂 %02d'%(i+1),arm,T,a=t)
    g=Geo()
    h=z+1.602
    g.lathe(gold,(0,0,0),[(h-.044,.033),(h+.009,.025),(h+.064,.021),(11.36,.023)],12)
    g.lathe(ant,(0,0,h),[(-.114,.04),(-.052,.067),(.01,.051),(.036,.033),(.076,.046),(.09,.031)],20)
    for x in (-.494,.234):
        g.thread(iron,[(0,0,h-.016),(x*k,0,z+.19)],.009,8,1)
        g.lathe(gold,(x*k,0,z+.221*k-x*k*sin(root.rotation_euler.y)),[(0,.027),(.026,.048),(.079,.034),(.108,.016)],14)
    model('悬索 %02d · 可调吊销'%(i+1),g,T,at(t,r),t)

# Ornament is modelled in relief, not painted onto a texture. The long faces
# alternate a diamond marquetry pattern with the winged four-point compass.
def panel_frame():
    g=Geo()
    def arch(w,y,z,cap,n=42):
        return [(-w,y,z),(w,y,z)]+[(w*cos(pi*i/n),y,cap+w*sin(pi*i/n)) for i in range(n+1)]
    # Thin inset plinth and alternating gilded rear mouldings.
    relief(g,ant,arch(1.286,-.002,1.974,7.384),.092,.026)
    relief(g,gold,arch(1.233,-.09,2.038,7.384),.037,.014)
    relief(g,cocoa,arch(1.202,-.123,2.081,7.384),.024,.009)
    relief(g,opal,arch(1.025,-.146,2.228,7.384),.026,.013)
    for r,y,d,m in [(1.247,-.111,.027,leaf),(1.189,-.148,.013,gold),(1.026,-.177,.017,leaf),(.995,-.18,.008,ant)]:
        q=arch(r,y,2.239 if r<1.05 else 2.052,7.384)
        g.thread(m,q+[q[0]],d,9,1)
    for s in signs:
        g.block(ant,(s*1.348,-.026,5.301),(.054,.044,6.642))
        g.thread(gold,[(1.348*s,-.064,1.973),(1.348*s,-.064,8.647)],.023,10,1)
        for i in range(23):
            bracket(g,gold,(s*1.104,-.155,2.259+i*.226),.0586,12)
        for i in range(7):
            a=pi*i/15
            bracket(g,gold,(s*1.104*cos(a),-.153,7.384+1.104*sin(a)),.0586,12)
        for i in range(7):
            z=2.531+i*.766
            kite(g,gold,.909*s,-.179,z,.034,.077,.011)
            g.bead(ruby,(.908*s,-.196,z),(.016,.008,.028),9)
        for h in [2.48,7.62]:
            for i in range(3):
                path=[(.036,.038),(.147,.074),(.396,.111),(.551,.197),(.586,.324),(.487,.421),(.38,.404),(.358,.332),(.425,.298)]
                g.thread((ant,gold,cocoa)[i],[(s*(x+.057*i),-.193,h+(.93*y if h<5 else -.93*y)+.051*i) for x,y in path],.012,7)
        # Crest wing leaves cut into the spandrels.
        q=[(.012,.043),(.302,.219),(.599,.238),(.856,.374),(.831,.226),(.668,.089),(.526,.064),(.427,-.003),(.292,-.058)]
        for j in range(4):
            ray=[(s*x*(1-.143*j),-.292-j*.042,8.441+z-.092*j) for x,z in q]
            relief(g,ant if j%2 else gold,ray if s>0 else ray[::-1],.068,.028)
            g.thread(leaf,[(s*(1-.143*j)*x,-.366-j*.042,8.432+z-.092*j) for x,z in [(.113,.028),(.282,.089),(.532,.134),(.742,.248)]],.009,7)
    for j in range(11):
        kite(g,(red if j%2 else gold),.183*(j-5),-.196,2.273,.076,.038,.019)
    for y,r,d,m in [(-.286,.306,.029,brasswood),(-.361,.248,.031,leaf),(-.398,.173,.029,gold)]:
        g.ring(m,(0,y,8.453),r,d,44,9,(0,1,0))
    g.bead(ant,(0,-.274,8.45),(.298,.133,.315),24)
    g.bead(ruby,(0,-.395,8.449),(.167,.071,.176),22)
    g.bead(leaf,(0,-.458,8.457),(.044,.023,.045),16)
    kite(g,gold,0,-.052,1.111,.377,.301,.076)
    kite(g,navy,0,-.127,1.111,.314,.24,.034)
    kite(g,ruby,0,-.168,1.111,.249,.194,.023)
    star(g,leaf,0,-.199,1.111,.123,tips=5)
    for s in signs:
        for j in range(5):
            x=s*(.485+j*.17)
            h=.069+.077*j/5
            kite(g,leaf,x,-.087,1.111,.073,h,.029)
            g.bead(crystal,(x,-.128,1.111),(.037,.017,.041),9)
    return g.data('灯拱 · 浮雕卷饰与扇形珠灯')
crystal=paint('月长石','ffa85a',.214,.242,.769,.47)
frame=panel_frame()
def pictures():
    g=Geo()
    y=5.126
    kite(g,brasswood,0,-.172,y,.868,2.183,.045)
    kite(g,gold,0,-.221,y,.817,2.114,.023)
    kite(g,navy,0,-.249,y,.789,2.043,.023)
    for i in signs:
        z=y+i*1.011
        kite(g,leaf,0,-.274,z,.386,.998,.016)
        kite(g,cocoa,0,-.297,z,.369,.94,.023)
        kite(g,red,0,-.325,z,.311,.813,.016)
        for j in range(3):kite(g,ant,0,-.347,z+(j-1)*.31,.102,.269,.019)
        for s in signs:
            for l in range(8):
                t=(l+.5)/8
                g.bead(gold,(s*.764*(1.-t),-.289,y+i*2.035*t),(.015,.011,.015),9)
    for i in signs:
        kite(g,gold,i*.382,-.288,y,.352,.923,.017)
        kite(g,blue,i*.382,-.319,y,.311,.854,.031)
    star(g,gold,0,-.391,y,.483,0,8)
    star(g,iv,0,-.429,y,.419,0,8)
    g.bead(ant,(0,-.475,y),(.202,.044,.216),24)
    g.bead(ruby,(0,-.507,y),(.161,.073,.173),22)
    g.ring(leaf,(0,-.549,y),.159,.019,36,8,(0,1,0))
    geom=g.data('菱形鎏金 · 四瓣彩绘')
    g=Geo()
    for r,d,m,f in [(.916,.031,ant,-.22),(.863,.017,leaf,-.228),(.803,.018,red,-.228)]:
        g.ring(m,(0,f,y),r,d,60,8,(0,1,0),1.332)
    for i in range(24):
        t=tau*(i+.5)/24
        g.bead(gold,(.867*sin(t),-.218,y+1.142*cos(t)),(.023,.011,.023),8)
    kite(g,ant,0,-.244,y,.747,1.695,.037)
    kite(g,cocoa,0,-.286,y,.72,1.611,.013)
    star(g,leaf,0,-.31,y,.886,tips=9)
    star(g,navy,0,-.345,y,.811,tips=9)
    for s in signs:
        for i in range(6):
            q=[(.015,.017),(.188,.163),(.744,.342),(1.028,.562),(.967,.334),(.818,.219),(.62,.117),(.713,.119),(.543,.044),(.285,-.052),(.097,-.082)]
            path=[(x*s*(1-.103*i),-.408-.031*i,y+z*(1-i*.038)-i*.172+.19) for x,z in q]
            relief(g,red if i%2 else gold,path if s>0 else path[::-1],.051,.013)
            g.thread(leaf,[(x*s*(1-.103*i),-.467-.031*i,y+z*(1-i*.038)-i*.172+.19) for x,z in [(.058,.013),(.302,.097),(.649,.201),(.922,.437)]],.0089,8,3)
    kite(g,leaf,0,-.624,y,.263,.68,.039)
    kite(g,red,0,-.668,y,.217,.556,.042)
    kite(g,gold,0,-.719,y,.159,.393,.041)
    g.bead(ruby,(0,-.758,y),(.111,.08,.159),22)
    return (geom,g.data('飞翼星盘 · 多层雕花'))
art=pictures()
def pilaster():
    g=Geo()
    def col(m,pr):g.lathe(m,(0,0,0),pr,40)
    col(ant,[(.712,.189),(.746,.213),(.788,.173),(.938,.118),(1.134,.136),(1.207,.127),(1.267,.147),(1.41,.171),(1.526,.183)])
    col(cocoa,[(1.848,.222),(1.967,.215),(2.121,.182),(2.272,.146),(8.582,.146),(8.712,.187),(8.819,.206),(8.975,.217)])
    for h in (1.992,8.76):
        g.ring(leaf,(0,0,h),.212,.017,36,8)
        g.ring(gold,(0,0,h+.041),.219,.028,36,8)
    for j in range(4):
        path=[at(pi/2*j+i*.20944,.145,2.117+6.536*i/132) for i in range(133)]
        g.thread(gold if j%2 else leaf,path,.021,8,1)
    for i in range(17):
        h=2.317+i*.379
        g.lathe(ant,(0,0,h),[(-.038,.142),(-.024,.176),(.019,.177),(.04,.145)],22)
        bracket(g,gold,(0,-.153,h),.088,16,bulb=lit if i%2 else wax)
    return g.data('八组盘龙柱 · 斜纹鎏金与灯座')
pill=pilaster()
def crown():
    g=Geo()
    # Repeated dark gallery grilles, acanthus scrolls and brass rosettes.
    q=[(-.697,-.009,9.281),(.697,-.009,9.281)]+[(.697*cos(i*pi/24),-.009,10.648+.697*sin(i*pi/24)) for i in range(25)]
    relief(g,ant,q,.046,.017)
    q=[(-.648,-.06,9.308),(.648,-.06,9.308)]+[(.648*cos(i*pi/24),-.06,10.637+.657*sin(i*pi/24)) for i in range(25)]
    relief(g,cocoa,q,.032,.017)
    g.thread(gold,q+[q[0]],.016,7,1)
    for s in signs:
        for h in signs:
            def path(p,off=.125):return [(s*x,-off,10.306+h*z) for x,z in p]
            motifs=[[(.026,.051),(.206,.196),(.462,.13),(.576,.016),(.455,-.013),(.354,.041),(.248,.122),(.21,.09)],
                    [(.022,.124),(.164,.291),(.392,.278),(.519,.42),(.459,.592),(.318,.583),(.267,.484),(.348,.43),(.402,.465)],
                    [(.06,.343),(.054,.584),(.156,.727),(.323,.753),(.404,.71),(.451,.633)]]
            for j,motif in enumerate(motifs):
                g.thread(gold if j else brasswood,path(motif),.018,8,4)
                g.bead(leaf,path(motif)[-1],.036,10)
            for i in range(3):
                a=.178+.133*i
                g.sweep(ant if i%2 else gold,[(*p,r,r*.513) for p,r in zip(path([(.184,.348),(.172,.48),(.227,a+.339),(.28,a+.414)],.158),[.009,.028,.024,.001])],9,3)
        g.lathe(inkwood,(.723*s,.023,0),[(9.212,.075),(9.338,.071),(9.463,.062),(11.191,.063),(11.365,.068)],14)
        for k in range(5):g.ring(gold,(.723*s,.022,9.446+k*.407),.064,.011,14,6)
    kite(g,leaf,0,-.157,10.295,.217,.442,.039)
    kite(g,red,0,-.194,10.295,.177,.37,.022)
    g.bead(gold,(0,-.225,10.295),(.083,.039,.147),14)
    for z in (9.444,10.982):g.bead(amberm,(0,-.168,z),.061,14)
    return g.data('冠层 · 金线卷草和宫廷窗')
amberm=paint('柑橘灯罩','ed974c',.286,.23,.645)
top=crown()
for i in range(8):
    a=(i+.5)*tau/8
    model('灯拱 %02d'%(i+1),frame,P,at(a,3.496),a)
    model('牌饰 %02d'%(i+1),art[i%2],P,at(a,3.496),a)
    model('盘龙灯柱 %02d'%(i+1),pill,P,at(a+pi/8,3.759),a+pi/8)
for i in range(16):
    a=(i+.5)*tau/16;model('冠顶嵌花 %02d'%(i+1),top,T,at(a,3.886),a)
# Remove just the previous coarse turntable geometry. The empty, animated root,
# stationary poles, instruments, optics and camera objects are intentionally unchanged.
assert len(oldparts)>0 and len(parent.animation_data.drivers)>=2
for o in oldparts:
    m=o.data;D.objects.remove(o,do_unlink=True)
    if not m.users:D.meshes.remove(m)
C['回转台直径']=15.;C['下层骑乘']=12;C['上层悬挂']=6
C['说明']='马具与承重装饰为造型还原。原节目表和控制台的木马升起通道驱动高度，原 carousel 时钟驱动旋转。'
bpy.context.view_layer.update()
def inspection():
    keys={o.data for o in C.all_objects if o.type=='MESH'}
    nodes=list(C.all_objects)
    assert len(H.children)==0
    assert len([o for o in nodes if o.data==skin])==18
    assert len([o for o in nodes if o.data==frame])==8
    print('HORSE ·',len(oldparts),'old →',len(nodes),'objects,',len(keys),'meshes,',sum(len(k.polygons) for k in keys),'unique faces,',sum(len(o.data.polygons) for o in nodes if o.type=='MESH'),'linked faces',flush=True)
inspection()

