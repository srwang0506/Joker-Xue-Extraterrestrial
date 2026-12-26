import bpy,json
from pathlib import Path
from mathutils import Matrix
S=bpy.context.scene;D=bpy.data
here=Path(__file__).resolve().parent
shots=json.loads((here/'标定.json').read_text())
g=D.collections.new('47  /  七机位 · 现场视线');S.collection.children.link(g);g.color_tag='COLOR_02'
for j,row in enumerate(shots,1):
 key='G%02d'%j
 name=key+'  /  '+row['title'];d=D.cameras.new(name);o=D.objects.new(name,d);g.objects.link(o)
 o.location=row['location'];o.rotation_euler=Matrix(row['rotation']).to_euler()
 d.sensor_width=36;d.lens=row['lens'];d.clip_start=[67.,9.,7.,55.,64.,6.0,.06][j-1];d.clip_end=760
 d.display_size=.33;d.passepartout_alpha=1
 o['拟合参考帧']=1+row['t']*24;o['目视控制点数']=row['n'];o['投影偏差 px @480']=row['rms']
 o['标注']='单个近似视角，非相机追踪。前景裁切用来避开近端遮挡。'
bpy.context.view_layer.update()
print('RESECTION',len(g.objects),flush=True)
