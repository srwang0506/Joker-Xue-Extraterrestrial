"""Sparse control point resection. Inputs are visual estimates in a 480x270 display, not surveyed landmarks."""
from pathlib import Path
import numpy as np,json,math
from math import sin,cos,pi
W=Path(__file__).resolve().parent
# Units are stage metres. Y increases towards audience. Screen vertices from V5 preview model.
anchors={}
for k,sign in [('L',-1),('R',1)]:
 for label,x,y in [('a',48.33,2.795),('b',63.49,4.545),('c',19.8,-1.175),('d',41.2,1.52)]:
  for zz,v in [('t',22.45 if label in 'ab' else 18.6),('b',-1.69 if label in 'ab' else .6)]:anchors[k+label+zz]=[x*sign,y,v]
anchors.update(M=[0,0,0],T=[0,24.2,31.62],W=[0,25.16,28.92],B=[0,23.97,26.19],D=[0,-1.4,17.5],P=[0,61,0],J=[-45,36,0],K=[45,36,0],U=[0,-1.4,29.1])
# Nonlinear resection fits 3D translation, optical axis, roll and focal length. Cauchy loss limits cropped and hazy corners.
sets=[
 ('714 左高',17,[-78,116,39,8,10,9,0,34],{'Lbt':[10,84],'Lat':[67,72],'Lbb':[14,198],'Lab':[70,186],'Ldt':[92,82],'Lct':[144,66],'Ldb':[94,166],'Lcb':[145,152],'Rct':[251,49],'Rdt':[319,42],'Rcb':[252,131],'Rdb':[322,121],'Rat':[340,32],'Rbt':[374,30],'Rab':[340,116],'Rbb':[374,110],'M':[201,148],'P':[436,203],'D':[196,62]}),
 ('713 前场',15,[-31,103,7,1,4,12,0,30],{'Lbt':[12,98],'Lat':[80,99],'Lbb':[12,196],'Lab':[80,196],'Ldt':[115,112],'Lct':[202,113],'Ldb':[117,190],'Lcb':[201,190],'Rct':[365,112],'Rdt':[471,112],'Rcb':[365,188],'Rdb':[469,190],'U':[273,51],'M':[273,190],'D':[274,112],'P':[445,229]}),
 ('717 左内场',15,[-13,50,1,0,-1,14,0,29],{'Lct':[165,98],'Lcb':[166,242],'D':[281,136],'M':[269,231],'Rct':[452,100],'Rcb':[451,235]}),
 ('717 右高',17,[80,105,32,0,1,15,0,33],{'Lbt':[8,97],'Lat':[42,98],'Lbb':[9,177],'Lab':[42,179],'Ldt':[81,113],'Lct':[146,120],'Ldb':[82,185],'Lcb':[151,199],'Rct':[284,146],'Rdt':[348,155],'Rcb':[284,218],'Rdb':[348,241],'Rat':[380,149],'Rbt':[455,160],'Rab':[376,259],'Rbb':[452,275],'U':[237,71],'D':[221,130],'M':[217,207]}),
 ('720 左侧',59,[-106,68,43,0,11,8,0,33],{'Lbt':[43,105],'Lat':[115,83],'Lbb':[63,246],'Lab':[134,213],'Ldt':[142,75],'Lct':[196,54],'Ldb':[154,197],'Lcb':[200,169],'Rct':[314,24],'Rdt':[410,5],'Rcb':[318,112],'Rdb':[408,86],'Rat':[432,0],'Rbb':[478,52],'M':[254,146]}),
 ('720 右低',22,[47,94,2,1,0,8,0,18],{'Lbt':[118,103],'Lat':[137,103],'Ldt':[151,107],'Lct':[194,107],'Rct':[258,107],'Rdt':[306,105],'Rcb':[259,148],'Rdb':[306,150],'Rat':[327,92],'Rbt':[373,90],'Rbb':[370,157],'U':[240,68],'D':[238,109],'M':[238,149]}),
 ('720 左低',15,[-37,83,1,1,1,10,0,17],{'Lbt':[80,99],'Lat':[130,100],'Lbb':[80,165],'Lab':[130,167],'Ldt':[150,117],'Lct':[209,122],'Ldb':[150,170],'Lcb':[211,169],'Rct':[289,130],'Rdt':[332,131],'Rcb':[289,168],'Rdb':[331,166],'Rat':[343,127],'Rbt':[361,127],'Rbb':[360,166],'M':[244,168],'D':[245,137],'U':[236,95]})]
def lm(title,t,guess,measure):
 pts=np.array([anchors[k] for k in measure]);v=np.array(list(measure.values()))
 X,Y,Z,A,B,C,R,L=guess
 init=np.array([X,Y,Z,math.atan2(A-X,Y-B),math.atan2(C-Z,math.hypot(X-A,Y-B)),R,L])
 def proj(vals):
  x,y,z,pan,tilt,g,l=vals
  a=np.array([cos(pan),sin(pan),0]);b=np.array([-sin(pan)*sin(tilt),cos(pan)*sin(tilt),cos(tilt)])
  d=np.cross(a,b);basis=np.array([cos(g)*a+sin(g)*b,-sin(g)*a+cos(g)*b,d]).T
  q=(pts-[x,y,z])@basis
  return q[:,:2]/np.maximum(5,q[:,2:])*[l*480/36,-l*480/36]+[240,135],basis
 def res(vals):
  pp,basis=proj(vals);r=pp-v
  return np.r_[np.arcsinh(r.ravel()/8), (vals-init)/[16,21,6 if Z>20 else 2,.49,.24,.046,10]]
 a=init.copy()
 for _ in range(65):
  f=res(a);j=np.array([(res(a+d)-f)/1.e-5 for d in np.eye(len(a))*1.e-5]).T
  h=np.linalg.lstsq(j,-f,rcond=None)[0]
  for scale in (1.,.5,.25,.125,.0625,0):
   cand=a+h*scale
   if np.linalg.norm(res(cand))<=np.linalg.norm(f):break
  a=cand
 pp,basis=proj(a)
 rms=np.sqrt(np.mean((pp-v)**2))
 # Change from Y+ audience to Blender world Y-, camera sees along -Z.
 camera=np.diag([1,-1,1])@basis@np.diag([1,1,-1])
 print(title,'xyz tilt lens',np.round(a,2),'RMS',round(rms,1))
 return dict(title=title,t=t+188,location=(a[:3]*[1,-1,1]).tolist(),rotation=camera.tolist(),lens=a[-1],rms=round(float(rms),2),n=len(pp),screenpoints=measure)
(W/'标定.json').write_text(json.dumps([lm(*s) for s in sets],ensure_ascii=False,indent=1))

