# -*- coding:utf-8 -*-
"""北京鸟巢 / 复核上舷、底边、外盘桁架与遮光面。
BV1kDcpecEDq P12 04:07 / 04:45  右高看台
BV14Ep2eoEbz P1 00:00 / 00:05  左内场
BV1xv83eCEbN 开场高位侧视；Showin 首演两环和收口，7 月 17 日舱底照片。
按透视比值估测。校正只作用于壳体，不移动主灯光轴、运动吊舱与开闭机构。
"""
import bpy, math
import numpy as np
from mathutils import Vector as V, Matrix
from math import pi,sin,cos,tau
from array import array

def shape_beijing():
    D=bpy.data; S=bpy.context.scene; O=D.objects
    H=O['shipHull']
    if 'V5_环幕外形' in H:return
    assert H.get('已校正环体')
    bpy.context.view_layer.update()
    # Hull local axes x, elevation, depth. Shell pieces use several local bases.
    # Move each linked mesh exactly once using its own coordinate system.
    WH=H.matrix_world.copy()
    inv=WH.inverted()
    dh=.548
    dr=1.042
    kz=H.scale.y;kr=H.scale.x
    def getmat(txt):return D.materials['舰体 | '+txt]
    truss=getmat('拉丝桁架');paint=getmat('设备烤漆')
    rim=getmat('铝镁板');steel=getmat('喷砂钢');seal=getmat('耐候密封垫')
    dark=getmat('石墨电泳钢');black=getmat('遮光百叶');alloy=getmat('镍铬')
    def coat(ref,name,col,metal,rough):
        m=ref.copy()
        m.name='外盘  /  '+name
        shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value=(*col,1)
        shader.inputs['Metallic'].default_value=metal
        shader.inputs['Coat Weight'].default_value=.018
        for node in m.node_tree.nodes:
            if node.type=='MAP_RANGE':
                node.inputs[3].default_value=rough-.038
                node.inputs[4].default_value=rough+.057
        m.diffuse_color=(*col,1)
        m.roughness=rough;m.metallic=metal
        return m
    flock=coat(seal,'半哑遮光板',(.0048,.0063,.0082),.085,.784)
    charcoal=coat(paint,'暗槽黑钢',(.013,.016,.022),.29,.545)
    topcoat=coat(rim,'上盖浅灰粉末涂层',(.175,.192,.227),.48,.407)
    milled=coat(rim,'外盘卷边铝型材',(.213,.243,.283),.62,.315)
    histories=[]; visited=set()
    def fit(o):
        name=o.name
        m=o.data
        if m in visited:return
        visited.add(m)
        if not(name.startswith(('舰 · 北京 · 外挑','舰 · 北京 · 斜面','舰 · 北京 · 腰部','舷缘 · 上盖','舷缘 · 腰梁','分隔 ·','承托 · 舷灯','舰 · 上环梁','承托 · 低位','承托 · 后场','舰 · 井道 ·','舰 · 升降井','舰 · 索具 ·')) or o.get('屏幕编号') in [31,32]):return
        assert not m.shape_keys
        pos=np.empty((len(m.vertices),3),np.float32); m.vertices.foreach_get('co',pos.ravel())
        B=np.array(inv@o.matrix_world)
        p=pos@B[:3,:3].T+B[:3,3]
        x,y,z=p.T
        r=np.hypot(x,z)
        # Fixed height interval across waist preserves every lens, rim and heat sink.
        dz=np.interp(y,[24.91,26.325,26.775,28.19],[0.,dh,dh,2*dh])
        delta=dr*np.clip((26.325-y)/1.415,0,1)*np.clip((r-15.55)/1.23,0,1)
        # Existing ring surfaces have 32 facets and 6 subsegments to each.
        if o.get('屏幕编号') in (31,32):
            a=np.arctan2(x,z)
            delta*=cos(pi/32)/np.cos((a%(pi/16))-pi/32)
            o['校正说明']='32组平面梯形模组。开口下沿半径及环幕高度已按北京 P12 高位修正。'
        if name.startswith('承托 · 舷灯'):
            delta*=y>24.79 # preserve underside assembly registration
        if name.startswith('舰 · 北京 · 外挑'):
            # Distinct shadow under the lip and a daylight silver top.
            m.materials.append(topcoat); slot=len(m.materials)-1
            for f in m.polygons:
                if f.center.z>=28.412 and f.normal.z>.37 and f.center.xy.length>2.2:
                    f.material_index=slot
        if name.startswith(('舰 · 井道','舰 · 升降井','舰 · 索具')):
            dz=2*dh*np.clip((y-26.22)/1.96,0,1)
        if name.startswith('承托 · 后场'):
            dz=2*dh*np.clip((y-24.4)/4.78,0,1)
            delta*=0
        if name.startswith(('舰 · 北京 · 腰部','舷缘 · 腰梁')):
            delta*=0
        p[:,1]+=dz
        p[:,[0,2]]*=(1.+delta/np.maximum(.00001,r))[:,None]
        out=(p-B[:3,3])@np.linalg.inv(B[:3,:3]).T
        assert np.all(np.isfinite(out))
        m.vertices.foreach_set('co',np.ascontiguousarray(out,dtype=np.float32).ravel());m.update()
        histories.append((name,int(m.users),round(float(dz.max()),4),round(float(delta.max()),4)))
    for o in list(H.children)+[o for o in S.objects if o.name.startswith(('承托 · 低位','承托 · 后场'))]:
        if o.type=='MESH':fit(o)
    assert len(histories)>=13
    # Underbelly photos show the lattice in silhouette between deep-black panels.
    # Blacken broad sheets only. Preserve yoke, maintenance covers and LED sockets.
    def first(txt):return next(o for o in H.children if o.name.startswith(txt))
    m=first('舰 · 主舷 ·').data
    m.materials.append(flock); ix=len(m.materials)-1
    for f in m.polygons:
        if f.area>1 and abs(f.normal.z)>.54:f.material_index=ix
    # Bare truss rails in the 32 apertures, including the transition below
    # the broader lower lip. Brackets at each joint and double return to rim.
    X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
    class Kit:
        def __init__(self):
            self.pts=[];self.faces=[];self.index=[];self.mats={};self.sm=[]
        def poly(self,a,m,s=False):
            self.faces.append(a);self.index.append(self.mats.setdefault(m,len(self.mats)));self.sm.append(s)
        def loop(self,points):
            i=len(self.pts); self.pts.extend(points)
            return list(range(i,len(self.pts)))
        def body(self,rows,m,smooth=False):
            prev=None
            for pts in rows:
                cur=self.loop(pts)
                if prev is None:self.poly(cur[::-1],m)
                else:
                    for i in range(len(cur)):self.poly((prev[i-1],prev[i],cur[i],cur[i-1]),m,smooth)
                prev=cur
            self.poly(prev,m)
        def rod(self,a,b,r,m,n=8):
            a,b=V(a),V(b);d=(b-a).normalized()
            t=d.cross(X if abs(d.x)<.7 else Y).normalized()*r
            u=d.cross(t)
            self.body([[p+t*cos(tau*i/n)+u*sin(tau*i/n) for i in range(n)] for p in [a,b]],m,n>6)
        def beam(self,a,b,width,depth,m,up=Z):
            a,b=V(a),V(b);d=(b-a).normalized();u=d.cross(up).normalized()
            w=u*width*.5; v=d.cross(u)*depth*.5
            self.body([[p+w+v,p-w+v,p-w-v,p+w-v] for p in (a,b)],m)
        def arc(self,r,z0,z1,t,a0,a1,m,n=8):
            self.body([[V((r0*sin(a),r0*cos(a),h)) for r0,h in ((r,z0),(r,z1),(r-t,z1),(r-t,z0))] for a in np.linspace(a0,a1,n+1)],m)
        def build(self,key,num):
            me=D.meshes.new(key)
            me.from_pydata(self.pts,[],self.faces)
            for m in self.mats:me.materials.append(m)
            me.polygons.foreach_set('material_index',array('i',self.index))
            me.polygons.foreach_set('use_smooth',array('b',self.sm))
            me.update()
            assert not me.validate(verbose=False)
            for i in range(num):
                o=O.new(key+'  /  %02d'%(i+1),me);graph.objects.link(o)
                o.parent=H
                o.matrix_basis=Matrix.Rotation(-pi/2,4,'X')@Matrix.Rotation(tau*i/num,4,'Z')
            print('RIM ·',key,len(self.pts),len(self.faces),num,flush=True)
    graph=D.collections.new('11  /  G 北京 · 环幕底缘与槽口桁架')
    D.collections['11  /  主舰 · 环形机库与降落舱'].children.link(graph)
    k=Kit()
    # Build the outer box return one sector at a time. The rim is still cut
    # into radial slots so it silhouettes rather than filling the whole face.
    a=pi/32
    outer=17.905
    def polar(r,h,ang):return V((sin(ang)*r,cos(ang)*r,h))
    for j in range(2):
        a0,a1=[-a+.0016,-.014,.014,a-.0016][2*j:2*j+2]
        def seat(h):
            return [polar(r,z+h,t) for r,z,t in [(16.48,24.309,a1),(16.48,24.309,a0),(outer,24.542,a0),(outer,24.542,a1)]]
        k.body([seat(.087),seat(0)],flock)
        mid=(a0+a1)*.5
        for t in [a0+.008,a1-.008]:
            k.beam(polar(16.51,24.31,t),polar(outer,24.541,t),.037,.045,charcoal)
        k.arc(17.88,24.498,24.617,.057,a0,a1,charcoal)
        for t in [a0+.007,mid,a1-.007]:
            p=polar(17.811,24.499,t)
            k.rod(p,p-.034*Z,.043,paint)
            k.rod(p-.034*Z,p-.059*Z,.026,steel,6)
    # Light baffles use dark faces and sharp light-catching aluminum edges.
    # Each spoke has a free central path for the existing segmented light strip.
    def level(y):return 23.19+.1764*(y-10.18)
    for s in (-1,1):
        def edge(y,h=0,x=.423):return V((s*x,y,level(y)+h))
        k.rod(edge(10.34,-.017),edge(17.84,-.017),.041,milled,10)
        k.rod(edge(10.34,.236,.414),edge(17.84,.236,.414),.037,steel)
        k.rod(edge(10.34,-.055,.492),edge(17.84,-.055,.492),.014,charcoal)
        def lower(i):return edge(10.34+(17.84-10.34)*i/17,-.014)
        def upper(i):return edge(10.34+(17.84-10.34)*i/17,.229,.414)
        for i in range(17):
            k.rod(lower(i),upper(i+1),.024,steel,7)
            k.rod(upper(i),lower(i+1),.022,truss,7)
            if i in [0,4,8,12,16]:
                k.rod(lower(i),upper(i),.039,charcoal,8)
                k.rod(lower(i)-.045*Z,lower(i)+.033*Z,.045,steel,6)
        k.rod(lower(17),upper(17),.036,charcoal)
        k.rod(lower(17),polar(18.1,24.619,s*.028),.055,steel)
        k.rod(lower(0),polar(9.98,22.973,s*.036),.044,steel)
        # Top and bottom rolled flashes meet at the newly bevelled V seam.
        p=polar(18.269,24.758,s*.0047); q=polar(19.094,26.317+dh,s*.0047)
        r=polar(18.284,28.338+2*dh,s*.0047);u=polar(19.094,26.78+dh,s*.0047)
        k.beam(p,q,.048,.118,charcoal);k.beam(r,u,.048,.118,charcoal)
    k.beam((-.488,17.75,24.466),(.488,17.75,24.466),.086,.079,steel)
    k.beam((-.45,17.752,24.548),(.45,17.752,24.548),.281,.122,charcoal)
    for y in [10.355,16.784,17.215,17.703]:
        p=V((0,y,level(y)+.006))
        k.rod(p-X*.417,p+X*.417,.027,truss)
    for y in [16.753,17.193]:
        k.rod(edge(y,-.014),edge(y+.404,-.014,-.423),.022,steel)
        k.rod(edge(y,-.014,-.423),edge(y+.404,-.014),.022,steel)
    k.build('外盘 · 辐槽交叉桁架与收边',32)
    # Roof crown has an exposed daylight perimeter visible from upper stands.
    # Keep the lifting yokes free at 5.264 m and 13.417 m.
    k=Kit()
    for r,h in ((17.96,28.59),(17.66,28.636)):
        z=h+dh*2
        k.arc(r,z-.038,z+.03,.084,-a+.00024,a-.00024,topcoat)
        for t in [-a+.006,0,a-.006]:
            q=polar(r-.04,z+.028,t)
            k.rod(q,q+.031*Z,.025,steel,6)
    for j in range(8):
        t0=-a+.001+j*.25*a;t1=t0+.25*a-.0014
        def slope(h):
            return [polar(r,z+dh*2+h,t) for r,z,t in [(17.386,28.611,t1),(17.386,28.611,t0),(17.949,28.56,t0),(17.949,28.56,t1)]]
        k.body([slope(.036),slope(.0)],topcoat)
    k.build('上盖 · 分段卷边与暗缝',32)
    # Under-edge black return and double rim frame reveal the inside opening.
    # All details stay outside the animated blade envelope.
    k=Kit()
    for r,z,d in [(10.11,22.957,.14),(9.45,21.48,.09)]:
        ang=tau/32
        k.arc(r,z-.02,z+.028,d,-a+.0005,a-.0005,steel)
        k.arc(r-.006,z+.026,z+.063,d,-a+.0005,a-.0005,charcoal)
        for j in range(3):
            p=polar(r-d*.45,z-.013,(j-1)*.069)
            k.rod(p,p-Z*.034,.021,steel,6)
    for j in range(2):
        l=-a+j*a
        def T(t,h):
            return polar(9.486+.479*h,21.475+1.479*h,t)
        k.rod(T(l,0),T(l,1),.028,charcoal)
        k.rod(T(l,.019),T(l+a,.941),.021,charcoal)
        k.rod(T(l,.941),T(l+a,.019),.019,charcoal)
    k.build('副盘 · 双折回边与内侧交叉撑',32)
    # Register retained camera close-ups and their reflected strips to the waist.
    for o in S.objects:
        if (o.type=='CAMERA' and o.name.split()[0] in {'M01','M02','M11','B08'}) or (o.type=='LIGHT' and o.name.startswith('舷边  /')):
            o.location.z+=dh*kz
        if o.type=='CAMERA' and o.name.startswith('B10  /'):
            o.rotation_euler.x+=.051
            o.data.lens*=.964
    H['V5_环幕外形']='2024 北京｜右侧高位与左内场透视校准，尺寸为预演估值'
    H['半径_下沿']=17.16+dr
    H['V5_环幕高度估计']=(28.19+dh*2-24.91)*kz
    H['V5_下环外径估计']=(17.16+dr+.109)*2*kr
    H['V5_腰线标高估计']=(26.55+dh)*kz+H.location.y
    H['V5_折面倾角估计']=math.degrees(math.atan((19.02-17.16-dr)/(1.415+dh)))
    print('HULL PROFILE',histories,'newHeight',H['V5_环幕高度估计'],'newDiameter',H['V5_下环外径估计'],flush=True)
    bpy.context.view_layer.update()
shape_beijing()
