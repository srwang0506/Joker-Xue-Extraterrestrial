"""Only independent, nonuniform QC stills. No animation output."""
import bpy,math,csv,json
from pathlib import Path
D=bpy.data;S=bpy.context.scene;W=Path(__file__).resolve().parent
rows=list(csv.reader((W/'../参考/新机位/七机位时间索引.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
dest=W.parent/'实渲'/'对照点';dest.mkdir(exist_ok=True)
S.camera=next(o for o in S.objects if o.type=='CAMERA' and o.name.startswith('F06 '))
rr=S.render;rr.resolution_percentage=100;rr.resolution_x=512;rr.resolution_y=288;rr.image_settings.file_format='PNG';rr.image_settings.color_depth='8';rr.use_persistent_data=True
S.cycles.device='CPU';S.cycles.samples=2;S.cycles.adaptive_min_samples=2;S.cycles.max_bounces=2;S.cycles.use_denoising=True
S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=1;S.cycles.transmission_bounces=1
sync=D.objects['航时  /  北京场 · 24 帧校正'];track=D.objects['同步  /  鸟巢场补充轨']
rec=[]
for r in rows:
 f=int(r[2]);S.frame_set(f)
 rec.append(dict(frame=f,wing=round(100*track['铰链'],1),lift=round(100*track['舱位'],1),door=round(100*sync['门片'],1),panel=int(sync['翼面']),centre=int(sync['主面']),ring=int(sync['舷面']),relay=int(sync['转播'])))
(dest/'测点.json').write_text(json.dumps(rec,ensure_ascii=False))
prior=[205,246,264,324,390,407,460,188,193,501,234,258,354,378,442,489]
for i in prior+[int(r[1]) for r in rows if int(r[1]) not in prior]:
 out=dest/f'F{1+24*i}.png'
 if out.exists():continue
 S.frame_set(1+24*i);rr.filepath=str(out)
 bpy.ops.render.render(write_still=True)
print('QC',len(rec))
