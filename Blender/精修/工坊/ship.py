# -*- coding: utf-8 -*-
"""天外来物  /  双环主舰、下照灯阵与载人平台
增量工坊。依赖原工程已有的四级控制器和原始 LED 节目调度。
在 Blender 中 exec，既不保存场景也不改渲染设置。
"""
import bpy,math
from mathutils import Matrix, Vector
from math import pi,sin,cos,sqrt
from array import array

D=bpy.data
S=bpy.context.scene
TAU=2*pi
CNAME='11  /  主舰 · 环形机库与降落舱'
X=Vector((1,0,0));Y=Vector((0,1,0));Z=Vector((0,0,1))
O=Vector((0,0,0));V=Vector;signs=(-1,1)
def Q(a):return Matrix.Rotation(a,4,'Z')
def pt(a,r,z=0,t=0):return V((t*cos(a)-r*sin(a),r*cos(a)+t*sin(a),z))
def axes(n):
    n=V(n).normalized()
    x=(Y if abs(n.z)>.93 else Z).cross(n).normalized()
    return x,n.cross(x),n

def coat(name,hexstr,metal,rough,dust=.05,anis=0.):
    c=tuple(((int(hexstr[i:i+2],16)/255.+.055)/1.055)**2.4 for i in (0,2,4))
    m=D.materials.new('舰体 | '+name)
    m.diffuse_color=(*c,1);m.metallic=metal;m.roughness=rough
    m.use_nodes=True;t=m.node_tree
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    p.inputs['Coat Weight'].default_value=.14 if metal>.4 else .062
    p.inputs['Coat Roughness'].default_value=min(1.,rough+.035)
    if anis and p.inputs.get('Anisotropic IOR Level'):p.inputs['Anisotropic IOR Level'].default_value=anis
    if dust:
        def node(typ,x,y):
            n=t.nodes.new(typ);n.location=(x,y);return n
        uv=node('ShaderNodeTexCoord',-970,-80)
        vec=node('ShaderNodeVectorMath',-762,-80);vec.operation='MULTIPLY'
        vec.inputs[1].default_value=(1,1,8 if anis else 1)
        t.links.new(uv.outputs['Object'],vec.inputs[0])
        tex=node('ShaderNodeTexNoise',-548,-80);tex.label='喷涂颗粒' if not anis else '拉丝加工'
        tex.inputs['Scale'].default_value=74 if anis else 179
        tex.inputs['Detail'].default_value=1.8;tex.inputs['Roughness'].default_value=.711
        t.links.new(vec.outputs[0],tex.inputs[0])
        rem=node('ShaderNodeMapRange',-301,-65)
        rem.inputs[3].default_value=max(.075,rough-dust*1.4)
        rem.inputs[4].default_value=rough+dust*1.32
        t.links.new(tex.outputs[0],rem.inputs[0]);t.links.new(rem.outputs[0],p.inputs['Roughness'])
        bump=node('ShaderNodeBump',-280,-352)
        bump.inputs['Strength'].default_value=dust*1.29
        bump.inputs['Distance'].default_value=.00092
        t.links.new(tex.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m
def optical(n,key,mult):
    ma=next(m for m in D.materials if m.name.startswith('灯带 %03d '%key)).copy()
    ma.name='舰体 | '+n
    t=ma.node_tree
    for d in t.animation_data.drivers:
        if 'inputs[1]' in d.data_path:d.driver.expression='('+d.driver.expression+')*'+str(mult)
    return ma

# A compact repeated assembly becomes one shared data-block. Faces retain their
# material indices and flat shoulders. Only turned surfaces share smooth normals.
class Part:
    def __init__(self):
        self.verts=[];self.faces=[];self.mat=[];self.slots={};self.sm=[]
    def loop(self,points):
        j=len(self.verts);self.verts.extend(tuple(p) for p in points)
        return list(range(j,len(self.verts)))
    def face(self,ids,m,smooth=False):
        self.faces.append(ids);self.mat.append(self.slots.setdefault(m,len(self.slots)));self.sm.append(smooth)
    def between(self,a,b,m,smooth=False,closed=True):
        for i in range(len(a) if closed else len(a)-1):
            k=(i+1)%len(a)
            self.face((a[i],a[k],b[k],b[i]),m,smooth)
    def solid(self,layers,m):
        prev=None
        for ring in layers:
            q=self.loop(ring)
            if prev is None:self.face(q[::-1],m)
            else:self.between(prev,q,m)
            prev=q
        self.face(prev,m)
    def box(self,p,size,m,bev=0,a=0,frame=None):
        h,w,d=(v*.5 for v in size)
        if min(h,w,d)<.00001:return
        c=V(p)
        if frame is None:
            u=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0));n=Z
        else:u,v,n=frame
        b=min(bev,h*.62,w*.62,d*.63)
        def band(z,k):
            x=h-k;y=w-k
            if b:
                t=max(.15*b,b-k*.5858)
                pts=[(-x+t,-y),(x-t,-y),(x,-y+t),(x,y-t),(x-t,y),(-x+t,y),(-x,y-t),(-x,-y+t)]
            else:pts=[(-x,-y),(x,-y),(x,y),(-x,y)]
            return [c+u*r+v*s+n*z for r,s in pts]
        self.solid([band(-d,b),band(-d+b,0),band(d-b,0),band(d,b)] if b else [band(-d,0),band(d,0)],m)
    def rod(self,p,q,r,m,n=8,r2=None,cap=True):
        p,q=V(p),V(q);axis=q-p
        if axis.length<1.e-6:return
        u,v,d=axes(axis)
        circle=[u*cos(TAU*i/n)+v*sin(TAU*i/n) for i in range(n)]
        a=self.loop(p+o*r for o in circle);b=self.loop(q+o*(r if r2==None else r2) for o in circle)
        self.between(a,b,m,n>=8)
        if cap:self.face(a[::-1],m);self.face(b,m)
    def bar(self,p,q,w,d,m,bev=0):
        p=V(p);q=V(q);u,v,n=axes(q-p)
        self.box((p+q)*.5,(w,d,(q-p).length),m,bev,frame=(u,v,n))
    def revolve(self,profile,m,n=96,p=O,axis=Z,span=TAU,start=0):
        p=V(p);u,v,axis=axes(axis);closed=span==TAU
        orbit=[u*cos(start+i*span/n)+v*sin(start+i*span/n) for i in range(n+(not closed))]
        for j,((r,z),(s,t)) in enumerate(zip(profile,profile[1:])):
            a=self.loop(p+o*r+axis*z for o in orbit)
            b=self.loop(p+o*s+axis*t for o in orbit)
            self.between(a,b,m[j] if type(m) is list else m,True,closed)
    def torus(self,p,n,R,r,m,k=24,j=6):
        # Smooth tube with a welded cross section.
        u,v,n=axes(n);p=V(p);prev=None
        for i in range(k):
            e=u*cos(TAU*i/k)+v*sin(TAU*i/k)
            q=self.loop(p+e*(R+r*cos(a*TAU/j))+n*(r*sin(a*TAU/j)) for a in range(j))
            if prev is None:first=q
            else:self.between(q,prev,m,True)
            prev=q
        self.between(first,prev,m,True)
    def cable(self,points,r,m,n=6):
        P=list(map(V,points));old=None
        for i,p in enumerate(P):
            t=(P[min(i+1,len(P)-1)]-P[max(0,i-1)]).normalized()
            if old is None:u=axes(t)[0]
            else:u=(u-u.dot(t)*t).normalized()
            v=t.cross(u)
            q=self.loop(p+r*(u*cos(j*TAU/n)+v*sin(j*TAU/n)) for j in range(n))
            if old is not None:self.between(old,q,m,True)
            old=q
    def screw(self,p,n,r,metal=None):
        n=V(n);p=V(p);metal=metal or nickel
        self.rod(p,p+n*(.189*r),r,steel,10)
        self.rod(p+n*(.185*r),p+n*(.693*r),r*.79,metal,6)
        self.rod(p+n*(.693*r),p+n*(.711*r),r*.349,black,6)
    def build(self,title):
        me=D.meshes.new('主舰 / '+title)
        me.from_pydata(self.verts,[],self.faces)
        for m in self.slots:me.materials.append(m)
        me.polygons.foreach_set('material_index',array('i',self.mat))
        me.polygons.foreach_set('use_smooth',array('b',self.sm))
        me.update()
        return me

def mounting_shell(parent,m,name,N=1,phi=0.,lineage=None):
    g=m.build(name)
    created=[]
    for i in range(N):
        o=lineage.copy() if lineage else D.objects.new(name,g)
        o.data=g;o.name='舰 · '+name+(f' · {i+1:02}' if N>1 else '')
        o.parent=parent;o.matrix_parent_inverse=Matrix.Identity(4)
        o.matrix_basis=Matrix.Rotation(-pi/2,4,'X') @ Q(phi+TAU*i/N)
        current.objects.link(o);created.append(o)
    parts.append((name,len(g.polygons),N))
    return created

def ship():
    global current,parts,steel,nickel,black,seal,dark,paint,rim,brass,foil,emit,led,trim,warm,dim,amber,glass,truss
    if D.collections.get(CNAME):
        print('主舰精修组已存在，跳过重复装配。');return
    parents=[D.objects[k] for k in ('shipHull','petals','pod','podCables')]
    hull,iris,pod,cords=parents
    old={p:[o for o in p.children if o.type=='MESH' and o.name.startswith(p.name+'  /  ')] for p in parents}
    panels=[o for o in hull.children if o.get('屏幕编号') in (31,32)]
    assert len(panels)==2 and old[pod] and old[cords]
    deck=D.collections.new(CNAME);S.collection.children.link(deck)
    def subgroup(name):
        global current
        current=D.collections.new('11  /  '+name);deck.children.link(current)
    parts=[]
    black=coat('遮光百叶','090D14',.075,.72,0)
    seal=coat('耐候密封垫','171D26',.118,.605,.061)
    dark=coat('石墨电泳钢','252D38',.57,.446,.10)
    paint=coat('设备烤漆','323E4C',.644,.327,.066)
    rim=coat('铝镁板','627388',.708,.302,.115,.236)
    steel=coat('喷砂钢','8390A1',.78,.356,.091)
    truss=coat('拉丝桁架','B4BEC7',.72,.291,.095,.377)
    nickel=coat('镍铬','D7DFE3',.87,.216,.057,.344)
    brass=coat('锁片黄铜','B78B57',.654,.331,.073,.19)
    foil=coat('舷窗氟碳涂层','414458',.79,.245,.081,.32)
    glass=coat('物镜深蓝镀膜','194274',.56,.116,0)
    amber=coat('检修标记','E1AC52',.22,.492,0)
    trim=optical('导光型材',9,1.29)
    emit=optical('变焦透镜',10,4.06)
    led=optical('发光叶片',6,.38)
    warm=optical('辅助灯珠',8,.76)
    dim=optical('叶片丝印',17,.181)
    subgroup('A 舷窗与维护层')
    diffuser(dim)
    build_rim(hull)
    subgroup('B 外圈桁架与灯舱')
    build_outer(hull)
    subgroup('C 下层镜组与光闸')
    build_inner(hull,iris)
    subgroup('D 接驳井与牵引平台')
    hangar_hardware(hull)
    build_platform(hull,iris,pod,cords,old[pod][0],old[cords][0])
    for p,objects in old.items():
        for o in objects:
            mesh=o.data;D.objects.remove(o,do_unlink=True)
            if mesh.users==0:D.meshes.remove(mesh)
    deck['说明']='依据工坊参考图 0、4、5、6。双环 LED 和场景已有调度保持不变。工程细部为预演模型。'
    print('SHIP-OK',len(parts),'shared meshes',sum(p[2] for p in parts),'objects',sum(p[1] for p in parts),'unique faces',sum(p[1]*p[2] for p in parts),'visible faces')
    print(parts,flush=True)


def tire(a,r0,r1,h0,h1,m,n=192,b=.0):
    b=min((r1-r0)*.45,b,(h1-h0)*.42)
    profile=[(r0,h0),(r1-b,h0),(r1,h0+b),(r1,h1-b),(r1-b,h1),(r0,h1),(r0,h0)] if b else [(r0,h0),(r1,h0),(r1,h1),(r0,h1),(r0,h0)]
    a.revolve(profile,m,n)
def build_rim(hull):
    a=Part()
    a.revolve([(1.62,21.92),(10.72,21.92),(11.64,23.57),(17.92,24.93),(18.19,24.96),(18.19,28.09),(17.93,28.53),(16.,28.64),(15.4,28.43),(2.08,28.43),(1.62,28.05),(1.62,21.92)], [black,dark,black,dark,black,paint,paint,dark,dark,paint,seal],192)
    for z,sg in [(24.968,-1),(28.132,1)]:
        pr=[(17.82,0),(18.36,0),(18.395,.038),(18.395,.10),(18.32,.135),(18.32,.25),(18.395,.278),(18.395,.34),(18.32,.39),(18,.39),(17.72,.113)]
        mm=[seal,steel,paint,rim,dark,nickel,paint,steel,paint,dark]
        if sg<0:pr=pr[::-1];mm=mm[::-1]
        a.revolve([(r,z+sg*h) for r,h in pr],mm,192)
        tire(a,18.31,18.38,*sorted((z+sg*.117,z+sg*.267)),trim)
        tire(a,17.9,18.02,*sorted((z+sg*.37,z+sg*.40)),rim)
    tire(a,18.16,18.33,26.449,26.651,seal,b=.012)
    for z in (26.449,26.628):tire(a,18.26,18.36,z,z+.023,rim)
    for r in (2.42,4.36,9.1,14.55,15.26,17.28):
        h=28.62 if r>16 else 28.42
        tire(a,r-.05,r+.06,h,h+.18,rim,b=.024)
        tire(a,r-.086,r+.091,h+.17,h+.21,steel)
    mounting_shell(hull,a,'双层环幕 · 承力筒与导光舷缘')
    a=Part()
    a.box((0,18.295,26.55),(.119,.084,3.16),seal,.012)
    a.box((0,18.344,26.55),(.058,.021,3.16),paint,.007)
    for z in (25.048,26.391,26.709,28.052):a.screw((0,18.355,z),Y,.0225)
    for s in signs:
        for i in range(1,6):
            ang=s*i*TAU/(12*32)
            v=pt(ang,1);p=pt(ang,18.32,26.55)
            a.rod(p,p+v*.055,.087,dark,12,.077)
            a.rod(p+v*.055,p+v*.065,.059,nickel,12)
            a.rod(p+v*.065,p+v*.073,.054,emit,12,.045)
    # Access walkway, upper bracing and grouped ventilation grilles.
    for r0,r1,z in ((2.65,4.21,28.48),(4.48,8.93,28.48),(9.21,14.44,28.48),(15.44,17.18,28.67)):
        t0=pt(-pi/32,r0,z);t1=pt(pi/32,r1,z)
        a.bar(t0,t1,.065,.075,paint,.01)
        a.bar((0,r0,z+.045),(0,r1,z+.045),.119,.124,steel,.011)
        a.rod((0,r0,z+.18),(0,r1,z+.18),.041,rim)
        for t in (r0,r1):a.box((0,t,z+.035),(.28,.24,.195),rim,.025)
    a.box((1.06,16.2,28.656),(1.32,1.48,.109),paint,.031)
    a.box((1.06,16.2,28.711),(1.22,1.38,.058),black,.013)
    for j in range(13):a.box((1.06,15.60+.099*j,28.738),(1.145,.058,.053),rim)
    for q in (.53,1.59):
        for r in (15.51,16.89):a.screw((q,r,28.719),Z,.025)
    mounting_shell(hull,a,'舷缘 · 节点、灯列与检修盖',32)

def spot(a,p,vec,k=1,body=None,src=None,full=True):
    # Pan journal and forks are vertical, tilt passes through both journals.
    c=V(p);d=V(vec).normalized();u=X;v=d.cross(u).normalized()
    body=body or paint;src=src or emit
    def P(x=0,y=0,z=0):return c+(u*x+v*y+d*z)*k
    def shell(profile,m,n=20):
        a.revolve([(r*k,h*k) for r,h in profile],m,n,c,d)
    def disk(z,r,m,delta=.006):
        a.rod(P(z=z),P(z=z+delta),k*r,m,20 if full else 12)
    shell([(.146,-.249),(.188,-.215),(.213,-.155),(.213,-.06),(.203,-.041),(.203,.079),(.188,.119),(.193,.154),(.179,.169),(.179,.206),(.165,.226),(.134,.226),(.129,.192)], [body,body,dark,rim,body,body,dark,rim,seal,body,rim,dark],20 if full else 12)
    disk(-.249,.147,dark);disk(.189,.13,glass)
    shell([(.128,.196),(.105,.215),(.078,.224),(.045,.231),(.011,.235)],[steel,glass,src,src],24 if full else 12)
    disk(.232,.019,src)
    if full:
        a.torus(P(z=.218),d,.103*k,.008*k,src)
        a.torus(P(z=.224),d,.144*k,.006*k,nickel)
        for t in range(12):
            a0=TAU*t/12
            b=u*cos(a0)+v*sin(a0)
            a.bar(P(z=-.194)+b*.202*k,P(z=-.068)+b*.218*k,.025*k,.017*k,dark)
            if t%2==0:a.screw(P(z=.225)+b*.159*k,d,k*.009)
        for z in (-.149,-.124,-.099):a.torus(P(z=z),d,.217*k,.005*k,dark,20,4)
    for s in signs:
        a.rod(c+X*(s*.16*k),c+X*(s*.28*k),.094*k,dark,12)
        a.rod(c+X*(s*.28*k),c+X*(s*.305*k),.069*k,steel,12)
        a.rod(c+X*(s*.305*k),c+X*(s*.309*k),.057*k,seal,12)
        a.box(c+V((s*.258,0,.149))*k,(.071*k,.155*k,.388*k),body,.03*k)
        if full:
            a.screw(c+X*(s*.309*k),X*s,.026*k)
            a.box(c+V((s*.269,-.079,.201))*k,(.035*k,.011*k,.156*k),seal,.002)
    a.box(c+Z*(.344*k),(.612*k,.259*k,.101*k),dark,.023*k)
    a.rod(c+Z*(.393*k),c+Z*(.473*k),.144*k,rim,16)
    a.box(c+Z*(.514*k),(.441*k,.34*k,.125*k),body,.025*k)
    if full:
        for y in (-.173,.173):
            for i in range(5):a.box(c+V((-.125+i*.061,y,.51))*k,(.036*k,.011*k,.06*k),black)
        a.cable([c+V(v0)*k for v0 in [(.18,.17,.51),(.273,.248,.474),(.329,.236,.238),(.333,.139,.064),(.282,.07,.051)]],.014*k,seal)
def ladder(a,A,B,width=.52,depth=.42,count=8,r=.041):
    A=V(A);B=V(B)
    n=(B-A).normalized();u=n.cross(Z).normalized();v=u.cross(n).normalized()
    def q(s,t,j):return A.lerp(B,j/count)+u*s*width*.5+v*t*depth*.5
    for s in signs:
        for t in signs:
            a.rod(q(s,t,0),q(s,t,count),r,truss,8)
            for j in (0,count):
                d=n*(1 if not j else -1)
                a.rod(q(s,t,j),q(s,t,j)+d*(r*2.7),r*1.38,steel)
        for j in range(count):
            t=1 if j%2==0 else -1
            a.rod(q(s,t,j),q(s,-t,j+1),r*.53,truss,6)
            a.rod(q(t,s,j),q(-t,s,j+1),r*.52,truss,6)
            if j%3==0:
                a.rod(q(s,-1,j),q(s,1,j),r*.64,steel,6)
                a.rod(q(-1,s,j),q(1,s,j),r*.64,steel,6)
            if s==-1:
                a.rod(q(-t,s,j),q(t,s,j+1),r*.39,rim,6)
        a.rod(q(-1,s,count),q(1,s,count),r*.7,steel,6)
        a.rod(q(s,-1,count),q(s,1,count),r*.7,steel,6)

def build_outer(hull):
    a=Part()
    for r,z in ((11.71,23.03),(10.91,21.13)):
        tire(a,r-.61,r+.048,z-.143,z+.137,dark,b=.058)
        tire(a,r,r+.06,z-.099,z+.106,trim)
        for dz in (-.151,.131):tire(a,r-.152,r+.025,z+dz,z+dz+.022,nickel)
        tire(a,r-.59,r-.5,z-.193,z+.18,paint,b=.015)
    for z in (22.52,22.92):
        for r in (11.17,11.60):a.torus((0,0,z),Z,r,.046,steel,192,8)
    a.revolve([(10.3,21.118),(10.3,21.48),(10.8,22.2),(11.15,22.7),(11.15,23.45),(11.61,23.73)],black,160)
    for r in (10.44,10.67,10.91):tire(a,r-.062,r,21.42+(r-10.4)*1.5,21.53+(r-10.4)*1.5,paint)
    mounting_shell(hull,a,'副舷 · 两级导光桥与遮光斗')
    a=Part()
    for j in range(4):
        a0=TAU*j/128;a1=TAU*(j+1)/128
        for r in (11.17,11.60):
            a.rod(pt(a0,r,22.52),pt(a1,r,22.92),.025,steel,6)
            a.rod(pt(a0,r,22.92),pt(a1,r,22.52),.025,rim,6)
        for z in (22.52,22.92):a.rod(pt(a0,11.17,z),pt(a0,11.6,z),.027,rim)
    a.bar((0,10.8,21.25),(0,11.44,22.57),.137,.115,paint,.019)
    a.bar((0,11.41,22.96),(0,11.71,23.69),.171,.211,dark,.024)
    for j in (-1,1):
        a.rod((0,10.75,21.25),(j*.46,11.42,22.51),.035,rim)
    # The beam generator's nozzle is 240 mm along this exact optical axis.
    spot(a,(0,14.52,23.44),(0,.27,-1))
    ladder(a,(0,11.83,23.46),(0,17.88,24.78),.546,.382,11,.038)
    for y in (11.99,14.52,17.64):
        z=23.46+(y-11.83)*1.32/6.05
        a.box((0,y,z-.111),(.684,.19,.164),paint,.023)
        for s in signs:
            a.box((s*.276,y,z-.162),(.12,.101,.22),rim,.016)
            a.screw((s*.276,y,z-.272),-Z,.03)
    for y in (12.04,17.52):
        z=23.46+(y-11.83)*1.32/6.05
        spot(a,(0,y,z-.49),(0,.15,-1),.612,src=warm,full=False)
    for j in range(2):
        a.cable([(j*.11-.05,y,23.42+(y-11.83)*.218+sin(y*3.42)*.045) for y in (11.81+i*.229 for i in range(28))],.026 if j==0 else .019,seal)
    # Radial shell panel with a dark slot allowing the truss to be viewed.
    for s in signs:
        q=[(.465,11.79),(1.128,11.71),(1.72,17.76),(.465,17.879)]
        if s<0:q=q[::-1]
        def skin(h):return [(s*x,y,23.19+(y-11.79)*.22+h) for x,y in q]
        a.solid([skin(0),skin(.11)],dark)
        a.bar((s*.459,11.79,23.17),(s*.459,17.879,24.51),.027,.041,rim)
        for i in range(4):
            y=12.05+i*1.78;z=23.19+(y-11.79)*.22
            a.screw((s*.534,y,z-.005),-Z,.028,steel)
            a.bar((s*.483,y-.13,z-.031),(s*(.095*y-.03),y-.13,z-.031),.017,.014,black)
    mounting_shell(hull,a,'主舷 · 辐条桁架与三组光学灯舱',32)


def build_inner(hull,iris):
    a=Part()
    for r in (3.56,5.92,8.18,9.84):
        tire(a,r-.10,r+.10,21.706,21.948,paint,128,.012)
        tire(a,r-.164,r+.164,21.639,21.711,rim,128,.021)
    tire(a,9.55,9.87,20.31,21.81,black,160)
    for r,z in ((9.88,20.344),(9.731,20.483),(9.89,21.612)):
        tire(a,r-.205,r+.043,z,z+.094,steel,144,.016)
    for z in (21.081,21.589):
        a.torus((0,0,z),Z,8.19,.081,rim,160,8)
    mounting_shell(hull,a,'暗舱 · 母线及回转支座')
    a=Part()
    spot(a,(0,8.19,20.54),(0,-.33,-1))
    for s in signs:
        p=V((s*.163,8.19,21.116));q=V((s*.317,8.19,21.682))
        a.bar(p,q,.084,.106,steel,.009)
    a.box((0,8.19,21.655),(.871,.32,.129),rim,.011)
    a.cable([(.19,8.29,21.074),(.254,8.412,21.173),(.357,8.44,21.266),(.392,8.417,21.482),(.299,8.29,21.62)],.02,seal)
    for j in range(3):
        t=TAU*j/72
        a.box(pt(t,9.974,20.927),(.29,.233,1.314),dark,.021,t)
        for z in (20.37,20.55,21.412):
            a.box(pt(t,10.095,z),(.203,.041,.037),rim,.005,t)
    mounting_shell(hull,a,'内环 · 聚光镜组与挂架',24)
    # Non-rotating lantern platforms. Horizontal crossed girders and banks of
    # smaller cans stay fully above the highest point on the turning shutters.
    a=Part()
    for s in signs:
        ladder(a,(s*.851,2.74,21.45),(s*2.891,9.18,21.45),.292,.32,12,.032)
        for q in range(3):
            y=3.9+2.287*q
            a.rod((s*(.283*y+.044),y,21.56),(s*(.283*y+.044),y,21.941),.093,paint)
    for i,y in enumerate((3.21,4.477,5.717,6.962,9.121)):
        w=.272*y+.04
        ladder(a,(-w,y,21.24),(w,y,21.24),.45,.38,int(4*w)+1,.033)
        amount=2 if i<2 else (3 if i<4 else 5)
        for j in range(amount):
            x=w*.691*(2*j/(amount-1)-1)
            c=V((x,y,20.674+.052*(i%2)))
            d=V((x*.06,-.20 if i%2 else .26,-1))
            spot(a,c,d,.789,dark,warm if j%2 else led,False)
            a.box((x,y,21.108),(.257,.542,.087),rim,.013)
    for s in signs:
        a.cable([(s*(.272*y+.07),y,21.37+sin(y*4)*.081) for y in (2.81+i*.286 for i in range(23))],.039,seal)
    mounting_shell(hull,a,'副灯桥 · 横置桁架与剧场面光',8)
    # Rolling tracks sit below static lamps. The visible front and the black
    # separation line make the bearing legible from the auditorium.
    a=Part()
    for r in (3.27,5.769,8.138):
        tire(a,r-.106,r+.111,20.064,20.149,dark,144,.014)
        tire(a,r-.092,r+.093,20.15,20.174,seal,144)
        tire(a,r-.128,r+.128,20.177,20.203,steel,144)
    mounting_shell(iris,a,'光闸 · 三道回转轨')
    a=Part()
    blade=[(-.316,2.65),(.316,2.65),(.51,2.94),(.947,8.33),(.891,8.87),(.646,9.25),(-.646,9.25),(-.891,8.87),(-.947,8.33),(-.51,2.94)]
    def base(y):return 18.34+y*.137
    def level(u,v,h):
        return [(x*u,r,base(r)+h) for x,y in blade for r in [(y-5.81)*v+5.81]]
    def layer(u,v,h,d,b,m):
        a.solid([level(u-b,v-b*.33,h),level(u,v,h+d*.16),level(u,v,h+d*.92),level(u-b,v-b*.33,h+d)],m)
    layer(1,1,.0,.58,.045,paint)
    layer(.989,.995,-.053,.063,.017,rim)
    layer(.953,.989,-.076,.026,.015,seal)
    layer(.895,.975,-.081,.019,.009,trim)
    layer(.765,.951,-.095,.021,.01,foil)
    layer(.701,.934,-.101,.019,.007,led)
    layer(.48,.912,-.105,.017,.01,warm)
    layer(.43,.889,-.108,.017,.009,dim)
    for yy in (3.66,4.73,5.80,6.87,7.94):
        wd=.824+.162*(yy-3.)
        a.box((0,yy,base(yy)-.109),(wd,.013,.011),seal)
        for j in signs:
            a.box((j*wd*.535,yy,base(yy)-.093),(.067,.035,.031),rim,.004)
            a.screw((j*wd*.535,yy,base(yy)-.108),-Z,.009)
    for s in signs:
        def edge(r,h,t=0):return V((s*(.516+.081*(r-3)+t),r,base(r)+h))
        for h,d,w,m in ((.298,.317,.034,seal),(.132,.065,.075,trim),(.537,.094,.083,rim),(.442,.023,.038,steel)):
            a.bar(edge(2.99,h),edge(8.33,h),w,d,m,.006)
        for i in range(6):
            r=3.163+i*.998
            a.bar(edge(r,.124,.024),edge(r,.495,.024),.074,.073,steel,.008)
            for h in (.189,.437):a.screw(edge(r,h,.06),X*s,.016)
            a.screw(edge(r,-.054,-.037),-Z,.022)
        for j in range(10):
            r=3.209+j*.538
            a.bar(edge(r,-.116,-.047),edge(r+.279,-.116,-.028),.018,.019,steel)
    for r in (3.27,5.769,8.138):
        w=.18+r*.045
        a.box((0,r,20.099),(2*w+.28,.259,.109),rim,.017)
        a.box((0,r,base(r)+.595),(2*w+.31,.374,.069),dark,.014)
        for s in signs:
            x=w*s
            z=base(r)+.62
            a.rod((x,r,z),(x,r,20.072),.074,nickel,14)
            a.rod((x,r,z),(x,r,z+.051),.132,rim,12)
            a.rod((x,r,z+.049),(x,r,.6*z+.4*20.078),.104,paint,12)
            a.box((x,r,20.042),(.185,.235,.095),steel,.017)
    a.box((0,9.239,19.866),(1.26,.095,.613),dark,.031)
    a.box((0,9.288,19.861),(1.116,.017,.515),seal,.005)
    for s in signs:
        a.box((s*.518,9.306,19.861),(.061,.038,.529),trim,.009)
        for j in range(8):
            a.box((s*.269,9.302,19.664+j*.058),(.365,.043,.023),rim,.004)
        a.box((s*.255,9.304,19.604),(.581,.038,.059),trim,.011)
    a.bar((0,2.38,19.014),(0,3.19,19.151),.424,.27,steel,.032)
    mounting_shell(iris,a,'光闸 · 复合导光叶片与伸缩臂',8,pi/8)

def build_platform(hull,iris,pod,cords,base,ropes):
    a=Part()
    a.revolve([(1.559,18.343),(1.936,18.343),(2.291,18.787),(2.371,20.02),(2.735,20.633),(2.726,21.192),(2.2,21.327),(1.558,21.327),(1.559,18.343)], [rim,paint,dark,rim,paint,dark,dark,steel],128)
    for r,z,w,h,m in ((1.621,18.304,.097,.073,nickel),(1.69,18.297,.071,.064,trim),(1.974,18.322,.079,.077,rim),(2.069,18.455,.156,.087,warm),(2.198,18.598,.113,.055,steel),(2.347,18.795,.168,.092,steel),(2.348,18.921,.105,.056,rim),(2.388,19.035,.193,.111,trim),(2.449,20.071,.144,.097,nickel),(2.553,20.231,.134,.135,dark),(2.769,20.648,.121,.116,led)):
        tire(a,r-w,r,z,z+h,m,128,.012)
    for z in (18.81,19.45,20.35,21.011):
        tire(a,1.526,1.562,z,z+.096,paint,128)
        tire(a,1.52,1.532,z+.031,z+.058,rim,128)
    mounting_shell(iris,a,'接驳口 · 回转井与环形标灯')
    a=Part()
    a.box((0,2.372,19.576),(.287,.229,.815),rim,.029)
    a.box((0,2.487,19.576),(.193,.046,.684),seal,.012)
    a.box((0,2.511,19.691),(.129,.018,.171),warm,.005)
    for z in (19.209,19.922):a.screw((0,2.49,z),Y,.028)
    for i in range(5):a.box((0,2.517,19.293+i*.057),(.148,.011,.018),steel)
    a.rod((0,1.812,18.335),(0,1.812,18.208),.113,dark,20,.097)
    a.rod((0,1.812,18.208),(0,1.812,18.173),.076,glass,20,.064)
    a.rod((0,1.812,18.173),(0,1.812,18.17),.044,emit,16)
    a.torus((0,1.812,18.203),Z,.088,.01,steel,20)
    for s in signs:
        a.screw((s*.172,1.816,18.343),-Z,.026)
        a.bar((s*.132,2.404,20.132),(s*.208,2.731,20.613),.074,.091,rim,.008)
    mounting_shell(iris,a,'接驳口 · 梳齿支座与定位灯',24)
    a=Part()
    a.rod((0,1.604,21.328),(0,1.604,28.117),.058,dark)
    for z in (22.86,24.64,26.861):
        a.box((0,1.593,z),(.18,.126,.151),rim,.012)
    a.box((0,1.63,21.496),(.318,.229,.301),paint,.016)
    mounting_shell(hull,a,'升降井 · 导轨',24)
    a=Part()
    a.rod((0,0,.032),(0,0,.292),1.27,dark,128)
    a.rod((0,0,.296),(0,0,.32),1.442,seal,128)
    a.revolve([(1.19,.032),(1.275,.018),(1.340,.027),(1.45,.092),(1.485,.129),(1.484,.282),(1.476,.303),(1.447,.317),(1.243,.314),(1.232,.047),(1.19,.032)], [paint,rim,dark,rim,dark,steel,rim,paint,black,paint],144)
    for r,z,h,m in ((1.441,.078,.014,steel),(1.465,.10,.011,seal),(1.477,.112,.015,nickel),(1.491,.139,.025,paint),(1.489,.266,.012,steel),(1.486,.289,.008,nickel)):
        tire(a,r-.027,r,z,z+h,m,144,.003)
    for r in (.637,1.172,1.271,1.428):
        a.torus((0,0,.32),Z,r,.005,paint if r<1.2 else rim,144)
    for r in (.216,.442,.872,1.17):
        tire(a,r-.02,r+.02,.004,.051,rim,96,.005)
    a.rod((0,0,.002),(0,0,.042),.187,paint,48)
    mounting_shell(pod,a,'平台 · 载盘与防滑台面',lineage=base)
    a=Part()
    a.box((0,1.487,.215),(.046,.028,.155),rim,.005)
    for z in (.161,.263):a.screw((0,1.501,z),Y,.011)
    a.box((.129,1.481,.214),(.151,.009,.065),seal,.002,-.087)
    for i in range(5):
        t=(.066+i*.028)/1.48
        a.box(pt(-t,1.493,.214),(.016,.011,.049),black,.003,-t)
    a.screw((0,1.218,.319),Z,.014,steel)
    mounting_shell(pod,a,'平台 · 护裙锁片与通风栅',36,lineage=base)
    a=Part()
    a.box((0,.748,.027),(.073,1.08,.045),rim,.007)
    a.box((0,1.446,.092),(.146,.027,.018),warm,.004)
    a.box((0,.907,.32),(.006,.518,.0018),black)
    for y in (.299,.802,1.214):a.screw((0,y,.0045),-Z,.014,paint)
    mounting_shell(pod,a,'平台 · 龙骨与嵌灯',12,lineage=base)
    # Clevis, through-pin, eye and crimp collar are on the moving assembly.
    # The four pairs of wire ropes stretch with the existing cable driver.
    a=Part();r=1.365
    a.box((0,r,.341),(.235,.184,.044),rim,.012)
    a.box((0,r,.374),(.112,.101,.037),paint,.008)
    for s in signs:
        for t in signs:a.screw((s*.088,r+t*.061,.364),Z,.018)
        a.box((s*.047,r,.415),(.021,.093,.111),steel,.007)
        a.rod((s*.039,r,.463),(s*.057,r,.463),.046,steel,16)
    a.rod((-.074,r,.461),(.072,r,.461),.024,nickel,12)
    for s in signs:a.screw((s*.071,r,.461),X*s,.029,brass)
    a.torus((0,r,.506),X,.061,.016,nickel,24,8)
    a.rod((0,r,.552),(0,r,.64),.037,steel,12,.05)
    a.rod((0,r,.639),(0,r,.774),.05,rim,16,.032)
    for z,rad in ((.609,.048),(.645,.053),(.658,.051),(.728,.042),(.772,.034)):
        a.rod((0,r,z),(0,r,z+.009),rad,brass if z==.609 else nickel,16)
    a.rod((0,r,.777),(0,r,.819),.032,seal,12,.025)
    mounting_shell(pod,a,'索具 · 叉耳、销轴、套环与压套',4,pi/4,lineage=base)
    a=Part()
    a.rod((0,r,0),(0,r,-1),.016,dark,10)
    for i in range(6):
        x=.013*cos(i*pi/3);y=r+.013*sin(i*pi/3)
        a.rod((x,y,0),(x,y,-1),.007,rim if i%2 else steel,6)
    cables=mounting_shell(cords,a,'索具 · 牵引钢索',4,pi/4,lineage=ropes)
    # The original cable controller measures deck-top to winch. Stop the wire
    # inside the socket exactly 488 mm above the deck at every lift position.
    for ob in cables:
        f=ob.driver_add('scale',2);d=f.driver;d.type='SCRIPTED'
        v=d.variables.new();v.name='span';v.type='SINGLE_PROP'
        v.targets[0].id=cords;v.targets[0].data_path='scale[1]'
        d.expression='1-.488/max(1,span)'


def hangar_hardware(hull):
    # Upper service deck and cable fairleads. Below 21.6 m a clear bore must
    # be maintained for the platform (including all four wire terminals).
    a=Part()
    a.rod((0,0,27.24),(0,0,27.31),1.64,dark,96)
    a.rod((0,0,27.30),(0,0,28.38),1.57,seal,96)
    tire(a,1.39,1.63,26.73,26.891,steel,96,.02)
    tire(a,1.42,1.606,26.856,27.25,dark,96)
    tire(a,.395,.543,27.171,27.266,paint,64,.011)
    a.rod((0,0,27.154),(0,0,27.247),.407,seal,48)
    a.rod((0,0,28.348),(0,0,28.513),1.648,paint,96)
    tire(a,1.533,1.743,28.461,28.566,rim,96,.016)
    mounting_shell(hull,a,'井道 · 卷扬检修板及止挡')
    a=Part()
    r=1.365*.9
    for s in signs:
        a.box((s*.12,r-.103,26.31),(.048,.491,.759),rim,.009)
        a.box((s*.138,r-.104,26.678),(.081,.943,.139),steel,.009)
        a.box((s*.12,r-.103,26.94),(.085,.356,.437),paint,.015)
        a.box((s*.12,r-.103,27.163),(.164,.574,.199),rim,.013)
        a.rod((s*.11,r-.153,26.),(s*.171,r-.153,26.),.049,nickel,16)
        a.screw((s*.167,r-.153,26),X*s,.04)
        for yy in (r-.321,r+.128):
            a.screw((s*.122,yy,25.929),-Z,.031)
    a.rod((-.106,r-.153,26),(.106,r-.153,26),.15,steel,32)
    for s in signs:a.rod((s*.023,r-.153,26),(s*.053,r-.153,26),.181,rim,32)
    a.rod((-.207,r-.103,26.321),(.207,r-.103,26.321),.151,paint,24)
    a.rod((-.261,r-.103,26.321),(-.2,r-.103,26.321),.124,rim,24)
    a.rod((.207,r-.103,26.321),(.465,r-.103,26.321),.156,dark,24)
    a.rod((.465,r-.103,26.321),(.487,r-.103,26.321),.148,steel,24)
    for t in range(7):
        a.rod((.212+t*.032,r-.103,26.321),(.227+t*.032,r-.103,26.321),.163,rim,16)
    a.cable([(0,r,26),(0,r-.017,26.069),(0,r-.057,26.116),(0,r-.092,26.141),(0,r-.121,26.147),(0,r-.174,26.161)],.016,rim)
    # Top hatch has flush grip rails and individually ribbed ventilation panels.
    a.box((0,.972,28.516),(.891,.942,.096),dark,.035)
    a.box((0,.972,28.571),(.832,.861,.027),black,.009)
    for j in range(13):
        a.box((0,.602+j*.062,28.591),(.755,.034,.041),steel,.007)
    for s in signs:
        for y in (.547,1.397):a.screw((s*.397,y,28.582),Z,.026)
    mounting_shell(hull,a,'索具 · 上牵引轮与导绳器',4,pi/4)
    # Structural slings seated onto the radial upper chords.
    a=Part()
    for r in (5.264,13.417):
        a.box((0,r,28.656),(.834,.731,.154),paint,.041)
        a.box((0,r,28.739),(.726,.637,.073),rim,.016)
        for s in signs:
            for t in signs:a.screw((s*.289,r+t*.232,28.774),Z,.037)
            a.box((s*.174,r,28.959),(.075,.334,.416),steel,.028)
            a.rod((s*.139,r,29.125),(s*.207,r,29.125),.148,steel,20)
            a.screw((s*.231,r,29.125),X*s,.089)
        a.rod((-.247,r,29.125),(.247,r,29.125),.078,rim,16)
        a.torus((0,r,29.226),X,.207,.064,nickel,32,8)
        a.torus((0,r,29.473),Y,.131,.045,rim,24,8)
    mounting_shell(hull,a,'上环梁 · 吊耳与双向卸扣',8)

def diffuser(mat):
    # Preset-coloured laminate, with small diffuser seams that fade in wide shots.
    t=mat.node_tree
    n=next(q for q in t.nodes if q.type=='EMISSION')
    o=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL')
    def node(typ,x,y):
        v=t.nodes.new('ShaderNode'+typ);v.location=(x,y);return v
    def mix(op,a,b,x,y):
        v=node('Math',x,y);v.operation=op
        for i,c in enumerate((a,b)):
            if isinstance(c,float):v.inputs[i].default_value=c
            else:t.links.new(c,v.inputs[i])
        return v.outputs[0]
    uv=node('TexCoord',-996,220)
    sep=node('SeparateXYZ',-790,260);t.links.new(uv.outputs['Object'],sep.inputs[0])
    y=mix('MULTIPLY',sep.outputs[1],TAU*5.4,-564,429)
    w=mix('COSINE',y,0.,-356,389)
    # Turn sine variation into fine optical fluting. Object space freezes UV on rotation.
    stripe=mix('GREATER_THAN',w,.958,-144,210)
    val=mix('MULTIPLY',stripe,.22,82,218)
    ramp=node('MapRange',-132,-128)
    camera=node('CameraData',-421,-123)
    t.links.new(camera.outputs['View Distance'],ramp.inputs[0])
    for i,d in enumerate((4.,25.,1.,0.),1):ramp.inputs[i].default_value=d
    fac=mix('SUBTRACT',1.,mix('MULTIPLY',val,ramp.outputs[0],286,205),463,212)
    coat=node('BsdfPrincipled',388,-147)
    coat.inputs['Base Color'].default_value=(.069,.083,.117,1)
    coat.inputs['Metallic'].default_value=.37
    coat.inputs['Roughness'].default_value=.292
    m=node('MixShader',889,73);o.location=(1122,73);n.location=(672,-86)
    t.links.new(fac,m.inputs[0]);t.links.new(coat.outputs[0],m.inputs[1])
    t.links.new(n.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],o.inputs[0])


if __name__=='__main__':
    ship()

