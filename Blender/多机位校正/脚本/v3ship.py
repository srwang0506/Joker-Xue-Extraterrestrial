# -*- coding: utf-8 -*-
"""北京返场飞船 · 原工程现场校正。原文件只读加载后运行。
参考 2024/07/12 BV1eqb4eeERy 首图、07/17 Commons 167925227、
Showin 工程展示。灯位与角度参照原时间线，绝对尺寸属透视估算。
"""
import numpy as np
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

def tire(a,r0,r1,h0,h1,m,n=192,b=.0):
    b=min((r1-r0)*.45,b,(h1-h0)*.42)
    profile=[(r0,h0),(r1-b,h0),(r1,h0+b),(r1,h1-b),(r1-b,h1),(r0,h1),(r0,h0)] if b else [(r0,h0),(r1,h0),(r1,h1),(r0,h1),(r0,h0)]
    a.revolve(profile,m,n)

def roof(a):
    for r in (2.42,4.36,9.1,14.55,15.26,17.28):
        h=28.62 if r>16 else 28.42
        tire(a,r-.05,r+.06,h,h+.18,rim,b=.024)
        tire(a,r-.086,r+.091,h+.17,h+.21,steel)

def walkway(a):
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

# Top and bottom battens are different in diameter; the broadest point
# is the raised silver waist carrying a row of individual twin emitters.
RT=18.22;RB=17.16;RW=19.02
HH=TAU/32
def material(s):return D.materials['舰体 | '+s]
black=material('遮光百叶');seal=material('耐候密封垫')
dark=material('石墨电泳钢');paint=material('设备烤漆')
rim=material('铝镁板');steel=material('喷砂钢');truss=material('拉丝桁架')
nickel=material('镍铬');brass=material('锁片黄铜')
foil=material('舷窗氟碳涂层');glass=material('物镜深蓝镀膜')
trim=material('导光型材');emit=material('变焦透镜')
led=material('发光叶片');warm=material('辅助灯珠')
def independent(template,title,gain):
    mat=template.copy()
    mat.name='舰体 | '+title
    for f in mat.node_tree.animation_data.drivers:
        if 'inputs[1]' in f.data_path:f.driver.expression='('+f.driver.expression+')*'+str(gain)
    return mat
def groups(name):return [o for o in list(D.objects) if o.name.startswith('舰 · '+name) and o.type=='MESH']
def discard(name):
    md=set()
    for o in groups(name):
        md.add(o.data);D.objects.remove(o,do_unlink=True)
    for g in md:
        if not g.users:D.meshes.remove(g)

def remap_body():
    # A piecewise engineering map keeps both moving-light pivots where the
    # beam engine expects them. Preserve the concert's moving central hatch,
    # rig clearances, slide height, topology and parent matrices.
    T=[0,2.77,7.81,8.55,9.87,10.91,11.71,14.09,14.94,17.98,18.4]
    U=[0,2.77,6.77,7.51,8.63,9.33,10.02,14.09,14.94,16.72,17.02]
    for key in ('副舷 ·','主舷 ·','暗舱 ·','内环 ·','副灯桥 ·','光闸 · 三道'):
        group=groups(key);assert group,key
        for m in set(o.data for o in group):
            a=np.empty((len(m.vertices),3),dtype='f');m.vertices.foreach_get('co',a.ravel())
            r=np.hypot(a[:,0],a[:,1])
            d=np.interp(r,T,U)
            a[:,:2]*=(d/np.maximum(1e-6,r))[:,None]
            if key.startswith('副舷'):
                # A black lower apron rather than a reflective chrome drum.
                a[:,2]=21.93+(a[:,2]-21.93)*.835
                for i,m0 in enumerate(m.materials):
                    if m0==paint:m.materials[i]=seal
            if key.startswith('主舷'):
                for i,m0 in enumerate(m.materials):
                    if m0==dark:m.materials[i]=seal
                # Wide outer edge below LED must not protrude through the skirt.
                a[:,2]-=np.clip((r-15.4)/2.6,0,1)*.19
            m.vertices.foreach_set('co',a.ravel());m.update()

def reshape_led(hull):
    # Existing indexed geometry remains intact, including every UV seam,
    # custom layer, material slot and geometry-nodes modifier.
    found=0
    for o in hull.children:
        k=o.get('屏幕编号')
        if k not in (31,32):continue
        found+=1
        m=o.data;z0,z1,lo,hi=(24.91,26.325,RB,RW) if k==31 else (26.775,28.19,RW,RT)
        ys=[v.co.y for v in m.vertices];mx=max(ys);mn=min(ys)
        assert mx-mn>1.3
        for v in m.vertices:
            x,y,z=v.co
            w=(y-mn)/(mx-mn)
            angle=math.atan2(x,z)
            # Front is now a row of large planed trapezoids, six native
            # angular segments per panel. The UV cadence stays as authored.
            d=(angle%HH)-HH*.5
            r=(lo*(1-w)+w*hi)*cos(HH*.5)/cos(d)
            v.co=(r*sin(angle),z0*(1-w)+z1*w,r*cos(angle))
        for f in m.polygons:f.use_smooth=False
        m.update()
        o['校正说明']='32块斜面，原三套UV及节目调度保留'
    assert found==2

def build_profile(hull):
    a=Part()
    a.revolve([(1.62,21.92),(9.19,21.92),(10.06,23.496),(16.78,24.70),(16.98,24.91),(18.832,26.33),(18.831,26.776),(18.038,28.191),(17.948,28.51),(16.,28.64),(15.4,28.43),(2.08,28.43),(1.62,28.05),(1.62,21.92)], [black,black,black,dark,black,seal,black,paint,paint,dark,dark,paint,seal],192)
    roof(a)
    for r,z,s in ((RB,24.91,-1),(RT,28.19,1)):
        q=[(r-.29,-.023),(r+.027,-.023),(r+.09,.024),(r+.09,.087),(r+.065,.118),(r+.065,.329),(r+.038,.366),(r-.351,.366),(r-.52,.189),(r-.29,-.023)]
        mats=[seal,rim,nickel,paint,rim,steel,rim,dark,seal]
        if s<0:q.reverse();mats.reverse()
        a.revolve([(rr,z+s*h) for rr,h in q],mats,192)
        tire(a,r+.052,r+.088,*sorted([z+s*.139,z+s*.312]),trim)
        tire(a,r+.067,r+.109,*sorted([z+s*.321,z+s*.35]),steel)
    # Raised bright aluminium waist. A straight fold, no barrel curvature.
    a.revolve([(18.781,26.353),(19.06,26.298),(19.142,26.329),(19.161,26.373),(19.137,26.404),(19.137,26.699),(19.172,26.727),(19.157,26.764),(19.066,26.792),(18.786,26.759),(18.781,26.353)], [seal,steel,rim,paint,truss,rim,nickel,rim,seal,dark],192)
    for z in (26.372,26.718):tire(a,19.137,19.172,z,z+.018,nickel)
    mounting_shell(hull,a,'北京 · 外挑腰线与内收底沿')
    a=Part()
    walkway(a)
    for r,z,r2,z2 in [(RT,28.189,RW,26.754),(RW,26.345,RB,24.91)]:
        p=V((0,r,z));q=V((0,r2,z2));v=(q-p).normalized()
        normal=X.cross(v).normalized()
        if normal.y<0:normal=-normal
        a.bar(p-normal*.011,q-normal*.011,.142,.088,seal,.012)
        a.bar(p+normal*.036,q+normal*.036,.076,.041,steel,.007)
        a.bar(p+normal*.057,q+normal*.057,.034,.011,truss)
        for u in (.045,.935):
            c=p.lerp(q,u)+normal*.032
            a.bar(c-v*.078,c+v*.078,.142,.061,rim,.014)
            a.screw(c+normal*.034,normal,.026)
        for u in (.226,.762):
            a.screw(p.lerp(q,u)+normal*.064,normal,.015,steel)
    for r,z in ((RT,28.318),(RB,24.726)):
        a.box((0,r+.092,z),(.038,.022,.254),steel,.002)
    mounting_shell(hull,a,'北京 · 斜面分格与机房盖板',32)
    # Each diffused twin PAR assembly sits proud of its casting, tilted
    # slightly downwards. Only three positions per nominal screen section.
    a=Part()
    p=V((0,19.156,26.55));axis=V((0,1,-.148)).normalized()
    a.box(p,(.438,.095,.249),paint,.041)
    a.box(p+Y*.041,(.403,.132,.228),dark,.061)
    for s in signs:
        c=p+X*s*.094+Y*.091
        a.rod(c,c+axis*.061,.089,seal,20,.088)
        a.rod(c+axis*.06,c+axis*.075,.085,rim,20,.078)
        a.rod(c+axis*.075,c+axis*.084,.073,glass,20)
        a.rod(c+axis*.084,c+axis*.092,.059,beltsrc,16,.048)
        a.torus(c+axis*.083,axis,.065,.006,paint,20)
        a.screw(p+X*s*.211+Y*.05,Y,.013)
    mounting_shell(hull,a,'北京 · 腰部双眼灯',96)


def blade_set(iris):
    # Two horizontal luminous flanges sandwich an open ladder and black end
    # cap, not eight tapered petals. The side return has its own luminous
    # acrylic panel. The shape rises and bevels away at the outer end.
    a=Part()
    y0=2.305;y1=8.037
    def rise(y):return 18.77+.107*(y-y0)
    outline=[(-.432,2.33),(.432,2.33),(.537,2.485),(.718,7.636),(.708,7.923),(.641,8.006),(-.641,8.006),(-.708,7.923),(-.718,7.636),(-.537,2.485)]
    def layer(inset,z,h,m):
        def band(hh):
            points=[]
            for x,y in outline:
                x=x-math.copysign(inset*.081,x)
                y=y-math.copysign(inset*.142,y-5)
                z=max(0,y-7.626)*.873
                points.append((x,y,rise(y)+hh+z))
            return points
        # split each angled fascia so planes are clean in both Cycles and viewport
        loops=[a.loop(band(hh)) for hh in (z,z+h)]
        for k,ids in enumerate(loops):
            for i in range(4):
                face=[ids[i],ids[i+1],ids[8-i],ids[9-i]]
                if i==0:face=[ids[9],ids[0],ids[1],ids[2]]
                if i==1:face=[ids[8],ids[9],ids[2],ids[3]]
                if i==2:face=[ids[7],ids[8],ids[3],ids[4]]
                if i==3:face=[ids[6],ids[7],ids[4],ids[5]]
                a.face(face if k else face[::-1],m)
        a.between(loops[0],loops[1],m)
    layer(0,.006,.057,paint)
    layer(.277,-.009,.018,edge)
    layer(.865,-.019,.018,laminate)
    layer(1.343,-.029,.018,core)
    # Black side framing, lightly diffused side fill, two bolted angles.
    def half(y):return .537+.0351*(y-2.486)
    for s in signs:
        def A(y,h,d=0):return V((s*(half(y)+d),y,rise(y)+h))
        for h,w,d,m in ((.044,.087,.095,seal),(.112,.051,.078,edge),(.396,.048,.048,edge),(.486,.095,.102,dark)):
            a.bar(A(2.51,h),A(7.654,h),w,d,m,.011)
        a.bar(A(2.51,.247,-.048),A(7.651,.247,-.048),.045,.372,laminate,.009)
        for j in range(8):
            y=2.55+j*.721
            p=A(y,.009,.036);q=A(y,.529,.036)
            a.bar(p,q,.056,.051,dark,.008)
            for h in (.052,.484):a.screw(A(y,h,.062),X*s,.011,nickel)
            if j<7:
                a.rod(A(y,.486,-.102),A(y+.714,.052,-.102),.022,rim)
        # blade tips show a black end plug and an upward swept luminous facet
        a.bar(A(7.614,.039),A(7.99,.37,-.081),.081,.074,dark,.009)
        a.bar(A(7.663,.493),A(7.99,.521,-.081),.083,.054,dark,.009)
        a.bar(A(7.622,.141),A(7.936,.416,-.055),.065,.051,edge)
        a.box((s*.612,7.949,rise(7.949)+.457),(.119,.213,.231),paint,.023)
    for i in range(8):
        y=2.564+i*.721
        a.bar((-half(y),y,rise(y)+.468),(half(y),y,rise(y)+.468),.064,.08,rim,.013)
        a.bar((-half(y)+.018,y,rise(y)-.029),(half(y)-.018,y,rise(y)-.029),.011,.006,seal)
    a.box((0,8.014,rise(8.014)+.459),(1.224,.119,.229),seal,.019)
    for t in range(9):
        a.box((-.417+t*.104,8.071,rise(8.014)+.444),(.052,.014,.117),black,.005)
    # A second independently legible lip and recessed marker dots.
    for s in signs:
        a.bar((s*.51,2.622,rise(2.622)-.022),(s*.674,7.568,rise(7.568)-.022),.025,.021,rim)
        for j in range(12):
            y=2.746+j*.426
            p=V((s*(half(y)-.021),y,rise(y)-.02))
            a.rod(p,p-Z*.029,.024,seal,10)
            a.rod(p-Z*.029,p-Z*.034,.016,warm,10)
    for r in (3.16,5.15,7.10):
        t=.296
        a.box((0,r,20.094),(.986,.234,.109),dark,.011)
        for s in signs:
            z=rise(r)+.466
            a.rod((s*t,r,z),(s*t,r,20.062),.063,nickel,12)
            a.rod((s*t,r,z),(s*t,r,z+(20.054-z)*.63),.094,paint,12)
            a.box((s*t,r,20.021),(.161,.202,.085),steel,.011)
            a.box((s*t,r,z),(.251,.247,.074),rim,.008)
    mounting_shell(iris,a,'北京 · 八段切角灯箱与侧板',8,pi/8)

def calibrate():
    global current,parts,edge,core,laminate,beltsrc
    hull=D.objects['shipHull'];iris=D.objects['petals']
    if hull.get('已校正环体'):return
    parent=D.collections[CNAME]
    current=D.collections.new('11  /  E 北京 · 舷缘与舱底校正')
    parent.children.link(current)
    parts=[]
    edge=independent(trim,'折面边光',.32)
    laminate=independent(led,'折面导光板',.255)
    core=independent(led,'折面内板',.066)
    beltsrc=independent(emit,'腰梁灯列',.79)
    reshape_led(hull);remap_body()
    build_profile(hull);blade_set(iris)
    for name in ('双层环幕 ·','舷缘 · 节点','光闸 · 复合导光叶片'):
        discard(name)
    hull['已校正环体']='2024-07 北京站 · 斜面双层、环腰透镜、折面灯箱'
    hull['半径_舷顶']=RT;hull['半径_腰带']=19.172;hull['半径_下沿']=RB
    hull['半径_外主灯']=14.52;hull['半径_内主灯']=7.15
    print('BEIJING-SHIP',parts,flush=True)

if __name__=='__main__':calibrate()

