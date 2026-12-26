"""跑道上的两座转播站。应在修改舞台侧屏尺寸之前对精修版运行。
保留舞台的屏幕调度、材质和节点组，分离本地网格，从原屏取独立 UV。
"""
def build_relay_stations():
    import bpy, math
    from mathutils import Vector as V
    D=bpy.data
    O=D.objects
    sc=bpy.context.scene
    flag='跑道转播屏'
    label='26  /  '+flag
    if D.collections.get(label):
        return
    desk=next(x for x in sc.objects if '自定义属性' in x.name and '30 左侧竖屏画面' in x)
    desk[flag]=True
    desk.id_properties_ui(flag).update(default=True, description='开启跑道两座转播屏与支架，分别跟随左右侧屏的画面')
    grp=D.collections.new(label)
    sc.collection.children.link(grp)
    root=O['wall29'].parent
    def link(o,par,col):
        col.objects.link(o)
        o.parent=par
        if o.type=='MESH':
            for key in ('hide_render','hide_viewport'):
                d=o.driver_add(key).driver
                d.type='SCRIPTED'
                var=d.variables.new()
                var.name='enabled'
                var.type='SINGLE_PROP'
                t=var.targets[0]
                t.id=desk
                t.data_path='["'+flag+'"]'
                d.expression='not enabled'
        return o
    def coat(name,rgb,metal,rough):
        m=D.materials.new('转播站  /  '+name)
        m.use_nodes=True
        c=tuple(((int(rgb[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
        m.diffuse_color=c
        m.metallic=metal
        m.roughness=rough
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        for k,v in (('Base Color',c),('Metallic',metal),('Roughness',rough)):
            p.inputs[k].default_value=v
        return m
    paint=coat('黑色钢构','242932',.64,.39)
    soft=coat('地脚防滑层','10121a',.02,.82)
    steel=coat('热镀锌连接件','747f91',.77,.32)
    dull=coat('铝合金桁架','424c5a',.72,.42)
    cloth=coat('哑光黑色围布','14141b',.0,.93)
    nodes=cloth.node_tree.nodes
    out=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    out.inputs['Sheen Weight'].default_value=.084
    out.inputs['Specular IOR Level'].default_value=.16
    class Parts:
        def __init__(s):
            s.v=[]; s.f=[]; s.m=[]; s.i=[]; s.smooth=[]
        def face(s,mat,ids,smooth=False):
            if mat not in s.m:s.m.append(mat)
            s.f.append(list(ids)); s.i.append(s.m.index(mat)); s.smooth.append(smooth)
        def box(s,m,p,dim):
            n=len(s.v)
            for a,b,c in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
                s.v.append(tuple(p[i]+t*dim[i]*.5 for i,t in enumerate((a,b,c))))
            for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                s.face(m,[n+i for i in f])
        def tube(s,m,a,b,r,n=8):
            u,v=V(a),V(b); d=(v-u).normalized(); x=d.orthogonal().normalized(); y=d.cross(x)
            k=len(s.v)
            for p in [u,v]:
                for j in range(n):
                    t=j*math.tau/n
                    s.v.append(tuple(p+r*(math.cos(t)*x+math.sin(t)*y)))
            for j in range(n):
                i=(j+1)%n
                s.face(m,(k+j,k+i,k+i+n,k+j+n),True)
            s.face(m,reversed(range(k,k+n))); s.face(m,range(k+n,k+2*n))
        def mesh(s,name):
            me=D.meshes.new('转播站  /  '+name)
            me.from_pydata(s.v,[],s.f)
            for m in s.m:me.materials.append(m)
            me.polygons.foreach_set('material_index',s.i)
            me.polygons.foreach_set('use_smooth',s.smooth)
            me.update()
            return me
    g=Parts()
    # 双轨底梁、四处调平脚及压载箱。支撑框限定在内场座椅之外。
    for s in (-1,1):
        x=2.1*s
        for z in (-.43,-2.58):
            g.box(soft,(x,.023,z),(.81,.046,.618))
            g.box(steel,(x,.060,z),(.71,.028,.55))
            g.tube(dull,(x,.074,z),(x,.192,z),.079)
            g.tube(steel,(x,.107,z),(x,.132,z),.117,6)
        g.box(paint,(x,.241,-1.49),(.24,.132,2.79))
        g.box(dull,(x,.322,-1.49),(.434,.046,2.80))
        g.box(paint,(x,.832,-2.26),(1.13,.965,1.12))
        for t in (-1,1):
            g.box(dull,(x+t*.483,.837,-2.26),(.072,.987,1.15))
            g.box(steel,(x+t*.483,.847,-2.837),(.098,.116,.024))
        g.box(soft,(x,.875,-2.824),(.262,.138,.012))
        g.tube(steel,(x-.1,.907,-2.844),(x+.1,.907,-2.844),.013)
        # 桁架立柱，交错腹杆，背部斜撑及耳板。
        for i in (-1,1):
            for j in (-1,1):
                a=x+i*.221; d=-.774+j*.221
                g.tube(dull,(a,.345,d),(a,10.272,d),.037)
                for h in (.363,3.649,6.94,10.226):
                    g.tube(steel,(a,h,d),(a,h+.05,d),.048)
                for k in range(15):
                    y=.391+k*.656
                    if i==1:
                        g.tube(dull,(x+.221*(-1)**k,y,d),(x-.221*(-1)**k,y+.656,d),.018,6)
                    if j==1:
                        g.tube(dull,(a,y,-.774+.221*(-1)**k),(a,y+.656,-.774-.221*(-1)**k),.017,6)
        g.box(dull,(x,.354,-.774),(.56,.04,.56))
        for t in (-1,1):
            a=x+t*.19
            g.tube(paint,(a,1.315,-2.63),(a,6.96,-1.001),.057)
            g.tube(dull,(a,1.34,-2.61),(a,2.55,-1.),.032)
            g.tube(steel,(a-.061,6.94,-1.014),(a+.061,6.94,-1.014),.071)
    # 屏框下承梁与上背梁，固定架从背板接到桁架正弦杆。
    for h in (.43,1.405,3.258,5.492,7.756,10.112):
        g.box(paint,(0,h,-.486),(5.932,.149,.149))
        for x in (-2.72,-2.1,-1.19,0,1.19,2.1,2.72):
            if h>1.5:g.box(dull,(x,h,-.293),(.144,.222,.265))
            g.tube(steel,(x,h,-.554),(x,h,-.59),.026,6)
    g.box(paint,(0,1.466,-.223),(6.071,.166,.55))
    g.box(dull,(0,1.551,-.184),(6.053,.018,.388))
    g.box(paint,(0,.139,-.112),(6.038,.065,.08))
    for x in (-2.98,2.98):
        g.box(paint,(x,.788,-.182),(.072,1.345,.182))
        for y in (.14,1.371):
            g.tube(paint,(x,y,-.115),(x,y,-2.81),.041)
        g.tube(paint,(x,.114,-2.81),(x,1.412,-2.81),.039)
        g.tube(dull,(x,1.37,-2.81),(x*.7,1.31,-2.64),.032)
    stand=g.mesh('桁架与落地座')
    g=Parts()
    # 有几何褶皱的前围布，两侧折返至压载箱后部。
    def drape(origin,direction,ahead,width,folds):
        for j in range(8):
            v=j/7
            for i in range(folds*9+1):
                u=i/(folds*9)
                t=math.tau*(folds*u+.147*math.sin(17*u+v*.37)+.027*math.cos(2.1*u+4.7*v))
                waved=(math.sin(t)+.22*math.sin(2*t+.3))*(.035-.021*v)*math.sin(math.pi*u)**.2
                y=.067+1.433*v+.011*(1-v)*math.sin(3*t+.19)-.012*v*abs(math.sin(math.pi*u*8))
                g.v.append(tuple(origin+direction*(u*width)+V((0,y,0))+ahead*waved))
                if i and j:
                    k=len(g.v)-1;n=folds*9+1
                    g.face(cloth,(k-n-1,k-n,k,k-1),True)
        for i in range(folds//3+1):
            p=origin+direction*(width*i/(folds//3))+V((0,1.412,0))
            g.tube(dull,p-ahead*.024,p+ahead*.032,.016)
    drape(V((-3.049,0,.054)),V((1,0,0)),V((0,0,1)),6.098,36)
    drape(V((3.049,0,.054)),V((0,0,-1)),V((1,0,0)),2.902,15)
    drape(V((-3.049,0,-2.848)),V((0,0,1)),V((-1,0,0)),2.902,15)
    curtain=g.mesh('黑色围幕')
    # 三维坐标沿用舞台父级的 Y 向上约定。场地图比例及视差推估，非施工图。
    for side,idx,where in [(-1,29,'左'),(1,30,'右')]:
        src=O['wall'+str(idx)]
        col=D.collections.new('跑道  /  '+where+'侧转播')
        grp.children.link(col)
        par=link(O.new('转播屏座  /  '+where,None),root,col)
        par.location=(side*25.95,-2.82,112.10)
        par.rotation_euler.y=side*.47
        par.empty_display_size=.45
        par['尺寸说明']='约 6 × 9 米，屏底离地 1.56 米。位置及朝向依看台视差估设'
        link(O.new('落地钢架  /  '+where,stand),par,col)
        link(O.new('遮挡帷幕  /  '+where,curtain),par,col)
        bank=link(O.new('转播箱体  /  '+where,None),par,col)
        bank.location=(0.,6.06,0.)
        bank.scale=(.5,9./21.3,.565)
        bank.empty_display_size=.31
        for part in src.children:
            if part.type!='MESH':continue
            ob=part.copy()
            ob.data=part.data.copy()
            ob.name='转播组件  /  '+where+' · '+part.name.rsplit('/',1)[-1].strip()
            ob.data.name=ob.name
            if '屏幕编号' in ob:
                del ob['屏幕编号']
                ob['转播来源']=idx
                ob.name='跑道转播画面  /  '+where
                ob.data.name=ob.name
                # 半米拼箱随本地尺寸更新，保留原生和画幅 UV 以及调度节点。
                uv=ob.data.uv_layers.get('模组')
                if uv:
                    for it in uv.uv:
                        it.vector.x*=12./24.
                        it.vector.y*=18./43.
            link(ob,bank,col)
    desk.update_tag()
    bpy.context.view_layer.update()
    print('RELAY',len(grp.all_objects),'objects / two stations',flush=True)
if __name__=='__main__':
    build_relay_stations()
