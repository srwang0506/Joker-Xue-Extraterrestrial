"""两翼 LED 屏·分缝和灯架校正。载入 V4 后单独执行。
舞台局部 Y 向上，Z 向观众。开合材质、投影和正反两套 UV 保持不变。
Beijing Showin 公开资料说明屏间竖向灯列，机组数按原工程保留。
7 月高位 BV1xv83eCEbN 00:45/00:55/01:05 可见两侧由整面转为各 7 条。
具体偏心、折角、灯头节距和支座为视觉估计，非实测机械图。
"""
def install_wing_drive():
    import bpy, math
    from mathutils import Vector
    D=bpy.data
    O=D.objects
    sc=bpy.context.scene
    root=O['ROOT']
    ctl=O[sc['当前总控']]
    track=O['同步  /  鸟巢场补充轨']
    label='47W  /  两翼 · 隐藏灯槽和折轴'
    if label in D.collections:raise RuntimeError('两翼组件已经安装')
    group=D.collections.new(label)
    sc.collection.children.link(group)
    steel,bolt,pad,alu=tuple(O['洗墙  /  第 09 组'].data.materials)[:4]
    mats=[steel,bolt,pad,alu]
    class Kit:
        def __init__(self):
            self.verts=[];self.faces=[];self.ids=[]
        def face(self,indices,m):
            self.faces.append(tuple(indices));self.ids.append(m)
        def box(self,p,r,m=0):
            k=len(self.verts)
            self.verts.extend([(p[0]+x*r[0]/2,p[1]+y*r[1]/2,p[2]+z*r[2]/2)
                for z in (-1,1) for y in (-1,1) for x in (-1,1)])
            for f in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)):
                self.face([k+i for i in f],m)
        def tube(self,p,q,r,m=0,n=8):
            p=Vector(p);q=Vector(q);v=(q-p).normalized();u=v.orthogonal().normalized();w=v.cross(u)
            k=len(self.verts)
            for point in (p,q):
                for i in range(n):
                    t=math.tau*i/n
                    self.verts.append(tuple(point+r*(math.cos(t)*u+math.sin(t)*w)))
            self.face(reversed(range(k,k+n)),m);self.face(range(k+n,k+2*n),m)
            for i in range(n):
                a=k+i;b=k+(i+1)%n;self.face((a,b,b+n,a+n),m)
        def mesh(self,name):
            mesh=D.meshes.new(name)
            mesh.from_pydata(self.verts,[],self.faces)
            for m in mats:mesh.materials.append(m)
            mesh.polygons.foreach_set('material_index',self.ids)
            mesh.update()
            return mesh
    def attach(name,mesh,parent):
        ob=O.new(name,mesh);group.objects.link(ob);ob.parent=parent
        return ob
    # One shared slender ladder behind each row. Depth coordinates retain the
    # factory mesh's origin; the entire ladder and fixtures use a single pose.
    t=Kit()
    for d in (-1,1):
        x=d*.246
        t.box((x,9.63,-1.905),(.076,18.84,.088))
        t.box((x,9.63,-1.951),(.028,18.84,.01),3)
        t.tube((x,19.02,-1.905),(x,19.46,-1.905),.027,3)
        t.tube((d*.19,.28,-2.031),(d*.19,19.08,-2.031),.021,2)
        for y in (.245,19.03):
            t.box((x,y,-1.916),(.117,.125,.158),3)
            t.tube((x,y,-1.84),(x,y,-1.81),.027,1,6)
    t.box((0,.133,-1.93),(.61,.15,.343),0)
    t.box((0,.046,-1.93),(.635,.045,.373),2)
    t.box((0,19.398,-1.908),(.628,.102,.134),3)
    for i in range(12):
        y=1.04+1.532*i
        t.box((0,y,-1.929),(.406,.293,.148),0)
        t.box((0,y,-1.848),(.44,.138,.225),3)
        for d in (-1,1):
            x=d*.245
            t.box((x,y,-1.92),(.104,.249,.135),0)
            for dy in (-.10,.10):
                t.tube((x,y+dy,-1.856),(x,y+dy,-1.833),.018,1,6)
            if i<11:
                t.tube((x,y+.11,-1.972),(-x,y+1.432,-1.972),.018,3)
                t.box((x,y+.61,-2.02),(.146,.048,.084),2)
                t.box((d*.296,y+.35,-1.716),(.054,.736,.074),0)
        for j in range(5):
            t.box((0,y-.09+.045*j,-2.005),(.271,.019,.012),2)
    rack=t.mesh('翼缝  /  双轨、背楞和检修脚')
    # Segmented axle. It turns about the back corner of the fold, so a folded
    # chassis can sit beside the main cassette rather than swing through it.
    t=Kit()
    t.tube((0,-8.993,0),(0,8.993,0),.012,3,10)
    for i in range(18):
        y=i-8.5
        for a,b,m,r in ((-.465,-.191,0,.017),(-.183,.183,3,.019),(.191,.465,0,.017)):
            t.tube((0,y+a,0),(0,y+b,0),r,m,10)
        for dy in (-.187,.187):t.tube((0,y+dy-.003,0),(0,y+dy+.003,0),.019,1,10)
        t.box((.056,y,0),(.096,.271,.011),0)
        for dy in (-.088,.088):
            t.tube((.077,y+dy,-.005),(.077,y+dy,-.014),.0105,1,6)
    spine=t.mesh('舌片  /  十八段销套与限位耳')
    fold='min(1,max(0,m*u+(1-m)*(v+(a-v)*k*e)))'
    # 0–1 manual full stroke, no early saturation. The chord shortens more
    # slowly near the fully closed position, with a soft stop at the open end.
    for i in range(1,29):
        ob=O['wall'+str(i)]
        j=(i-1)%14;inner=j<7;side=-1 if i<=14 else 1
        wash=O['洗墙  /  第 %02d 组'%i]
        base=wash.rotation_euler.y
        if inner:
            # Reduce rear projection at the side edges of the thick return
            # boxes. The front raster, base bearings and hinge centres stay put.
            for c in ob.children:
                if '屏幕编号' in c:continue
                c.scale.z*=.445
                if c.type=='MESH' and '边框' in c.name:c.scale.x*=.987
            # Recess each row between the turning leaves, facing diagonally
            # into the opening. The adjacent inner bays have the same pitch.
            tang=-.013;depth=.789
            wash.scale=(.645,1,.63)
        else:
            for c in ob.children:
                if '屏幕编号' not in c:c.scale.x*=.986
            for d in (-1,1):
                arm='%02d · %s'%(i,'左' if d<0 else '右')
                h=O['折轴  /  '+arm]
                q=O['箱体  /  '+arm]
                if i==8 and d==-1:
                    # Recess the old locking tab, now carried by the new knuckle.
                    for vertex in q.data.vertices:
                        if vertex.co.x<.18:
                            vertex.co.x=.006+.64*(vertex.co.x+.0795)
                    q.data.update()
                led=O['折边光栅  /  '+arm]
                h.location.x+=d*.013
                h.location.z=-.075
                q.scale.z=.296
                q.location.z=.069
                led.location.z=.075
                led.location.x-=d*.013
                f=next(fc for fc in h.animation_data.drivers if fc.data_path=='rotation_euler')
                f.driver.expression=('%f*(%s)*(1.655-.655*(%s))'%(d*1.557,fold,fold))
                joint=attach('回折销  /  '+arm,spine,h)
                joint.scale.x=d
            # Keep the centre pitch, leave enough room for the rear of a
            # folded flap. Place LEDs on fixed axes behind the seam.
            tang=math.hypot(3.069,.385)*.5+.228
            depth=.983
            wash.scale=(.79,1,.765)
        attach('缝内灯架  /  %02d'%i,rack,wash)
        # Geometry of the legacy fixtures is offset from their parent pivot.
        z=-depth+1.474*wash.scale.z
        wash.location.x+=math.cos(base)*side*tang+math.sin(base)*z
        wash.location.z+=-math.sin(base)*side*tang+math.cos(base)*z
        wash['所在屏缝']=i
        wash['列位']='内翼' if inner else '外翼'
    # In V4 the lamps followed the legacy programme's wall channel even when
    # the manual motion override or the July scene track controlled the panels.
    # The same channel now controls emission, plus the existing bridge dimmer.
    for key in ('主色透镜','副色透镜'):
        m=D.materials['翼屏  /  '+key]
        for f in m.node_tree.animation_data.drivers:
            if 'inputs[1]' not in f.data_path:continue
            for name,src,key2 in (('manual',ctl,'07 机构手动接管'),('ang',ctl,'08 翼屏开度'),('cal',track,'翼控'),
                                    ('act',track,'铰链'),('live',ctl,'49 现场分屏'),('trim',ctl,'45 屏间灯架')):
                v=f.driver.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=src;v.targets[0].data_path='["'+key2+'"]'
            x='(ang if manual else w+(act-w)*cal*live)'
            f.driver.expression=f.driver.expression.replace('(.09+w)','max(0,min(1,('+x+'-.16)*1.67))')+'*trim*.785'
    ctl.id_properties_ui('45 屏间灯架').update(description='两翼竖向缝灯、侧塔透镜与灯条的总亮度。缝内灯列随 08 开度和节目轨接通。')
    ctl.update_tag()
    sc['校正 · 双翼']='28排屏缝灯架、28处偏心折页。实体开度跟随 08 或节目轨，灯阵总增益 45。'
    bpy.context.view_layer.update()
    print('V5 WING',len(group.objects),'new mounts, 28 rows, 28 pivot joints',flush=True)
install_wing_drive()
