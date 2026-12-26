"""舞台侧屏、灯墙与顶排灯的无源安装件。适用于已校正的 2024 北京场。
场内坐标仍为 Y 向上、Z 朝观众。尺寸以原舞台固定构件为基准，部件是预演近似。
仅创建新集合、材质及几何体。无外部依赖，不改动原灯、屏、摄影机及节目数据。
"""
def build_rig():
    import bpy
    from mathutils import Vector as V
    from math import tau, sin, cos, pi
    from array import array
    D=bpy.data; O=D.objects
    scene=bpy.context.scene
    label='42  /  屏架 · 支座、配线与固定件'
    if D.collections.get(label):return
    signs=(-1,1)
    X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
    def group(name,par):
        g=D.collections.new(name);par.children.link(g);return g
    top=group(label,scene.collection);top.color_tag='COLOR_06'
    soffit=group('42  /  01 · 翼屏上楣、灯座和防坠索',top)
    shaft=group('42  /  02 · 灯墙格口、横撑与配线',top)
    borders=group('42  /  03 · 竖屏包边与检修门',top)
    back=group('42  /  04 · 屏后接线与安装框',top)
    def metal(name,h,m,r,depth=0):
        v=tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
        material=D.materials.new('屏架 · '+name);material.use_nodes=True
        material.diffuse_color=v;material.roughness=r;material.metallic=m
        t=material.node_tree;ln=t.links.new;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        for k,w in [('Base Color',v),('Metallic',m),('Roughness',r)]:
            bs.inputs[k].default_value=w
        if depth:
            def node(id,x,y):
                n=t.nodes.new('ShaderNode'+id);n.location=(x,y);return n
            tc=node('TexCoord',-961,-34);noise=node('TexNoise',-736,29)
            ln(tc.outputs['Object'],noise.inputs['Vector']);noise.inputs['Scale'].default_value=155.
            noise.inputs['Detail'].default_value=1.8;noise.inputs['Roughness'].default_value=.55
            remap=node('MapRange',-439,209)
            remap.inputs[3].default_value=.84*r;remap.inputs[4].default_value=1.13*r
            ln(noise.outputs[0],remap.inputs[0]);ln(remap.outputs[0],bs.inputs['Roughness'])
            n=node('Bump',-356,-132);n.inputs['Distance'].default_value=depth;n.inputs['Strength'].default_value=.31
            ln(noise.outputs[0],n.inputs['Height']);ln(n.outputs[0],bs.inputs['Normal'])
        return material
    powder=metal('细纹黑色粉末涂层','272c35',.33,.47,.00033)
    satin=metal('炭灰冲压钢板','38414a',.53,.45,.00024)
    cold=metal('氧化铝合金','616c7a',.69,.38,.00012)
    silver=metal('镀锌件','a5adb0',.79,.32)
    dark=metal('凹槽内衬','090d12',.055,.75)
    cable=metal('橡胶护套','15171c',.025,.55,.00027)
    braided=metal('金属编织护套','475461',.64,.45)
    gold=metal('琥珀锁片','ca862c',.42,.47)
    teal=metal('信号接头','205669',.18,.36)
    panel=metal('通风面网','262c34',.48,.48)
    # A recessed 10 mm punched panel with distinct shading at a grazing angle.
    # It uses the two physical object-space axes of each enclosure's front.
    t=panel.node_tree; ln=t.links.new
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    def node(typ,x,y):
        n=t.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
    tc=node('TexCoord',-1263,97);sep=node('SeparateXYZ',-1094,111);mix=node('CombineXYZ',-923,96)
    ln(tc.outputs['Object'],sep.inputs[0]);ln(sep.outputs[0],mix.inputs[0]);ln(sep.outputs[1],mix.inputs[1])
    vo=node('TexVoronoi',-732,97);vo.voronoi_dimensions='2D'
    vo.inputs['Scale'].default_value=91.;vo.inputs['Randomness'].default_value=0
    ln(mix.outputs[0],vo.inputs['Vector'])
    grad=node('ValToRGB',-451,145)
    for st,val,pos in zip(grad.color_ramp.elements,[(.002,.003,.005,1),(.038,.047,.059,1)],[.289,.379]):
        st.color=val;st.position=pos
    ln(vo.outputs[0],grad.inputs[0]);ln(grad.outputs[0],bs.inputs['Base Color'])
    bp=node('Bump',-309,-163);bp.inputs['Strength'].default_value=.41;bp.inputs['Distance'].default_value=.0018
    ln(grad.outputs[0],bp.inputs['Height']);ln(bp.outputs[0],bs.inputs['Normal'])
    class G:
        def __init__(s):
            s.v=[];s.f=[];s.mat=[];s.idx=[];s.sm=[]
        def ring(s,points):
            i=len(s.v);s.v.extend(points);return list(range(i,len(s.v)))
        def face(s,m,f,smooth=False):
            if m not in s.mat:s.mat.append(m)
            s.f.append(f);s.idx.append(s.mat.index(m));s.sm.append(smooth)
        def bridge(s,m,f,g,smooth=False):
            for i in range(len(f)):
                j=(i+1)%len(f)
                s.face(m,(f[i],f[j],g[j],g[i]),smooth)
        def box(s,m,p,size,b=0,axes=(X,Y,Z)):
            u,v,n=axes;a,h,d=[r*.5 for r in size];p=V(p)
            bevel=min(b,.72*min(a,h,d))
            def contour(z,k):
                x=a-k;y=h-k;t=bevel-k*.589
                if not bevel:loop=[(-x,-y),(x,-y),(x,y),(-x,y)]
                else:loop=[(-x+t,-y),(x-t,-y),(x,-y+t),(x,y-t),(x-t,y),(-x+t,y),(-x,y-t),(-x,-y+t)]
                return s.ring(p+u*i+v*j+n*z for i,j in loop)
            last=contour(-d,bevel);s.face(m,last[::-1])
            for z,k in ([(-d+bevel,0),(d-bevel,0),(d,bevel)] if bevel else [(d,0)]):
                q=contour(z,k);s.bridge(m,last,q);last=q
            s.face(m,last)
        def bar(s,m,a,c,width,height=None):
            a=V(a);c=V(c);d=(c-a).normalized()
            u=(Z if abs(d.z)<.9 else X).cross(d).normalized()
            s.box(m,(a+c)*.5,(width,height or width,(c-a).length),0,(u,d.cross(u),d))
        def tube(s,m,p,q,r,n=9,r2=None):
            p=V(p);q=V(q);d=(q-p).normalized();u=d.orthogonal().normalized();v=d.cross(u)
            C=[u*cos(a*tau/n)+v*sin(a*tau/n) for a in range(n)]
            A=s.ring(p+r*i for i in C);B=s.ring(q+(r2 or r)*i for i in C)
            s.face(m,A[::-1]);s.bridge(m,A,B,n>6);s.face(m,B)
        def wire(s,m,points,r,n=6):
            p=list(map(V,points));old=None
            for i,x in enumerate(p):
                d=(p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
                u=(u-u.dot(d)*d).normalized() if old else d.orthogonal().normalized()
                w=d.cross(u)
                q=s.ring(x+r*(u*cos(j*tau/n)+w*sin(j*tau/n)) for j in range(n))
                if old:s.bridge(m,old,q,True)
                old=q
        def loop(s,m,p,u,v,r,w,n=14):
            s.wire(m,[V(p)+r*(u*cos(j*tau/n)+v*sin(j*tau/n)) for j in range(n+1)],w)
        def nut(s,p,n=Z,r=.018,washer=cold):
            p=V(p)
            s.tube(washer,p,p+n*r*.25,r,9)
            s.tube(silver,p+n*r*.23,p+n*r*.76,.704*r,6)
            s.tube(dark,p+n*r*.76,p+n*r*.775,.31*r,6)
        def build(s,name):
            me=D.meshes.new('屏架 · '+name);me.from_pydata(s.v,[],s.f)
            for m in s.mat:me.materials.append(m)
            me.polygons.foreach_set('material_index',array('i',s.idx));me.polygons.foreach_set('use_smooth',array('b',s.sm))
            me.update();return me
    def emit(n,me,col,par,p=(0,0,0),ang=0):
        o=O.new(n,me);col.objects.link(o);o.parent=par;o.location=p;o.rotation_euler.y=ang
        if not me:o.empty_display_size=.06
        return o
    anchors={};screens={}
    for sign in signs:
        word='右' if sign>0 else '左'
        anchor=emit('屏架安装坐标  /  '+word,None,top,O['ROOT'])
        anchor.scale.x=sign;anchors[sign]=anchor
        src=O['wall30' if sign>0 else 'wall29']
        s=emit('竖屏基准面  /  '+word,None,top,anchor,(abs(src.location.x),src.location.y,src.location.z),-abs(src.rotation_euler.y))
        screens[sign]=s
    def repeat(g,name,col,points=((0,0,0),),local=False):
        me=g.build(name)
        for j,p in enumerate(points,1):
            for sign in signs:
                who='右' if sign>0 else '左'
                emit(who+' · '+name+' · %02d'%j,me,col,(screens if local else anchors)[sign],p)
    # Wing lights. Existing yokes terminate at y=19.328 m. Each saddle bears
    # on the fascia face z=3.0345 m. Keep the original conical light path clear.
    pts=sorted((tuple(ob.location) for ob in scene.objects if ob.name.startswith('顶边  /  5 · ') and ob.type=='MESH'))
    assert len(pts)==10 and pts[0][0]>20, '预期精修版的十个右翼灯架'
    stride=(pts[-1][0]-pts[0][0])/9
    g=G()
    # Continuous rails with a blackened outer lip, an underside drip groove and module seams.
    for x0 in (-1,1):
        x=x0*(stride*.5-.021)
        g.box(powder,(x,.509,-.947),(.042,1.828,.098),.005)
        for h in (-.289,1.254):g.nut((x,h,-.895),Z,.014)
    for y0 in (-.536,1.468):
        g.box(powder,(0,y0,-.948),(stride-.008,.123,.209),.009)
        g.box(cold,(0,y0+.037,-.835),(stride-.011,.022,.021))
        for x0 in (-.88,.88):g.nut((x0,y0-.012,-.84),Z,.018)
    # Cable duct, ventilated power cassette and folded hood. Deep grooves remain dark
    # with the floodlights on. Quick-release clips are placed at the two access ends.
    g.box(cable,(0,.953,-.984),(stride-.115,.805,.045),.009)
    g.box(powder,(0,.958,-.94),(stride-.157,.768,.069),.016)
    g.box(dark,(0,.981,-.891),(1.51,.444,.036),.009)
    g.box(panel,(0,.981,-.868),(1.423,.389,.023))
    for d in signs:
        g.box(satin,(d*.889,.989,-.885),(.134,.348,.059),.012)
        g.box(dark,(d*.889,.989,-.852),(.091,.179,.025),.006)
        g.tube(cold,(d*.889,.93,-.826),(d*.889,1.05,-.826),.018,8)
        for hh in (.922,1.06):g.box(satin,(d*.889,hh,-.842),(.086,.029,.062))
        for hh in (.676,1.247):g.nut((d*.87,hh,-.904),Z,.016)
    for k in range(6):
        g.box(satin,(0,.815+.066*k,-.827),(1.463,.016,.083),.004,(X,.929*Y-.370*Z,.370*Y+.929*Z))
    g.box(powder,(0,1.272,-.851),(1.653,.041,.164),.007)
    g.box(cold,(0,1.254,-.783),(1.61,.008,.025))
    for k in (.614,1.307):
        g.box(satin,(0,k,-.882),(1.446,.017,.045))
    for k in (0,1,2):
        h=.278+.062*k; dip=.083-.011*k
        g.wire(cable if k!=1 else braided,[(stride*(u-.5),h-dip*4*u*(1-u),-.877+.024*sin(pi*u)) for u in (0,.16,.32,.5,.68,.84,1)],.019 if k!=0 else .024)
    for x in (-1.,1.):
        g.box(cold,(x,.342,-.876),(.05,.225,.072),.004)
        for hh in (.248,.435):g.nut((x,hh,-.838),Z,.012)
    # Two retaining feet and their locked cheek plates.
    g.box(satin,(0,-.587,-.572),(.877,.064,.914),.009)
    g.box(powder,(0,-.563,-.596),(.672,.028,.836),.005)
    for s in signs:
        x=s*.352
        g.box(powder,(x,-.337,-.938),(.152,.505,.112),.011)
        g.bar(satin,(x,-.133,-.892),(x,-.543,-.276),.055,.051)
        for z in (-.823,-.261):
            g.box(cold,(s*.257,-.544,z),(.148,.019,.089),.004)
            g.nut((s*.349,-.554,z),Y,.021)
        g.box(satin,(s*.533,.013,-.935),(.201,.212,.142),.013)
        g.tube(dark,(s*.533,.013,-.865),(s*.533,.013,-.821),.08,12)
        g.tube(cold,(s*.533,.013,-.821),(s*.533,.013,-.796),.065,8)
        g.tube(teal if s<0 else cable,(s*.533,.013,-.796),(s*.533,.013,-.717),.053,12,.036)
    # Separate jumper and steel secondary bond. Each end terminates on a plug or cable eye.
    g.wire(cable,[(-.533,.013,-.718),(-.533,-.018,-.593),(-.521,-.163,-.512),(-.489,-.327,-.532),(-.439,-.438,-.603),(-.401,-.46,-.678),(-.307,-.467,-.684)],.022,8)
    g.wire(cable,[(.533,.013,-.718),(.546,-.096,-.592),(.606,-.399,-.537),(.537,-.598,-.501),(.471,-.656,-.472),(.397,-.672,-.39),(.336,-.609,-.311),(.324,-.478,-.315)],.019,8)
    g.box(satin,(.728,.381,-.832),(.167,.066,.26),.012)
    g.loop(silver,(.728,.313,-.731),Y,Z,.063,.011)
    g.loop(cold,(.43,-.581,-.197),X,Z,.047,.009)
    g.wire(braided,[(.706,.277,-.73),(.744,.157,-.65),(.713,-.195,-.53),(.638,-.494,-.401),(.59,-.647,-.307),(.516,-.676,-.234),(.455,-.621,-.191),(.458,-.581,-.173)],.009)
    g.tube(silver,(.702,.28,-.727),(.739,.163,-.649),.018,8)
    g.tube(gold,(.727,.206,-.679),(.734,.186,-.666),.02,8)
    repeat(g,'上楣通风仓、托座和防坠绳',soffit,pts)
    # Right and left grille towers. Separate upper bay, not a facade over the optics.
    g=G()
    for s in signs:
        x=s*1.076
        g.box(powder,(x,20.195,3.094),(2.063,1.328,.114),.025)
        g.box(satin,(x,20.204,3.16),(1.989,1.247,.051),.012)
        g.box(cable,(x,20.203,3.193),(1.785,1.019,.033),.011)
        g.box(panel,(x,20.207,3.216),(1.727,.964,.027))
        for off in (-.81,0,.81):g.box(powder,(x+off,20.21,3.236),(.046,1.055,.051),.007)
        for dx in (-.944,.944):
            for y in (19.685,20.712):g.nut((x+dx,y,3.188),Z,.023)
        g.bar(satin,(s*.09,19.517,3.309),(s*2.052,20.901,3.309),.069,.083)
        for xx,y in ((s*.09,19.517),(s*2.052,20.901)):
            g.box(powder,(xx,y,3.312),(.218,.143,.154),.012)
            g.nut((xx,y,3.389),Z,.029)
    for y in (19.443,20.93):
        g.box(powder,(0,y,3.201),(4.269,.116,.334),.013)
        g.box(satin,(0,y,3.38),(4.283,.043,.022))
    repeat(g,'顶桥换气格栅与双斜撑',shaft,[(44.8,0,0)])
    g=G()
    # Inset hardware mounted on the existing blanking plates, set behind the two luminous rails.
    for s in signs:
        x=s*.682
        g.box(powder,(x,2.341,2.431),(1.213,3.27,.072),.011)
        for j in range(4):
            h=1.123+j*.81
            g.box(dark,(x,h,2.476),(1.152,.771,.035),.009)
            g.box(panel,(x,h,2.5),(1.063,.679,.023))
            g.box(satin,(x,h+.346,2.529),(1.118,.039,.076),.005)
            g.box(cable,(x,h-.35,2.529),(1.113,.024,.064))
            for u in (-1,1):
                g.box(powder,(x+.55*u,h,2.513),(.058,.651,.042))
                g.nut((x+.55*u,h-.244,2.533),Z,.018)
        g.box(powder,(s*1.307,2.343,2.502),(.108,3.399,.173),.014)
        for i in range(6):
            yy=.858+i*.578
            g.box(satin,(s*1.309,yy,2.601),(.136,.114,.06),.009)
            g.nut((s*1.309,yy,2.63),Z,.021)
        # Narrow flight of steel braces and a tensioned secondary pair.
        for y,h in [(1.,2.35),(3.87,2.35)]:
            g.bar(powder,(s*1.299,y,2.629),(s*.124,h,2.629),.045,.062)
        g.wire(cable,[(s*1.72,.36,3.06),(s*1.57,.424,3.06),(s*1.456,.67,2.916),(s*1.437,.97,2.893),(s*1.443,1.316,2.933),(s*1.538,1.544,3.031),(s*1.732,1.626,3.056)],.019,7)
    g.box(satin,(0,2.334,2.601),(.213,3.398,.142),.014)
    g.box(cable,(0,2.338,2.669),(.127,3.313,.041))
    for y in (.819,1.64,2.338,3.05,3.877):
        g.box(powder,(0,y,2.69),(.271,.094,.071),.009)
        for x in (-.091,.091):g.nut((x,y,2.725),Z,.014)
    repeat(g,'双竖灯后侧 · 模块化遮网和压板',shaft,[(44.8,.29+4.476*i,0) for i in range(4)])
    # Side chase between the tower and the portrait wall. Existing columns
    # are at x=47.457 and the back of the return flange passes x=48.30 here.
    g=G()
    for x in (47.623,48.127):
        g.box(powder,(x,9.787,2.979),(.078,19.459,.364),.014)
    for j in range(5):
        x=47.684+.086*j
        g.tube(cable if j!=2 else braided,(x,.168,3.074),(x,19.5,3.074),.032 if j<3 else .022,9)
    for j in range(13):
        y=.339+1.581*j
        g.box(powder,(47.873,y,3.011),(.517,.129,.062),.007)
        g.box(satin,(47.873,y,3.154),(.567,.097,.054),.009)
        for x in (47.636,48.114):g.nut((x,y,3.18),Z,.017)
    for j in range(5):
        y=.29+j*4.476
        g.bar(satin,(47.438,y,2.904),(48.302,y,2.904),.114,.111)
        g.bar(powder,(47.458,y,2.792),(48.302,y+.573,2.802),.076)
        g.box(satin,(48.249,y+.258,2.864),(.113,.764,.431),.01)
        for off in (-.027,.507):g.nut((48.248,y+off,3.083),Z,.027)
        # The service branch returns into the bay below the light line.
        g.wire(cable,[(47.795,y+.04,3.07),(47.762,y+.08,3.212),(47.707,y+.152,3.244),(47.577,y+.262,3.253),(47.392,y+.321,3.178),(47.309,y+.318,3.018)],.023,8)
    for x in (47.687,47.87,48.05):
        g.box(satin,(x,19.446,3.087),(.151,.138,.189),.012)
        g.tube(cable,(x,19.417,3.089),(x,19.333,3.086),.05,9)
    g.box(powder,(47.85,.136,3.035),(.653,.199,.398),.014)
    g.box(cable,(47.831,.034,3.023),(.632,.068,.398))
    # Opposite feed wraps the inboard chord. Clear of the moving edge as well as the lens column.
    for j in range(4):
        y=.29+4.476*j
        g.tube(satin,(41.783,y-.04,2.995),(41.783,y+4.428,2.995),.047,9)
        for z in (2.696,2.79):
            g.tube(cable,(41.783,y-.05,z),(41.783,y+4.432,z),.035,8)
        for h in (.09,1.531,3.25):
            g.box(powder,(41.91,y+h,2.872),(.375,.084,.483),.009)
            g.box(satin,(41.838,y+h,3.132),(.189,.143,.044),.009)
            g.nut((41.848,y+h,3.155),Z,.019)
    repeat(g,'侧缝强弱电分线槽、过桥与箍片',shaft)
    # Side screen frame in its own unscaled coordinates. Exposed face ends
    # at |x|=7.63 m; all hardware at the front is outside that boundary.
    # The outboard lower corner adjoins a seating tier, so the rear service
    # panels stop above the sightline of those seats.
    pitch=24.14/8
    for side in signs:
        g=G()
        x=side*7.758
        g.box(powder,(x,0,.157),(.149,pitch-.018,.074),.011)
        g.box(cold,(side*7.694,0,.186),(.021,pitch-.032,.035),.004)
        g.box(cable,(side*7.741,0,.195),(.051,pitch-.034,.008))
        g.box(satin,(side*7.821,0,.133),(.046,pitch-.03,.18),.009)
        for v in (-1.317,-.884,-.245,.245,.884,1.317):
            g.nut((x,v,.196),Z,.016)
        for v in (-1.476,1.476):
            g.box(cold,(x,v,.206),(.131,.056,.024),.004)
            for d in signs:g.nut((x+.037*d,v,.219),Z,.011)
        repeat(g,'内缘压条和止退螺栓' if side<0 else '外缘压条和止退螺栓',borders,[(0,(i-3.5)*pitch,0) for i in range(8)],True)
        g=G()
        # Sheeted side access hatch. The angle frame and the hand grip are
        # geometrical, so the narrow silhouette still reads from the stands.
        x=side*7.84
        for z in (.008,-.69,-2.654,-3.729):
            g.box(satin,(x,0,z),(.098,pitch-.012,.11),.009)
            for h in (-1.235,0,1.235):g.nut((x+.05*side,h,z),X*side,.021)
        g.box(cable,(x,0,-1.664),(.059,pitch-.12,1.883),.009)
        g.box(powder,(x+.039*side,0,-1.664),(.031,pitch-.263,1.731),.008)
        for i in range(2):
            h=(-.5+i)*1.334
            g.box(dark,(side*7.899,h,-1.649),(.019,1.234,1.583))
            g.box(satin,(side*7.911,h,-1.65),(.021,1.179,1.544),.006)
            for z in (-2.362,-.919):
                g.box(powder,(side*7.934,h,z),(.047,.553,.096),.006)
                for d in signs:g.nut((side*7.955,h+.206*d,z),X*side,.017)
            for j in range(9):
                g.box(dark,(side*7.925,h-.36+j*.09,-1.655),(.015,.056,.887))
                g.box(powder,(side*7.941,h-.337+j*.09,-1.655),(.043,.026,.929))
        for h in (-1.,1.):
            g.tube(cold,(side*7.916,h-.144,-.827),(side*7.916,h+.144,-.827),.033,10)
            for off in (-.11,.11):
                g.box(powder,(side*7.901,h+off,-.791),(.079,.064,.183),.008)
            g.box(cable,(side*7.93,h,-2.445),(.057,.231,.097))
            g.box(cold,(side*7.976,h,-2.443),(.042,.149,.059),.008)
        # Rear edge channel with split plates. Each panel has a single lifting ring and retainer.
        g.box(powder,(side*7.864,0,-3.178),(.087,pitch-.091,.869),.015)
        for h in (-1.296,.0,1.296):
            g.box(satin,(side*7.924,h,-3.172),(.04,.114,.824),.008)
            for z in (-3.483,-2.881):g.nut((side*7.945,h,z),X*side,.022)
        g.loop(cold,(side*7.951,.087,-3.26),X,Y,.071,.017)
        repeat(g,'内侧箱房 · 合页和通风门' if side<0 else '外侧箱房 · 合页和通风门',borders,[(0,(i-3.5)*pitch,0) for i in range(8) if (side<0 or i>=3)],True)
    # Top and bottom hems clear of all active pixels. Ribbed retention strip
    # at the base meets the existing low plinth instead of creating a second one.
    g=G()
    for d in signs:
        h=12.153*d
        g.box(powder,(0,h,.095),(1.896,.143,.094),.009)
        g.box(satin,(0,h-.045*d,.153),(1.89,.022,.026),.004)
        for off in (-.82,-.28,.28,.82):g.nut((off,h+.014*d,.144),Z,.016)
    g.box(powder,(0,-12.269,.297),(1.897,.093,.061),.007)
    for x in (-.81,.81):
        g.box(satin,(x,-12.79,.312),(.031,1.008,.031))
        for h in (-12.402,-13.118):g.nut((x,h,.33),Z,.015)
    g.box(satin,(0,-13.105,.318),(1.901,.068,.034),.007)
    repeat(g,'上下缘和裙幕压条',borders,[((j-3.5)*15.26/8,0,0) for j in range(8)],True)
    # Rear plate, data and mains drops. Service trays follow the pitch of the
    # original five columns and eight rows of die-cast screen housings.
    pitchx=15.26/5
    g=G()
    for s in signs:
        x=s*.42
        g.box(satin,(x,0,-.571),(.099,pitch-.036,.365),.009)
        g.box(powder,(x,0,-.765),(.147,pitch-.067,.064),.006)
        for y in (-1.012,1.012):
            g.box(cold,(x,y,-.799),(.166,.18,.043),.004)
            g.nut((x,y,-.825),-Z,.024)
    g.box(cable,(0,0,-.729),(.762,1.061,.102),.015)
    g.box(powder,(0,0,-.864),(.749,1.004,.219),.021)
    g.box(satin,(0,.124,-.98),(.671,.693,.036),.008)
    for j in range(9):
        h=.347-.043*j
        g.box(dark,(0,h,-1.003),(.47,.025,.016))
        g.box(powder,(0,h+.015,-1.018),(.496,.014,.04))
    for x in (-.29,.29):
        for y in (.419,-.168):g.nut((x,y,-1.001),-Z,.015)
    for k in range(4):
        x=(k-1.5)*.163;y=-.354
        g.tube(cable,(x,y,-.969),(x,y,-1.033),.062,10)
        g.tube(cold,(x,y,-1.021),(x,y,-1.084),.054,8)
        g.tube(teal if k%2==0 else powder,(x,y,-1.08),(x,y,-1.164),.051,10,.032)
        s=(-1 if k<2 else 1);dy=.158*(k%2)
        g.wire(cable,[(x,y,-1.16),(x,y-.113,-1.226),(x*1.16,-.555-dy,-1.168),(s*.381,-.62-dy,-1.103),(s*.54,-.58-dy,-.967),(s*.577,-.452-dy,-.816),(s*.578,-.409-dy,-.689)],.018 if k%2 else .013,6)
        g.box(satin,(s*.59,-.414-dy,-.629),(.199,.077,.48))
    repeat(g,'屏后配电仓、航空接头与滴水弯',back,[(j*pitchx,(i-3.5)*pitch,0) for j in (-1,0,1,2) for i in range(8) if j!=2 or i>=3],True)
    g=G()
    for s in signs:
        x=s*.577
        g.tube(cable,(x,-pitch*.5,-.692),(x,pitch*.5,-.692),.023,8)
        g.tube(braided,(x+s*.068,-pitch*.5,-.692),(x+s*.068,pitch*.5,-.692),.015,7)
        for y in (-1.163,.233,1.089):
            g.box(satin,(x+s*.033,y,-.582),(.18,.054,.336))
            g.nut((x+s*.029,y,-.754),-Z,.014)
    repeat(g,'屏后强弱电立管',back,[(j*pitchx,(i-3.5)*pitch,0) for j in (-1,0,1,2) for i in range(8) if j!=2 or i>=3],True)
    # Pair of deep rear edge returns. Short tubular diagonals leave access
    # for the existing flying frame and the links of the top catwalk.
    for d in signs:
        g=G();x=d*7.426
        for z in (-.825,-3.608):
            g.box(powder,(x,0,z),(.117,pitch,.142),.011)
            for y in (-1.43,1.43):
                g.box(satin,(x,y,z),(.195,.152,.236),.011)
                g.nut((x,y,z-.118),-Z,.032)
        for y in (-1.463,1.463):
            g.box(powder,(x,y,-2.242),(.147,.088,2.914),.008)
            g.box(satin,(x+.098*d,y,-.769),(.305,.142,.149),.011)
            g.box(satin,(x+.098*d,y,-3.61),(.305,.142,.149),.011)
        g.tube(satin,(x,-1.4,-.86),(x,1.4,-3.606),.061,8)
        g.tube(satin,(x-d*.115,1.4,-.86),(x-d*.115,-1.4,-3.606),.046,8)
        for h in (-1.34,1.34):
            g.box(cold,(x,h,-2.368),(.061,.158,.124),.009)
            g.nut((x,h,-2.436),-Z,.018)
            g.bar(powder,(x,h,-2.374),(d*7.784,h,-2.374),.083)
        repeat(g,'屏后外立柱及耳板' if d>0 else '屏后内立柱及耳板',back,[(0,(i-3.5)*pitch,0) for i in range(8) if d<0 or i>=3],True)
    bpy.context.view_layer.update()
    geom={ob.data for ob in top.all_objects if ob.type=='MESH'}
    print('V4RIG',len(top.all_objects),'objects /',len(geom),'meshes /',sum(len(me.polygons) for me in geom),'unique faces',flush=True)
if __name__=='__main__':build_rig()
