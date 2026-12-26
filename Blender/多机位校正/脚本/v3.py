"""Rebuild on a pristine V2. All data stay on the project volume."""
from pathlib import Path
here=Path(__file__).resolve().parent
def run(p,ns=None):
    p=p.resolve()
    if ns is None:ns={'__file__':str(p),'__name__':'__main__'}
    exec(compile(p.read_text(),str(p),'exec'),ns)
for nm in ['v3relay','v3ship','v3pylon']:run(here/(nm+'.py'))
run(here/'../../精修/工坊/base.py',globals())
# base.py may use its own W. Make it explicit for scripted building across volumes.
W=here
assert '已校正环体' in O['shipHull'] and not sc.get('校准版')
sc['校准版']='3.0'
sc['精修版本']='3.0'
sc.name='天外来物   /  2024 鸟巢 · 多机位校正'
cabinet=collection('27  /  分屏调度与采光')
ctrl('42 自然天光',1,0,2,'跟随开场日光逐渐衰减。0 可直接改为全夜场')
ctrl('43 舷缘灯带',1,0,3,'主舰腰灯和上、下边缘')
ctrl('44 舱底灯箱',1,0,3,'内盘导光板和八组折角灯箱')
ctrl('45 屏间灯架',1,0,3,'两翼与竖屏之间的透镜矩阵和灯带')
ctrl('46 中央透光',1,0,1,'开启开场透景幕。0 关闭透光')
ctrl('47 舷幕亮度',1,0,3,'双排折面屏独立增益')
ctrl('48 两翼内折',1,0,1,'内侧七扇保持独立退折，0 为全闭')
def boolctl(key,v,desc):
 desk[key]=v;desk.id_properties_ui(key).update(default=v,description=desc);desk.update_tag()
boolctl('49 现场分屏',True,'启用补充画面及开场、组曲与返航的校正调度。手动指定画面优先')
track=obj('同步  /  鸟巢场补充轨',None,cabinet)
track.empty_display_size=.01;track.hide_select=True
def channel(prop,seq,mode='LINEAR'):
 for sec,val in seq:
  track[prop]=float(val)
  track.keyframe_insert(data_path='["'+prop+'"]',frame=1+round(sec*24),group=prop)
 track.update_tag()
 if mode!='LINEAR':
  act=track.animation_data.action
  for fc in act.layers[0].strips[0].channelbags[0].fcurves:
   if fc.data_path=='["'+prop+'"]':
    for key in fc.keyframe_points:key.interpolation=mode
def var(fc,name,src,key):
 v=fc.driver.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=src;v.targets[0].data_path='["'+key+'"]'
def mul(fc,expr,**kwargs):
 for a,k in kwargs.items():var(fc,a,track if k in track else desk,k)
 fc.driver.expression='('+fc.driver.expression+')*('+expr+')'
def relink(o,attr,seq):
 for f in o.animation_data.drivers:
  if f.data_path==attr:
   for k in seq:var(f,*k)
   return f
channel('天光',[(0,1),(218,.97),(600,.77),(1250,.39),(1950,.12),(2560,.034),(3200,0)])
channel('桥灯',[(0,.06),(157,.06),(170,.62),(190,1),(213,.74),(230,.06),(285,.46),(345,.83),(381,.06),(388,1),(399,.04),(460,.73),(496,.94),(500,.025),(536,.05),(542,.91),(570,.7)])
channel('舷灯',[(0,.015),(158,.015),(169,.51),(188,.88),(215,1),(230,.34),(256,.5),(385,.59),(393,1),(413,.32),(445,.67),(460,1),(496,.77),(499,.02),(538,.04),(542,.75),(1310,.5),(1668,.42),(1679,.75),(2858,.7),(2870,.41),(3411,.65),(4378,.43),(4426,.24),(5870,.45),(5920,.18),(6038,.71),(6465,.32),(6784,.7),(9910,.94)])
channel('盘灯',[(0,.024),(157,.024),(178,.14),(194,.55),(225,.43),(249,.14),(298,.22),(388,.45),(420,.15),(448,.5),(490,.95),(499,.02),(540,.07),(544,.64),(4300,.47),(4414,.42),(4800,.75),(6050,.32),(6465,.23),(6784,.7),(9910,.93)])
channel('开口',[(0,1),(166,1),(185,.87),(190,.85),(195,.49),(221,.61),(234,.92),(273,.68),(326,.58),(330,.36),(350,.61),(365,.65),(386,.87),(444,.78),(455,.45),(490,.52),(500,.94),(540,.9),(545,.18),(580,0)])
channel('铰链',[(0,0),(233,0),(243,.39),(261,.64),(325,.64),(334,.55),(348,.55),(355,.64),(381,.64),(390,.85),(420,.77),(443,.76),(457,.72),(496,.72),(501,.78),(537,.78),(544,.62),(784,.46),(800,.31),(2630,.6),(2858,.54),(4378,.4),(4415,.72),(4600,.66),(5919,.45),(6465,.03),(6782,.04),(9865,.6),(9955,.62),(10103,.72),(10270,.8)])
channel('翼控',[(0,1),(781,1),(792,0),(2627,0),(2634,1),(2850,1),(2859,0),(4411,0),(4414,1),(4584,1),(4593,0),(6461,0),(6466,1),(6778,1),(6784,0),(9860,0),(9866,1)])
channel('舱位',[(0,0),(201,.0),(217,.052),(233,.18),(252,.31),(270,.43),(292,.64),(316,.78),(357,.91),(382,1),(497,1)])
channel('舱控',[(0,1),(388,1),(392,0)])
# -1 leaves the original programme's 101 variants, fades and cue routing alone.
channel('分镜',[(0,-1),(51,0),(123,1),(165,2),(188,12),(193,3),(221,4),(229,12),(249,4),(330,3),(350,4),(384,5),(399,12),(426,5),(447,6),(498,12),(541,9),(600,-1),(2628,13),(2701,-1),(4378,8),(4575,-1),(6465,7),(6784,-1),(10103,11),(10276,-1)],'CONSTANT')
channel('环幕',[(0,12),(51,0),(165,2),(193,3),(226,5),(255,3),(380,6),(398,5),(450,3),(475,6),(498,12),(541,9),(605,-1),(1049,12),(1679,-1),(2628,13),(2701,-1),(2858,12),(3411,-1),(4378,8),(4660,-1),(4744,8),(4821,-1),(5199,8),(5262,-1),(5919,12),(6038,-1),(6465,7),(6784,-1),(7780,12),(7916,10),(8274,12),(8359,-1),(9408,12),(9589,-1),(9866,2),(9970,-1),(10103,11),(10276,-1)],'CONSTANT')
for chan in (track.animation_data.action.layers[0].strips[0].channelbags[0].fcurves):
 for k in chan.keyframe_points:
  if k.interpolation!='CONSTANT':k.interpolation='LINEAR'
track.animation_data.action.name='北京场  /  日落、分屏、舱体与翼屏'
for step3 in ('飞行与台口','翼幕','折页','放映','照明','复核','遮幕','审看'):
 if step3=='审看':
  run(here/'v3hanging.py')
  run(here/'v3stands.py')
 run(here/(step3+'.py'),globals())
 print('READY',step3,flush=True)

