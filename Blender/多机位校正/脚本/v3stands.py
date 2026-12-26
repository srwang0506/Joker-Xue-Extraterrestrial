"""补充被舞台遮住的三层观众席和屋盖。依照精修版的椭圆分区对位。
14 日包厢与 17 日高位用于配色和轮廓。席位、入口及看台的数量按预演等分。
在照明.py 之后运行。本模块不改变灯、机位、舞台或总控的时刻表。
"""
def stands():
    import bpy, random
    from math import sin,cos,tau,pi,atan2
    from mathutils import Vector as V, Matrix as M
    import numpy as np
    D=bpy.data; O=D.objects; sc=bpy.context.scene
    title='32  /  国家体育场 · 背场看台与屋盖'
    if D.collections.get(title):return
    tg=O['同步  /  鸟巢场补充轨']
    desk=next(o for o in sc.objects if '42 自然天光' in o)
    parent=O['birdNest']
    out=D.collections.new(title);sc.collection.children.link(out)
    out.color_tag='COLOR_08'
    def make(name,me):
        ob=O.new(name,me);out.objects.link(ob);ob.parent=parent;return ob
    def track(sock,f):
        d=sock.driver_add('default_value').driver; d.type='SCRIPTED'
        for name,id_,key in [('sun',tg,'天光'),('gain',desk,'42 自然天光')]:
            item=d.variables.new();item.name=name;item.type='SINGLE_PROP'
            item.targets[0].id=id_;item.targets[0].data_path='["'+key+'"]'
        d.expression=str(f)+'*sun*gain'
    def lin(h):
        return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
    def surface(name,hexrgb,day=0.,metal=0.,rough=.65):
        mat=D.materials.new('看台  /  '+name);mat.use_nodes=True
        mat.cycles.emission_sampling='NONE'
        mat.diffuse_color=lin(hexrgb);mat.roughness=rough;mat.metallic=metal
        t=mat.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        for k,v in [('Base Color',mat.diffuse_color),('Metallic',metal),('Roughness',rough),('Emission Color',mat.diffuse_color)]:
            p.inputs[k].default_value=v
        # 阴面天光反射只作用于画面，夜晚仍由现场灯光决定。
        if day:
            cam=t.nodes.new('ShaderNodeLightPath'); cam.location=(-780,-312)
            f=t.nodes.new('ShaderNodeMath');f.operation='MULTIPLY';f.location=(-437,-310)
            t.links.new(cam.outputs['Is Camera Ray'],f.inputs[1]);track(f.inputs[0],day)
            t.links.new(f.outputs[0],p.inputs['Emission Strength'])
        return mat
    class Mesh:
        def __init__(s):
            s.v=[];s.f=[];s.mat=[];s.i=[];s.sm=[]
        def face(s,m,ids,smooth=False):
            if m not in s.mat:s.mat.append(m)
            s.f.append(list(ids));s.i.append(s.mat.index(m));s.sm.append(smooth)
        def panel(s,m,*points):
            k=len(s.v);s.v.extend(points);s.face(m,range(k,len(s.v)))
        def box(s,m,pos,size,ang=0):
            k=len(s.v);rot=M.Rotation(ang,3,'Y');p=V(pos)
            for a,b,c in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
                s.v.append(p+rot@V((a*size[0]/2,b*size[1]/2,c*size[2]/2)))
            for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                s.face(m,[k+x for x in f])
        def rod(s,m,p,q,r,n=5):
            p=V(p);q=V(q);d=(q-p).normalized()
            h=d.orthogonal().normalized();w=d.cross(h);k=len(s.v)
            for pt in (p,q):
                for j in range(n):
                    a=j*tau/n;s.v.append(pt+r*(h*cos(a)+w*sin(a)))
            for j in range(n):
                u=(j+1)%n;s.face(m,(k+j,k+u,k+n+u,k+n+j),True)
            s.face(m,reversed(range(k,k+n)));s.face(m,range(k+n,k+2*n))
        def data(s,name):
            me=D.meshes.new(name)
            me.from_pydata(s.v,[],s.f)
            for m in s.mat:me.materials.append(m)
            me.polygons.foreach_set('material_index',np.asarray(s.i,dtype='i'))
            me.polygons.foreach_set('use_smooth',np.asarray(s.sm,dtype=bool))
            me.update()
            return me
        def show(s,name):return make(name,s.data(name))
    def b(a,r,y):return V(((66+r)*sin(a),y,38+(82+r)*cos(a)))
    def theta(a,r):return atan2((82+r)*sin(a),(66+r)*cos(a))
    def strip(g,m,a,c,r,y,h):
        g.panel(m,b(a,r,y),b(a,r,y+h),b(c,r,y+h),b(c,r,y))
    def walk(g,m,a,c,r,d,y):
        g.panel(m,b(a,r,y),b(a,d,y),b(c,d,y),b(c,r,y))
    def scatter(n,me,pos,rot):
        # 只生成点，座椅和分区台阶都以节点实例显示。
        points=D.meshes.new(n+' · 锚点')
        points.from_pydata(pos,[],[]);points.update()
        a=points.attributes.new('姿态','FLOAT_VECTOR','POINT')
        a.data.foreach_set('vector',np.asarray(rot,dtype='f').ravel())
        group=make(n,points);proto=make(n+' · 母件',me)
        proto.hide_render=True;proto.hide_set(True);proto.hide_select=True
        net=O['内场及看台  /  折叠座椅'].modifiers[0].node_group.copy()
        net.name=n+' · 保持实例'
        next(node for node in net.nodes if node.type=='OBJECT_INFO').inputs['Object'].default_value=proto
        md=group.modifiers.new('轻量实例','NODES');md.node_group=net
        return group
    rng=random.Random(20240714)
    powd=surface('深灰烤漆','30353b',.075,.32)
    metal=surface('铝合金栏杆','b0b5b4',.26,.51,.35)
    rim=surface('浅色混凝土','adada9',.40)
    pale=surface('浅灰踏面','e0ddcf',.59)
    recess=surface('门洞阴影','151822',.05)
    emerald=surface('疏散指示','57bf9d',.91)
    carbon=surface('包厢隔墙','1b212a',.085)
    windows=[surface('包厢玻璃 %d'%i,c,g,.42,.25) for i,(c,g) in enumerate([
        ('3d4955',.26),('2a3947',.23),('545d6a',.21),('4b3e32',.28),('324650',.32),('bd9062',.42)])]
    cladding=surface('弧廊衬板','6c6e71',.26)
    railblue=surface('侧缘蓝绿色包边','477e91',.3)
    light=surface('灯箱柔光罩','f4e6c8',1.64)
    orange=surface('内衬朱红','a32935',.18)
    tiers=[(0,-.7,.455),(15.3,9.3,.545),(30,21,.635)]
    pitch=tau/42
    # 现场下层以红色为主，中层红白杂色，最上层有更多灰白座椅。
    colors=[('朱砂','db3d3c',.57),('绛红','af2833',.5),('橙红','ed6153',.56),
            ('烟粉','eb877a',.44),('米白','e4e1d3',.39),('暖灰','b0aca7',.33)]
    shell=[surface(n,col,amt,.012,.39) for n,col,amt in colors]
    pointsets=[([],[]) for _ in colors]
    for t,(r,y,rise) in enumerate(tiers):
        for k in range(19):
            rad=r+k*.716+.36
            for j in range(14,28):
                n=round(pitch*.864*((66+rad)**2*cos((j+.5)*pitch)**2+(82+rad)**2*sin((j+.5)*pitch)**2)**.5/.504)
                for i in range(n):
                    a=(j+.101+.867*(i+.5)/n)*pitch
                    if 6<=k<=10 and (i<2 and j>14 or i>=n-2 and j<27):continue
                    # 下层红色成片，白色从两侧向上逐渐增加。
                    weights=[(60,24,13,1,1,1),(34,19,18,10,15,4),(13,9,16,18,29,15)][t]
                    ident=rng.choices(range(6),weights)[0]
                    pos,rot=pointsets[ident]
                    pos.append(b(a,rad,y+k*rise+.043));rot.append((0,theta(a,rad),0))
    for mi,(pos,rot) in enumerate(pointsets):
        g=Mesh();m=shell[mi]
        # 弯曲的一体注塑底托与靠背，顶部折回形成圆角帽檐。
        for y,z,half,dip in [( .392,-.233,.212,.012),(.371,-.137,.222,.021),(.374,.082,.225,.024),
                    (.423,.16,.224,.026),(.682,.188,.221,.035),(.821,.22,.202,.038),(.834,.25,.2,.036)]:
            k=len(g.v)
            for p in [-1,-.5,0,.5,1]:
                g.v.append((p*half,y+p*p*dip*(1 if y<.6 else -.29),z-p*p*dip))
            if k:
                for q in range(4):g.face(m,(k+q-5,k+q,k+q+1,k+q-4),True)
        g.box(m,(0,.349,-.034),(.412,.05,.276))
        g.box(powd,(0,.185,.05),(.094,.379,.111))
        g.box(powd,(0,.015,.05),(.315,.051,.196))
        scatter('固定席  /  '+colors[mi][0],g.data('防雨座椅 · '+colors[mi][0]),pos,rot)
    # 原有观众席保留全部锚点和内场折叠椅。仅在较高的看台席位叠加自然反光。
    old=O['内场及看台  /  折叠座椅 · 母件']
    m=old.data.materials[0].copy();old.data.materials[0]=m
    m.name='看台  /  已入座席位与内场'
    t=m.node_tree; L=t.links.new
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    geo=t.nodes.new('ShaderNodeNewGeometry');geo.location=(-1060,-240)
    sep=t.nodes.new('ShaderNodeSeparateXYZ');sep.location=(-817,-225);L(geo.outputs[0],sep.inputs[0])
    mask=t.nodes.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.inputs[1].default_value=-1.52
    mask.location=(-631,-290);L(sep.outputs[2],mask.inputs[0])
    mul=t.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-348,-286)
    L(mask.outputs[0],mul.inputs[0]);track(mul.inputs[1],.49)
    ci=t.nodes.new('ShaderNodeLightPath');ci.location=(-385,-667)
    gl=t.nodes.new('ShaderNodeMath');gl.operation='MULTIPLY';gl.location=(-128,-454)
    L(ci.outputs['Is Camera Ray'],gl.inputs[0]);L(mul.outputs[0],gl.inputs[1])
    L(gl.outputs[0],p.inputs['Emission Strength'])
    # 跨旧分区按实例色差连续过渡。内场折叠席的遮罩为零。
    info=t.nodes.new('ShaderNodeObjectInfo');info.location=(-1358,-318)
    ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(-811,-662)
    L(info.outputs['Random'],ramp.inputs[0])
    cc=ramp.color_ramp;cc.interpolation='CONSTANT'
    cc.elements[0].color=lin('b72130');cc.elements[1].color=lin('d2c8b4')
    for r0,c in [(.19,'e12e36'),(.51,'f14341'),(.72,'d43b31'),(.84,'f47965'),(.91,'dbb8a5'),(.962,'e1ded5')]:
        cc.elements.new(r0).color=lin(c)
    L(ramp.outputs[0],p.inputs['Emission Color'])
    m.cycles.emission_sampling='NONE'
    # 每层过道按椭圆径向展开。两侧扶手同踏步一起实例化。
    for t,(r,y,rise) in enumerate(tiers):
        for inside in (True,False):
            g=Mesh()
            width=1.02+.179*t
            height=rise/3
            for i in range(19*3):
                if inside and 18<=i<33:continue
                top=height*(i+1);d=i*.716/3
                g.box(pale,(0,top-height*.48-.06,d+.1195),(width,.968*height+.123,.239))
                g.box(rim,(0,top-.012,d+.022),(width+.013,.028,.048))
            if inside:
                # 开口朝向场内，长廊两侧随座席坡度逐级加宽。
                dd=6*.716-.044; floor=6*rise
                h=2.105+.121*t;w=2.23+.082*t
                g.box(recess,(0,floor+h*.5,dd+.112),(w,h,.203))
                g.box(metal,(0,floor+h+.063,dd+.05),(w+.214,.125,.334))
                g.box(powd,(0,floor+h-.119,dd-.072),(w,.239,.194))
                g.box(emerald,(0,floor+h-.122,dd-.175),(.55,.133,.017))
                g.box(pale,(0,floor+.036,dd-.203),(w,.068,.416))
                for side in (-1,1):
                    g.box(rim,(side*(w*.5+.045),floor+h*.5,dd+.013),(.181,h,.316))
                    g.rod(metal,(side*(w*.5+.054),floor+.054,dd-.16),(side*(w*.5+.054),floor+h-.09,dd-.16),.025)
                    for i in range(15):
                        g.box(pale,(side*(width*.5+.497),floor+(i+.5)*height-.045,dd+.12+i*.716/3),(.971,height+.077,.239))
                    g.rod(metal,(side*(w*.5+.182),floor+.864,dd),(side*(w*.5+.182),floor+rise*5+.864,dd+3.58),.028)
                # 遮蔽入口上方的原始阶面。
                g.panel(cladding,(-w*.5,floor+h,dd),(w*.5,floor+h,dd),(w*.5,floor+rise*5-.01,dd+3.59),(-w*.5,floor+rise*5-.01,dd+3.59))
            for start,end in ([(0,5.47),(11.15,18.39)] if inside else [(0,18.39)]):
                for side in (-1,1):
                    x=side*(width*.5-.039)
                    for r0 in np.linspace(start,end,1+int((end-start)/2.15)):
                        g.rod(metal,(x,r0*rise-.028,r0*.716),(x,r0*rise+.945,r0*.716),.019)
                    g.rod(metal,(x,start*rise+.94,start*.716),(x,end*rise+.94,end*.716),.026,6)
            angs=[(j+.034)*pitch for j in range(42) if (15<=j<=27)==inside]
            scatter('过道  /  %d层 · %s'%(t+1,'球门侧出入口' if inside else '观众区'),g.data('踏步与扶手'),
                    [b(a,r,y) for a in angs],[(0,a,0) for a in angs])
    # 用连续面连接前缘、包厢和吊顶下方。梁、玻璃隔断与腰线并排展开。
    g=Mesh()
    for j in range(168):
        a=j*tau/168;c=(j+1)*tau/168
        for level,(r,y,_) in enumerate(tiers):
            if level==0:
                strip(g,railblue,a,c,r-.328,y-1.26,.71)
                strip(g,rim,a,c,r-.343,y-.56,.21)
                continue
            strip(g,carbon,a,c,r-.331,y-1.87,1.87)
            strip(g,metal,a,c,r-.371,y-.048,.125)
            strip(g,railblue if level==2 else rim,a,c,r-.35,y-.382,.215)
            strip(g,orange if level==2 else cladding,a,c,r-.36,y-.479,.102)
            walk(g,cladding,a,c,r-.57,r+.05,y-.479)
            for f in range(3):
                lo=a+(c-a)*f/3;hi=lo+(c-a)*.311
                strip(g,rng.choice(windows[:5]),lo,hi,r-.344,y-1.596,1.055)
                strip(g,powd,hi,lo+(c-a)/3,r-.365,y-1.619,1.09)
            strip(g,metal,a,c,r-.38,y-1.632,.053)
            strip(g,powd,a,c,r-.362,y-1.808,.141)
        # 三层上缘的环廊与包厢，后墙遮住外壳支撑的空隙。
        h=35.97+7*sin(a)**2; h1=35.97+7*sin(c)**2
        R=43.655
        g.panel(cladding,b(a,R,32.28),b(a,R,h+.11),b(c,R,h1+.11),b(c,R,32.28))
        strip(g,carbon,a,c,R-.05,32.81,2.498)
        strip(g,metal,a,c,R-.19,33.02,.087)
        strip(g,powd,a,c,R-.098,35.249,.185)
        for f in range(3):
            lo=a+(c-a)*f/3;hi=lo+(c-a)*.315
            strip(g,rng.choice(windows),lo,hi,R-.125,33.139,2.035)
            strip(g,metal,hi,lo+(c-a)/3,R-.138,33.133,2.066)
            if (j+f)%5==0:strip(g,light,lo+.003,hi-.003,R-.151,35.021,.059)
        if j%2==0:g.rod(powd,b(a,R-.077,32.62),b(a,R-.077,h+.03),.108,6)
        walk(g,rim,a,c,43.47,R,32.95)
        g.rod(metal,b(a,R-.39,33.82),b(c,R-.39,33.82),.035)
    g.show('国家体育场  /  环廊、玻璃包厢及层间收边')
    # 白色声学内膜在旧金属屋架之下。斜向接缝和悬索构成连续鞍面。
    g=Mesh()
    skin=[surface('声学内膜 %02d'%i,c,.49,.01,.84) for i,c in enumerate(('bdc2c2','d6d4cc','d5d7d7','c3c7ca','c9cfce'))]
    upper=surface('天井白边','e0e5e5',.82,.03,.68)
    wire=surface('屋盖斜索','6b747e',.15,.42)
    perfor=surface('天井灯槽','292d32',.22,.18)
    def cap(a,r,adj=0):
        return b(a,r,35.97+7*sin(a)**2+(43.655-r)*.076+adj)
    N=132
    bands=[8.61,12.,20.6,29.4,36.08,43.655]
    for j in range(N):
        a=j*tau/N;c=(j+1)*tau/N
        for i,(u,v) in enumerate(zip(bands,bands[1:])):
            A=cap(a,u);B=cap(a,v);C=cap(c,v);E=cap(c,u)
            m=cap((a+c)*.5,(u+v)*.5,-.19)
            for q,(l,r1) in enumerate(((A,B),(B,C),(C,E),(E,A))):
                g.panel(skin[(j//4+i+q//2)%5],l,m,r1)
            g.rod(wire,cap(a,u,-.047),cap(a,v,-.047),.05 if j%3 else .086,5)
            if i>0:g.rod(wire,cap(a,u,-.037),cap(c,u,-.037),.044,5)
            if j%3!=2 and i>0:
                p,q=((A,C) if (j+i)%2==0 else (B,E))
                off=V((0,.057,0));g.rod(wire,p-off,m-off,.032);g.rod(wire,m-off,q-off,.032)
        u=bands[0]
        for y1,y2 in [(-.21,.11),(.11,1.06),(1.06,3.04)]:
            g.panel(upper,cap(a,u,y1),cap(a,u,y2),cap(c,u,y2),cap(c,u,y1))
        g.panel(upper,cap(a,u,3.04),cap(a,12.52,4.19),cap(c,12.52,4.19),cap(c,u,3.04))
        g.rod(metal,cap(a,u-.06,1.022),cap(c,u-.06,1.022),.039)
        if j%6 in (2,3,4):
            l,r1=(.22,.22) if j%6==3 else ((.71,.24) if j%6==2 else (.24,.71))
            g.panel(perfor,cap(a,u-.068,l),cap(a,u-.068,.883),cap(c,u-.068,.883),cap(c,u-.068,r1))
            for f in range(3):
                x=a+(c-a)*(f+.5)/3
                g.rod(metal,cap(x,u-.09,.686),cap(x,u-.21,.686),.131,7)
                g.rod(light,cap(x,u-.209,.686),cap(x,u-.234,.686),.109,7)
        if j%4==0:
            h=cap(a,14.3,-.62)
            for d in (-.008,.008):
                g.rod(metal,cap(a+d,14.3,-.097),h,.04)
            g.box(cladding,h,(1.27,.29,.777),theta(a,14.3))
            g.box(light,h-V((0,.162,0)),(1.15,.035,.706),theta(a,14.3))
    g.show('国家体育场  /  鞍形吸声内膜、斜索与天井')
    sc['背场看台补充']='三层固定座椅、分区踏步、入口、包厢及屋顶声学内膜，按照片和分区推估'
    bpy.context.view_layer.update()
    print('STANDS',sum(len(p[0]) for p in pointsets),'seats /',len(out.objects),'objects /',sum(len(o.data.polygons) for o in out.objects),'unique faces',flush=True)
if __name__=='__main__':stands()
