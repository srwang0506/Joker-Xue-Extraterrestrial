"""《天外来物》 | 北京鸟巢 2024.07.14 纯舞台 · Blender 5.0.1
blender -b --factory-startup --python-exit-code 1 -P blender.py -- --data <folder> --out <file.blend>
读取 scene.json、scene.bin、timeline.json、art/*.jpg 及可选的 samples.json。生成的工程可单独打开。
"""
import sys, time, re, json, random, argparse, math
from pathlib import Path
from math import pi, tau, sin, cos, radians, tan, hypot
import bpy
import numpy as np
from mathutils import Vector as V

if not bpy.app.background: raise RuntimeError('请仅在独立的 Blender 后台进程执行重建。')
ts=time.perf_counter()
def log(*args): print('ALIEN',round(time.perf_counter()-ts,2),*args,flush=True)
home=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--data',type=Path,default=home if (home/'scene.json').is_file() else home.parent)
ap.add_argument('--out',type=Path,default=None)
ap.add_argument('--test',action='store_true',help='仅输出检查图，不保存工程')
ap.add_argument('--time',type=float,default=None)
ap.add_argument('--timeline',type=Path,help='使用中控台导出的编排 JSON')
ap.add_argument('--cam',type=int,default=2,help='检查镜头序号，从 1 开始')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
src=args.data.resolve()
out=(args.out if args.out else src/'天外来物_纯舞台.blend').resolve()
if out.suffix.lower()!='.blend': out=out/'天外来物_纯舞台.blend'
out.parent.mkdir(parents=True,exist_ok=True)
def read(name): return json.loads((src/name).read_text(encoding='utf-8-sig'))
stage=read('scene.json')
score=read(args.timeline.resolve() if args.timeline else 'timeline.json')
if args.timeline and args.out is None:
    out=out.with_name('天外来物_用户编排.blend')
    ix=2
    while out.exists():
        out=out.with_name('天外来物_用户编排_'+str(ix)+'.blend');ix+=1
cues=score['cues']; shows=score['shows']; total=score['total']; fps=24
patterns=['静光','扇面','交叉','光柱','扫射','波浪','隧道','冠冕']
fxlabels=['无','雪','星尘','火花','彩片','花瓣']
arts='巡演字标 星际航道 降落舱门 湛蓝星球 炽红断层 细雪 金色剧场 水面 心电波 火星地表 棱镜 霓虹都市 光柱 蔷薇 日蚀 星云 纸飞机 万花筒 暗幕 返航'.split()
def F(t): return 1+int(t*fps+.5)
def tc(t):
    i=int(t); return f'{i//3600:02d}:{i//60%60:02d}:{i%60:02d}'
assert shows[0]['start']==0 and shows[-1]['start']+shows[-1]['duration']==total
assert all(x['start']+x['duration']==y['start'] for x,y in zip(shows,shows[1:]))
assert cues[0]['t']==0 and all(y['t']>x['t'] for x,y in zip(cues,cues[1:])) and cues[-1]['t']<total
assert all(0<=q['art']<len(arts) and 0<=q['fx']<len(fxlabels) and 0<=q['pattern']<len(patterns) for q in cues)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
D=bpy.data; sc=bpy.context.scene
sc.name='天外来物  /  2024.07.14  北京 · 鸟巢'
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'; sc.render.resolution_x=1920; sc.render.resolution_y=1080
sc.render.resolution_percentage=100; sc.render.fps=fps
sc.render.image_settings.file_format='PNG'; sc.render.filepath='//渲染/镜头_'
sc.frame_start=1; sc.frame_end=F(total)-1; sc.sync_mode='FRAME_DROP'
sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.preview_samples=6
sc.cycles.use_preview_denoising=True; sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=0; sc.cycles.glossy_bounces=1
sc.cycles.transparent_max_bounces=128; sc.cycles.min_transparent_bounces=96
sc.cycles.sample_clamp_indirect=3.; sc.cycles.sample_clamp_direct=16.
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.43
sc.world=D.worlds.new('体育场 · 夜空'); sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.018,.027,.057,1); bg.inputs[1].default_value=.36
def coll(name):
    c=D.collections.new(name);sc.collection.children.link(c);return c
control,building,deck,wall,ship,props,optics,lights,fxgroup,camgroup=map(coll,[
'00  /  演出总控','01  /  场馆与观众席','02  /  舞台、延伸道与升降台','03  /  画面与开合屏','04  /  主舰与降落舱',
'05  /  木马、花瓣与灯塔','06  /  十二区光束与雾效','07  /  舞台照明','08  /  纸花与环境特效','09  /  机位'])
def obj(name,dat,c,parent=None,pos=(0,0,0)):
    o=D.objects.new(name,dat); c.objects.link(o);o.parent=parent;o.location=pos
    if dat is None:o.empty_display_size=.28
    return o
def node(t,tp,x,y,label=''):
    n=t.nodes.new(tp);n.location=(x,y); n.label=label; return n
def connect(t,v,input):
    if hasattr(v,'node'): t.links.new(v,input)
    else: input.default_value=v
def calc(t,op,a,b,x,y):
    n=node(t,'ShaderNodeMath',x,y);n.operation=op
    connect(t,a,n.inputs[0]);connect(t,b,n.inputs[1]);return n.outputs[0]
def linear(v):
    v=v/255.;return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
def rgb(val):
    if isinstance(val,str): val=int(val.lstrip('#'),16)
    return tuple(linear((int(val)>>k)&255) for k in (16,8,0))
def world(p): return V((p[0],-p[2],p[1]))
root=obj('00  /  米制坐标 · Y 向上转 Z 向上',None,control)
root.rotation_euler.x=pi*.5; root.hide_select=True
desk=obj('00  /  舞台总控 · 自定义属性',None,control,pos=(0,-73,2.5))
desk.empty_display_type='CUBE';desk.empty_display_size=.6
bus=obj('01  /  调度轨 · 时间线关键帧',None,control)
bus.empty_display_size=.08
mix=obj('02  /  测光与灯区输出',None,control)
mix.empty_display_size=.05;outputs=set()
settings={}
def slider(key,label,value,low,high,desc):
    settings[key]=label; desk[label]=value
    if isinstance(value,bool):desk.id_properties_ui(label).update(default=value,description=desc);return
    desk.id_properties_ui(label).update(min=low,max=high,default=value,description=desc)
slider('master','01 灯光亮度',1.,0.,3.,'调整舞台灯光、灯带和光束')
slider('screen','02 画面亮度',1.,0.,3.,'母屏、翼屏和飞船环屏联动')
slider('beam','03 空中光束',1.,0.,3.,'仅改变光束亮度')
slider('air','04 雾光',1.,0.,3.,'调整近场散射亮度')
slider('fx','05 粒子特效',1.,0.,2.,'调整雪、星尘、火花、彩片和花瓣')
slider('override','06 画面指定',-1,-1,19,'负一跟随节目，0 至 19 对应内置画面编号')
slider('manual','07 机构手动接管',False,0,1,'启用后使用下列手动开度，取消后跟随时间线')
for k,l in zip(('wall','tower','carousel','pod','lift'),('08 翼屏开度','09 灯塔升起','10 木马升起','11 降落舱下降','12 台板升起')):
    slider('set_'+k,l,0.,0.,1.,'手动接管启用时有效')
for i in range(12):
    slider('bank'+str(i),f'{13+i:02d} '+['主舰外环','主舰内环','翼屏上沿','台口','中轴延伸道','侧向延伸道'][i//2]+['左','右'][i%2],1.,0.,2.5,'独立调节该区扫光和面光强度')
def drive(host,prop,expr,refs,index=-1):
    fc=host.driver_add(prop,index) if index!=-1 else host.driver_add(prop)
    d=fc.driver; d.type='SCRIPTED'
    for name,src_key in refs.items():
        v=d.variables.new();v.name=name;v.type='SINGLE_PROP';target=v.targets[0]
        if src_key in outputs and host!=mix:
            target.id=mix;target.data_path='["'+src_key+'"]';continue
        target.id=desk if src_key in settings else bus
        target.data_path='["'+settings.get(src_key,src_key)+'"]'
    d.expression=expr
    return fc
def channel(key,values=None,step=False,series=None):
    pts=[]
    if series is not None: pts=series
    else:
        last=None
        for i,(q,val) in enumerate(zip(cues,values)):
            if last==val:continue
            f=F(q['t'])
            if step: pts.append((f,val))
            else:
                end=min(F(cues[i+1]['t'] if i+1<len(cues) else total)-1,F(q['t']+q.get('fade',0))) if i else f
                if i: pts.append((f if end>f else f-1,last))
                pts.append((end,val))
            last=val
    path='["'+key+'"]';bus[key]=float(pts[0][1]);bus.keyframe_insert(data_path=path,frame=1)
    act=bus.animation_data.action
    fc=act.layers[0].strips[0].channelbags[0].fcurves.find(path)
    assert fc is not None
    pts=list(dict(pts).items())
    knots=fc.keyframe_points;knots.add(len(pts)-1);knots.foreach_set('co',np.array(pts,dtype='f').ravel())
    for p in knots:p.interpolation='CONSTANT' if step else 'LINEAR'
    fc.update()
for k in ['wall','tower','carousel','pod','lift','power','rate','density','art','fx','pattern']:
    channel(k,(q[k] for q in cues),k in ('art','fx','pattern'))
for a in 'ab':
    for j in range(3): channel(a+str(j),(rgb(q[a])[j] for q in cues))
for j in range(8):channel('灯型'+str(j),(float(q['pattern']==j) for q in cues))
for j in range(1,6):channel('特效'+str(j),(q['density'] if q['fx']==j else 0. for q in cues))
phase=0.; keys=[]
for i,q in enumerate(cues):
    keys.append((F(q['t']),phase))
    phase+=((cues[i+1]['t'] if i+1<len(cues) else total)-q['t'])*(.22+q['rate']*1.54)
keys.append((F(total),phase));channel('phase',series=keys)
channel('clock',series=[(1,0.),(F(total),float(total))])
# Screen colour and brightness sampled from public static previews. No video/audio dependency.
photos=read('samples.json') if (src/'samples.json').is_file() else []
slider('follow','26 观测光色混合',.56 if photos else 0.,0.,1.,'以现场预览图的光色与明暗修正提示值，手编提示自动跳过')
channel('观测开关',(0. if q.get('manual',False) else 1. for q in cues),True)
def from_sample(key,j,default=1.,color=False):
    samples=[(F(x[0]),linear(x[j]) if color else x[j]) for x in photos]
    channel(key,series=samples or [(1,default)])
def output(key,expr,refs):
    outputs.add(key);mix[key]=1.
    drive(mix,'["'+key+'"]',expr,refs)
from_sample('亮度',4,.456);from_sample('可信',5,0.)
output('power','p*(1+f*k*(.79*z-.36))',{'p':'power','f':'follow','k':'观测开关','z':'亮度'})
for i in range(3):
    from_sample('颜色'+str(i),i+1,.0,True)
    output('a'+str(i),'base+(c-base)*f*k*v*.62',{'base':'a'+str(i),'c':'颜色'+str(i),'v':'可信','k':'观测开关','f':'follow'})
def bankval(q,i):
    b=(q.get('banks') or [{}]*12)[i] or {}
    return 0. if b.get('mute') else max(0.,min(float(b.get('gain',1.)),2.))
for i in range(12):
    key='bank'+str(i)
    from_sample('分区'+str(i),6+i,.444)
    channel('灯区'+str(i),(bankval(q,i) for q in cues),True)
    output(key,'g*a*(1+f*k*(.81*v-.36))',{'a':'灯区'+str(i),'g':key,'f':'follow','k':'观测开关','v':'分区'+str(i)})
for s in shows:sc.timeline_markers.new(f"{s['id']:02d}  {s['title']}",frame=F(s['start']))
log('Score',len(shows),len(cues),total,'s')
def motion(o,prop,index,k,formula):
    drive(o,prop,formula.replace('VAL','(m*u+(1-m)*v)'),{'m':'manual','u':'set_'+k,'v':k},index)
def group_coll(n):
    if n.startswith('wall'):return wall
    if n.startswith(('lift','stage','grid','deck','floor','bridge','rig','band','piano','drum','lighting','instruments')):return deck
    if n.startswith(('ship','pod','petals','ring','cable','ufo')):return ship
    if n.startswith(('tower','fair','carousel','spire','horse')):return props
    return building
groups={}; labels={}
for item in stage['groups']:
    n=item['name']; assert n not in groups
    c=group_coll(n);o=obj(n,None,c,None,item['p']);groups[n]=o
    o.rotation_mode='ZYX';o.rotation_euler=item['r'];o.scale=item['s'];o['组名']=n
for item in stage['groups']:
    n=item['name']; o=groups[n];o.parent=root if item.get('parent') is None else groups[item['parent']]
    if re.fullmatch(r'wall\d+',n):
        i=int(n[4:])
        if 1<=i<=28:
            gain=(1 if i<=14 else -1)*(.55 if (i-1)%14<4 else 1.)
            motion(o,'rotation_euler',1,'wall',f'{item["r"][1]}+({gain})*VAL')
    if re.fullmatch(r'tower[0-7]|spire',n):motion(o,'location',1,'tower','-12*(1-VAL)')
    if n in ('carousel','fairLights'):motion(o,'location',1,'carousel','-16*(1-VAL)')
    if n=='carousel':drive(o,'rotation_euler','t*.22',{'t':'clock'},1)
    if n=='petals':drive(o,'rotation_euler','t*.05',{'t':'clock'},1)
    if n=='pod':motion(o,'location',1,'pod','19.9*(1-VAL)')
    if n=='podCables':motion(o,'scale',1,'pod','25.68-19.9*(1-VAL)')
    if re.fullmatch(r'lift\d+',n):motion(o,'location',1,'lift','2.5*VAL')

# Use standard shader nodes, with a single material selector for all mapped LED surfaces.
def material(n,c):
    m=D.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1.)
    if hasattr(m,'cycles'):m.cycles.emission_sampling='NONE'
    nt=m.node_tree;nt.nodes.clear();out=node(nt,'ShaderNodeOutputMaterial',520,0)
    return m,nt,out
def emit(n,c=(1,1,1),v=1.):
    m,t,out=material(n,c);em=node(t,'ShaderNodeEmission',170,0,'辐亮度');em.name='发光'
    em.inputs[0].default_value=(*c,1.); em.inputs[1].default_value=v
    t.links.new(em.outputs[0],out.inputs[0]);return m,t,em
def chan_color(host,prop,key):
    for i in range(3):
        if key in ('a','b'):drive(host,prop,'c',{'c':key+str(i)},i)
        elif key=='white':drive(host,prop,'.39+.61*d',{'d':'b'+str(i)},i)
        elif key=='trim':drive(host,prop,'.05+.70*c+.25*d',{'c':'a'+str(i),'d':'b'+str(i)},i)
        elif key=='crowd':drive(host,prop,'.016+.38*c+.49*d',{'c':'b'+str(i),'d':'a'+str(i)},i)
slider('crowd','25 观众灯海',1.,0.,3.,'控制观众席灯点亮度')
cards=[]
for i,lab in enumerate(arts):
    fn=src/'art'/f'{i:02d}.jpg'
    im=D.images.load(str(fn));im.pack();im.filepath='//art/'+fn.name;im.use_fake_user=True
    m,t,em=emit(f'LED {i:02d} · {lab}',(.25,.4,.59))
    tex=node(t,'ShaderNodeTexImage',-330,70,lab);tex.image=im;tex.extension='REPEAT'
    t.links.new(tex.outputs[0],em.inputs[0]);t.nodes.active=tex
    drive(em.inputs[1],'default_value','gain*(.72+1.36*power)',{'gain':'screen','power':'power'})
    cards.append(m)
# Only the two pictures participating in the current dissolve are evaluated.
# All other combinations remain lightweight pointers to the same 20 packed images.
pairs={};blend_keys=[(1,1.)];steps=[[] for _ in range(6)]
def pairindex(a,b):
    if a==b:return b
    if (a,b) not in pairs:
        pairs[a,b]=len(cards);mat=cards[b].copy();cards.append(mat)
        mat.name=f'换屏 {a:02d} → {b:02d} · '+arts[b]
        tmat=mat.node_tree; tex=next(x for x in tmat.nodes if x.type=='TEX_IMAGE')
        prev=node(tmat,'ShaderNodeTexImage',-650,-225,arts[a]);prev.extension='REPEAT'
        prev.image=next(x for x in cards[a].node_tree.nodes if x.type=='TEX_IMAGE').image
        tex.location=(-650,180);blend=node(tmat,'ShaderNodeMixRGB',-221,15,'画面叠化')
        tmat.links.new(prev.outputs[0],blend.inputs[1]);tmat.links.new(tex.outputs[0],blend.inputs[2])
        tmat.links.new(blend.outputs[0],tmat.nodes['发光'].inputs[0]);tmat.nodes.active=tex
        drive(blend.inputs[0],'default_value','x*x*(3-2*x)',{'x':'叠化'})
    return pairs[a,b]
for i,q in enumerate(cues):
    a=cues[max(0,i-1)]['art'];b=q['art'];t=F(q['t']);end=min(F(q['t']+q['fade']),F(cues[i+1]['t'] if i+1<len(cues) else total)-1)
    if a!=b and end>t:blend_keys.extend(((t-1,1.),(t,0.),(end,1.)))
    for z in range(6):
        chosen=int((q.get('routes') or [-1]*6)[z])
        if chosen>=0:
            assert chosen<len(arts);steps[z].append(chosen);continue
        x=(2 if z==5 else 1) if z and a in (0,19) else a
        y=(2 if z==5 else 1) if z and b in (0,19) else b
        steps[z].append(pairindex(x,y) if end>t else y)
channel('叠化',series=blend_keys)
for z,seq in enumerate(steps):channel('画面组合'+str(z),seq,True)
def geomtree(name):
    t=D.node_groups.new(name,'GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):t.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    return t
zones=['中央母屏','左翼','右翼','左侧竖屏','右侧竖屏','主舰双环']
def zone_for(i):return 0 if i==0 else 1 if i<15 else 2 if i<29 else 3 if i==29 else 4 if i==30 else 5
def video_zone(z):
    key='zone'+str(z); slider(key,f'{27+z:02d} '+zones[z]+'画面',-1,-1,19,'本区指定画面，负一继承总控选择')
    ng=geomtree('节目换屏  /  '+zones[z])
    srcnode=node(ng,'NodeGroupInput',-1130,520);dst=node(ng,'NodeGroupOutput',460,520)
    sw=node(ng,'GeometryNodeIndexSwitch',-166,236,'画面号');sw.data_type='MATERIAL'
    while len(sw.index_switch_items)<len(cards):sw.index_switch_items.new()
    for i,m in enumerate(cards):sw.inputs[i+1].default_value=m
    drive(sw.inputs[0],'default_value','z if z>=0 else manual if manual>=0 else auto',{'z':key,'manual':'override','auto':'画面组合'+str(z)})
    setmat=node(ng,'GeometryNodeSetMaterial',175,520)
    source=srcnode.outputs[0]
    if z in (1,2,5):
        uv=node(ng,'GeometryNodeInputNamedAttribute',-1154,262,'原始 UV')
        uv.data_type='FLOAT_VECTOR';uv.inputs['Name'].default_value='UVMap'
        pan=node(ng,'ShaderNodeVectorMath',-870,255,'画幅滚动');pan.operation='ADD'
        drive(pan.inputs[1],'default_value','t*.37-floor(t*.37)' if z==5 else 't*.024-floor(t*.024)',{'t':'clock'},0)
        ng.links.new(uv.outputs['Attribute'],pan.inputs[0])
        store=node(ng,'GeometryNodeStoreNamedAttribute',-590,520)
        store.data_type='FLOAT2';store.domain='CORNER';store.inputs['Name'].default_value='UVMap'
        ng.links.new(source,store.inputs[0]);ng.links.new(pan.outputs[0],store.inputs['Value']);source=store.outputs[0]
    ng.links.new(sw.outputs[0],setmat.inputs['Material']);ng.links.new(source,setmat.inputs[0]);ng.links.new(setmat.outputs[0],dst.inputs[0])
    return ng
ledgraphs=[video_zone(i) for i in range(6)]
def standard(i,m):
    if m.get('led') is not None:return cards[0]
    c=rgb(m['color']);chan=m.get('channel','');glow=m.get('glow',0)
    if glow>0 and chan:
        label={'a':'主色','b':'辅色','trim':'轮廓','white':'冷白','crowd':'观众灯'}.get(chan,chan)
        ma,nt,em=emit(f'灯带 {i:03d} · '+label,c);chan_color(em.inputs[0],'default_value',chan)
        gain=glow*(1.05 if chan=='crowd' else 1.14)
        if chan=='crowd':
            geo=node(nt,'ShaderNodeNewGeometry',-1260,366)
            vec=node(nt,'ShaderNodeVectorMath',-1040,361);vec.operation='DOT_PRODUCT'
            nt.links.new(geo.outputs['Position'],vec.inputs[0]);vec.inputs[1].default_value=(.19,-.12,.24)
            tick=node(nt,'ShaderNodeValue',-1028,126,'场灯波纹')
            drive(tick.outputs[0],'default_value',f't*1.92+{i*.74:.3f}',{'t':'clock'})
            ph=calc(nt,'ADD',vec.outputs[1],tick.outputs[0],-800,348)
            wave=calc(nt,'SINE',ph,0,-605,348)
            val=calc(nt,'MULTIPLY',wave,.34,-408,341)
            val=calc(nt,'ADD',val,.67,-226,333)
            level=node(nt,'ShaderNodeValue',-230,75)
            drive(level.outputs[0],'default_value',f'{gain:.5f}*(.19+.82*p)*g',{'p':'power','g':'crowd'})
            nt.links.new(calc(nt,'MULTIPLY',val,level.outputs[0],-36,282),em.inputs[1])
        else:
            drive(em.inputs[1],'default_value',f'{gain:.5f}*p*g',{'p':'power','g':'master'})
        return ma
    metal=m.get('m',.3);rough=m.get('r',.42)
    label='琉璃' if glow else ('合金' if metal>.5 else '涂层')
    ma,t,out=material(f'{label} {i:03d} / {m["color"]:06X}',c)
    p=node(t,'ShaderNodeBsdfPrincipled',120,0);t.links.new(p.outputs[0],out.inputs[0])
    p.inputs['Base Color'].default_value=(*c,1.);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    ma.metallic=metal;ma.roughness=rough
    if glow>0:
        p.inputs['Emission Color'].default_value=(*c,1.)
        drive(p.inputs['Emission Strength'],'default_value',f'{glow:.5f}*g',{'g':'master'})
    if .3<metal<.85 and not glow:
        geo=node(t,'ShaderNodeTexCoord',-840,-70)
        noise=node(t,'ShaderNodeTexNoise',-598,-73,'拉丝微表面')
        noise.inputs['Scale'].default_value=23.;noise.inputs['Detail'].default_value=1.4
        remap=node(t,'ShaderNodeMapRange',-329,-69,'粗糙度')
        remap.inputs[3].default_value=max(.09,rough-.17);remap.inputs[4].default_value=min(.95,rough+.14)
        t.links.new(geo.outputs['Object'],noise.inputs[0]);t.links.new(noise.outputs[0],remap.inputs[0]);t.links.new(remap.outputs[0],p.inputs['Roughness'])
        p.inputs['Coat Weight'].default_value=.14
    return ma
mats=[standard(i,m) for i,m in enumerate(stage['mats'])]
def uvmap(me,array):
    uv=me.uv_layers.new(name='UVMap')
    uv.uv.foreach_set('vector',np.ascontiguousarray(array,dtype='<f4').reshape(-1))
def geometry(n,dat):
    # Weld positions while preserving UV seams and individual corner normals.
    me=D.meshes.new(n); assert len(dat)%3==0
    xyz=np.ascontiguousarray(dat[:,:3]); xyz[xyz==0]=0.
    unq,idx,ix=np.unique(xyz.view('V12').reshape(-1),return_index=True,return_inverse=True)
    ix=ix.reshape(-1,3)
    keep=(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,2]!=ix[:,0])
    if not np.all(keep):
        dat=dat.reshape(-1,3,8)[keep].reshape(-1,8);ix=ix[keep]
    count=len(ix);assert count
    me.vertices.add(len(idx));me.vertices.foreach_set('co',xyz[idx].ravel())
    me.loops.add(count*3);me.loops.foreach_set('vertex_index',np.ascontiguousarray(ix,dtype='<i4').ravel())
    me.polygons.add(count);me.polygons.foreach_set('loop_start',np.arange(0,len(dat),3,dtype='<i4'))
    me.polygons.foreach_set('use_smooth',np.ones(count,dtype=bool));me.update(calc_edges=True)
    uvmap(me,dat[:,6:8]); normals=np.ascontiguousarray(dat[:,3:6])
    if not np.isfinite(normals).all():normals=np.nan_to_num(normals)
    me.normals_split_custom_set(normals)
    return me
raw=np.memmap(src/'scene.bin',dtype='<f4',mode='r').reshape(-1,8)
screenobjs=[];totpoly=0
for j,it in enumerate(stage['meshes']):
    g=it['group'];matid=it['mat'];led=stage['mats'][matid].get('led');start=it['start'];count=it['count']
    name=f'屏幕 {led:02d}  /  {g}' if led is not None else f'{g}  /  {matid:03d}'
    assert start>=0 and start+count<=len(raw)
    if not count:continue
    me=geometry(name,raw[start:start+count]);totpoly+=len(me.polygons)
    ob=obj(name,me,group_coll(g),groups[g]);me.materials.append(mats[matid])
    moving=('pod' if g in ('pod','podCables') else 'carousel' if g in ('carousel','fairLights') else 'tower' if g.startswith('tower') or g=='spire' else '')
    if moving:
        for prop in ('hide_render','hide_viewport'):
            drive(ob,prop,'(u if m else v)<.001',{'m':'manual','u':'set_'+moving,'v':moving})
    if led is not None:
        mod=ob.modifiers.new('节目调度 · LED','NODES');mod.node_group=ledgraphs[zone_for(led)]
        ob['屏幕编号']=led;screenobjs.append(ob)
del raw
log('Imported',len(groups),'groups',totpoly,'faces and',len(screenobjs),'surfaces')

# Eight geometric light positions share one set of apertures per bank.
# Phase moves only the far end, so the source never leaves the lamp.
def ghost(n,c,bank=None):
    ma,t,em=emit(n)
    chan_color(em.inputs[0],'default_value',c)
    tr=node(t,'ShaderNodeBsdfTransparent',145,176)
    add=node(t,'ShaderNodeAddShader',390,82)
    out=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL');out.location=(607,77)
    L=t.links.new; L(tr.outputs[0],add.inputs[0]);L(em.outputs[0],add.inputs[1]);L(add.outputs[0],out.inputs[0])
    geo=node(t,'ShaderNodeNewGeometry',-1640,322)
    dot=node(t,'ShaderNodeVectorMath',-1390,322);dot.operation='DOT_PRODUCT'
    L(geo.outputs['Normal'],dot.inputs[0]);L(geo.outputs['Incoming'],dot.inputs[1])
    proj=calc(t,'ABSOLUTE',dot.outputs[1],0,-1183,286)
    fall=calc(t,'POWER',proj,4.65 if bank is not None else 3.45,-973,277)
    wind=node(t,'ShaderNodeVectorMath',-1388,-10,'烟雾漂移');wind.operation='ADD';L(geo.outputs['Position'],wind.inputs[0])
    for i,v in enumerate((.43,-.53,.21)): drive(wind.inputs[1],'default_value',f't*{v}',{'t':'phase'},i)
    noise=node(t,'ShaderNodeTexNoise',-1189,-12)
    noise.inputs['Scale'].default_value=.19 if bank is not None else .1
    noise.inputs['Detail'].default_value=2.65;noise.inputs['Roughness'].default_value=.6
    L(wind.outputs[0],noise.inputs[0])
    rng=node(t,'ShaderNodeMapRange',-967,-43)
    for j,k in enumerate((.31,.71,.27,1.87),1):rng.inputs[j].default_value=k
    L(noise.outputs[0],rng.inputs[0]);fog=calc(t,'MULTIPLY',rng.outputs[0],fall,-730,250)
    gain=node(t,'ShaderNodeValue',-463,-44)
    if bank is not None:
        uv=node(t,'ShaderNodeTexCoord',-993,-384);sp=node(t,'ShaderNodeSeparateXYZ',-732,-310)
        L(uv.outputs['UV'],sp.inputs[0])
        fog=calc(t,'MULTIPLY',fog,sp.outputs[0],-472,250)
        drive(gain.outputs[0],'default_value','.66*g*p*b*a*(1-.86*v)',{'g':'master','p':'power','b':'beam','a':'bank'+str(bank),'v':'灯型0'})
    else:drive(gain.outputs[0],'default_value','.038*g*p*d',{'g':'master','p':'power','d':'air'})
    lum=calc(t,'MULTIPLY',fog,gain.outputs[0],-166,185)
    L(lum,em.inputs[1]);return ma
def invisible_shadow(o):
    o.visible_shadow=False; o.visible_glossy=False;o.visible_diffuse=False;o.visible_transmission=False
    o.display_type='WIRE';o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),dtype=bool))
def raypath(p,j,b,pat):
    x,y,z=p;side=1 if b%2 else -1
    f=(j%5-2)*.5;odd=1 if j%2 else -1
    if b<4:
        d=V((x,0,z+1.4)).normalized()
        e=V((d.z,0,-d.x))
        spread=(4.,20.,-18.,0.,7.,15.,-5.,26.)[pat]
        shift=(1.,9*f,-5*odd,0,5*f,13*sin(j*.69),10,2*f)[pat]
        q=p+spread*d+shift*e+V((0,-y+.08,0))
        if pat==4:q.x+=12*side
        sweep=e*(6.5+1.5*odd)+d*3.8
    elif b<6:
        q=p+V(((0,14*f,-31*side,0,15*side,11*sin(j*.577),-x*.82,side*14)[pat],
               (5,20,11,-18,4,9+14*sin(j*.68),1,24)[pat],
               (25,47,53,11,46,39,48,42)[pat]))
        sweep=V((10,5.+5*f,4))
    elif b<8:
        q=p+V(((0,17*f,-x*.7+odd*18,.05,23*side,13*cos(j*.56),-x*.94,15*side)[pat],
               (16,31,33,34,15,18+10*cos(j*.55),23,31)[pat],
               (8,19,25,1,33,28,39,6)[pat]))
        sweep=V((8.,2.,7*f))
    else:
        q=p+V(((.8*side,side*24,(-x*1.55 if b<10 else -side*29),0,side*12,side*22,(-x if b>=10 else side*13),side*28)[pat],
               (11,21,20,32,12,16+9*cos(j*.56),13,27)[pat],
               (0,16*f,7*odd,0,29,14*sin(j*.622),-z+67,6)[pat]))
        sweep=V((5*side,3.,8.1))
    radius=(.82,1.64,.94,1.05,1.8,1.88,1.03,.96)[pat]*(.88+.19*cos(j*.78))
    return q,sweep,radius
def beam_bank(b,points):
    n=14;at=[(0.,1.82),(.018,.91),(.085,.514),(.264,.323),(.608,.125),(.838,.026),(1.,0.)]
    faces=[];uv=[];indices=[];offsets=[];sets=[[] for _ in patterns]
    for j,p in enumerate(points):
        for mode,vertices in enumerate(sets):
            tip,sweep,radius=raypath(p,j,b,mode)
            d=(tip-p).normalized()
            e=d.cross(V((1.,0.,0.)) if b<4 else V((0.,0.,1.))).normalized()
            v=d.cross(e)
            for k,(z,f) in enumerate(at):
                for i in range(n):
                    a=i*tau/n
                    vertices.append(p.lerp(tip,z)+(e*cos(a)+v*sin(a))*(.105+radius*z))
                    if mode==0:offsets.append(sweep*z*(.78+.19*cos(j*.6)))
                if k and mode==0:
                    base=len(vertices)-n*2
                    gain=(1.07 if b<6 else .79)*(.82+.21*cos(j*.9))
                    for i in range(n):
                        s=base+i;u=base+(i+1)%n
                        faces.append((s,u,u+n,s+n));indices.append(int((j+b)%4<2))
                        uv.extend([(at[k-1][1]*gain,0)]*2+[(f*gain,1)]*2)
    name=f'光区 {b+1:02d}  /  '+settings['bank'+str(b)][3:]
    mesh=D.meshes.new(name);mesh.from_pydata(sets[0],[],faces);mesh.update()
    ob=obj(name,mesh,optics,root)
    for k in 'ab':mesh.materials.append(ghost(name+' · '+k,k,b))
    mesh.polygons.foreach_set('material_index',np.array(indices,dtype='<i4'))
    invisible_shadow(ob);uvmap(mesh,uv)
    ob.shape_key_add(name='静光')
    for j,vs in enumerate(sets[1:],1):
        key=ob.shape_key_add(name=patterns[j],from_mix=False)
        key.data.foreach_set('co',np.array(vs,dtype='f').ravel());drive(key,'value','q',{'q':'灯型'+str(j)})
    key=ob.shape_key_add(name='动态扫射',from_mix=False);key.slider_min=-1.45;key.slider_max=1.45
    key.data.foreach_set('co',(np.array(sets[0],dtype='f')+np.array(offsets,dtype='f')).ravel())
    drive(key,'value',f'(.36+v*.61+w*.22)*(1-.95*h-.96*p)*sin(t*{.678+.027*(b//2):.3f}+{b*.696:.3f})',
          {'t':'phase','h':'灯型0','v':'灯型4','w':'灯型5','p':'灯型3'})
for i in range(12):
    points=[V(l['p']) for l in stage['lamps'] if l['bank']==i]
    if points:beam_bank(i,points)
def haze():
    for i,tag in enumerate('ab'):
        points=[];faces=[];rng=random.Random(471+i)
        for k in range(18):
            q=V(((k%9-4)*10+rng.uniform(-4,4),rng.uniform(1,5) if k<9 else rng.uniform(13,21),rng.uniform(2,10)))
            r=V((rng.uniform(8,15),rng.uniform(3,7),rng.uniform(5,11)))
            for row in range(9):
                a=(row/8.-.5)*pi*.998
                base=len(points)
                for j in range(16):
                    t=tau*j/16
                    points.append(q+V((r.x*cos(a)*sin(t),r.y*sin(a),r.z*cos(a)*cos(t))))
                    if row:faces.append((base-16+j,base-16+(j+1)%16,base+(j+1)%16,base+j))
        m=D.meshes.new('局部雾光');m.from_pydata(points,[],faces);m.update()
        o=obj('局部散射 · '+tag,m,optics,root);invisible_shadow(o);m.materials.append(ghost(o.name,tag))
haze()
log('In-air light',len(stage['lamps']))
def luminaire(name,kind,p,target,power,color,size,bank=None):
    d=D.lights.new(name,kind);d.energy=power
    if kind=='AREA':d.shape='DISK';d.size=size
    elif kind=='SPOT':d.spot_size=radians(size);d.spot_blend=.67;d.shadow_soft_size=.19
    elif kind=='SUN':d.angle=radians(size)
    ob=obj(name,d,lights,None,world(p));ob.rotation_euler=(world(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    if isinstance(color,str):
        chan_color(d,'color',color);refs={'g':'master','p':'power'}
        if bank is not None:refs['z']='bank'+str(bank)
        drive(d,'energy',f'{power:.3f}*g*p'+('*z' if bank is not None else ''),refs)
    else:d.color=color
    return ob
luminaire('屋顶天光','SUN',(7,44,48),(0,4,1),1.54,(.59,.72,1.),16.)
luminaire('冷逆光','SUN',(-13,16,-14),(0,3,1),1.05,(.67,.47,1.),10.)
for side in [-1,1]:
    luminaire('轮廓 · 外沿','AREA',(side*23,36,19),(side*12,23,0),10400,(.7,.78,.97),13.)
    luminaire('舞群面光','AREA',(side*12,11,20),(side*8,2,0),4200,(1,.81,.65),8.)
    luminaire('舱底反光','AREA',(side*7,8,8),(side*2,21,0),3550,'b',6.)
    luminaire('乐队区 · 暖白','AREA',(side*23,6,8),(side*23,1,3),1480,(1.,.82,.67),3.6)
for i,x in enumerate(range(-36,37,12)):
    luminaire('屏幕溢光','AREA',(x,8.9,-.72 if abs(x)<15 else 1.16),(x,0.,10),3100,'b' if i%2 else 'a',11.)
    luminaire('台口染色','AREA',(x,3.5,11.7),(x,0.,5),1050,'a' if i%2 else 'b',5.)
for i in range(12):
    samples=[p['p'] for p in stage['lamps'] if p['bank']==i]
    for j,p in enumerate(samples[1::5]):
        x,y,z=p;side=1 if i%2 else -1
        target=(.72*x,.08,6+.19*z) if i<6 else (x+side*14,8.,z+69)
        spot=luminaire('追光  /  '+settings['bank'+str(i)][3:],'SPOT',p,target,5200 if i<6 else 21200,'a' if (i+j)%2 else 'b',14.5 if i<6 else 18.,i)
        drive(spot,'rotation_euler',f'{spot.rotation_euler.z:.6f}+(1-h)*.38*sin(t*.77+{i*.32+j*.577:.4f})',{'t':'phase','h':'灯型0'},2)
views=[]
for i,rec in enumerate(stage['cams'],1):
    name=f"{i:02d}  /  "+rec['name'];dat=D.cameras.new(name)
    dat.clip_start=.065;dat.clip_end=1060.;dat.sensor_fit='VERTICAL';dat.sensor_height=20.25
    dat.lens=dat.sensor_height/(2.*tan(.5*radians(rec['fov'])))
    ob=obj(name,dat,camgroup,None,world(rec['p']));ob['镜头ID']=str(rec['id'])
    ob.rotation_euler=(world(rec['target'])-ob.location).to_track_quat('-Z','Y').to_euler()
    views.append(ob)
sc.camera=views[args.cam-1]
sc.render.use_compositing=True
nt=D.node_groups.new('后期  /  镜头光晕','CompositorNodeTree');sc.compositing_node_group=nt
nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=node(nt,'CompositorNodeRLayers',-335,0);glow=node(nt,'CompositorNodeGlare',-20,0);target=node(nt,'NodeGroupOutput',295,0)
for k,v in {'Type':'Fog Glow','Quality':'High','Threshold':.75,'Strength':.73,'Size':.69}.items():glow.inputs[k].default_value=v
nt.links.new(rl.outputs['Image'],glow.inputs['Image']);nt.links.new(glow.outputs['Image'],target.inputs[0])

# Procedural atmospheric particles. Random values are stored on the model,
# time is evaluated by Geometry Nodes and any frame can be opened independently.
def particles(k,N):
    seed=random.Random(3791+k);U=seed.uniform
    name=f'粒子 {k:02d}  /  '+fxlabels[k]
    colors=[[],[0xd5f2ff,0xffffff],[0xffb25a,0xffeabd],[0xffab1a,0xff672a,0xffd788],
            [0x5bd7ff,0xff6493,0xfffff3,0xf9b75b,0x74f2bc],[0xff5e86,0xf94064,0xe981ac]][k]
    mats=[];vtx=[];fac=[];ids=[];seeded=[];speeds=[];starts=[]
    for color in colors:
        m,t,em=emit(name+f' · {color:06X}',rgb(color))
        lum=[0,2.25,2.6,14.2,2.63,2.51][k]
        drive(em.inputs[1],'default_value',f'{lum}*g*d',{'g':'fx','d':'特效'+str(k)})
        mats.append(m)
    for i in range(N):
        phase=seed.random();x=U(-42,42);z=U(-8,34)
        if k==3:x=9*(i%8-3.5);z=11+U(-.14,.14)
        speed=U(.67,.94) if k==3 else U(.043,.11)
        start=len(vtx);sel=i%len(colors)
        r=U(.37,1.26)*[0,.068,.041,.035,.084,.118][k]
        if k in (1,2,3):
            h=[0,1,1,4.6][k]*r
            shape=[(r,0,0),(0,0,r),(-r,0,0),(0,0,-r),(0,h,0),(0,-h,0)]
            polygons=[(j,(j+1)%4,4) for j in range(4)]+[((j+1)%4,j,5) for j in range(4)]
        elif k==4:
            shape=[(-r,.5*r,0),(r,.5*r,0),(r,-.5*r,0),(-r,-.5*r,0)]
            polygons=[(0,1,2,3)]
        else:
            shape=[(-r,0,0),(-r*.25,-.58*r,.28*r),(.69*r,-.59*r,.31*r),(r,0,0),(.69*r,.59*r,.31*r),(-r*.25,.58*r,.28*r)]
            polygons=[(0,1,2,3),(0,3,4,5)]
        vtx.extend(shape);fac.extend(tuple(start+j for j in f) for f in polygons);ids.extend([sel]*len(polygons))
        seeded.extend([phase]*len(shape));speeds.extend([speed]*len(shape));starts.extend([(x,0,z)]*len(shape))
    me=D.meshes.new(name); me.from_pydata(vtx,[],fac);me.update()
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.asarray(ids,dtype='<i4'))
    for key,dat in [('随机相位',seeded),('速度',speeds),('原点',starts)]:
        vec=key=='原点'
        a=me.attributes.new(key,'FLOAT_VECTOR' if vec else 'FLOAT','POINT')
        a.data.foreach_set('vector' if vec else 'value',np.asarray(dat,dtype='f').ravel())
    ob=obj(name,me,fxgroup,root);ob.visible_shadow=False;ob.visible_glossy=False
    for prop in ('hide_render','hide_viewport'):drive(ob,prop,'g*d<.001',{'g':'fx','d':'特效'+str(k)})
    ng=geomtree(name);L=ng.links.new;md=ob.modifiers.new('不依赖缓存的运动','NODES');md.node_group=ng
    srcnode=node(ng,'NodeGroupInput',280,1050)
    dst=node(ng,'NodeGroupOutput',1290,1050)
    setpos=node(ng,'GeometryNodeSetPosition',1030,1050)
    L(srcnode.outputs[0],setpos.inputs[0]);L(setpos.outputs[0],dst.inputs[0])
    def attr(key,y,vec=False):
        a=node(ng,'GeometryNodeInputNamedAttribute',-1800,y);a.data_type='FLOAT_VECTOR' if vec else 'FLOAT';a.inputs['Name'].default_value=key
        return a.outputs['Attribute']
    phase=attr('随机相位',300);speed=attr('速度',628);origin=attr('原点',1034,True)
    now=node(ng,'GeometryNodeInputSceneTime',-1800,851)
    t=calc(ng,'MULTIPLY',now.outputs['Seconds'],speed,-1580,770)
    dt=calc(ng,'ADD',t,phase,-1350,740)
    q=calc(ng,'FRACT',dt,0,-1117,750)
    v=calc(ng,'MULTIPLY',phase,93.43,-1350,350)
    spin=calc(ng,'MULTIPLY',q,22.37,-900,272)
    angle=calc(ng,'ADD',v,spin,-698,148)
    wobble=calc(ng,'MULTIPLY',q,1.4 if k==3 else 5.6,-900,-13)
    wa=calc(ng,'ADD',v,wobble,-680,-175)
    drift=calc(ng,'SINE',wa,0,-445,-261);ds=calc(ng,'COSINE',wa,0,-445,-488)
    drift=calc(ng,'MULTIPLY',drift,q if k==3 else 1.65,-225,-186)
    if k==3:
        dt=calc(ng,'MULTIPLY',q,10.,-884,856);dy=calc(ng,'SUBTRACT',15.,dt,-668,845)
        height=calc(ng,'MULTIPLY',q,dy,-448,844)
    else:
        dy=q if k==2 else calc(ng,'SUBTRACT',1.,q,-738,850)
        height=calc(ng,'MULTIPLY',dy,24. if k==2 else 27.,-446,815)
    shift=node(ng,'ShaderNodeCombineXYZ',12,0);L(drift,shift.inputs[0]);L(height,shift.inputs[1]);L(ds,shift.inputs[2])
    axis=node(ng,'ShaderNodeVectorMath',281,0);axis.operation='ADD';L(origin,axis.inputs[0]);L(shift.outputs[0],axis.inputs[1])
    L(axis.outputs[0],setpos.inputs['Offset'])
    size=calc(ng,'MULTIPLY',q,pi,-674,512);scale=calc(ng,'SINE',size,0,-428,512)
    p=node(ng,'GeometryNodeInputPosition',-165,466);mul=node(ng,'ShaderNodeVectorMath',75,460);mul.operation='SCALE'
    L(p.outputs[0],mul.inputs[0]);L(scale,mul.inputs['Scale'])
    end=mul.outputs[0]
    if k in (4,5):
        spin=node(ng,'ShaderNodeVectorRotate',414,468,'翻飞');spin.rotation_type='AXIS_ANGLE'
        L(end,spin.inputs['Vector']);spin.inputs['Axis'].default_value=(.8,.7,.2);L(angle,spin.inputs['Angle']);end=spin.outputs[0]
    L(end,setpos.inputs['Position'])
for k,n in enumerate((3300,1940,1520,2800,2350),1): particles(k,n)
log('Particle layers',len(fxgroup.objects))

# The score, source images and short operating notes travel with the .blend file.
def textblock(name,body):
    txt=D.texts.new(name);txt.write(body);txt.use_fake_user=True;return txt
def setup_editor():
    sc['节目数']=len(shows);sc['调度提示数']=len(cues);sc['秒数']=total
    sc['导入三角面']=totpoly;sc['屏幕数']=len(screenobjs);sc['机位数']=len(views)
    sc['灯位数']=len(stage['lamps']);sc['静态观测数']=len(photos)
    sc['当前总控']=desk.name;sc['开场预览帧']=sc.frame_current
    sc['说明']='纯舞美演出预演。舞台尺寸、机构行程、灯光和画面均为设计重建。'
    for f in D.images:
        if f.source=='FILE':
            assert f.packed_file,f.name
            f.use_fake_user=True
    guide=f"""《天外来物》  |  2024.07.14 · 北京国家体育场

直接打开 .blend 即可，所有画面已嵌入。无需外接插件或启用脚本。工程只包含舞美、器材和光效，无人像与音乐。
使用数字键盘 0 进入当前摄像机。实体模式适合查看结构，切换至渲染模式或按 F12 检查灯光、发光和叠化。
时间轴每秒 24 帧，起点 1，终点 {sc.frame_end}，总长 {tc(total)}。在时间线上使用标记跳转到 {len(shows)} 个节目段落。
工程打开时预览第 {sc.frame_current} 帧，返回第 1 帧从头查看。静态机位可在集合 09 中选择，再按 Ctrl 加数字键盘 0。
为方便手动巡视，节目段切换时不强制切换机位。

选中集合 00 的「舞台总控」，在物体属性底部展开「自定义属性」。
01 至 05 调节灯具、屏幕、光束、雾光与粒子。06 可全局指定画面。07 开启手动接管，08 至 12 调整翼屏和升降机构。
13 至 24 是十二个灯区的独立增益，25 为观众灯海，26 是对现场静态缩略图观测值的混合量。
27 至 32 可逐区单独选画面。负一继承上级控制，0 至 19 对应「04  /  屏幕索引」。
关闭机构手动接管即可恢复自动编排。实时画面切换使用几何节点。演出提示、动作和光色可在「调度轨」动作曲线中微调。
叶片以本地 Y 轴开合，机构以米为单位。八种灯型通过十二组形态键过渡。雪、星尘、火花、彩片与花瓣使用几何节点，支持任意帧跳转。

{len(cues)} 条提示依据现场画面、分段资料和创作编排，非官方控台记录。场次片长按 28 段公开视频标称时长相加，段内曲目分界部分为估计。
用 --timeline 指定中控台导出文件时，读取节目及提示、灯色、画面、机构、特效、六路画面指定和十二区增益与静音。
网页独立灯区的水平、俯仰、束宽、色彩覆盖和镜头操作不随编排转入。Blender 光束和粒子用原生几何与材质重新实现，画面与网页会有差异。
"""
    manual=textblock('00  /  使用说明',guide)
    textblock('01  /  节目表','\n'.join(f"{q['id']:02d}   {tc(q['start'])}   {F(q['start']):6d} 帧   {q['title']}   {q['duration']} 秒" for q in shows))
    textblock('02  /  调度提示','\n'.join(f"{i+1:03d}   {tc(q['t'])}   {F(q['t']):6d} 帧   {q['a']}   {q['b']}   {patterns[q['pattern']]}   {fxlabels[q['fx']]}   {arts[q['art']]}" for i,q in enumerate(cues)))
    textblock('03  /  机位索引','\n'.join(f"{o.name:<24}  {o.data.lens:.2f} mm" for o in views))
    textblock('04  /  屏幕索引','\n'.join(f"{i:02d}   {s}" for i,s in enumerate(arts)))
    textblock('timeline.json',json.dumps(score,ensure_ascii=False,indent=2))
    if photos:textblock('samples.json',json.dumps(photos,separators=(',',':')))
    for o in bpy.context.selected_objects:o.select_set(False)
    desk.select_set(True);bpy.context.view_layer.objects.active=desk
    for screen in D.screens:
        for area in screen.areas:
            space=area.spaces.active
            if area.type=='VIEW_3D':
                space.camera=sc.camera;space.overlay.show_overlays=False
                space.clip_start=.03;space.clip_end=950;space.shading.type='SOLID';space.shading.color_type='TEXTURE'
                space.shading.light='STUDIO';space.shading.show_object_outline=False
                space.region_3d.view_distance=82;space.region_3d.view_location=(0,-6,10)
                space.region_3d.view_rotation=sc.camera.matrix_world.to_quaternion()
                space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=6.2
            elif area.type=='TEXT_EDITOR':space.text=manual
            elif area.type=='PROPERTIES':
                try:space.context='OBJECT'
                except TypeError:pass
            elif area.type=='DOPESHEET_EDITOR':space.show_markers=True
    if 'Layout' in D.workspaces:D.workspaces['Layout'].name='舞台总控'
    if 'Scripting' in D.workspaces:D.workspaces['Scripting'].name='节目与说明'
def drivers_ok():
    bad=[]
    for seq in [D.objects,D.lights,D.shape_keys,D.node_groups,[m.node_tree for m in D.materials if m.node_tree]]:
        for ob in seq:
            if ob.animation_data:
                for fc in ob.animation_data.drivers:
                    if not fc.driver.is_valid or not fc.is_valid or not fc.driver.is_simple_expression:bad.append((ob.name,fc.data_path,fc.driver.expression))
    if bad:raise RuntimeError('无效驱动器 '+repr(bad[:6]))
def validate():
    assert len(sc.timeline_markers)==len(shows)
    assert set(o['屏幕编号'] for o in screenobjs)==set(range(33))
    assert len(views)==len(stage['cams']) and len(fxgroup.objects)==5
    for q in (cues[0],cues[len(cues)//4],cues[len(cues)//2],cues[-1]):
        pos=min(F(q['t']+q['fade'])+1,sc.frame_end);sc.frame_set(pos)
        if not args.timeline:
            for g,attr,expect in (('carousel',groups['carousel'].location.y,-16*(1-q['carousel'])),
                                 ('tower0',groups['tower0'].location.y,-12*(1-q['tower'])),
                                 ('pod',groups['pod'].location.y,19.9*(1-q['pod'])),
                                 ('lift0',groups['lift0'].location.y,2.5*q['lift'])):
                assert abs(attr-expect)<.002,(g,attr,expect)
            assert abs(bus['power']-q['power'])<.001
        for z,ng in enumerate(ledgraphs):
            select=next(n for n in ng.nodes if n.bl_idname=='GeometryNodeIndexSwitch')
            assert select.inputs[0].default_value==round(bus['画面组合'+str(z)]),(z,pos)
    drivers_ok()
validate()
preview=args.time if args.time is not None else min(total-.25,4528)
sc.frame_set(max(1,min(F(preview),sc.frame_end)));bpy.context.view_layer.update()
log('Checked',len(D.objects),'objects',sc.frame_current,'preview frame')
if args.test:
    sc.render.resolution_x=1066;sc.render.resolution_y=600;sc.cycles.samples=3
    sc.render.filepath=str(out.parent/f'测试_{int(preview)}_{args.cam}.png')
    bpy.ops.render.render(write_still=True)
else:
    setup_editor()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    log('Saved',out.name)
