# -*- coding: utf-8 -*-
"""北京场主舰 · 外环近景结构。独立执行，保留 LED 面、灯控、原始层级和相机。
尺寸沿用多机位校正版外形。灯壳内部、紧固件、检修门根据舞台灯具的
结构补全，供预演和近景观察。无外部贴图与附加依赖。
"""
import bpy,math
from mathutils import Matrix, Vector
from math import pi,sin,cos,sqrt
from array import array

D=bpy.data
S=bpy.context.scene
TAU=2*pi
CNAME='11  /  F 外环 · 近景机械装配'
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
        me=D.meshes.new('外环 / '+title)
        me.from_pydata(self.verts,[],self.faces)
        for m in self.slots:me.materials.append(m)
        me.polygons.foreach_set('material_index',array('i',self.mat))
        me.polygons.foreach_set('use_smooth',array('b',self.sm))
        me.update()
        return me


    def panel(self,phi,R,L,h,w,z,b,m,sections=4):
        # Bent strip from an eight-corner extrusion. Each sector has true
        # end faces so the black insulating joints are visible at grazing angles.
        z0=z-h*.5;z1=z+h*.5;r0=R-w;r1=R
        b=min(b,w*.42,h*.42)
        rz=[(r0+b,z0),(r1-b,z0),(r1,z0+b),(r1,z1-b),(r1-b,z1),(r0+b,z1),(r0,z1-b),(r0,z0+b)]
        prev=None
        for i in range(sections+1):
            a=phi+L/R*(i/sections-.5)
            cur=self.loop((sin(a)*r,cos(a)*r,y) for r,y in rz)
            if prev is None:self.face(cur[::-1],m)
            else:self.between(prev,cur,m)
            prev=cur
        self.face(prev,m)
    def keeper(self,p,n,r,m=None,kind=0):
        n=V(n);t,b,n=axes(n);p=V(p)
        self.rod(p,p+n*r*.119,r,black,12)
        self.rod(p+n*r*.102,p+n*r*.306,r*.794,m or steel,12,r*.693)
        self.rod(p+n*r*.292,p+n*r*.343,r*.325,seal,6)
        if kind:
            self.box(p+n*r*.338,(r*.91,r*.141,r*.03),black,frame=(t,b,n))

H=D.objects['shipHull']
RT=18.22;RB=17.16;RW=19.02
CW=TAU/96
def mp(n):return D.materials['舰体 | '+n]
def kit(prefix):return [o for o in S.objects if prefix in o.name and o.type=='MESH']
def finish(n,rgb,metal,rough,fine):
    m=mp('铝镁板' if fine else '设备烤漆').copy()
    m.name='舷缘 | '+n
    color=tuple(((int(rgb[j:j+2],16)/255+.055)/1.055)**2.4 for j in (0,2,4))+(1.,)
    m.diffuse_color=color;m.metallic=metal;m.roughness=rough
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value=color
            n.inputs['Metallic'].default_value=metal
            n.inputs['Roughness'].default_value=rough
            n.inputs['Coat Weight'].default_value=.22
        if n.type=='MAP_RANGE':
            n.inputs[3].default_value=rough-.079
            n.inputs[4].default_value=rough+.081
        if n.type=='TEX_NOISE':n.inputs['Scale'].default_value=81 if fine else 229
        if n.type=='BUMP':
            n.inputs['Strength'].default_value=.155 if fine else .231
            n.inputs['Distance'].default_value=.00045 if fine else .00063
    return m
def optical(src,label,factor):
    m=src.copy();m.name='舷缘 | '+label
    for fc in m.node_tree.animation_data.drivers:
        if 'inputs[1]' in fc.data_path:
            fc.driver.expression='('+fc.driver.expression+')*'+str(factor)
    return m
def cover_glass():
    # Thin clear front window. One surface, no refractive caustics.
    # The actual reflector, small emitters and Fresnel steps sit behind it.
    m=D.materials.new('舷缘 | 多层减反射窗')
    m.use_nodes=True;m.diffuse_color=(.035,.09,.131,1.)
    t=m.node_tree;t.nodes.clear()
    def node(k,x,y):
        n=t.nodes.new(k);n.location=x,y;return n
    a=node('ShaderNodeBsdfTransparent',-346,120)
    a.inputs[0].default_value=(.949,.964,.989,1.)
    w=node('ShaderNodeLayerWeight',-632,280)
    w.inputs['Blend'].default_value=.328
    f=node('ShaderNodeMapRange',-346,384)
    t.links.new(w.outputs['Facing'],f.inputs[0])
    f.inputs[3].default_value=.083;f.inputs[4].default_value=.399
    g=node('ShaderNodeBsdfPrincipled',-343,-61)
    g.inputs['Base Color'].default_value=(.371,.529,.836,1.)
    g.inputs['Metallic'].default_value=.961;g.inputs['Roughness'].default_value=.11
    k=node('ShaderNodeMixShader',-31,235)
    t.links.new(f.outputs[0],k.inputs[0]);t.links.new(a.outputs[0],k.inputs[1]);t.links.new(g.outputs[0],k.inputs[2])
    o=node('ShaderNodeOutputMaterial',186,217)
    t.links.new(k.outputs[0],o.inputs[0])
    return m
def replace(parts,m,n,three=False):
    data=m.build(n)
    if three:data.transform(Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1))))
    old=set()
    for o in parts:
        old.add(o.data);o.data=data
    for k in old:
        if not k.users:D.meshes.remove(k)
    info.append((n,len(parts),len(data.polygons)))
def instance(m,name,n,offset=0):
    g=m.build(name)
    for i in range(n):
        ob=D.objects.new('舷缘 · '+name+' · %02d'%(i+1),g)
        deck.objects.link(ob);ob.parent=H
        ob.matrix_basis=Matrix.Rotation(-pi/2,4,'X')@Q(offset+i*TAU/n)
    info.append((name,n,len(g.polygons)))
def frame(t):
    return V((cos(t),-sin(t),0)),V((sin(t),cos(t),0)),Z

def dual_assembly():
    a=Part()
    c=V((0,19.156,26.55))
    f=V((0,1,-.148)).normalized();u=X;v=f.cross(u)
    # Broad backing plate, seals and a double-gang, die-cast metal heat sink.
    a.box(c+Y*.005,(.534,.059,.279),seal,.018)
    a.box(c+Y*.021,(.516,.054,.266),satin,.014)
    a.box(c+Y*.047,(.471,.042,.241),graphite,.011)
    a.box(c+Y*.071,(.397,.07,.218),coat,.026)
    for s in signs:
        for t in signs:
            a.keeper(c+V((s*.232,.048,t*.102)),Y,.015,satin,1)
        for i in range(6):
            a.box(c+V((s*.211,.085,-.081+.032*i)),(.038,.068,.016),graphite,.004)
        a.box(c+V((s*.197,.078,.11)),(.066,.037,.014),steel,.003)
    # Front yoke is tilted slightly down. Each lamp has its own barrel and
    # retaining ring. The light source sits in a cluster of seven small wells.
    for s in signs:
        ctr=c+X*(s*.1)+Y*.098
        def P(z,r=0,t=0):return ctr+f*z+u*(r*cos(t))+v*(r*sin(t))
        def turn(rz,ms,n=48):
            a.revolve(rz,ms,n,ctr,f)
        turn([(.089,-.015),(.096,-.005),(.096,.006),(.091,.011),(.091,.031),(.095,.035),(.095,.044),(.091,.047),(.091,.058),(.094,.061),(.094,.071),(.089,.076),(.089,.082),(.084,.087),(.072,.087),(.069,.084),(.069,.08),(.066,.079),(.066,.064)], [coat,coat,steel,graphite,seal,paint,steel,seal,coat,paint,satin,graphite,steel,graphite,seal,rim,nickel,seal])
        for k in range(3):
            h=.012+.006*k
            turn([(.091,h),(.093,h+.0015),(.092,h+.003),(.091,h+.004)],paint,32)
        for i in range(8):
            t=(i+.5)*TAU/8
            a.rod(P(.0868,.0786,t),P(.0875,.0786,t),.0039,black,8)
            a.rod(P(.0873,.0786,t),P(.0884,.0786,t),.0028,steel,6)
        turn([(.068,.063),(.064,.071),(.063,.071),(.062,.068),(.06,.068),(.059,.067),(.058,.066)], [glass,nickel,glass,halo,steel,glass])
        a.rod(P(.06),P(.0655),.0595,glass,32)
        for i in range(7):
            t=i*TAU/6
            origin=P(.066,.038 if i<6 else 0,t)
            # Compound cups and an inset luminous die. Alternating reflector
            # facets break highlights at grazing angles without a painted image.
            a.revolve([(.0189,-.0005),(.0184,.005),(.0172,.006),(.0158,.005),(.0133,.0038),(.0118,.0023),(.0101,.0016)],[satin,nickel,glass,halo,coref,nickel],16,origin,f)
            a.rod(origin+f*.0005,origin+f*.0022,.0106,hot if i==6 else lamp,16,.0098)
            a.rod(origin+f*.0022,origin+f*.0032,.0059,hot,12,.0054)
        # A low convex cover with real polished inner and outer surfaces.
        turn([(.068,.0788),(.059,.0812),(.041,.0843),(.022,.0862),(.002,.0868)],window)
        a.rod(P(.0867),P(.0869),.002,window,12)
    replace(kit('腰部双眼灯'),a,'双路灯头 · 调焦环、七眼反射器及防尘窗')

def waist():
    a=Part()
    # Separate aluminium panels sit within the rolled lip. Gaps and the
    # central stacked seam expose the black gasket underneath the cassette.
    R=19.161;L=R*CW
    a.panel(0,R,L-.014,.292,.033,26.55,.006,satin,8)
    for s in signs:
        a.panel(0,R+.007,L-.021,.014,.017,26.55+s*.126,.002,steel,8)
        a.panel(0,R+.004,L-.025,.009,.009,26.55+s*.11,.002,graphite,8)
    # Fit a slim plate over the join between every two cassettes.
    t=CW*.5;u,n,k=frame(t);c=n*(R+.004)+Z*26.55
    a.box(c,(.107,.025,.283),seal,.007,-t)
    a.box(c+n*.016,(.085,.018,.275),alum,.005,-t)
    a.box(c+n*.028,(.047,.011,.154),rim,.004,-t)
    for s in signs:
        a.keeper(c+n*.026+Z*(s*.1),n,.0145,steel,1)
        a.rod(c+u*.025+n*.026+Z*(s*.041),c+u*.025+n*.027+Z*(s*.041),.0052,black,8)
    # Intake side of the power supply. Real slats have an angled return.
    t=.415/R;u,n,k=frame(t);c=n*(R+.001)+Z*26.55
    a.box(c,(.267,.021,.192),seal,.006,-t)
    a.box(c+n*.01,(.245,.015,.166),alum,.005,-t)
    a.box(c+n*.018,(.218,.008,.131),black,.003,-t)
    for j in range(6):
        z=.054-.021*j
        p=c+n*.022+Z*z
        a.bar(p-u*.096,p+u*.096,.013,.006,paint)
        a.box(p+n*.009+Z*.002,(.191,.011,.004),steel,frame=(u,n,Z))
    for s in signs:
        for q in signs:a.keeper(c+u*.117*s+n*.011+Z*(q*.078),n,.009,steel,1)
    # Latched re-lamping hatch. Mounting, retaining and spring parts are built
    # as separate profiles so that detail still reads edge-on.
    t=-.414/R;u,n,k=frame(t);c=n*(R+.001)+Z*26.55
    a.box(c,(.264,.023,.199),seal,.006,-t)
    a.box(c+n*.011,(.249,.019,.181),alum,.006,-t)
    a.box(c+n*.022-u*.013,(.173,.013,.112),graphite,.004,-t)
    a.box(c+n*.028-u*.013,(.15,.012,.092),seal,.005,-t)
    for s in signs:
        a.box(c+n*.035+u*(s*.068-.013),( .02,.037,.069),steel,.005,-t)
        a.rod(c+n*.049+u*(s*.069-.014),c+n*.049+u*(s*.085-.014),.0115,nickel,12)
        a.box(c+u*.111+n*.02+Z*(s*.036),(.023,.016,.049),steel,.004,-t)
        a.rod(c+u*.11+n*.032+Z*(s*.033-.031),c+u*.11+n*.032+Z*(s*.033+.031),.012,rim,12)
        for q in signs:
            a.keeper(c+n*.021+u*(q*.104)+Z*s*.071,n,.011,satin,1)
    a.cable([c+n*v+u*w+Z*z for w,v,z in ((-.073,.05,0),(-.065,.072,-.012),(-.052,.079,-.016),(.029,.079,-.016),(.045,.072,-.012),(.054,.05,0))],.0088,nickel,10)
    a.rod(c+Z*.006+u*.084+n*.019,c+Z*.006+u*.084+n*.026,.0098,brass,12)
    # Rolled upper and lower connectors catch the light where the seam starts.
    for s in signs:
        z=26.551+s*.174
        a.panel(CW*.5,19.192,.154,.036,.028,z,.006,rim,2)
        for q in signs:
            t=CW*.5+q*.052/19.19;n=frame(t)[1]
            a.keeper(n*19.192+Z*z,n,.012,steel)
    instance(a,'腰梁 · 接片、通风百叶及带扣检修门',96)


def rims():
    old=kit('外挑腰线')[0].data
    for i,m in enumerate(old.materials):
        if m==mp('导光型材'):old.materials[i]=seal
    a=Part()
    for r,z,s in ((RB,24.91,-1),(RT,28.19,1)):
        # Rolled channel with twin shadow rebates. Continuous underlying strip
        # is now the black bed for a series of individually fitted diffusers.
        R=r+.109;L=R*CW
        a.panel(0,R,L-.011,.222,.042,z+s*.224,.009,graphite,6)
        a.panel(0,R+.005,L-.033,.176,.016,z+s*.222,.004,seal,6)
        for h in (-1,1):
            a.panel(0,R+.014,L-.021,.022,.031,z+s*.224+h*.094,.004,satin,6)
        for i in range(3):
            t=(i-1)*CW/3
            a.panel(t,R+.011,L/3-.021,.148,.011,z+s*.222,.002,edge,3)
            for k in signs:
                a.panel(t,R+.013,L/3-.027,.019,.007,z+s*.222+k*.054,.001,lightline,3)
        # A recessed bridge and inspection screw on every perimeter join.
        t=CW*.5;u,n,k=frame(t);p=n*(R+.008)+k*(z+s*.22)
        a.box(p,(.068,.024,.227),paint,.006,-t)
        for sign in signs:a.keeper(p+n*.013+k*.082*sign,n,.012,steel,1)
        # Cover the underside / upper return in short aluminium cappings.
        a.panel(0,r+.021,L-.019,.024,.33,z+s*.373,.006,alum,6)
        a.panel(0,r-.203,L-.024,.008,.022,z+s*.387,.002,dark,6)
        for j in (-2,-1,1,2):
            n=frame(j*CW/5)[1]
            a.keeper(n*(r-.053)+Z*(z+s*.384),Z*s,.0124,rim,1)
        for s0 in signs:
            n=frame(s0*.42*CW)[1]
            a.keeper(n*(r-.266)+Z*(z+s*.384),Z*s,.0134,nickel,1)
    instance(a,'上盖和底圈 · 弧形灯槽与防雨唇',96)

def dividers():
    a=Part()
    # The original LED itself and the upright underneath are untouched.
    # The new gasket, extruded U-channel and segmented lenses follow the
    # support clips of the V3 beam with an x-extent inside the existing seam.
    for r,y,r2,y2 in [(17.29,24.91,19.17,26.345),(19.14,26.754,18.347,28.189)]:
        p=V((0,r,y));q=V((0,r2,y2));length=(q-p).length
        d=(q-p).normalized();n=d.cross(X);fr=(X,n,d)
        def pos(x,h,t):return p.lerp(q,t)+x*X+h*n
        a.box(pos(0,-.017,.5),(.106,.067,length-.035),seal,.007,frame=fr)
        a.box(pos(0,.009,.5),(.098,.047,length-.042),alum,.006,frame=fr)
        for sign in signs:
            a.box(pos(.044*sign,.037,.5),(.013,.036,length-.044),steel,.002,frame=fr)
        for i in range(6):
            t=(.5+i)/6
            a.box(pos(0,.037,t),(.072,.021,length/6-.036),glass,.005,frame=fr)
            a.box(pos(0,.047,t),(.062,.011,length/6-.041),slit,.003,frame=fr)
            for j in range(5):
                tt=t+(j-2)*(.026-.005/length)
                a.box(pos(0,.053,tt),(.047,.0023,.011),linekern,.0006,frame=fr)
            if i:
                q0=pos(0,.031,i/6)
                a.box(q0,(.101,.052,.021),graphite,.004,frame=fr)
                for sign in signs:a.keeper(q0+n*.026+X*sign*.033,n,.007,nickel,1)
        for t in (.038,.951):
            for s in signs:
                v=pos(s*.047,-.014,t)
                a.box(v,(.032,.082,.051),rim,.005,frame=fr)
                a.keeper(v+.041*n,n,.011,steel)
    replace(kit('分隔 · '),a,'灯肋 · 双段折面压边及嵌灯',True)

def service():
    # Plane through the sloping sheet between spoke trusses. All lid returns
    # point downwards, away from maintenance and fixture clearances.
    a=Part()
    n=V((0,.1764,-1)).normalized();t=V((0,1,.1764)).normalized()
    def pt0(x,y,d=0):return V((x,y,23.19+(y-10.18)*.1764))+n*d
    fr=(-X,t,n)
    for s in signs:
        x=s*.946
        c=pt0(x,15.08,.007)
        a.box(c,(.704,1.477,.081),seal,.025,frame=fr)
        a.box(c+n*.041,(.654,1.416,.039),paint,.015,frame=fr)
        a.box(c+n*.059,(.524,1.212,.027),graphite,.01,frame=fr)
        for side in signs:
            for i in range(4):
                a.keeper(c+X*side*.292+t*(-.582+.388*i)+n*.061,n,.019,rim,1)
        if s>0:
            a.box(c+n*.069,(.42,.974,.021),black,.007,frame=fr)
            for j in range(14):
                z=-.43+j*.065
                a.box(c+n*.089+t*z,(.369,.035,.028),paint,.005,frame=fr)
                a.box(c+n*.101+t*(z-.012),(.356,.008,.009),rim,frame=fr)
        else:
            for j in signs:
                d=c+t*j*.337+n*.078
                a.box(d,(.228,.136,.029),black,.008,frame=fr)
                a.box(d+n*.018,(.188,.113,.027),rim,.006,frame=fr)
                a.box(d+n*.031,(.161,.076,.014),seal,.004,frame=fr)
                a.rod(d+n*.044-X*.076,d+n*.044+X*.076,.011,steel)
                b=c+t*j*.407+n*.069+s*X*.272
                a.box(b,(.131,.199,.041),paint,.014,frame=fr)
                a.rod(b-.11*t,b+.11*t,.035,steel,12)
        # Bonded stiffener and fasteners at radial seam. Three small retaining
        # cleats secure the cable race on the inboard hatch.
        for y in (10.83,12.08,13.892,16.318):
            maxx=.096*y-.09
            a.bar(pt0(s*.457,y,.014),pt0(s*maxx,y,.014),.053,.039,dark,.008)
            for x0 in (.516,maxx-.053):a.keeper(pt0(s*x0,y,.034),n,.014,steel,1)
        p=pt0(s*.768,12.928,.017)
        a.box(p,(.434,1.206,.081),seal,.017,frame=fr)
        for k in signs:
            a.rod(p+t*.519+X*k*.091+n*.059,p-t*.519+X*k*.091+n*.059,.017,paint)
        for k in (-1,0,1):
            g=p+t*k*.435+n*.074
            a.box(g,(.379,.074,.026),paint,.008,frame=fr)
            for side in signs:a.keeper(g+X*side*.161+n*.013,n,.017,rim)
    instance(a,'外盘 · 维护门、通风网与线槽',32)

def build():
    global info,deck,glass,seal,black,paint,dark,rim,steel,nickel,brass,graphite,satin,alum,coat
    global hot,lamp,halo,coref,window,edge,lightline,slit,linekern
    if D.collections.get(CNAME):return
    assert H.get('已校正环体') and len(kit('腰部双眼灯'))==96 and len(kit('分隔 · '))==32
    deck=D.collections.new(CNAME);D.collections['11  /  主舰 · 环形机库与降落舱'].children.link(deck)
    info=[]
    glass=mp('物镜深蓝镀膜');seal=mp('耐候密封垫');black=mp('遮光百叶')
    paint=mp('设备烤漆');dark=mp('石墨电泳钢');rim=mp('铝镁板')
    steel=mp('喷砂钢');nickel=mp('镍铬');brass=mp('锁片黄铜')
    graphite=finish('哑光压铸','343D4A',.46,.385,False)
    alum=finish('抛丸铝型材','737D87',.47,.331,True)
    coat=finish('高温烤漆','272F38',.39,.368,False)
    satin=finish('阳极氧化铝','929DA9',.556,.327,True)
    source=mp('腰梁灯列')
    hot=optical(source,'透镜光芯',1.93)
    lamp=optical(source,'小透镜',.85)
    halo=optical(source,'反光碗内环',.297)
    coref=optical(source,'反光碗侧壁',.545)
    window=cover_glass()
    edge=optical(mp('导光型材'),'边缘混光罩',.69)
    lightline=optical(mp('导光型材'),'边缘导光丝',.91)
    src=D.materials['肋灯 | 竖向折线']
    slit=optical(src,'立筋混光罩',.582)
    linekern=optical(src,'立筋光芯',.86)
    dual_assembly();waist();rims();dividers();service()
    deck['备注']='保留32片双层屏面及原有96个腰灯位置，灯罩与灯体依旧跟随原舷缘调度。'
    print('V4RIM',info,'unique',sum(i[2] for i in info),'instances',sum(i[1]*i[2] for i in info),flush=True)
if __name__=='__main__':build()

