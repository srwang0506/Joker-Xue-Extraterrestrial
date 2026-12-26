"""天外来物 V4 · 走台面层与快挂裙布。对打开的多机位校正版独立执行。
仅重铺原有板面的饰面、补充台边细部。原台架、液压机构、灯槽及灯控保留。
接缝按原板块测量。撑布、紧固与检修件为舞美预演估算。
"""
import bpy, bmesh, math, random
from math import sin,cos,pi,tau
from mathutils import Vector as V
D=bpy.data
stage=D.objects['stageDeck']
name='39  /  走台 · 铺板、止滑条与快挂裙布'
assert not D.collections.get(name),'已装配台口结构'
def coll(n,parent):
    c=D.collections.new(n);parent.children.link(c);return c
base=coll(name,bpy.context.scene.collection)
edging=coll('39  /  台沿 · 挤压型材和护边',base)
fabric=coll('39  /  围合 · 黑绒和搭接扣带',base)
hardware=coll('39  /  压板 · 连接和检修',base)
rng=random.Random(71424)
def mat(n,h,m,r):
    a=D.materials.new('39  /  '+n)
    a.use_nodes=True
    a.diffuse_color=tuple(((((h>>b)&255)/255+.055)/1.055)**2.4 for b in (16,8,0))+(1.,)
    a.metallic=m;a.roughness=r
    t=a.node_tree
    p=next(i for i in t.nodes if i.type=='BSDF_PRINCIPLED')
    for k,v in [('Base Color',a.diffuse_color),('Roughness',r),('Metallic',m)]:p.inputs[k].default_value=v
    return a,t,p
def node(t,typ,x,y,cap=''):
    n=t.nodes.new('ShaderNode'+typ);n.location=(x,y);n.label=cap
    return n
def noise(t,x,y,c,uv,scale,d=2.2):
    n=node(t,'TexNoise',x,y,c);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=d
    t.links.new(uv,n.inputs['Vector']);return n.outputs['Fac']
def ramp(t,x,y,cap,src,spec):
    n=node(t,'ValToRGB',x,y,cap)
    cr=n.color_ramp;cr.interpolation='EASE'
    for j,(p,c) in enumerate(spec):
        e=cr.elements[j] if j<2 else cr.elements.new(p);e.position=p;e.color=(c,c,c,1.)
    t.links.new(src,n.inputs[0]);return n.outputs[0]
def bump(t,x,y,h,strength,distance,normal=None):
    n=node(t,'Bump',x,y)
    n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=distance
    t.links.new(h,n.inputs['Height'])
    if normal:t.links.new(normal,n.inputs['Normal'])
    return n.outputs['Normal']
def finish(n,h,m,r,scale=None,depth=0,sheen=0):
    a,t,p=mat(n,h,m,r)
    if scale:
        tex=node(t,'TexCoord',-960,120)
        s=noise(t,-720,140,n,tex.outputs['Object'],scale)
        t.links.new(bump(t,-400,130,s,.34,depth),p.inputs['Normal'])
    if sheen:
        p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Sheen Roughness'].default_value=.69
        p.inputs['Sheen Tint'].default_value=(.27,.293,.326,1)
    return a
ash=finish('边条 · 阳极氧化铝',0x575f69,.81,.347,187,.00016)
inox=finish('折铆 · 发黑钢',0x343c46,.76,.29,210,.00019)
silver=finish('锁舌 · 亚光镍',0x939997,.855,.276)
shadow=finish('凹位 · 黑胶垫',0x090c10,.01,.72)
rubber=finish('防滑 · 烧结砂粒',0x14181c,.073,.65,383,.00172)
twil=finish('包缝 · 棉织带',0x151820,.026,.694,311,.00063,.094)
drape=finish('阻燃 · 炭黑绒',0x12161d,.017,.844,243,.00131,.14)
casing=finish('槽盖 · 密封漆',0x242934,.46,.418,156,.00032)
stripe=finish('标边 · 尼龙纤维色条',0x91999a,.029,.64,303,.00066)
def flooring():
    # True distance to the four edges in metres is interpolated on every cap.
    # This respects all old cut boards at intersections and narrow perimeter infill.
    a,t,p=mat('防水覆膜 · 边缘压痕与辊纹',0x202631,.21,.36)
    p.location=(480,300);next(i for i in t.nodes if i.type=='OUTPUT_MATERIAL').location=(864,310)
    L=t.links.new
    def op(x,y,kind,label,*vals):
        n=node(t,'Math',x,y,label);n.operation=kind
        for s,v in zip(n.inputs,vals):
            if type(v) in (int,float):s.default_value=v
            else:L(v,s)
        return n.outputs[0]
    attrs=[]
    for j,k in enumerate(('板首','板尾')):
        v=node(t,'Attribute',-1950,1074-j*225,k);v.attribute_name=k
        attrs.append(v.outputs['Vector'])
    k=node(t,'VectorMath',-1730,927);k.operation='MINIMUM'
    for i,s in enumerate(attrs):L(s,k.inputs[i])
    u=node(t,'SeparateXYZ',-1510,927,'按实板尺寸');L(k.outputs['Vector'],u.inputs[0])
    edge=op(-1310,975,'MINIMUM','至最近拼缝 · 米',u.outputs[0],u.outputs[2])
    mask=ramp(t,-1096,1057,'止水胶与覆膜收边',edge,[(0,.089),(.006,.179),(.012,.47),(.021,.54),(.029,.86),(.063,1.)])
    height=ramp(t,-1096,776,'滚压直槽',edge,[(0,.03),(.004,.23),(.009,.79),(.012,.66),(.016,.4),(.022,.79),(.049,.835)])
    grain=op(-844,495,'MULTIPLY_ADD','板间色差',u.outputs[1],.455,.737)
    rough=op(-844,282,'MULTIPLY_ADD','涂层磨耗',u.outputs[1],-.128,.188)
    uv=node(t,'TexCoord',-2030,50).outputs['Object']
    big=noise(t,-1625,342,'行走磨亮区',uv,1.037,4)
    b=node(t,'VectorMath',-1890,-87);b.operation='MULTIPLY';b.inputs[1].default_value=(4.7,1.,.27);L(uv,b.inputs[0])
    streak=noise(t,-1625,8,'压辊方向',b.outputs[0],6.38,3.1)
    g=noise(t,-1625,-320,'砂纹',uv,228.,2.)
    patch=op(-1395,218,'MULTIPLY','面层漫光',big,.75)
    patch=op(-1195,180,'MULTIPLY_ADD','条纹磨痕',streak,.25,patch)
    val=op(-1010,-71,'MULTIPLY_ADD','底色起伏',patch,.72,.631)
    val=op(-606,525,'MULTIPLY','色差',val,grain)
    val=op(-362,550,'MULTIPLY','边缘',val,mask)
    basecolor=node(t,'VectorMath',-116,646,'石墨灰');basecolor.operation='SCALE'
    basecolor.inputs[0].default_value=a.diffuse_color[:3];L(val,basecolor.inputs['Scale'])
    L(basecolor.outputs[0],p.inputs['Base Color'])
    rough=op(-605,260,'MULTIPLY_ADD','光泽深浅',patch,.349,rough)
    rough=op(-365,260,'MULTIPLY_ADD','缝内散光',mask,-.31,rough)
    rough=op(-109,260,'ADD','表面糙度',rough,.326)
    L(rough,p.inputs['Roughness']);L(rough,p.inputs['Coat Roughness'])
    p.inputs['Coat Weight'].default_value=.219
    n=bump(t,-1180,-388,g,.312,.00061)
    n=bump(t,-807,-373,streak,.282,.00074,n)
    n=bump(t,-491,-378,big,.358,.0032,n)
    n=bump(t,-155,-366,height,.75,.00214,n)
    L(n,p.inputs['Normal']);L(n,p.inputs['Coat Normal'])
    return a
film=flooring()
# Local x = tangent, d = outwards, z = vertical, as in the original deck builder.
def co(p):return(p[0],p[2],p[1])
def instance(label,me,c,p=(0,0,0),yaw=0,parent=stage,scale=1):
    o=D.objects.new('39 · '+label,me);c.objects.link(o);o.parent=parent
    o.location=co(p);o.rotation_euler.y=yaw;o.scale.x=scale
    return o
class Geometry:
    def __init__(self):self.v=[];self.f=[];self.ids=[];self.mats=[];self.smooth=[]
    def face(self,m,loop,s=False):
        if m not in self.mats:self.mats.append(m)
        self.f.append(tuple(reversed(loop)));self.ids.append(self.mats.index(m));self.smooth.append(s)
    def loft(self,m,rings,cap=True,s=False):
        n=len(rings[0]);o=len(self.v)
        for j,q in enumerate(rings):
            b=len(self.v);self.v.extend(q)
            if j:
                for i in range(n):
                    a=(i+1)%n
                    self.face(m,(b+i-n,b+a-n,b+a,b+i),s)
        if cap:
            self.face(m,list(range(o+n-1,o-1,-1)));self.face(m,list(range(b,b+n)))
    def profile(self,m,start,end,curve):
        self.loft(m,[[(x,d,z) for d,z in curve] for x in (start,end)])
    def box(self,m,x,d,z,w,h,k):
        p,q=d-h/2,d+h/2;r,s=z-k/2,z+k/2
        self.profile(m,x-w/2,x+w/2,[(p,r),(q,r),(q,s),(p,s)])
    def disc(self,m,x,y,z,curve,forward=False,n=10):
        rings=[]
        for r,h in curve:
            ring=[]
            for j in range(n):
                a=tau*j/n
                if forward:ring.append((x+r*sin(a),y+h,z+r*cos(a)))
                else:ring.append((x+r*cos(a),y+r*sin(a),z+h))
            rings.append(ring)
        self.loft(m,rings)
    def mesh(self,label):
        me=D.meshes.new('39  /  '+label)
        me.from_pydata([co(v) for v in self.v],[],self.f)
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.ids);me.polygons.foreach_set('use_smooth',self.smooth)
        me.update()
        return me
# Colour only the surface of the moving saddle. Its structure, rig and coordinates stay intact.
covered_objects=tuple(stage.children)+tuple(D.objects['lift0'].children)
panels=0
for o in covered_objects:
    if o.type!='MESH' or not o.name.startswith(('13 · 中央长台','13 · 两翼短台','13 · 黑色半亮舞面','13 · 中轴升降平台')):continue
    me=o.data
    slots=[j for j,m in enumerate(me.materials) if m and m.name.startswith('13  /  舞面 /')]
    if not slots:continue
    assert me.users==1
    me.materials.append(film);slot=len(me.materials)-1
    me.attributes.new('板首','FLOAT_VECTOR','POINT');me.attributes.new('板尾','FLOAT_VECTOR','POINT')
    near,far=me.attributes['板首'].data,me.attributes['板尾'].data
    g=Geometry();n=0
    for f in me.polygons:
        if f.material_index not in slots or f.normal.y<.995:continue
        if '主场' in o.name and f.center.z<9.84:continue
        verts=[me.vertices[i].co for i in f.vertices]
        l=min(p.x for p in verts);r=max(p.x for p in verts);d=min(p.z for p in verts);e=max(p.z for p in verts)
        h=max(p.y for p in verts)
        k=rng.uniform(.012,.988)
        f.material_index=slot;n+=1
        for i,p in zip(f.vertices,verts):
            near[i].vector=(p.x-l,k,p.z-d);far[i].vector=(r-p.x,k,e-p.z)
        if min(r-l,e-d)<.48 or o.parent!=stage:continue
        # Flush countersunk screws, with the top of their dark socket 0.7 mm above the panel.
        for x in (l+.044,r-.044):
            for y in (d+.057,e-.057):
                if '主场' in o.name and abs(x)>46.882:continue
                if '短台' in o.name and (abs(x)>3.86 or y>36.375):continue
                if '长台' in o.name and abs(x)>3.76:continue
                g.disc(inox,x,y,h,[(.0096,-.0006),(.00835,.00052)],False,8)
                g.disc(shadow,x,y,h,[(.0032,.00046),(.003,.00069)],False,6)
    me.update();panels+=n
    if g.v:instance('嵌平 · 沉头内六角',g.mesh('铺板锁螺丝'),hardware,(o.location.x,o.location.z,o.location.y))
    print('V4 DECK',o.name,n)
assert panels>310,panels
# Stretch one of five linked, hand-tensioned fabric drops between each pair of battens.
def hang(seed):
    g=Geometry();w=1.96
    phase=seed*4.74;n=64;freq=6+seed%3
    courses=[-.239,-.264,-.285,-.309,-.417,-.58,-.81,-1.09,-1.44,-1.77,-2.1,-2.43,-2.575,-2.619,-2.642,-2.688,-2.711]
    for j,z in enumerate(courses):
        v=(-z-.239)/2.472
        for i in range(n+1):
            u=i/n
            swing=sin(pi*v)
            f=sin(u*pi)**.51
            droop=(sin(tau*u*3)**2)*.019+.033*sin(pi*u)
            t=tau*freq*u+.64*sin(u*11+phase)+.95*sin(v*3+phase+4*u)
            r=.78*sin(t)+.18*sin(t*2+.33)+.29*cos(10*u+phase+3*v)
            d=-.018+f*(.017+.034*swing**.4)*r
            x=(u-.5)*(w-.028)+f*.014*swing*sin(4*v+phase+u*3)
            g.v.append((x,d,z-f*swing*droop-.017*f*v))
            if j and i:
                a=len(g.v)-1;b=a-n-1
                g.face(twil if j in (1,2,14,15,16) or i in (1,n) else drape,(b-1,b,a,a-1),True)
    return g.mesh('悬挂裙布 · %02d'%seed)
cloth=[hang(i) for i in range(5)]
def rails():
    g=Geometry()
    # Thin ridges mechanically key the anti-slip insert into the original extrusion.
    a=.965
    g.profile(rubber,-a,a,[(-.113,.002),(-.053,.002),(-.053,.006),(-.06,.007),(-.109,.007)])
    for j in range(5):
        y=-.0645-j*.010
        g.profile(inox,-a,a,[(y-.003,.006),(y+.003,.006),(y+.002,.0087),(y-.002,.0087)])
    g.box(stripe,0,-.116,.001,1.917,.009,.002)
    g.profile(inox,-.967,.967,[(.021,-.078),(.032,-.079),(.039,-.066),(.039,-.018),(.034,-.011),(.021,-.011)])
    for z in (-.105,-.227):
        g.profile(ash,-.948,.948,[(.061,z-.009),(.073,z-.009),(.078,z-.003),(.078,z+.003),(.072,z+.008),(.061,z+.008)])
    for x in (-.927,.927):
        g.box(inox,x,.063,-.243,.082,.015,.044)
        g.box(twil,x,.005,-.326,.042,.023,.163)
        g.box(inox,x,.027,-.342,.061,.022,.078)
        g.box(shadow,x,.04,-.34,.04,.006,.051)
        g.box(ash,x,.048,-.341,.05,.014,.018)
        for z in (-.242,-.349,-2.738):
            g.disc(ash,x,.039 if z==-.349 else .068,z,[(.015,-.016),(.014,.004),(.011,.007)],True,10)
            g.disc(shadow,x,.039 if z==-.349 else .068,z,[(.004,.006),(.004,.008)],True,6)
    # Hem weights, continuous narrow spine and hold-downs are independent of the lighting strip.
    g.box(inox,.967,.011,-1.465,.033,.029,2.456)
    for z in (-.509,-1.466,-2.49):
        g.box(casing,.964,.028,z,.041,.011,.072)
        g.disc(ash,.964,.032,z,[(.008,0),(.007,.005)],True,8)
    for x in (-.644,-.32,0,.32,.644):
        g.disc(inox,x,.039,-.045,[(.01,-.003),(.009,.003)],True)
        g.disc(silver,x,.039,-.045,[(.005,.003),(.005,.005)],True,6)
        for z in (-.286,-2.664):
            g.box(twil,x,.006,z,.039,.042,.087)
            g.disc(inox,x,.027,z,[(.014,-.006),(.013,.004)],True)
            g.disc(shadow,x,.027,z,[(.006,.003),(.006,.005)],True,8)
    return g.mesh('防滑嵌条 · 翻边、快扣及压铆')
lip=rails()
def service():
    g=Geometry()
    g.box(shadow,0,0,.0006,.327,.175,.003)
    g.box(ash,0,0,.0021,.318,.168,.0016)
    g.box(inox,0,0,.0029,.303,.149,.001)
    g.box(shadow,0,0,.0038,.127,.052,.0014)
    g.box(ash,0,.009,.0049,.086,.011,.0022)
    for s in (-1,1):
        g.box(ash,.045*s,-.004,.0049,.009,.031,.0022)
        g.box(inox,.045*s,-.021,.0051,.019,.013,.003)
        for q in (-1,1):
            g.disc(silver,.135*s,.056*q,.0034,[(.007,0),(.006,.001)],False,8)
            g.disc(shadow,.135*s,.056*q,.0044,[(.003,0),(.003,.0003)],False,6)
    return g.mesh('收平拉手 · 检修盖')
hatch=service()
# Remove only the old skirt polygons. The old animated LED strip stays on its original object.
saved={}
count=0
for o in covered_objects:
    if not o.name.startswith('13 · 台沿型材') or o.type!='MESH' or o.location.z<11.99:continue
    me=o.data
    if me not in saved:
        w=max(v.co.x for v in me.vertices if abs(v.co.y-.006)<.0001)*2+.003
        out=me.copy()
        clothid=next(j for j,m in enumerate(me.materials) if '黑色阻燃裙布' in m.name)
        bm=bmesh.new();bm.from_mesh(out)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==clothid],context='FACES')
        bm.to_mesh(out);bm.free();out.update()
        out.name='39  /  原灯槽与型材 · %.2f'%w
        saved[me]=(out,w)
    o.data,w=saved[me]
    assert 1.8<w<2.1,w
    instance('台沿 · 止滑与压扣',lip,edging,parent=o,scale=w/1.96)
    instance('帷幔 · 分片搭接',rng.choice(cloth),fabric,parent=o,scale=w/1.96)
    count+=1
    if abs(o.rotation_euler.y)>1 and o.location.z<50 and count%5==3:
        instance('线槽 · 平拉手盖板',hatch,hardware,(.1,-.59,0),parent=o)
assert count==146,count
base['铺板数量']=panels;base['裙片数量']=count
base['说明']='保留地灯与嵌条、机械和灯控。面层依据现有板块边界定位，止滑、缝纫及紧固件为舞美推估。'
print('V4 DECK OK',panels,count,len(base.all_objects),flush=True)
