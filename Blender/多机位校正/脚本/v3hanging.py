# -*- coding: utf-8 -*-
"""北京场精修 · 飞船悬挂网架、桁架灯吊具和下照沿口。
本脚本与已载入精修工程联动，不保存文件。遮挡处支撑依据预演几何补全。
灯具、支撑和吊装细部仅用于三维预演，不可作为现场吊装图。
"""
import bpy,math
from mathutils import Matrix, Vector
from math import pi,sin,cos,sqrt
from array import array

D=bpy.data
S=bpy.context.scene
TAU=2*pi
CNAME='25C  /  北京 · 主舰附属桁架与吊装'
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
        me=D.meshes.new('索桥 / '+title)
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
import numpy as np
H=D.objects['shipHull'];root=H.parent
K=H.scale.x;KY=H.scale.y
def height(y):return H.location.y+KY*y
def place(m,name,par,n=1,phi=0):
    data=m.build(name)
    for i in range(n):
        o=D.objects.new('承托 · '+name+(' · %02d'%(i+1) if n>1 else ''),data)
        group.objects.link(o);o.parent=par;o.rotation_euler.y=phi+i*TAU/n
    totals.append((name,len(data.polygons),n))

def move_rear():
    # The former 12.6 m rear line passed both through the secondary ring
    # and the lower trusses after rescaling. Move the entire bank together.
    for o in D.objects['stageGrid'].children:
        if o.type!='MESH':continue
        m=o.data
        a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel())
        x,y,z=a.T;mask=(np.abs(x)<19.35)&(y>18.7)&(z<-11.565)&(z>-13.56)
        # The two old mast caps lie directly beneath the enlarged radial
        # fixtures at azimuths 67.5/292.5 degrees. Ease the upper chord down
        # only in the rear corners; keep front lighting and fascia untouched.
        relief=np.clip((y-21.85)*.87,0.,1.)*np.clip((-z-6.13)*.4,0.,1.)
        relief*=((z>-11.56)&(np.abs(x)<19.55))
        if mask.any() or np.any(relief):
            y[:]-=.544*relief
            z[mask]-=7.34
            m.vertices.foreach_set('co',a.ravel());m.update()
def girder(m,p,q,w=.35,d=.35,step=1.14,r=.041,tint=None):
    p=V(p);q=V(q);a=(q-p).normalized()
    u=(Y if abs(a.y)<.8 else X).cross(a).normalized();v=a.cross(u)
    count=max(1,round((q-p).length/step))
    c=tint or dark
    def at(s,t,i):return p.lerp(q,i/count)+u*s*w*.5+v*t*d*.5
    for s in signs:
        for t in signs:m.rod(at(s,t,0),at(s,t,count),r,c)
        for i in range(count):
            j=1 if i%2 else -1
            m.rod(at(s,j,i),at(s,-j,i+1),r*.49,paint if i%2 else c,6)
            m.rod(at(j,s,i),at(-j,s,i+1),r*.48,c,6)
            if not i%2:
                m.rod(at(s,1,i),at(s,-1,i),r*.53,c,6)
                m.rod(at(1,s,i),at(-1,s,i),r*.53,c,6)
        m.rod(at(s,1,count),at(s,-1,count),r*.63,c,6)
        m.rod(at(1,s,count),at(-1,s,count),r*.63,c,6)
def supports():
    # Local stage, Y up. The back stays rise behind the relocated wall, then
    # return horizontally, with no posts above the near or lateral rim.
    m=Part();cap=height(29.473)+.762
    r=K*13.417
    for s in signs:
        x=s*12.72;z=-27.14;zz=-19.96
        girder(m,(x,20.1,zz),(x,20.1,z),.531,.47,1.11,.057)
        girder(m,(x,23.105,zz),(x,23.105,z),.59,.51,1.13,.054)
        girder(m,(x,19.78,z),(x,cap,z),.58,.534,1.16,.057,seal)
        # Slender rear tower concealed behind the picture plane.
        girder(m,(x,-.25,z),(x,19.78,z),.58,.534,1.23,.057,seal)
        m.box((x,.021,z),(.872,.119,.866),paint,.029)
        a=TAU/8
        q=V((s*r*sin(a),cap,H.location.z-r*cos(a)))
        girder(m,(x,cap,z),q,.493,.459,1.19,.051,seal)
        m.rod((x,cap-2.52,z),(x,cap-.13,z+3.379),.067,seal)
        for y in (20.11,23.106,cap):
            m.box((x,y,z),(.69,.23,.61),dark,.016)
        # Tie into the retained stage-grid and the main screen's back rail.
        for y in (20.11,23.105):
            m.box((x,y,zz),(.663,.241,.763),paint,.023)
            for k in signs:
                m.rod((x+k*.217,y,zz),(x+k*.217,y,zz+k*.77),.061,dark)
        m.bar((x,20.1,zz),(s*10.74,19.59,-18.41),.174,.208,paint,.014)
        # Join the shifted beam ends to the outer wing bridge.
        girder(m,(s*18.68,20.024,zz),(s*18.68,20.024,-10.365),.486,.44,1.22,.049)
        m.rod((s*18.68,23.112,zz),(s*18.68,20.08,-15.312),.089,seal)
    girder(m,(-12.72,cap,-27.14),(12.72,cap,-27.14),.35,.366,1.43,.042,seal)
    place(m,'后场回挑梁与背部承力架',root)
    m=Part()
    def q(r,a=0):return V((-sin(a)*K*r,cap,-cos(a)*K*r))
    # Beam loops above the 16 existing shackles. Use only short drop links.
    for rad in (5.264,13.417):
        p=q(rad);z=p.z
        girder(m,p,q(rad,pi/4),.292,.302,1.21,.034,seal)
        m.box(p,(.485,.221,.462),dark,.024)
        m.box(p-Y*.127,(.419,.103,.339),seal,.019)
        for u in signs:
            m.rod(p+X*u*.139-Y*.199,p+X*u*.139+Y*.16,.019,rim,8)
            m.screw(p+X*u*.139+Y*.16,Y,.039,steel)
        # Connect through the eye of the original upper shackle, whose
        # normal is radial in the ship's local modelling coordinates.
        ey=V((0,height(29.473),z))
        m.rod(ey-Z*.126,ey+Z*.126,.038,steel,12)
        for u in signs:
            m.rod(ey+Z*u*.102,ey+Y*.265+Z*u*.046,.027,paint,10)
            m.rod(ey+Y*.265+Z*u*.046,p-Y*.166+Z*u*.046,.022,steel,10)
            m.rod(ey+Y*.371+Z*u*.046,ey+Y*.454+Z*u*.046,.041,dark,10)
            m.screw(ey+Z*u*.127,Z*u,.038)
        m.bar(ey+Y*.252-Z*.075,ey+Y*.252+Z*.075,.088,.071,paint,.009)
    girder(m,q(5.264),q(13.417),.302,.302,1.151,.032,seal)
    m.rod(q(5.264),q(13.417,pi/4),.018,seal)
    # Attach above the hull centre and follow the inherited stage transform.
    dat=m.build('悬挂 · 低位八边桁架')
    for j in range(8):
        ob=D.objects.new('承托 · 低位八边桁架与叉销 · %02d'%(j+1),dat)
        group.objects.link(ob);ob.parent=root
        ob.location=(H.location.x,0,H.location.z);ob.rotation_euler.y=j*pi/4
    totals.append(('低位悬网',len(dat.polygons),8))

def light_support():
    # Existing twin strips are a shared mesh. Align to the bottom chord
    # instead of leaving the outboard half hanging horizontally in space.
    ob=next(o for o in S.objects if o.name.startswith('放射 · ') and o.type=='MESH')
    g=ob.data
    def truss(r):
        y=np.interp(r,[10.02,14.09,14.94,16.72],[11.71,14.09,14.94,17.98])
        return float(23.46+(y-11.83)*1.32/6.05-min(1,max(0,(y-15.4)/2.6))*.19-.196)
    for v in g.vertices:
        x,y,z=v.co
        if z<14.4:z=10.743+(z-10.61)*(13.64-10.743)/(13.64-10.61)
        else:z=15.083+(z-15.04)*(16.123-15.083)/(16.55-15.04)
        v.co=(x,y-23.566+truss(z)-.154,z)
    g.update()
    m=Part()
    for r in (10.848,11.706,12.614,13.534,15.167,15.99):
        h=truss(r)
        m.box((0,h-.073,r),(.635,.062,.077),dark,.01)
        for s in signs:
            x=.273*s
            m.box((x,h-.012,r),(.119,.135,.075),paint,.011)
            m.rod((x,h,r-.041),(x,h,r+.041),.054,rim,12)
            m.screw((x,h-.105,r),-Y,.019)
            m.box((.133*s,h-.114,r),(.146,.031,.093),dark,.005)
    for rstart,rend in ((10.76,13.592),(15.12,16.04)):
        m.cable([(.031+.018*sin(i*1.2),truss(r)-.067,r) for i in range(12) for r in [rstart+(rend-rstart)*i/11]],.011,seal)
    # Short stand-offs attach the tilted fin profile to its recessed ribs.
    for r1,h1,r2,h2,dr in ((17.16,24.91,19.02,26.345,.143),(19.02,26.754,18.22,28.189,.129)):
        for f in (.091,.5,.907):
            r=r1+f*(r2-r1);y=h1+f*(h2-h1)
            m.box((0,y,r+dr*.59),(.058,.049,dr*.856),paint,.008)
    place(m,'舷灯 · 分段托架与吊夹',H,32)


def limit_beams():
    # Each opening is served by three lights. The central eight keep all
    # original movement. Adjacent pairs pan only inside the opening, retaining
    # radial sweep and all cues. A single displacement proportional to length
    # keeps every beam straight through all seven profile rings and all keys.
    progress=np.array([0.,.018,.085,.264,.608,.838,1.],dtype='f')
    for bank in (3,4):
        ob=next(o for o in S.objects if o.name.startswith('光区 %02d  /'%bank))
        me=ob.data
        uv=me.uv_layers.get('UVMap')
        def direct(shape):
            a=np.empty((len(me.vertices),3),'f');shape.foreach_get('co',a.ravel())
            a=a.reshape(-1,7,14,3)
            for i,v in enumerate(a):
                source=v[0].mean(axis=0)
                angle=math.atan2(source[0],source[2]-H.location.z)
                rel=(angle+pi/8)%(pi/4)-pi/8
                if abs(rel)<.1:continue
                tangent=np.array([cos(angle),0,-sin(angle)],dtype='f')
                direction=-math.copysign(1,rel)
                swing=float((v[-1].mean(axis=0)-source)@tangent)*direction
                safe=2.94+.52*max(-3.22,min(15.75,swing))
                v[:]+=((safe-swing)*direction)*progress[:,None,None]*tangent
            shape.foreach_set('co',a.ravel())
        direct(me.vertices)
        for key in me.shape_keys.key_blocks:direct(key.data)
        if uv is not None:
            n=len(me.loops)
            data=np.empty((n,2),'f');uv.uv.foreach_get('vector',data.ravel())
            idx=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',idx)
            coords=np.empty((len(me.vertices),3),'f')
            me.vertices.foreach_get('co',coords.ravel())
            p=coords.reshape(-1,7,14,3)[:,0].mean(axis=1)
            angle=np.arctan2(p[:,0],p[:,2]-H.location.z)
            side=np.abs((angle+pi/8)%(pi/4)-pi/8)>.1
            data[side[idx//98],0]*=.83
            uv.uv.foreach_set('vector',data.ravel())
        me.update()

def hanging():
    global totals,group
    if D.collections.get(CNAME):return
    assert H.get('已校正环体') and D.objects.get('stageGrid')
    totals=[]
    group=D.collections.new(CNAME);S.collection.children.link(group)
    move_rear()
    supports()
    light_support()
    limit_beams()
    group['说明']='固定回转位置的灯具取向依据八处空间限制。吊装为预演模型。'
    print('HANGING',K,KY,totals,flush=True)
if __name__=='__main__':hanging()

