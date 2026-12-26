"""Adapt the shipped real-time camera and lighting engine for the V5 baked edit."""
from pathlib import Path
w=Path(__file__).resolve().parent; (w/'build').mkdir(exist_ok=True)
base=(w/'../源码/engine.mjs').read_text()
def replace(a,b):
 global base
 assert a in base,a
 base=base.replace(a,b,1)
base="import {bowlDetail} from '../roof.mjs'\nimport {applyWalls} from '../wings.mjs'\n"+base
replace("const t=await new T.TextureLoader().loadAsync(src);","""let image=await new T.TextureLoader().loadAsync(src)
  if(image.image.width>2060){
   let canvas=document.createElement('canvas');canvas.width=1920;canvas.height=1280
   canvas.getContext('2d').drawImage(image.image,0,0,1920,1280);image.dispose()
   image=new T.CanvasTexture(canvas)
  }
  const t=image;""")
replace('const attrs=',"""// Discard the old stationary racks inside V5's return wings and the legacy ceiling lights.
 const cut=(x,y,z,group)=>group==='stageGrid'?
  (Math.abs(x)<18&&y<19.79&&z<-.5||Math.abs(x)>19.51&&Math.abs(x)<46.92&&y>.15&&y<18.85&&z>-4.25&&z<2.2&&Math.abs(z+3.95)>.47):
  (group==='lighting'&&y>18.65)
 for(const m of P.model.meshes)if(['stageGrid','lighting'].includes(m.group)){
  for(let i=m.start*8;i<(m.start+m.count)*8;i+=24){
   if([i,i+8,i+16].some(u=>cut(raw[u],raw[u+1],raw[u+2],m.group)))raw.fill(0,i,i+24)
  }
 }
 const attrs=""")
replace('const count=lamps.length',"""for(let l of lamps){
   let [x,y,z]=l.p
   if(l.bank<4){
    let ratio=1.386*(l.bank<2?1:7.15/8.19)
    l.p=[x*ratio,19.9+(y-19.9)*1.255,-1.4+(z+1.4)*ratio]
   }else if(l.bank<6)l.p=[Math.sign(x)*(19.78+(Math.abs(x)-19.51)*.792),y,z]
 }
 const count=lamps.length""")
replace("const dummy=V()", """const stadium=bowlDetail(rig)\n const move=applyWalls({P,rig,art,scene})
 const dummy=V()""")
replace('function render(q,tm=q.t,ph=q.phase){',"""function render(q,tm,ph,state){
  const day=state.day=state.天光
  q.pod=state.舱位
  stadium(day)\n  desk.crowd=.56-.545*day
  desk.haze=.80-.48*day
  desk.bloom=.48-.27*day
  scene.background.setRGB(.001+day*.344,.002+day*.521,.006+day*.84)
  scene.fog.color.setRGB(.005+day*.33,.006+day*.401,.019+day*.616)
  scene.fog.density=.0034-.0011*day""")
replace('rig.podCables.scale.y=25.68','rig.podCables.scale.y=27.2355')
replace('rig.podCables.visible=q.pod>.001','rig.podCables.visible=true')
base=base[:base.index("  for(let i=1;i<=28;i++){")]+"""  move(q,tm,state)
"""+base[base.index("  rig.lightsticks.visible="):]
replace("m.emissive.set(color).lerp(a,.63)","m.color.set(color).multiplyScalar(.035);m.emissive.set(color).lerp(a,.63)")
replace('  const bankSet=',"""  main.color.lerp(Col(0xfff6ee),day);main.intensity+=1.85*day;fill.intensity+=1.38*day;side.intensity+=.44*day
  const bankSet=""")
replace('const {total,shows,cues}=P.line', 'const {total,shows,cues}=P.line')
replace("const cam=new T.PerspectiveCamera","""cams.push(...P.bake.cams)
 Object.assign(cams.find(c=>c.id==='ship'),{p:[32,19.4,43],target:[0,24,-1],fov:34})
 Object.assign(cams.find(c=>c.id==='led'),{p:[0,10,14],target:[0,9.7,-17],fov:38})
 const cam=new T.PerspectiveCamera""")
replace("cam.position.copy(d.add(center));cam.lookAt(center);cam.fov=fov;", """cam.position.copy(d.add(center));cam.lookAt(center);cam.fov=fov;""")
(w/'build/lighting.mjs').write_text(base)
