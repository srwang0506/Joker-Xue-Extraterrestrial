"""舞台台面、地面音响与灯头 | Blender 5.x，直接在原场景副本内执行。
模型尺寸均为预演估值。以同场公开画面和巡演场照的暗色舞面、台侧围栏、
剪叉伸台及低位地灯为依据。看不清的紧固件和箱体内部按舞台器材结构补绘。
不创建灯光、相机、处理器或外部资源。保留原始空物体和所有调度驱动。
"""
import bpy, math, random, json
from math import pi,tau,sin,cos,atan2,hypot,sqrt,ceil
from mathutils import Vector as V, Matrix
from pathlib import Path
import numpy as np

D=bpy.data; scene=bpy.context.scene; O=D.objects
W=Path(__file__).resolve().parent
catalog=json.loads((W/'../../../源码/scene.json').read_text(encoding='utf-8-sig'))
deck=O['stageDeck'];drives=[O[f'lift{i}'] for i in range(21)]
rigcol='13  /  主台 · 三条延伸台与地面设备'
if D.collections.get(rigcol): raise RuntimeError('本场已装配舞台台面，请在原始工程副本上执行。')
def collection(name,parent):
    c=D.collections.new(name);parent.children.link(c);return c
main=collection(rigcol,scene.collection)
def sub(s):return collection('13  /  '+s,main)
sheet=sub('01  面板、压边与背台');under=sub('02  台架、底座与围护')
move=sub('03  二十一组升降机械');heads=sub('04  地面摇头灯与信号')
audio=sub('05  返听与前区补声');gate=sub('06  观众隔离栏')
backup=sub('90  原始台面备份 · 停用')
# The merged originals include both the draft feet and the floor. Keep them
# available for inspection without duplicating anything in the live stage.
for root in [deck]+drives:
    for ob in list(root.children):
        if ob.type!='MESH' or not ob.name.startswith(root.name+'  /  '):continue
        backup.objects.link(ob)
        for c in list(ob.users_collection):
            if c!=backup:c.objects.unlink(ob)
backup.hide_viewport=True;backup.hide_render=True
def rgb(code):
    return tuple((((code>>i)&255)/255/12.92 if ((code>>i)&255)<11 else ((((code>>i)&255)/255+.055)/1.055)**2.4) for i in (16,8,0))
def newnode(t,kind,x,y):
    n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
def finish(n,c,m,r,micro=0.,coat=0.,scale=95.,gradient=.09,light=0):
    mat=D.materials.new('13  /  '+n);mat.use_nodes=True;mat.metallic=m;mat.roughness=r
    mat.diffuse_color=(*rgb(c),1.)
    t=mat.node_tree;L=t.links.new;p=t.nodes.get('Principled BSDF')
    p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r
    p.inputs['Base Color'].default_value=mat.diffuse_color
    p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.204
    if light:
        p.inputs['Emission Color'].default_value=mat.diffuse_color;p.inputs['Emission Strength'].default_value=light
        mat.cycles.emission_sampling='NONE'
    if micro:
        uv=newnode(t,'TexCoord',-1190,250)
        a=newnode(t,'TexNoise',-948,215);a.inputs['Scale'].default_value=scale
        a.inputs['Roughness'].default_value=.62;a.inputs['Detail'].default_value=2.1
        L(uv.outputs['Object'],a.inputs[0])
        b=newnode(t,'Bump',-364,24)
        b.inputs['Strength'].default_value=.31;b.inputs['Distance'].default_value=micro
        L(a.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
        rmap=newnode(t,'MapRange',-365,298);rmap.label='使用痕迹 · 漫反射变化'
        rmap.inputs[1].default_value=.19;rmap.inputs[2].default_value=.81
        rmap.inputs[3].default_value=max(.075,r-gradient);rmap.inputs[4].default_value=min(.99,r+gradient)
        if coat>.28:
            q=newnode(t,'TexNoise',-947,533);q.inputs['Scale'].default_value=1.78;q.inputs['Detail'].default_value=5.2
            L(uv.outputs['Object'],q.inputs[0])
            mix=newnode(t,'MixRGB',-628,373);mix.inputs[0].default_value=.47;L(a.outputs[0],mix.inputs[1]);L(q.outputs[0],mix.inputs[2])
            L(mix.outputs[0],rmap.inputs[0])
        else:L(a.outputs[0],rmap.inputs[0])
        L(rmap.outputs[0],p.inputs['Roughness'])
    return mat
dark=finish('哑黑 / 防反光内壁',0x080a10,.12,.78)
gasket=finish('氯丁胶 / 止震',0x12151a,.05,.68,.00057)
cord=finish('橡胶线材',0x0d1017,.1,.344,.00019)
steel=finish('粉末喷涂 / 深钢',0x303745,.62,.404,.00031)
alloy=finish('拉丝铝合金',0x737c8a,.83,.301,.00024,.12,223.)
bright=finish('镀锌钢销',0xa7afbb,.84,.22,.00018)
black=finish('黑色氧化铝',0x1a1f28,.57,.37,.00032,.14)
skin=finish('压铸外壳',0x252b34,.315,.384,.00033,.16,218.)
wood=finish('音箱 / 黑色聚脲',0x161a21,.175,.564,.00138,.04,247.)
meshcoat=finish('穿孔防护网',0x282d36,.67,.438,.00018)
velvet=finish('黑色阻燃裙布',0x0d1016,.015,.876,.00142,.0,126.)
deckmat=[finish('舞面 / '+str(i+1),col,.32,r,.00068,.316,176.,.115)
         for i,(col,r) in enumerate(((0x202633,.32),(0x1f2532,.34),(0x242a36,.351),(0x202633,.305)))]
gold=finish('黄锌插销',0xbc8d49,.72,.365)
safety=finish('黄黑警示 / 面漆',0xdf9d3e,.16,.411)
tape=finish('荧光定位胶带',0xbed3d1,.04,.56,light=.215)
green=finish('讯号 / 在线',0x42f3d0,.24,.256,light=1.5)
blue=finish('电源 / 锁扣',0x2465b8,.31,.419)
red=finish('音频 / 编组',0xa93831,.25,.329)
glass=finish('灯头 / 增透镀膜',0x22385e,.72,.114,coat=.55)
def source_material(n,label):
    source=next(o for o in backup.objects if o.name==f'stageDeck  /  {n:03d}')
    m=source.active_material.copy();m.name='13  /  '+label;return m
lens=source_material(10,'地灯出光镜 · 冷白')
strip=source_material(9,'台沿嵌入光条 · 演出联动')
line=source_material(6,'升降平台灯列 · 主色')
# Builders use x, distance towards the house, height. Reflection swaps face
# winding on conversion to the existing Y-up parent, preserving split normals.
def co(p):return (p[0],p[2],p[1])
def place(name,me,parent,c,p=(0,0,0),yaw=0.):
    o=O.new(name,me);c.objects.link(o);o.parent=parent;o.location=co(p);o.rotation_euler[1]=-yaw
    return o
X=V((1.,0.,0.));Y=V((0.,1.,0.));Z=V((0.,0.,1.));E=(X,Y,Z)
def basis(k):
    d=V(k).normalized();x=(Y if abs(d.z)>.95 else Z).cross(d).normalized()
    return (x,d.cross(x),d)
def yawaxes(t):
    return (V((cos(t),sin(t),0)),V((-sin(t),cos(t),0)),Z)
def tilt(t):
    return (X,V((0,cos(t),sin(t))),V((0,-sin(t),cos(t))))
def P(p,axes,x,y,z):return V(p)+axes[0]*x+axes[1]*y+axes[2]*z
def path6(a,b,c,d,steps=11):
    a,b,c,d=map(V,(a,b,c,d))
    return [a*(1-u)**3+b*(3*u*(1-u)**2)+c*(3*u*u*(1-u))+d*u**3 for u in np.linspace(0,1,steps+1)]
class G:
    def __init__(g):
        g.v=[];g.f=[];g.ix=[];g.mt=[];g.sm=[];g.geo=None
    def polygon(g,m,idx,smooth=False):
        if m not in g.mt:g.mt.append(m)
        g.f.append(tuple(reversed(idx)));g.ix.append(g.mt.index(m));g.sm.append(smooth)
    def bridge(g,m,a,b,n,smooth=False):
        for j in range(n):
            i=(j+1)%n;g.polygon(m,(a+j,a+i,b+i,b+j),smooth)
    def loft(g,m,rings,smooth=False,caps=True):
        n=len(rings[0]);start=len(g.v)
        for k,ring in enumerate(rings):
            j=len(g.v);g.v.extend(ring)
            if k:g.bridge(m,j-n,j,n,smooth)
        if caps:
            g.polygon(m,range(start+n-1,start-1,-1));g.polygon(m,range(j,j+n))
    def box(g,m,p,d,axes=None):
        if min(d)<=0:return
        x,y,z=(.5*e for e in d);o=len(g.v)
        if axes:
            g.v.extend(P(p,axes,*v) for v in [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)])
        else:
            a,b,c=p
            for h in (c-z,c+z):g.v.extend(((a-x,b-y,h),(a+x,b-y,h),(a+x,b+y,h),(a-x,b+y,h)))
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            g.polygon(m,[o+i for i in f])
    def slab(g,m,p,d,r=.02,steps=3,bevel=0.,axes=E):
        x,y,z=(.5*e for e in d);r=min(r,x*.93,y*.93);bevel=min(bevel,.9*z,r*.9)
        rings=[];sections=[(-z+bevel,0),(z-bevel,0)]
        if bevel:sections=[(-z,bevel)]+sections+[(z,bevel)]
        for h,inset in sections:
            row=[]
            for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for k in range(steps+1):
                    a=(j+k/steps)*pi*.5;row.append(P(p,axes,(x-r)*sx+(r-inset)*cos(a),(y-r)*sy+(r-inset)*sin(a),h))
            rings.append(row)
        g.loft(m,rings)
    def bar(g,m,a,b,w,h=None):
        a,b=V(a),V(b);d=b-a
        if d.length>1e-6:g.box(m,(a+b)*.5,(w,h if h else w,d.length),basis(d))
    def lathe(g,m,p,axis,sections,n=16,smooth=True,caps=True):
        x,y,z=basis(axis);p=V(p);circle=[x*cos(tau*i/n)+y*sin(tau*i/n) for i in range(n)]
        g.loft(m,[[p+z*h+v*r for v in circle] for h,r in sections],smooth,caps)
    def cyl(g,m,a,b,r,n=12,r1=None):
        d=V(b)-V(a)
        if d.length>.000001:g.lathe(m,a,d,[(0,r),(d.length,r if r1 is None else r1)],n,n>8)
    def bolt(g,p,d=Z,r=.012):
        a=V(p);d=V(d).normalized()
        g.cyl(alloy,a,a+d*(r*.21),r*1.25,9)
        g.cyl(bright,a+d*r*.21,a+d*r*.84,r,6)
    def pipe(g,m,points,r=.012,n=7,closed=False):
        path=list(map(V,points));rr=[];u=None
        for j,p in enumerate(path):
            a=path[(j-1)%len(path)] if j or closed else p
            b=path[(j+1)%len(path)] if j+1<len(path) or closed else p
            d=(b-a).normalized()
            if u is None:u=basis(d)[0]
            u=(u-d*u.dot(d)).normalized();v=d.cross(u)
            rr.append([p+(u*cos(i*tau/n)+v*sin(i*tau/n))*r for i in range(n)])
        if closed:rr.append(rr[0])
        g.loft(m,rr,True,not closed)
    def ring(g,m,p,d,R,r,n=22,t=6):
        u,v,w=basis(d);p=V(p)
        g.pipe(m,[p+R*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)],r,t,True)
    def build(g,n):
        if g.geo is not None:return g.geo
        me=D.meshes.new('13  /  '+n)
        me.from_pydata([co(v) for v in g.v],[],g.f);me.update()
        for m in g.mt:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.asarray(g.ix,dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.asarray(g.sm,dtype=bool))
        g.geo=me;return me
    def show(g,n,c=sheet,p=(0,0,0),a=0.,parent=deck):
        return place('13 · '+n,g.build(n),parent,c,p,a)

# Replaceable boards have a lip on the two upper millimetres and a dark joint below.
rng=random.Random(7140714)
def divisions(a,b,span):
    return [a+(b-a)*i/ceil((b-a)/span) for i in range(1+ceil((b-a)/span))]
def floor(g,x0,x1,y0,y1,top=.0,width=1.22,depth=2.44):
    if x1-x0<.01 or y1-y0<.01:return
    xs=divisions(x0,x1,width);ys=divisions(y0,y1,depth)
    g.box(gasket,((x0+x1)*.5,(y0+y1)*.5,top-.055),(x1-x0,y1-y0,.069))
    for x,a in zip(xs,xs[1:]):
        for y,b in zip(ys,ys[1:]):
            c=deckmat[rng.choice((0,0,0,1,2,3))]
            g.loft(c,[[(x+s,y+s,h),(a-s,y+s,h),(a-s,b-s,h),(x+s,b-s,h)]
                      for s,h in ((.0025,top-.021),(.0025,top-.0026),(.0044,top))])
def assembly():
    g=G()
    for y0,y1 in [(-12.,5.438),(9.842,12.)]:floor(g,-47,47,y0,y1)
    floor(g,-9.588,9.588,5.438,9.842)
    for s in (-1,1):
        floor(g,*sorted((43.752*s,47*s)),5.438,9.842)
        for i in range(9):
            x=s*(12.99+3.42*i)
            g.box(black,(x,7.64,-.05),(.046,4.404,.098))
        for d in (5.447,9.833):
            g.box(steel,(s*26.67,d,-.071),(34.164,.018,.14))
            g.box(alloy,(s*26.67,d,-.004),(34.164,.013,.008))
        for x in (9.596,43.745):
            g.box(black,(s*x,7.64,-.045),(.015,4.37,.086))
    g.show('黑色半亮舞面 · 主场')
    for x,w,end in ((0.,7.8,61.),(-43.,8.,36.5),(43.,8.,36.5)):
        g=G();width=w*.5
        floor(g,-width,width,12,51.149 if not x else end)
        if not x:
            for side in (-1,1):
                floor(g,*sorted((width*side,3.728*side)),51.149,60.851)
                g.box(steel,(side*3.718,56,-.076),(.018,9.71,.15))
            floor(g,-width,width,60.851,61.)
            for d in (51.159,60.841):g.box(steel,(0,d,-.075),(7.446,.019,.147))
        g.show('中央长台 · 铜套导轨' if not x else '两翼短台 · 舞面',sheet,(x,0,0))
assembly()

# Modular stage framing. Keep the lift paths and the area below the turntable clear.
def post_proto():
    g=G()
    g.box(steel,(0,0,.009),(.294,.294,.018))
    g.cyl(alloy,(0,0,.019),(0,0,.27),.032,12)
    g.cyl(steel,(0,0,.116),(0,0,.159),.065,8)
    g.cyl(alloy,(0,0,.159),(0,0,.187),.07,10)
    g.cyl(steel,(0,0,.187),(0,0,2.602),.059,12)
    for z in (.31,1.474,2.54):
        g.cyl(alloy,(0,0,z-.019),(0,0,z+.019),.104,10)
    g.box(steel,(0,0,2.61),(.21,.22,.022))
    return g
columns=post_proto()
def subframe():
    g=G()
    for x,w,d0,d1 in [(0,94,-12,12),(0,7.8,12,51.13),(-43,8,12,36.5),(43,8,12,36.5),(0,41,-14.8,-12)]:
        # Orthogonal girders, screw jacks and staggered transverse anti-sway braces.
        xs=divisions(x-w*.5+.27,x+w*.5-.27,3.9)
        ds=divisions(d0+.3,d1-.30,3.97)
        if w==94:ds=[-11.62,-8.3,-5.03,-1.97,1.61,5.12,10.16,11.66]
        def clear(u,v):
            if w==94 and hypot(u,v-1)<10.32:return False
            return True
        for j,u in enumerate(xs):
            for i,v in enumerate(ds):
                if not clear(u,v):continue
                columns.show('可调底座 · 门架',under,(u,v,-2.82))
                for a,b in ((j+1,i),(j,i+1)):
                    if a>=len(xs) or b>=len(ds):continue
                    x1,d2=xs[a],ds[b]
                    if not clear(x1,d2):continue
                    if w==94 and min(v,d2)<7.64<max(v,d2) and 9.54<abs(u)<43.79:continue
                    g.bar(steel,(u,v,-.15),(x1,d2,-.15),.115,.121)
                    g.cyl(steel,(u,v,-2.51),(x1,d2,-2.51),.034,7)
                    if (i+j)%3!=2:
                        g.cyl(alloy,(u,v,-2.51),(x1,d2,-.28),.026,7)
                        g.cyl(steel,(u,v,-.28),(x1,d2,-2.51),.026,7)
    g.show('台下结构 · 横梁与斜撑',under)
    for side in (-1,1):
        g=G()
        for z in (-2.58,-.23):
            g.box(steel,(side*3.781,56,z),(.133,9.81,.125))
        for d in (51.38,53.82,56,58.18,60.62):
            g.box(steel,(side*3.797,d,-1.465),(.11,.151,2.71))
            g.box(alloy,(side*3.795,d,-2.798),(.171,.25,.034))
        for v in (-10.44,-3.95):
            g.box(black,(side*47.12,v,-.074),(1.54,1.64,.15))
            for d in (-.57,.57):
                g.bar(steel,(side*46.36,v+d,-.1),(side*47.8,v+d,-.1),.108)
                g.bar(alloy,(side*46.48,v+d,-1.58),(side*47.74,v+d,-.177),.103)
        # 沿用桁架原脚点，以防振板和双轨补齐离地高度。
        for xx,dd,w in [(18.68,1.39,1.055),(18.68,-9.94,1.13),(47.09,-3.95,1.18),(47.09,-10.44,1.18),(12.72,-12.75,1.23)]:
            g.box(gasket,(side*xx,dd,.018),(w+.256,w+.256,.036))
            g.box(steel,(side*xx,dd,.068),(w+.238,w+.238,.064))
            for a in (-1,1):
                g.box(black,(side*xx,dd+a*w*.47,.117),(w+.229,.132,.035))
        g.show('末端框边 / 翼屏脚座',under)
subframe()
# Side skirts have shallow cloth ripples, edge battens, recessed lighting and bolt heads.
fascias={}
def fascia(p,angle,length,light=True):
    nn=max(1,round(length/1.96));w=length/nn
    key=round(w,6),light
    if key not in fascias:
        g=G()
        # Vertical top edge all the way to the deck surface. The cap is a separate extrusion.
        for z,h,d,y,m in [(-.046,.090,.038,.013,steel),(-.103,.026,.092,.028,black),
                           (-.164,.096,.058,.012,black),(-.233,.035,.11,.016,steel),
                           (-2.74,.091,.058,.013,black)]:
            g.box(m,(0,y,z),(w-.004,d,h))
        g.box(alloy,(0,-.025,.003),(w-.003,.056,.006))
        g.box(gasket,(0,-.083,.002),(w-.002,.055,.004))
        if light:
            g.box(dark,(0,.045,-.158),(w-.047,.014,.065))
            g.box(strip,(0,.053,-.158),(w-.094,.009,.019))
            for s in (-1,1):
                g.box(alloy,(0,.055,-.158+s*.022),(w-.12,.009,.006))
        for h in (-2.766,-.24):
            g.box(black,(0,.051,h),(w-.014,.031,.021))
        # Ripples remain behind the trim and do not intersect the floor or the sound cabinets.
        st=len(g.v);count=28
        for k,h in enumerate((-.238,-.32,-1.2,-2.05,-2.624,-2.702)):
            for i in range(count+1):
                t=i/count
                d=-.026+.023*sin(pi*t)*(sin(t*29+.55*k)+.56*sin(11*t+.21*k))
                g.v.append(((t-.5)*(w-.034),d,h+.012*sin(t*8.+.67*k)))
                if k and i:
                    a=len(g.v)-1;b=a-count-1;g.polygon(velvet,(b-1,b,a,a-1),True)
        g.box(black,(w*.5-.008,-.019,-1.481),(.042,.051,2.49))
        for s in (-1,1):
            x=s*(w*.5-.082)
            g.bolt((x,-.039,.006),Z,.0085)
            for h in (-.045,-.233,-2.737):
                g.cyl(alloy,(x,.038,h),(x,.055,h),.0125,8)
        fascias[key]=g
    g=fascias[key]
    for j in range(nn):
        u=(j+.5)*w-length*.5
        g.show('台沿型材 · 可拆裙布',under,(p[0]+u*cos(angle),p[1]+u*sin(angle),0),angle)
for s in (-1,1):
    fascia((21.45*s,12.),0,35.10)
    fascia((47*s,0),-s*pi/2,24.,False)
    fascia((33.75*s,-12),pi,26.5,False)
    fascia((s*20.5,-13.4),-s*pi/2,2.8,False)
fascia((0,-14.8),pi,41,False)
for x,w,end in ((0,7.8,61.),(-43,8,36.5),(43,8,36.5)):
    fascia((x,end),0,w)
    for s in (-1,1):fascia((x+s*w/2,(12+end)*.5),-s*pi/2,end-12)
# Non-slip service stairs, restrained safety edging and dual handrails at the rear.
def backstage():
    g=G();floor(g,-20.5,20.5,-14.8,-12)
    for s in (-1,1):
        x=s*15.61
        for j in range(15):
            z=-.17625*(j+1);y=-14.966-j*.33
            g.box(steel,(x,y,z-.056),(1.98,.332,.108))
            g.box(gasket,(x,y,z-.005),(1.941,.308,.01))
            for dy in (.135,-.135):g.box(alloy,(x,y+dy,z+.003),(1.93,.022,.007))
            g.box(safety,(x,y-.163,z-.018),(1.94,.013,.029))
        for v in (-1,1):
            a=x+1.027*v
            g.bar(steel,(a,-14.79,-.116),(a,-20.054,-2.765),.128,.149)
            for h in (.524,1.089):
                g.cyl(alloy,(a,-14.75,h),(a,-20.03,h-2.815),.032,12)
            for i in range(5):
                d=i/4;g.cyl(steel,(a,-14.75-d*5.28,-.089-min(d*2.81,2.68)),(a,-14.75-d*5.28,1.093-d*2.815),.042,10)
        for a,b in ((0.,14.583),(16.637,20.43)):
            for h in (.526,1.09):g.cyl(alloy,(a*s,-14.75,h),(b*s,-14.75,h),.034,12)
            g.box(steel,((a+b)*s*.5,-14.754,.089),(b-a,.032,.175))
            for j in divisions(a,b,1.96):
                if j==0 and s>0:continue
                g.cyl(black,(j*s,-14.75,.0),(j*s,-14.75,1.1),.039,10)
                g.cyl(alloy,(j*s,-14.75,0),(j*s,-14.75,.162),.062,10)
    g.show('背台 · 双向登台通道',sheet)
backstage()

def by_lift(o,prop,k,formula):
    d=o.driver_add(prop,k).driver;d.type='SCRIPTED';v=d.variables.new()
    v.name='h';v.type='SINGLE_PROP';v.targets[0].id=drives[0];v.targets[0].data_path='location[1]'
    d.expression=formula
def lift_car(w,d,tip):
    g=G();floor(g,-w/2+.049,w/2-.049,-d/2+.049,d/2-.049,top=.009)
    for side in (-1,1):
        x=side*(w/2-.0245);y=side*(d/2-.0245)
        g.box(steel,(x,0,-.076),(.049,d,.168))
        g.box(steel,(0,y,-.076),(w-.1,.049,.168))
        g.box(alloy,(x,0,.008),(.027,d-.077,.004))
        g.box(black,(0,y-.004*side,-.131),(w-.056,.056,.035))
        g.box(line,(0,y+.025*side,-.088),(w-.18,.006,.015))
        for q in (-1,1):
            g.box(gasket,((w/2-.108)*side,(d/2-.132)*q,.009),(.052,.184,.003))
            g.box(alloy,((w/2-.108)*side,(d/2-.132)*q,.012),(.026,.122,.005))
            g.box(tape,((w/2-.21)*side,(d/2-.109)*q,.01),(.091,.022,.002))
        for j in divisions(-d/2+.09,d/2-.09,.866):
            g.cyl(bright,(x,j,.01),(x,j,.012),.009,7)
    if tip:
        for xx in (-3.4,-2.43,-1.2,0,1.2,2.43,3.4):
            g.box(steel,(xx,0,-.167),(.106,d-.11,.164))
        for yy in divisions(-4.62,4.62,.924):g.box(black,(0,yy,-.168),(w-.15,.12,.167))
    else:
        # Accordion guard follows the saddle; lower fold remains under the fixed floor.
        for s in (-1,1):
            for i in range(13):
                y=s*(d*.5-.072);z=-.251-i*.184
                g.box(black,(0,y,z),(w-.106,.083,.178))
                g.box(steel,(0,y+.042*s,z-.079),(w-.144,.011,.015))
                if s==1 and i in (2,6,10):
                    for j in range(8):g.box(line,((j-3.5)*.394,y+.044*s,z),(.305,.015,.021))
            g.box(black,(s*(w*.5-.041),0,-1.345),(.063,d-.143,2.389))
            for x in (w*.5-.051,-w*.5+.051):
                g.box(steel,(x,s*(d*.5-.052),-1.351),(.081,.082,2.401))
                for z in (-.204,-1.322,-2.48):g.bolt((x,s*(d*.5-.009),z),s*Y,.014)
        g.box(dark,(0,0,-2.538),(w-.11,d-.125,.049))
    return g
sidecar=lift_car(3.34,4.36,False)
for i in range(1,21):sidecar.show(f'台口升降模块 {i:02d}',move,parent=drives[i])
lift_car(7.41,9.66,True).show('中轴升降平台 · 钢骨',move,parent=drives[0])
def scissor():
    # One hinged X pair per side. The runner is solved from the moving
    # saddle's own height. Bar lengths and the central pin remain invariant.
    base=G();lid=G();runner=G()
    L=6.48;depth=52.78;z0=-2.467;z1=-.415;dh=z1-z0
    upper=drives[0]
    for s in (-1,1):
        u=2.55*s
        base.box(steel,(u,56,-2.736),(.60,9.33,.168))
        for side in (-1,1):
            x=u+.253*side
            base.box(alloy,(x,56,-2.595),(.085,9.23,.13))
            lid.box(steel,(x,0,-.327),(.087,9.33,.16))
            for j in range(10):base.bolt((x,51.8+j*.93,-2.530),Z,.017)
        for g,x,y,h,sg in ((base,u,depth,z0,1),(lid,u,depth-56,z1,-1)):
            for dx in (-.212,.212):
                g.box(black,(x+dx,y,h-sg*.092),(.069,.379,.259))
                g.cyl(alloy,(x+dx-.045,y,h),(x+dx+.045,y,h),.139,16)
            g.cyl(bright,(x-.288,y,h),(x+.288,y,h),.061,14)
        for z in (-.172,.172):
            runner.cyl(steel,(u+z-.043,0,0),(u+z+.043,0,0),.166,16)
        runner.cyl(alloy,(u-.308,0,0),(u+.308,0,0),.067,14)
        for k in range(2):
            g=G();dx=(k-.5)*.192*s
            g.box(steel,(0,L*.5,0),(.165,L,.218))
            for sign in (-1,1):
                g.box(alloy,(0,L*.5,.111*sign),(.177,L-.108,.021))
                for j in (0,L*.5,L):
                    g.cyl(black,(0,j,0),(sign*.089,j,0),.146,16)
                    g.cyl(alloy,(sign*.089,j,0),(sign*.096,j,0),.107,16)
            if not k:
                x=L*.5;g.cyl(bright,(-s*.124,x,0),(s*.334,x,0),.065,16)
                for v in (0,L*.5,L):g.cyl(gold,(-s*.099,v,0),(-s*.127,v,0),.053,8)
            for j in range(6):
                y=.37+.119*j
                g.box(safety if j%2 else dark,(-s*.0833 if not k else s*.0833,y,0),(.004,.112,.176))
            o=g.show('剪叉连杆 · '+('上轴' if k else '下轴'),move,
                     (u+dx,depth-(56 if k else 0),z1 if k else z0),parent=upper if k else deck)
            by_lift(o,'rotation_euler',0,f'({1 if k else -1})*asin(min(.999,max(.01,({dh}+h)/{L})))')
    for i in (0,1):
        parent=upper if i else deck
        runnerob=runner.show('导轨滚轮架',move,(0,0,z1 if i else z0),parent=parent)
        by_lift(runnerob,'location',2,f'{depth-(56 if i else 0)}+sqrt(max(.001,{L**2}-({dh}+h)*({dh}+h)))')
    for y in (52.1,56,59.92):base.box(black,(0,y,-2.757),(5.7,.28,.117))
    base.show('中轴升降机 · 固定底框',move);lid.show('中轴升降机 · 随动导轨',move,parent=upper)
scissor()

# Barricades follow the crowd-free aisle, not the moving edge of the platform.
# Leave a break in the long straight runs for access from the wings.
barricades={}
def rails(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];t=atan2(dy,dx);total=hypot(dx,dy)
    count=max(1,round(total/1.57));w=total/count;idx=round(w,4)
    if idx not in barricades:
        g=G()
        for h,r in ((.184,.027),(1.108,.038)):
            g.cyl(steel,(-w*.5+.019,0,h),(w*.5-.019,0,h),r,10)
        for q in (-1,1):
            x=q*(w*.5-.047)
            g.cyl(steel,(x,0,.029),(x,0,1.11),.032,8)
            g.box(black,(x,0,.026),(.073,.574,.052))
            for d in (-.23,.23):g.bar(steel,(x,d,.04),(x,0,.43),.035)
            for h in (.27,.863):g.cyl(alloy,(x-q*.012,0,h),(x+q*.057,0,h),.022,8)
        for x in divisions(-w*.5+.128,w*.5-.128,.128):
            g.box(black,(x,0,.645),(.022,.033,.919))
        g.box(black,(0,0,.233),(w-.111,.046,.122))
        barricades[idx]=g
    for j in range(count):
        f=(j+.5)/count
        barricades[idx].show('观众隔离 · 单元栏',gate,(a[0]+f*dx,a[1]+f*dy,-2.82),t)
for side in (-1,1):
    for d0,d1 in ((13.38,33.),(34.17,62.47)):rails((side*5.16,d0),(side*5.16,d1))
    rails((side*5.16,13.38),(side*37.71,13.38))
    rails((side*37.71,13.38),(side*37.71,37.84))
    rails((side*37.71,37.84),(side*48.33,37.84))
    rails((side*48.33,37.84),(side*48.33,13.02))
rails((-5.16,62.47),(5.16,62.47))

# Ground lights: one shared fixture geometry per body, a separate pan pedestal
# and input loom. The optical exit, not the centre of the base, matches the bank.
def ground_fixture(tip=False):
    g=G()
    # Shock-isolated base, cast corners and recessed grip handles.
    for x in (-.227,.227):
        for d in (-.106,.106):
            g.cyl(gasket,(x,d,0),(x,d,.023),.033,12)
            g.cyl(black,(x,d,.023),(x,d,.03),.031,12)
        g.pipe(steel,[(x*.98,-.123,.062),(x*1.33,-.119,.065),(x*1.39,-.092,.066),
                      (x*1.39,.092,.066),(x*1.33,.119,.065),(x*.98,.123,.062)],.014,9)
        g.cyl(gasket,(x*1.39,-.085,.066),(x*1.39,.085,.066),.018,12)
    g.slab(black,(0,0,.039),(.57,.353,.026),.042,4,.004)
    g.slab(skin,(0,0,.076),(.553,.348,.061),.047,4,.008)
    g.slab(black,(0,0,.112),(.527,.323,.021),.052,4,.005)
    for i in (-1,1):
        for j in range(8):g.box(dark,(.129*i+i*.014*j,.1745,.077),(.008,.004,.034))
        for d in (-.137,.137):g.bolt((i*.218,d,.1227),Z,.0061)
    g.slab(dark,(0,.174,.078),(.224,.008,.05),.009,2,.002)
    g.box(glass,(-.041,.1787,.078),(.106,.003,.034))
    for j in range(3):
        g.box(green,(-.068+j*.008,.181,.077),(.005,.001,.009+j*.004))
    for j in range(4):
        x=.029+.019*j
        g.cyl(skin,(x,.179,.078),(x,.185,.078),.007,9)
        g.cyl(tape if j!=3 else blue,(x,.185,.078),(x,.186,.078),.004,8)
    # Power-in, power-through and two recessed signal connections.
    for i,x in enumerate((-.101,-.045,.042,.099)):
        g.box(dark,(x,-.1754,.077),(.046,.005,.046))
        g.cyl(blue if i==0 else alloy,(x,-.178,.077),(x,-.186,.077),.017,14)
        g.cyl(dark,(x,-.186,.077),(x,-.187,.077),.0136,12)
        if i in (0,2):
            g.cyl(black,(x,-.186,.077),(x,-.208,.077),.0125,12)
            g.cyl(blue if not i else red,(x,-.198,.077),(x,-.202,.077),.013,12)
        else:
            for a in (0,2.1,4.2):g.cyl(gold,(x+.007*cos(a),-.186,.077+.007*sin(a)),(x+.007*cos(a),-.19,.077+.007*sin(a)),.0017,6)
    g.lathe(steel,(0,0,.121),Z,[(0,.152),(.014,.155),(.018,.148),(.025,.14)],28)
    g.lathe(black,(0,0,.144),Z,[(0,.143),(.012,.143),(.017,.122)],28)
    g.ring(alloy,(0,0,.145),Z,.142,.0035,27,5)
    for i in range(6):
        a=tau*i/6;g.cyl(bright,(.12*cos(a),.12*sin(a),.16),(.12*cos(a),.12*sin(a),.163),.005,7)
    pedestal=g;g=G()
    # Separate rotating U-shaped yoke. Pivot is at local height .450.
    g.slab(black,(0,0,.177),(.486,.142,.045),.049,4,.008)
    for side in (-1,1):
        x=side*.217
        g.slab(skin,(x,0,.316),(.067,.128,.283),.018,4,.014)
        g.lathe(skin,(x,0,.45),X,[(-.034,.073),(-.03,.083),(.03,.083),(.034,.073)],20)
        g.lathe(black,(x,0,.45),side*X,[(.033,.069),(.042,.068),(.048,.061),(.050,.046)],24)
        g.cyl(steel,(x+side*.05,0,.45),(x+side*.052,0,.45),.046,20)
        g.cyl(alloy,(x+side*.053,0,.45),(x+side*.054,0,.45),.023,16)
        g.cyl(black,(x+side*.054,0,.45),(x+side*.056,0,.45),.014,6)
        g.cyl(steel,(x-side*.033,0,.45),(side*.152,0,.45),.045,16)
        for i in range(5):
            a=tau*i/5;g.cyl(alloy,(x+side*.048,.052*sin(a),.45+.052*cos(a)),(x+side*.051,.052*sin(a),.45+.052*cos(a)),.0046,7)
        for j in range(4):g.box(black,(side*.251,0,.233+j*.014),(.004,.081,.006))
        g.box(black,(side*.251,0,.343),(.003,.092,.071))
        g.box(alloy,(side*.253,-.028,.34),(.001,.006,.038))
        g.box(alloy,(side*.253,-.017,.34),(.001,.006,.038))
        g.box(tape,(side*.254,.013,.34),(.001,.039,.011))
    yoke=g;g=pedestal
    # Strain-relieved loom enters the cable cup, fixed to the same stage section.
    for j,x in enumerate((-.101,.042)):
        d=(-.224-.017*j) if tip else (-.312-.033*j)
        g.pipe(cord,path6((x,-.208,.077),(x,-.255,.077),(.093+j*.038,d,.009),(.239+j*.036,d,.009)),.0085-j*.0018,8)
        g.pipe(cord,path6((.239+j*.036,d,.009),(.349+j*.03,d,.009),(.393,-.236 if tip else -.31,.02),(.393,-.205 if tip else -.241,.007)),.0085-j*.0018,8)
    g.slab(black,(.39,-.216 if tip else -.248,.004),(.129,.098,.008),.012,2,.002)
    g.slab(gasket,(.39,-.218 if tip else -.254,.009),(.092,.047,.007),.012,2,.002)
    for x in (.339,.44):g.cyl(bright,(x,-.225,.008),(x,-.225,.011),.006,7)
    return g,yoke
def head_proto():
    g=G()
    # Optical axis is local +depth. Optical centre is 0.24 m from the trunnion.
    g.lathe(skin,(0,0,0),Y,[(-.224,.109),(-.207,.136),(-.171,.156),(-.093,.171),(.03,.173),(.072,.168),(.105,.161),(.197,.16),(.221,.156)],32)
    g.lathe(black,(0,0,0),Y,[(-.247,.105),(-.239,.122),(-.209,.138)],27)
    for r,y in ((.042,-.248),(.068,-.248),(.091,-.249),(.107,-.247)):
        g.ring(steel,(0,y,0),Y,r,.003,24,5)
    g.cyl(dark,(0,-.246,0),(0,-.248,0),.098,26)
    for j in range(6):
        a=tau*j/6;g.bar(steel,(0,-.25,0),(.102*cos(a),-.25,.102*sin(a)),.006)
    g.cyl(black,(0,-.247,0),(0,-.254,0),.028,12)
    for i in range(14):
        a=tau*(i+.5)/14;d=V((cos(a),0,sin(a)));at=lambda y,r:d*r+Y*y
        g.bar(black,at(-.189,.154),at(-.087,.172),.013,.009)
        g.bar(dark,at(-.164,.165),at(-.094,.174),.005,.005)
        g.bar(black,at(.089,.164),at(.159,.161),.008)
    for y,r,w,m in ((-.078,.171,.005,black),(.079,.165,.005,steel),(.174,.159,.007,black),(.186,.159,.004,alloy),(.197,.16,.006,black)):
        g.ring(m,(0,y,0),Y,r,w,32,6)
    for s in (-1,1):
        g.cyl(steel,(s*.159,0,0),(s*.177,0,0),.057,16)
        g.cyl(black,(s*.177,0,0),(s*.185,0,0),.041,16)
    # Cone-shaped lens hood, retaining ring, interference glass, central optical face.
    g.lathe(black,(0,0,0),Y,[(.205,.164),(.226,.165),(.237,.162),(.239,.144),(.227,.141),(.225,.135)],40,True,False)
    g.cyl(glass,(0,.22,0),(0,.227,0),.141,40)
    g.ring(alloy,(0,.234,0),Y,.139,.003,40,5)
    g.lathe(lens,(0,0,0),Y,[(.227,.124),(.232,.116),(.237,.093),(.24,.051)],36)
    g.ring(glass,(0,.232,0),Y,.127,.005,36,5)
    for i in range(10):
        a=tau*i/10;x=.152*cos(a);z=.152*sin(a)
        g.cyl(alloy,(x,.238,z),(x,.2399,z),.0041,7)
    return g
def mount_heads():
    base,yoke=ground_fixture();other,_=ground_fixture(True);body=head_proto()
    brackets=G();anchors=[]
    for idx,lamp in enumerate(catalog['lamps']):
        b=lamp['bank'];x,y,z=lamp['p']
        if b<6:continue
        s=1 if x>0 else -1
        dx,dy,dh=(0.,1.,.48) if b<8 else (.92*s,.12,.42) if b<10 else (-.54*s,.62,.64)
        n=V((dx,dy,dh)).normalized();yaw=-atan2(n.x,n.y)
        tip=b in (8,9) and z>51
        lens_pt=V((x+(.48*s if tip else 0),z,y+.21))
        pivot=lens_pt-n*.24;foot=V((pivot.x,pivot.y,0))
        if tip:
            # Outboard brackets clear the moving saddle across its full travel.
            for j in (-.28,.28):
                t=pivot.y+j
                brackets.box(black,(s*3.994,t,-.429),(.13,.084,.723))
                brackets.bar(steel,(s*4.028,t,-.761),(s*4.452,t,-.041),.072)
                for h in (-.171,-.718):brackets.bolt((s*4.064,t,h),s*X,.018)
            brackets.box(steel,(s*4.184,pivot.y,-.033),(.734,1.13,.066))
            brackets.box(black,(s*4.245,pivot.y,-.086),(.598,1.066,.056))
            for q in (-1,1):brackets.box(alloy,(s*4.245,pivot.y+.548*q,-.041),(.579,.02,.049))
        if pivot.z>.45+.001:
            foot.z=pivot.z-.45
            brackets.slab(steel,foot-Z*.015,(.59,.369,.03),.039,3,.004)
            brackets.slab(black,foot+V((.225,-.266,-.015)),(.489,.213,.03),.012,2,.002)
        label=f'{b+1:02d}.{idx+1:03d}'
        (other if tip else base).show('灯座 · '+label,heads,foot,yaw)
        fork=yoke.show('转臂 · '+label,heads,foot,yaw); fork['臂号']=idx
        o=body.show('地灯 · '+label,heads,pivot,yaw)
        o.rotation_euler[0]=-atan2(n.z,hypot(n.x,n.y))
        o['灯位']=idx;o['灯区']=b
        anchors.append((o,co(lens_pt)))
    brackets.show('固定侧架 · 避让中轴升降台',heads)
    return anchors
anchors=mount_heads()

# Perforated metal fronts are optical masks. Diaphragms, horns, suspension and
# cabinet sides are separate geometry, so close and oblique views remain valid.
def grille(name,c,slope):
    m=finish(name,c,.61,.381,.00028)
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.location=(78,-180)
    L=nt.links.new;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    coord=newnode(nt,'TexCoord',-1340,-486)
    uv=newnode(nt,'VectorMath',-1118,-547);uv.operation='MULTIPLY';uv.inputs[1].default_value=(1.,slope,0.)
    L(coord.outputs['Object'],uv.inputs[0]);holes=newnode(nt,'TexVoronoi',-831,-501)
    holes.voronoi_dimensions='2D';holes.distance='EUCLIDEAN';holes.inputs['Scale'].default_value=165.
    holes.inputs['Randomness'].default_value=0.
    L(uv.outputs[0],holes.inputs[0])
    scale=newnode(nt,'MapRange',-582,-519);scale.inputs[1].default_value=.346;scale.inputs[2].default_value=.39
    scale.inputs[3].default_value=.97;scale.inputs[4].default_value=0
    L(holes.outputs[0],scale.inputs[0])
    mask=newnode(nt,'BsdfTransparent',354,202);mix=newnode(nt,'MixShader',640,-4)
    L(scale.outputs[0],mix.inputs[0]);L(p.outputs[0],mix.inputs[1]);L(mask.outputs[0],mix.inputs[2])
    L(mix.outputs[0],out.inputs[0]);out.location=(891,-2);return m
perf=grille('舞台返听 · 冲孔铝网',0x292f39,1.53)
submesh=grille('近场声道 · 冲孔网',0x202630,1.)
def diaphragm(g,p,axis,r):
    p=V(p);u,v,w=basis(axis)
    g.lathe(black,p,w,[(-.064*r,r),(-.052*r,r*.935),(.0,r*.855)],24,True,False)
    g.ring(gasket,p,w,.825*r,.077*r,26,6)
    g.lathe(dark,p,w,[(-.25*r,.09*r),(-.221*r,.374*r),(-.014*r,.805*r)],28,True,False)
    g.lathe(black,p,w,[(-.202*r,.343*r),(-.11*r,.264*r),(-.059*r,.115*r)],22)
def handle(g,p,side,size=1.):
    p=V(p);x=side*X
    g.box(steel,p,(.008,.177*size,.099*size))
    g.box(dark,p+x*.006,(.006,.151*size,.083*size))
    g.cyl(skin,p+x*.018-Y*(.073*size),p+x*.018+Y*(.073*size),.012*size,10)
    for s in (-1,1):
        g.box(black,p+x*.011+Y*(.072*size*s),(.032,.016,.052))
        for j in (-1,1):g.cyl(bright,p+Y*(.076*size*s)+Z*(.038*size*j),p+x*.011+Y*(.076*size*s)+Z*(.038*size*j),.0038,6)
def wedge():
    g=G()
    # 12-inch coaxial wedge, with a compression horn beside the woofer.
    for s in (-1,1):
        for y in (-.113,.178):
            g.cyl(gasket,(s*.249,y,0),(s*.249,y,.024),.029,10)
    path=[(-.192,.02),(.221,.02),(.246,.043),(.246,.325),(.215,.354),(.192,.354),(-.192,.028)]
    g.loft(wood,[[(x,d,h) for d,h in path] for x in (-.33,.33)])
    for s in (-1,1):
        h=[(-.198,.019),(.227,.019),(.25,.044),(.25,.328),(.214,.361),(.177,.361),(-.198,.046)]
        g.loft(black,[[(x,d,z) for d,z in h] for x in sorted((s*.331,s*.342))])
        handle(g,(s*.344,.111,.131),s)
        g.box(steel,(s*.258,.246,.166),(.059,.01,.156))
        for i in (0,1):
            g.cyl(black,(s*.258,.251,.132+i*.065),(s*.258,.262,.132+i*.065),.023,14)
            g.cyl(blue,(s*.258,.261,.132+i*.065),(s*.258,.269,.132+i*.065),.016,14)
    axes=tilt(atan2(.315,.375));u,v,w=axes;p=V((0,-.009,.206))
    g.box(dark,p-w*.014,(.644,.484,.016),axes)
    diaphragm(g,p-X*.098+w*.011,w,.169)
    h=p+X*.193+w*.009
    g.slab(skin,h,(.213,.241,.028),.034,3,.005,axes)
    g.slab(dark,h+w*.016,(.192,.217,.009),.028,4,.003,axes)
    g.slab(black,h+w*.023,(.118,.096,.009),.02,3,.003,axes)
    for k in (-1,0,1):g.box(steel,h+w*.026+v*(k*.054),(.175,.006,.005),axes)
    g.slab(perf,p+w*.045,(.641,.471,.003),.019,3,0.,axes)
    for s in (-1,1):
        g.box(black,p+w*.023+u*.319*s,(.016,.477,.058),axes)
        g.box(skin,p+w*.023+v*.232*s,(.638,.016,.057),axes)
        for y in (-.219,0,.219):g.bolt(p+w*.052+u*.318*s+v*y,w,.0041)
    g.box(steel,p+v*(-.192)+w*.049+u*.228,(.099,.031,.004),axes)
    for j in range(3):g.box(alloy,p+v*(-.192)+w*.052+u*(.212+.01*j),(.005,.014,.002),axes)
    # Low slack loop to a recessed patch point behind the monitor.
    g.cyl(skin,(.258,.269,.132),(.258,.309,.132),.016,12)
    g.cyl(red,(.258,.289,.132),(.258,.296,.132),.017,12)
    lead=path6((.258,.309,.132),(.258,.4,.132),(.192,.479,.012),(.113,.481,.01))
    lead+=path6(lead[-1],(-.199,.488,.008),(-.239,.32,.008),(-.417,.329,.009))[1:]
    g.pipe(cord,lead,.009,8);g.slab(black,(-.415,.329,.006),(.129,.092,.012),.019,3,.003)
    g.box(gasket,(-.415,.329,.013),(.082,.033,.004))
    return g
def ground_cab():
    g=G();center=V((0,.012,.302))
    g.slab(wood,center,(1.413,.681,.56),.042,3,.012)
    for s in (-1,1):
        for d in (-.247,.263):
            g.box(gasket,(.57*s,d,.012),(.108,.106,.024))
            g.box(steel,(.57*s,d,.584),(.125,.131,.004))
        for d in (-.154,.178):handle(g,(.707*s,d,.302),s,1.23)
        g.box(black,(s*.694,.295,.302),(.023,.253,.518))
        diaphragm(g,(.315*s,.377,.307),Y,.233)
        for i in range(3):
            x=s*(.593+i*.026)
            g.box(dark,(x,.355,.30),(.021,.024,.394))
    g.slab(submesh,(0,.407,.302),(1.364,.519,.003),.041,3,0.,(X,-Z,Y))
    for s in (-1,1):
        g.box(steel,(s*.68,.402,.302),(.024,.036,.517))
        g.box(black,(0,.382,.302+s*.256),(1.344,.079,.019))
        for k in range(7):
            g.cyl(alloy,(-.612+.204*k,.417,.302+s*.255),(-.612+.204*k,.424,.302+s*.255),.005,6)
        g.box(steel,(s*.39,.421,.059),(.076,.005,.051))
    g.box(steel,(.0,.412,.299),(.086,.019,.043))
    g.box(alloy,(.0,.423,.30),(.043,.005,.012))
    return g
def fill_box():
    g=G()
    g.slab(wood,(0,.023,.0),(.883,.421,.282),.033,3,.009)
    g.box(dark,(0,.238,0),(.859,.022,.264))
    for s in (-1,1):diaphragm(g,(s*.247,.252,0),Y,.11)
    g.box(skin,(0,.265,0),(.159,.013,.159))
    g.box(dark,(0,.275,0),(.136,.009,.118))
    g.box(submesh,(0,.284,0),(.862,.003,.268))
    for s in (-1,1):
        g.box(steel,(s*.438,.16,0),(.019,.276,.278))
        g.box(black,(0,.25,s*.132),(.883,.081,.018))
        g.box(black,(s*.369,-.207,.071),(.08,.051,.22))
        g.bar(alloy,(s*.369,-.207,-.041),(s*.369,-.292,.262),.053)
        g.bar(black,(s*.371,-.195,.146),(s*.369,-.295,.256),.047)
        g.box(steel,(s*.369,-.268,.23),(.125,.102,.128))
        # 每侧后吊架咬合台口通长梁，伸入裙幕背面。
        g.box(black,(s*.369,-.344,.282),(.097,.123,.086))
        g.box(steel,(s*.369,-.348,.423),(.077,.059,.318))
        g.box(alloy,(s*.369,-.339,.562),(.125,.064,.061))
        g.cyl(bright,(s*.369,-.306,.537),(s*.369,-.286,.537),.014,8)
        g.cyl(bright,(s*.369,-.216,.214),(s*.369,-.2,.214),.019,7)
    return g
monitor=wedge();woofer=ground_cab();fill=fill_box()
for s in (-1,1):
    for k in (1,5,10,14,18):
        x=(4.63+1.784*(k+.5))*s
        monitor.show('返听 · 台唇',audio,(x,10.593,0),-s*(.045 if k>4 else .094))
    for d in (20.33,31.64):
        monitor.show('返听 · 短台',audio,(s*46.26,d,0),-s*pi*.5)
    for x in (10.16,23.9,35.51):
        for k in range(2):woofer.show('双低音 · 近场',audio,(x*s,12.411,-2.82+.586*k))
        fill.show('前区补声',audio,(x*s,12.343,-.81))
    for d in (20.63,33.47,46.52):
        fill.show('长台补声',audio,(s*4.243,d,-.763),-s*pi*.5)
# Physical alignment check independent of world transform and camera.
bpy.context.view_layer.update()
errors=[(ob.matrix_local @ V((0.,0.,.24))-V(pt)).length for ob,pt in anchors]
assert len(errors)==72 and max(errors)<.00001
main['地灯数']=len(errors);main['最大出光误差_米']=max(errors)
main['说明']='保留二十一组原升降父级。中央剪叉按固定杆长联动。地面设备与背台支承按可见结构估算。'
print('DECK',len(main.all_objects),'objects',len(anchors),'lenses. Max delta:',max(errors),flush=True)
