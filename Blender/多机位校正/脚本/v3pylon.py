# -*- coding: utf-8 -*-
"""北京鸟巢返场侧塔 · 屏间双列灯墙和屏顶灯桥。
观众拍摄素材 BV1Fab6eLEbE、BV1aw4m1Y7M1 的公开预览图用于形态判断。
模型按原始 Y 向上坐标建造，单位米。不会覆盖中控设置或修改既有灯具。
"""
import bpy,math
from mathutils import Matrix, Vector
from math import pi,sin,cos,sqrt
from array import array

D=bpy.data
S=bpy.context.scene
TAU=2*pi
CNAME='25B  /  北京 · 屏间灯墙与上层灯桥'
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
        me=D.meshes.new('侧塔 / '+title)
        me.from_pydata(self.verts,[],self.faces)
        for m in self.slots:me.materials.append(m)
        me.polygons.foreach_set('material_index',array('i',self.mat))
        me.polygons.foreach_set('use_smooth',array('b',self.sm))
        me.update()
        return me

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
    mat.name='侧塔 | '+title
    for f in mat.node_tree.animation_data.drivers:
        if 'inputs[1]' in f.data_path:f.driver.expression='('+f.driver.expression+')*'+str(gain)
    return mat

K=4.476
X0=44.8
def instances(pa,name,pts,col):
    g=pa.build(name);amount=0
    for j,p in enumerate(pts):
        for side in signs:
            parent=sides[side]
            ob=D.objects.new(('东' if side>0 else '西')+' · '+name+' · %02d'%(j+1),g)
            col.objects.link(ob);ob.parent=parent;ob.location=p
            amount+=1
    results.append((name,len(g.polygons),amount))
def footings():
    a=Part()
    # Six uprights on lattice chords. Profile sizes and insets are deliberately
    # nonuniform to leave a readable dark void behind the double vertical slots.
    for s in signs:
        for z in (2.32,3.23):
            x=s*2.657
            a.rod((x,.025,z),(x,21.168,z),.071,dark,12)
            a.box((x,.088,z),(.351,.169,.229),rim,.021)
            for t in signs:a.screw((x+t*.123,.17,z),Y,.024)
            for j in range(5):
                y=.294+K*j
                a.rod((x,y-.121,z),(x,y+.132,z),.094,paint,10)
                a.box((x,y,z+.083),(.137,.19,.054),steel,.009)
                for t in signs:a.screw((x,y+t*.049,z+.11),Z,.019)
        for z in (2.38,3.18):
            a.rod((s*1.832,.147,z),(s*1.832,21.129,z),.05,paint,10)
        a.bar((s*2.373,.068,3.189),(s*2.373,21.14,3.189),.073,.069,seal,.008)
        for j in range(18):
            y=.238+j*1.152
            for z in (2.338,3.211):
                a.rod((s*2.658,y,z),(s*1.82,y+1.152,z),.031,dark)
                a.rod((s*1.821,y,z),(s*2.65,y+1.152,z),.028,paint)
                a.rod((s*1.813,y,z),(s*2.65,y,z),.034,paint)
            a.rod((s*2.657,y,2.352),(s*2.657,y+1.152,3.195),.034,steel)
            a.rod((s*2.657,y,3.196),(s*2.657,y+1.152,2.344),.028,paint)
            a.rod((s*2.657,y,2.342),(s*2.657,y,3.195),.035,rim)
    for y in (.21,18.217,20.972):
        for z in (2.319,3.218):
            a.box((0,y,z),(5.436,.154,.153),dark,.019)
            for x in (-2.632,-1.79,-.719,.719,1.79,2.632):
                a.box((x,y,z+.073),(.246,.183,.048),paint,.008)
                for d in signs:a.screw((x+d*.073,y,z+.097),Z,.019)
    # Ladder and uninterrupted fall arrest guide run behind the outer lattice.
    for s in signs:
        x=2.224+.246*s
        a.box((x,10.586,2.647),(.057,20.978,.071),rim,.008)
    for j in range(71):
        y=.25+j*.292
        a.rod((1.974,y,2.647),(2.477,y,2.647),.022,steel,8)
        if j%4==0:
            for s in signs:
                x=2.224+s*.246
                a.bar((x,y,2.31),(x,y,2.652),.066,.058,dark,.008)
                a.screw((x,y,2.685),Z,.022)
    a.rod((1.887,.23,2.67),(1.887,20.986,2.67),.011,nickel)
    for j in range(7):
        x=-2.521+j*.066
        a.rod((x,.214,2.495),(x,21.151,2.495),.029 if j<4 else .019,seal,8)
    for y in (.34,2,4,6,8,10,12,14,16,18,20):
        a.box((-2.32,y,2.493),(.547,.051,.095),paint,.009)
    instances(a,'承重格柱 · 检修梯和电缆立管',[(X0,0,0)],structure)
def bay():
    a=Part()
    # Open floor panels bounded by box-section girders.
    for z in (2.331,3.179):
        for y in (-.198,.194):a.rod((-2.683,y,z),(2.683,y,z),.046,rim,10)
        for j in range(12):
            x=-2.66+j*.443
            a.rod((x,-.19,z),(x+.443,.191,z),.023,paint)
            a.rod((x,.19,z),(x+.443,-.19,z),.021,steel)
    for i in range(11):
        a.box((0,.237,2.341+i*.083),(5.27,.036,.042),dark)
    for i in range(6):
        x=-2.594+i*1.033
        a.rod((x,.187,2.335),(x,.187,3.181),.044,rim)
        a.rod((x,-.187,2.335),(x,-.187,3.18),.036,dark)
    for s in signs:
        a.rod((s*1.788,.231,2.323),(-s*1.788,K-.185,2.323),.039,paint)
        a.rod((s*1.815,.24,2.346),(s*1.803,K-.189,3.201),.031,dark)
        a.box((s*.891,K*.5,2.366),(.068,K-.345,.113),seal,.011)
        # Recessed cable chain; a graphite screen closes only the central bay.
        a.box((s*.677,K*.5,2.359),(1.263,K-.522,.032),black,.011)
        for i in range(6):
            a.box((s*.683,.424+.698*i,2.394),(1.31,.043,.063),seal)
            a.box((s*1.32,.433+.698*i,2.411),(.114,.11,.074),paint,.011)
        for j in range(2):
            a.cable([(s*1.74,.212,2.63+j*.109),(s*1.64,.41,2.637+j*.117),(s*1.58,.821,2.54+j*.128),(s*1.609,K-.74,2.713+j*.044),(s*1.725,K-.439,2.788+j*.038),(s*2.05,K-.211,2.807+j*.039)],.024 if j==0 else .018,seal)
    instances(a,'通透横桥 · 格栅地板和斜撑',[(X0,.29+K*i,0) for i in range(4)],structure)
def strip():
    a=Part()
    for s in signs:
        x=s*1.66
        a.box((x,K*.5,3.226),(.26,K-.58,.195),dark,.031)
        for d in signs:
            a.box((x+d*.115,K*.5,3.355),(.043,K-.638,.151),paint,.008)
            a.box((x+d*.135,K*.5,3.431),(.031,K-.639,.021),rim,.003)
        for j in range(4):
            y=.764+j*.979
            a.box((x,y,3.383),(.202,.964,.088),seal,.018)
            a.box((x,y,3.418),(.169,.893,.059),glass,.012)
            for k in range(14):
                a.box((x,y-.414+k*.06371,3.46),(.126,.058,.029),slot,.004)
            for t in signs:
                a.screw((x+t*.078,y-.461,3.426),Z,.012)
                a.screw((x+t*.078,y+.461,3.426),Z,.012)
            a.box((x,y,3.077),(.331,.088,.145),rim,.013)
            a.bar((x,y,3.056),(x+.239*s,y,2.99),.067,.061,dark,.007)
    instances(a,'立面 · 双道像素灯匣',[(X0,.29+K*i,0) for i in range(4)],fixtures)
def spotlight(big):
    a=Part();src=top if big else row
    k=1 if big else .728
    def p(x,y,z):return V((x*k,y*k,z*k))
    # Lens is at object origin; clamp and electrical block face backstage.
    steps=[(.148,-.638),(.188,-.61),(.234,-.548),(.237,-.392),(.217,-.356),(.217,-.21),(.239,-.182),(.236,-.131),(.222,-.109),(.222,-.056),(.212,-.032),(.178,-.032),(.167,-.089)]
    a.revolve([(k*r,k*z) for r,z in steps],[dark,paint,seal,dark,paint,dark,paint,rim,seal,paint,steel,dark],28)
    a.rod(p(0,0,-.646),p(0,0,-.636),k*.159,black,20)
    for j in range(6):
        z=-.571+j*.034
        a.rod(p(0,0,z),p(0,0,z+.016),k*(.239+.004*sin(j*.5)),dark,24)
    a.rod(p(0,0,-.088),p(0,0,-.074),.166*k,glass,24)
    a.torus(p(0,0,-.042),Z,.159*k,.011*k,glass,28,6)
    if big:
        a.revolve([(r*k,z*k) for r,z in ((.147,-.072),(.136,-.035),(.112,-.017),(.052,-.005),(.011,-.002))],[glass,src,src,src],24)
        a.rod(p(0,0,-.005),p(0,0,0),.015*k,src,18)
        a.torus(p(0,0,-.019),Z,.112*k,.006*k,steel,28,5)
    else:
        for j in range(7):
            x=.096*sin(TAU*j/6) if j else 0;y=.096*cos(TAU*j/6) if j else 0
            a.rod(p(x,y,-.076),p(x,y,-.037),.045*k,steel,12)
            a.rod(p(x,y,-.036),p(x,y,-.021),.039*k,src,12,.032*k)
    for j in range(6):
        a.screw(p(.194*sin(j*pi/3),.194*cos(j*pi/3),-.031),Z,.011*k)
    for s in signs:
        a.rod(p(s*.19,0,-.33),p(s*.327,0,-.33),.112*k,seal,16)
        a.rod(p(s*.327,0,-.33),p(s*.342,0,-.33),.088*k,rim,16)
        a.screw(p(s*.342,0,-.33),s*X,.042*k)
        a.box(p(s*.287,-.171,-.33),(.079*k,.512*k,.216*k),dark,.036*k)
        a.box(p(s*.29,-.206,-.209),(.058*k,.221*k,.026*k),paint,.007*k)
        a.box(p(s*.19,-.444,-.539),(.093*k,.084*k,.479*k),seal,.013*k)
        a.rod(p(s*.191,-.441,-.806),p(s*.191,-.441,-.684),.063*k,steel)
    a.box(p(0,-.414,-.33),(.651*k,.106*k,.227*k),paint,.024*k)
    a.rod(p(0,-.447,-.33),p(0,-.536,-.33),.128*k,rim,14)
    a.box(p(0,-.574,-.352),(.586*k,.121*k,.382*k),dark,.021*k)
    for j in range(7):a.box(p(-.134+.043*j,-.57,-.158),(.027*k,.059*k,.012*k),black)
    a.cable([p(*q) for q in [(0,-.573,-.535),(.08,-.635,-.659),(.19,-.668,-.776),(.319,-.562,-.843),(.311,-.314,-.816),(.252,-.19,-.696),(.142,-.089,-.568)]],.017*k,seal)
    return a


def bridge():
    a=Part()
    for z in (2.312,3.045):
        for y in (22.71,22.991):
            a.rod((-.729,y,z),(.729,y,z),.046,rim,10)
        for j in range(4):
            x=-.723+.362*j
            a.rod((x,22.715,z),(x+.362,22.993,z),.021,paint)
            a.rod((x,22.993,z),(x+.362,22.719,z),.021,dark)
        a.rod((-.709,22.99,z),(-.709,24.154,z),.033,rim,8)
        for y in (23.536,24.13):a.rod((-.728,y,z),(.728,y,z),.026,steel,8)
        a.box((-.709,23.024,z),(.142,.134,.11),paint,.013)
        a.screw((-.709,23.026,z+.057),Z,.018)
    for j in range(8):a.box((0,23.032,2.314+j*.103),(1.452,.039,.069),seal)
    a.box((0,22.675,2.36),(1.443,.049,.123),dark)
    for x in (-.689,0,.689):
        a.rod((x,22.721,2.306),(x,22.721,3.038),.037,dark)
        a.rod((x,22.98,2.31),(x,22.98,3.03),.037,steel)
    for t in signs:
        a.cable([(-.728,22.71,2.627+t*.074),(-.381,22.688,2.628+t*.074),(-.22,22.666,2.629+t*.074),(.22,22.666,2.622+t*.074),(.48,22.69,2.626+t*.074),(.728,22.71,2.627+t*.074)],.022,seal)
    instances(a,'上层栈道 · 扶手、索道及桁架',[(42.50+i*1.45,0,0) for i in range(15)],structure)
    a=Part()
    for x in (42.23,47.411):
        for z in (2.342,3.092):
            a.box((x,21.813,z),(.171,1.776,.162),dark,.02)
            for y in (21.113,22.665):
                a.box((x,y,z),(.334,.137,.288),paint,.011)
                for d in signs:a.screw((x+d*.109,y,z+.152),Z,.029)
        a.rod((x,21.223,2.349),(x,22.515,3.078),.054,rim)
        a.rod((x,22.515,2.349),(x,21.223,3.078),.053,rim)
    for z in (2.354,3.087):
        a.rod((42.24,21.055,z),(44.82,22.726,z),.057,paint)
        a.rod((44.82,22.726,z),(47.411,21.055,z),.055,paint)
    # Truss is suspended by its rear connection points, clear of the LED face.
    for x in (49.71,54.128,58.416,62.813):
        a.rod((x,22.83,2.304),(x,22.83,1.412),.068,dark)
        a.rod((x,22.812,2.324),(x,22.578,1.416),.043,rim)
        a.box((x,22.651,1.403),(.32,.482,.14),paint,.018)
    instances(a,'顶桥 · 门架和背部支点',[(0,0,0)],structure)

def assemble():
    global slot,row,top,sides,structure,fixtures,results
    if D.collections.get(CNAME):return
    deck=D.collections.new(CNAME);S.collection.children.link(deck)
    structure=D.collections.new('25B  /  支撑、爬梯与栈道')
    fixtures=D.collections.new('25B  /  灯箱、横桥与吊排')
    for c in (structure,fixtures):deck.children.link(c)
    sides={};results=[]
    for side in signs:
        o=D.objects.new(('东' if side>0 else '西')+' · 屏间灯墙控制',None)
        deck.objects.link(o);o.parent=D.objects['lighting'].parent;o.scale.x=side
        o.empty_display_size=.05;o.hide_select=True;sides[side]=o
    slot=independent(led,'纵灯条',2.7)
    row=independent(warm,'横桥透镜',3.6)
    top=independent(emit,'顶排透镜',1.42)
    footings();bay();strip();bridge()
    instances(spotlight(True),'顶桥 · 变焦光束灯',[(42.50+1.45*i,23.25,3.57) for i in range(15)],fixtures)
    instances(spotlight(False),'横桥 · 七眼染色灯',[(X0+.718*j,.661+K*i,3.55) for i in range(5) for j in range(-3,4)],fixtures)
    print('BEIJING-PYLON',results,flush=True)
if __name__=='__main__':assemble()

