"""Sample only public JPEG seek thumbnails. Do not store faces or audio."""
from pathlib import Path
import json, numpy as np
from PIL import Image
root=Path('ref')
pages=json.loads((root/'BV1u3b7ehEBo.json').read_text())
all=[]
t=0
for part in pages:
    p=root/'stills'/('A'+str(part['page']))
    meta=json.loads(p.with_suffix('.json').read_text())
    for i,dt in enumerate(meta['times']):
        if i%100==0:
            im=np.array(Image.open(str(p)+'-'+str(i//100)+'.jpg').convert('RGB'))
            h,w=im.shape[:2];h/=10;w/=10
        x=i%10;y=i//10%10
        rgba=im[round((y+.06)*h):round((y+.9)*h):2,round((x+.07)*w):round((x+.93)*w):2].astype(float)
        peak=rgba.max(2)
        sat=(peak-rgba.min(2))/(peak+12)
        ww=np.minimum(peak,180)*(sat**1.8)+1e-7
        rgb=(rgba*ww[:,:,None]).sum((0,1))/ww.sum()
        rgb=np.clip(rgb*242/max(1,rgb.max()),0,255).round().astype(int)
        level=float(np.clip((np.percentile(peak,87)*.77+peak.mean()*.42)/180,.05,1))
        confidence=float(np.clip(np.average(sat,weights=peak+1)*1.39,.07,.95))
        band=[float(np.round(np.percentile(v,80)/255,3)) for v in np.array_split(peak,12,axis=1)]
        if dt<part['duration']:all.append([t+dt,*rgb.tolist(),round(level,3),round(confidence,3),*band])
    t+=part['duration']
Path('samples.json').write_text(json.dumps(all,separators=(',',':')))
print('Observed frames',len(all),t)

