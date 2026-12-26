/** Main show props, metres, +Z faces the crowd. Based on the ShowIN stage photos
 * and the 2024 return-show angles. Ø15 m turntable, 8 × 9 m towers. Horse poses,
 * carvings, fittings and unseen surfaces are original reconstructions.
 * https://www.d-arts.cn/article/article_info/key/MTIwMDM4NDQyMjWDuYGqr5yocw.html
 * Nothing in this file needs a network connection or a texture loader.
 */
export function buildProps(b) {
  const {T,group,box,rod,ball,mesh,ring}=b
  const pi=Math.PI,tau=2*pi,{sin,cos,hypot}=Math,z0=[0,0,0],flip=[pi/2,0,0],sides=[-1,1]
  const gold=[0xf1b95c,.65,.28,.095],brass=[0xb06b32,.72,.28,.07],
    ink=[0x180e23,.27,.34],oxblood=[0x8b1227,.36,.33,.14],
    silk=[0xec3139,.23,.29,.2],lapis=[0x133d7c,.37,.31,.24],
    turquoise=[0x128c98,.27,.26,.21],ivory=[0xffddad,.14,.35,.14],
    amber=[0xff882d,.17,.3,1.32],lamp=[0xffdf96,.08,.22,3.35],
    glass=[0xffc27d,.23,.39,.62],lily=[0x88e6ff,.11,.3,1.2],
    coal=[0x0b1119,.31,.55],gun=[0x243549,.61,.38],metal=[0x7d95ab,.72,.28],
    silver=[0xc3d1df,.63,.28],tube=[0x9eeaff,.2,.24,2.6,'trim'],
    panel=[0xb5dbff,.13,.38,1.4,'a'],edge=[0xe2f3ff,.12,.23,2.0,'white']
  const at=(a,r,y=0)=>[sin(a)*r,y,cos(a)*r]
  const put=(g,m,y0,y1,r,r2=r,n=64)=>rod(g,m,[0,y0,0],[0,y1,0],r,n,r2)
  // Bake local transforms directly into objects. Each named group is one moving part.
  const V=(p)=>new T.Vector3(...p)
  function local(g,p=z0,a=0,k=1,tilt=0) {
    const R=new T.Quaternion().setFromEuler(new T.Euler(0,a,tilt,'YXZ')),base=V(p)
    const w=q=>V(q).multiplyScalar(k).applyQuaternion(R).add(base).toArray()
    const turn=o=>{o.quaternion.premultiply(R);o.scale.multiplyScalar(k);return o}
    return {
      point:w, add:(m,geo,q=z0,r=z0,sz=[1,1,1])=>turn(mesh(g,m,geo,w(q),r,sz)),
      box:(m,q,sz,r=z0)=>turn(box(g,m,w(q),sz,r)),
      ball:(m,q,sz,n=8,r=z0)=>{const o=ball(g,m,w(q),sz,n);o.rotation.set(...r);return turn(o)},
      rod:(m,j,l,d,n=6,e=d)=>rod(g,m,w(j),w(l),k*d,n,k*e),
      ring:(m,q,d,t,r=z0,n=16)=>turn(ring(g,m,w(q),d,t,r,n))
    }
  }
  // Meridional loft with hand-defined XY centre, profile radius and lateral radius.
  // This preserves sharp anatomy landmarks at knees, hooves, jaw and breast.
  function loft(path,n=10) {
    const a=[],ix=[]
    for(let i=0;i<path.length;i++) {
      const [x,y,h,w=h,z=0]=path[i],prev=path[Math.max(0,i-1)],next=path[Math.min(i+1,path.length-1)]
      const dx=next[0]-prev[0],dy=next[1]-prev[1],d=hypot(dx,dy)||1
      for(let j=0;j<n;j++) {
        let t=tau*j/n,f=h*cos(t)/d
        a.push(x-dy*f,y+dx*f,z+w*sin(t))
        if(i) {
          const u=i*n+j,v=i*n+(j+1)%n
          ix.push(u-n,v-n,u,u,v-n,v)
        }
      }
    }
    const tip=(path.length-1)*n
    for(let j=1;j<n-1;j++) ix.push(0,j+1,j,tip,tip+j,tip+j+1)
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(a,3))
    geo.setIndex(ix);geo.computeVertexNormals()
    return geo
  }
  const curve=(pts,d,n=5,steps=pts.length*2)=>new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(V)),steps,d,n,false)
  const plaque=(pts,depth=.02)=>new T.ExtrudeGeometry(new T.Shape(pts.map(([x,y])=>new T.Vector2(x,y))),{bevelEnabled:false,depth})
  const bead=new T.IcosahedronGeometry(1,0)
  const dot=(L,m,p,d)=>L.add(m,bead,p,z0,[d,d,d])
  const stone=(x,y)=>plaque([[0,y],[x,0],[0,-y],[-x,0]],.024)
  const cache=new Map()
  const use=(id,f)=>{if(!cache.has(id))cache.set(id,f());return cache.get(id)}
  // Hand-painted racing horses. The saddle, mantle, reins and tack are separate shells.
  function horse(L,id,flying) {
    const hide=[ivory,[0xf0d2af,.24,.32,.16],ivory,brass,ivory,ivory][id%6],velvet=[silk,lapis,turquoise,oxblood][id%4]
    const mane=id%3===0?brass:gold
    let serial=0
    const carve=(m,path,n=10)=>L.add(m,use('horse'+(serial++),()=>loft(path,n)))
    const line=(m,pts,d,n=5)=>L.add(m,use('curve'+(serial++),()=>curve(pts,d,n)))
    carve(hide,[[-.739,.12,.038,.036],[-.68,.085,.17,.152],[-.57,.066,.236,.204],[-.39,.024,.244,.21],[-.18,-.012,.223,.202],[.03,-.02,.222,.205],[.23,.018,.245,.214],[.38,.043,.24,.20],[.5,.081,.168,.163],[.556,.11,.053,.043]],16)
    carve(hide,[[.222,.04,.18,.179],[.31,.179,.207,.173],[.365,.285,.172,.138],[.409,.413,.14,.108],[.482,.554,.125,.095],[.576,.633,.097,.09],[.645,.648,.068,.055]],14)
    carve(hide,[[.438,.576,.051,.063],[.526,.591,.126,.109],[.598,.601,.131,.099],[.661,.551,.103,.076],[.735,.487,.069,.058],[.8,.438,.065,.059],[.837,.41,.064,.053],[.873,.397,.029,.034]],12)
    carve(mane,[[.135,.195,.016,.072],[.19,.322,.074,.097],[.27,.48,.066,.089],[.381,.604,.066,.067],[.464,.65,.044,.066],[.575,.69,.038,.048],[.656,.656,.008,.034]])
    carve(mane,[[-.57,.202,.048,.053],[-.68,.21,.074,.078],[-.77,.155,.092,.095],[-.817,.033,.091,.078],[-.81,-.117,.082,.073],[-.85,-.241,.064,.051],[-.946,-.335,.047,.042],[-1.024,-.333,.013,.014]])
    line(oxblood,[[-.61,.248,.05],[-.769,.184,.066],[-.81,.027,.078],[-.834,-.208,.059],[-.961,-.321,.021]],.013)
    for(const s of sides) {
      carve(hide,[[.538,.666,.039,.026,.055*s],[.525,.741,.034,.021,.066*s],[.486,.822,.003,.005,.078*s]],7)
      L.ball(ink,[.621,.61,.089*s],[.031,.027,.019],7)
      dot(L,lamp,[.632,.617,.104*s],.008)
      L.ball(ink,[.825,.442,.05*s],[.017,.011,.01],6)
      for(let j=0;j<4;j++) {
        const x=.41-j*.049,y=.613-j*.066
        carve(mane,[[x+.04,y+.02,.028,.026,.064*s],[x-.021,y-.054,.041,.032,.092*s],[x-.058,y-.137,.008,.012,.125*s]],6)
      }
      line(gold,[[.505,.722,.066*s],[.54,.59,.11*s],[.56,.499,.091*s],[.756,.393,.059*s],[.803,.401,.057*s]],.015)
      L.rod(velvet,[.742,.51,.055*s],[.68,.414,.07*s],.022)
      L.ring(brass,[.737,.388,.068*s],.04,.009,z0,10)
      line(oxblood,[[.756,.374,.068*s],[.614,.278,.159*s],[.394,.242,.215*s],[.157,.296,.138*s]],.01)
      line(velvet,[[.516,.134,.082*s],[.442,.034,.187*s],[.279,.073,.225*s],[.158,.134,.204*s]],.031)
      for(let j=0;j<3;j++) dot(L,gold,[.399-.079*j,.043+.019*j,(.216+.016*sin(j))*s],.016)
      // Curved cloth, saddle roll and leather stirrup.
      carve(velvet,[[-.377,.157,.019,.045,.153*s],[-.302,.106,.104,.066,.182*s],[-.15,.064,.147,.066,.194*s],[.01,.078,.136,.064,.195*s],[.147,.134,.082,.057,.167*s],[.166,.176,.012,.018,.144*s]],8)
      line(gold,[[-.372,.125,.211*s],[-.281,.019,.24*s],[-.124,-.077,.238*s],[.039,-.035,.234*s],[.146,.087,.21*s]],.014)
      L.rod(ink,[.016,.133,.232*s],[.026,-.16,.26*s],.012)
      L.ring(gold,[.027,-.22,.261*s],.054,.011,z0,10)
      for(let j=0;j<5;j++) dot(L,gold,[-.263+.057*j,.071-.029*sin(j*.79),.258*s],.014)
    }
    carve(oxblood,[[-.342,.256,.029,.148],[-.285,.232,.059,.198],[-.131,.193,.05,.203],[.027,.211,.049,.197],[.153,.25,.057,.174],[.199,.283,.026,.138]],10)
    carve(ink,[[-.324,.296,.023,.135],[-.26,.266,.04,.151],[-.133,.242,.034,.146],[.054,.253,.033,.145],[.143,.303,.043,.137],[.179,.321,.022,.121]],10)
    // Front and hind legs are swept through distinct bent profiles.
    const pose=(id+(flying?1:0))%3
    serial=200+pose*50
    for(const [i,points] of [
      [[.291,.076,.119],[.354,-.095,.092],[.49,-.119,.069],[.609,-.084,.054],[.669,-.119,.05],[.633,-.197,.037],[.59,-.29,.032],[.598,-.342,.041]],
      [[.314,.045,.127],[.348,-.132,.096],[.369,-.252,.068],[.402,-.369,.044],[.456,-.526,.033],[.481,-.614,.044]],
      [[-.531,.11,.161],[-.535,-.069,.149],[-.457,-.173,.092],[-.571,-.317,.057],[-.649,-.34,.038],[-.716,-.487,.033],[-.774,-.561,.046]],
      [[-.494,.052,.153],[-.422,-.119,.143],[-.335,-.202,.081],[-.466,-.349,.054],[-.499,-.391,.048],[-.442,-.536,.031],[-.402,-.614,.043]]
    ].entries()) {
      const z=(i%2?-1:1)*.122
      const spread=pose===1?[.105,.071,-.086,.032]:pose===2?[-.028,-.06,.051,-.043]:[0,0,0,0]
      points.forEach((q,j)=>{const t=(j/(points.length-1))**1.5;q[0]+=t*spread[i];if(i===0)q[1]+=pose===1?.085*t:pose===2?-.095*t:0})
      carve(hide,points.map(([x,y,d])=>[x,y,d,d*.794,z]),9)
      const [x,y]=points.at(-1)
      L.rod(brass,[x,y+.006,z],[x+.004,y-.028,z],.048,8,.041)
      L.rod(ink,[x+.003,y-.027,z],[x+.022,y-.071,z],.043,8,.055)
    }
    if(flying) {
      // Wire stays enter brass sockets at withers and rump.
      for(const x of [-.43,.253]) L.ball(brass,[x,.245,0],[.057,.038,.059],7)
    }
  }

  const car=group('carousel',[0,0,1]),board=local(car)
  // Bearing, segmented timber deck, inset lights, tiered plinth.
  put(car,coal,.008,.32,7.41,7.49,112)
  put(car,oxblood,.048,.289,7.495,7.495,112)
  put(car,brass,.296,.369,7.50,7.46,112)
  put(car,ink,.366,.395,7.42,7.42,112)
  for(const y of [.044,.29])ring(car,gold,[0,y,0],7.49,.026,flip,104)
  for(let j=0;j<40;j++) {
    const a=tau*j/40
    mesh(car,j%2?oxblood:brass,new T.RingGeometry(3.7,7.27,3,1,a+.002,tau/40-.004),[0,.396,0],[-pi/2,0,0])
    const L=local(car,at(a,7.5,.165),a)
    L.box(gold,[0,0,0],[.041,.265,.04])
    for(let i=1;i<=5;i++) dot(board,i%5?lamp:amber,at(a+.02618*i,7.503,.164),.071)
  }
  for(const [y,r,h,m,r2] of [[.39,3.95,.21,ink,3.90],[.6,3.90,.17,gold,3.85],[.77,3.78,.68,oxblood,3.78],[1.45,3.88,.113,gold,3.88],[1.56,3.88,.23,ink,3.74],[1.79,3.78,.18,brass,3.74],[1.97,3.78,7.02,lapis,3.78],[8.94,3.98,.19,oxblood,3.95],[9.13,3.98,.11,gold,4.02],[9.24,3.99,2.19,ink,3.82],[11.43,3.96,.167,oxblood,3.96],[11.593,3.94,.142,gold,3.85],[11.735,3.83,.33,ink,3.41]]) {
    put(car,m,y,y+h,r,r2,(y===1.97||y===.77)?8:72)
  }
  const arch=(w,h,n=22)=>plaque([[-w,0],[w,0],...Array.from({length:n+1},(_,i)=>[cos(pi*i/n)*w,h+sin(pi*i/n)*w])],.039)
  const midArch=arch(1.168,5.27),trimArch=arch(1.231,5.27),smallArch=arch(1.033,.95,14)
  const facet=stone(.813,2.005),focus=stone(.395,1.002),rhomb=stone(.32,.276),crown=stone(.248,.445)
  const jewel=stone(.156,.196),bevel=stone(.766,1.923)
  const flame=plaque([[-.245,0],[.096,.14],[.46,.286],[.425,.154],[.255,.038],[.34,.019],[.24,-.05],[.11,-.077]],.039)
  const curl=curve([[.04,.12,0],[.214,.335,0],[.494,.39,0],[.762,.214,0],[.818,-.035,0],[.661,-.168,0],[.52,-.085,0],[.555,.031,0]],.026,5,14)
  const curl2=curve([[.095,.084,0],[.218,.393,0],[.531,.548,0],[.823,.603,0],[1.002,.756,0]],.036,5,10)
  for(let j=0;j<8;j++) {
    const t=tau*(j+.5)/8,L=local(car,at(t,3.499),t)
    L.add(gold,trimArch,[0,2.076,.012])
    // Fine border, inlaid fittings and scrolls on the illuminated panels.
    for(const sx of sides) {
      L.box(brass,[sx*.952,4.88,.108],[.018,5.075,.014])
      L.box(gold,[sx*.924,4.88,.109],[.008,5.087,.014])
      for(let i=0;i<4;i++){
        const x=sx*(.127+.23*i)
        L.add(amber,jewel,[x,2.315,.119],z0,[.43,.33,.74])
        L.add(brass,jewel,[x,2.315,.137],z0,[.21,.169,.74])
      }
      for(const [y,sy] of [[2.46,1],[8.041,-1]]) {
        L.add(brass,curl,[0,y,.128],z0,[sx*.96,sy*.661,.7])
        L.add(gold,flame,[0,y+sy*.21,.13],z0,[sx*.547,sy*.558,.64])
      }
    }
    L.add(brass,use('arch upper line',()=>curve(Array.from({length:16},(_,i)=>[.951*cos(pi*i/15),7.389+.951*sin(pi*i/15),.11]),.011,4,28)))
    L.box(brass,[0,2.281,.117],[1.938,.027,.014])
    L.add(glass,midArch,[0,2.119,.06])
    L.add(brass,rhomb,[0,1.109,.022])
    L.add(amber,jewel,[0,1.109,.047])
    L.add(oxblood,smallArch,[0,9.36,.428])
    L.add(gold,crown,[0,10.323,.524])
    L.add(ink,jewel,[0,10.323,.555])
    for(const s of sides) {
      const rib=(x,y,z=0)=>[s*x,y,z]
      L.box(gold,rib(1.346,5.29,.032),[.067,6.61,.127])
      L.box(oxblood,rib(1.444,5.29,.04),[.116,6.61,.148])
      L.box(brass,rib(1.077,10.36,.315),[.094,2.22,.135])
      for(let i=0;i<19;i++)dot(L,lamp,rib(1.085,2.239+i*.273,.117),.083)
      for(let i=0;i<8;i++)dot(L,lamp,[s*1.085*cos(i*pi/16),7.389+1.085*sin(i*pi/16),.113],.08)
      L.add(gold,curl,[0,10.338,.507],z0,[s,1,1])
      L.add(brass,curl,[0,10.337,.494],z0,[s,-1,1])
      L.add(gold,curl2,[0,10.403,.426],z0,[s,1,1])
      L.add(gold,curl2,[0,10.235,.46],z0,[s,-1,1])
      for(let i=0;i<7;i++)dot(L,amber,rib(1.048,9.56+i*.287,.435),.044)
      L.add(gold,flame,[0,8.457,.281],z0,[s*1.27,1.4,1])
      L.add(gold,flame,[0,8.434,.279],z0,[s*.99,-.89,1])
    }
    L.ball(gold,[0,8.489,.3],[.265,.296,.107],9)
    L.ball(silk,[0,8.489,.38],[.15,.172,.06],8)
    if(j%2) {
      L.add(brass,facet,[0,5.041,.116])
      L.add(lapis,bevel,[0,5.041,.149])
      for(const i of [-1,1]) L.add(oxblood,focus,[0,5.041+i*.966,.182])
      L.add(amber,focus,[0,5.041,.212],z0,[1,.55,1])
      L.add(ivory,crown,[0,5.041,.244])
      L.ball(silk,[0,5.041,.281],[.126,.135,.059])
    } else {
      L.ring(brass,[0,5.09,.19],.944,.049,z0,36)
      L.ring(oxblood,[0,5.09,.19],.893,.024,z0,36)
      L.add(oxblood,facet,[0,5.095,.17],z0,[.732,.719,1])
      L.add(gold,focus,[0,5.095,.212],z0,[1.147,1.246,1])
      L.add(ink,focus,[0,5.095,.242],z0,[.98,1.12,1])
      for(const s of sides)for(let i=0;i<5;i++)L.add(i%2?gold:silk,flame,[0,5.184-.128*i,.29+i*.018],[0,0,s*(.231-.101*i)],[s*(2.84-.30*i),1.64,1])
      L.add(gold,crown,[0,5.09,.432]);L.add(silk,jewel,[0,5.09,.464])
    }
    const edgeL=local(car,at(t+pi/8,3.762),t+pi/8)
    edgeL.rod(ink,[0,1.84,0],[0,8.98,0],.151,10)
    for(let i=0;i<17;i++) {
      const y=2.02+.404*i
      edgeL.rod(brass,[0,y-.04,0],[0,y+.04,0],.162,8)
      dot(edgeL,i%2?amber:lamp,[0,y,.145],.114)
    }
    const helix=use('helix',()=>curve(Array.from({length:48},(_,j)=>at(j*.657,.152,1.95+.146*j)),.03,4,80))
    edgeL.add(gold,helix)
    for(let k=0;k<3;k++)edgeL.add(gold,rhomb,[0,10.4+(k-1)*.47,.235],z0,[.49,.77,1])
  }
  for(const [y,r,n,d] of [[1.547,3.891,86,.057],[9.026,3.987,100,.081],[11.513,3.963,96,.05]]) {
    for(let i=0;i<n;i++)dot(board,i%4?lamp:amber,at(i*tau/n,r,y),d)
  }
  // Lower mounts turn on a common brass floor. Six airborne figures hang from the canopy.
  for(let i=0;i<12;i++){
    const t=tau*i/12,L=local(car,at(t,6.19),t)
    const k=1.012+.052*sin(i*4.42),y=.61+.708*k+.141*sin(i*2.54)
    L.rod(ink,[0,.398,0],[0,.496,0],.354,14,.334)
    L.rod(gold,[0,.494,0],[0,.542,0],.329,14,.311)
    L.rod(brass,[0,.535,0],[0,y-.108,0],.051,8)
    horse(local(car,at(t,6.19,y),t,k,.033*sin(i)),i,false)
  }
  for(let i=0;i<6;i++){
    const t=tau*(i+.333)/6,L=local(car,z0,t),y=[6.44,7.89,5.07,7.64,8.82,5.78][i]
    const r=7.023,k=1.175
    L.box(ink,[0,11.638,5.128],[.27,.278,4.326])
    for(let k=0;k<13;k++)dot(L,amber,[0,11.48,4.141+k*.212],.041)
    for(const s of sides)L.rod(brass,[s*.146,11.609,3.05],[s*.071,11.536,r],.034)
    L.rod(gold,[0,10.196,3.855],[0,11.578,5.307],.054)
    L.rod(oxblood,[0,11.496,5.782],[0,11.496,r],.099)
    L.ball(gold,[0,11.481,r],[.218,.208,.218],8)
    L.rod(brass,[0,11.496,r],[0,y+1.47,r],.026,7)
    L.ball(gold,[0,y+1.47,r],.075)
    for(const x of [-.438,.257])L.rod(metal,[0,y+1.47,r],[x*k,y+.26*k,r],.013,5)
    horse(local(car,at(t,r,y),t,k),i,true)
  }
  // Fixed poles and floating coloured clusters are intentionally independent of the turntable.
  const fair=group('fairLights',[0,0,1])
  for(const s of sides)for(let i=0;i<4;i++){
    const h=[10.2,11.76,9.29,10.93][i],L=local(fair,[s*(8.86+1.876*i),0,[-3.88,.58,-1.47,2.91][i]])
    L.rod(ink,[0,.02,0],[0,.14,0],.37,10,.286)
    L.rod(brass,[0,.14,0],[0,.48,0],.196,9,.11)
    L.rod(gold,[0,.46,0],[0,h,0],.061,9,.042)
    for(const q of [1.51,5.617,h-1.142]) {
      L.rod(brass,[0,q-.46,0],[0,q-.017,0],.063,7,.123)
      L.ball(gold,[0,q,0],[.162,.181,.162])
      L.rod(brass,[0,q+.017,0],[0,q+.46,0],.124,7,.062)
    }
    L.ball(i%2?lamp:lily,[0,h,0],.239,10)
    for(let j=0;j<4;j++){
      const m=[turquoise,silk,amber,lapis,lily][(j+2*i)%5],side=(j%2?1:-1)*s
      const p=[side*(.29+.187*sin(j)),h-3.225+.501*j,.124+.152*cos(i+j)]
      L.rod(gold,[0,h-4.52,0],p,.011,5)
      L.rod(m,[p[0],p[1]-.347,p[2]],[p[0],p[1]-.246,p[2]],.043,6,.027)
      L.ball(m,p,[.217,.297,.219],9,[.04,0,-.196*side])
    }
  }

  // 欲望之塔. The 8 luminous buttresses meet on a ring. The audience sees a gap
  // between the two forward ramps, through which the horizontal bands are visible.
  const spire=group('spire',[0,0,1])
  put(spire,coal,.008,.39,2.54,2.43)
  put(spire,gun,.396,8.85,2.069,2.19)
  put(spire,metal,8.84,8.936,2.321,2.296)
  put(spire,gun,8.936,8.974,2.282)
  for(let k=0;k<24;k++) {
    const t=tau*k/24,L=local(spire,z0,t)
    L.box(coal,[0,4.614,2.126],[.444,8.27,.131])
    L.box(gun,[.224,4.65,2.157],[.042,8.3,.136])
    for(const y of [1.87,4.01,6.13,8.27]) {
      L.box(metal,[.224,y,2.214],[.1,.175,.04])
      L.box(panel,[0,y-.064,2.193],[.184,.032,.012])
    }
  }
  for(const y of [.57,2.55,4.7,6.83,8.85]) {
    put(spire,metal,y-.195,y-.126,2.261,2.364)
    put(spire,tube,y-.126,y+.055,2.371)
    put(spire,silver,y+.055,y+.114,2.37,2.339)
    put(spire,coal,y+.114,y+.145,2.339,2.323)
  }
  const incline=Math.atan2(6.82,7.181)
  const height=hypot(6.82,7.181),sn=sin(incline),cs=cos(incline)
  for(let j=0;j<8;j++) {
    const a=tau*(j+.5)/8
    const tpos=at(a,9.43);tpos[2]++
    const carrier=group('tower'+j,tpos),L=local(carrier,z0,a)
    const f=(x,d,z=0)=>[x,.389+d*cs+z*sn,-d*sn+z*cs]
    const rect=(m,x,d,z,w,h,l)=>L.box(m,f(x,d,z),[w,h,l],[-incline,0,0])
    L.box(coal,[0,.162,-.314],[2.073,.321,1.695])
    L.box(gun,[0,.354,-.403],[1.912,.096,1.524])
    rect(coal,0,height/2,-.029,1.795,height,.486)
    for(const s of sides) {
      rect(metal,s*.901,height/2,.078,.077,height,.363)
      rect(tube,s*.869,height/2,.289,.069,height,.04)
      rect(gun,s*.793,height/2,.231,.067,height,.091)
      rect(metal,s*.743,height/2,-.487,.094,height,.104)
      L.rod(metal,[s*1.027,.253,-.568],[s*1.027,.253,.277],.089,8)
      for(let i=0;i<10;i++){
        const t=height*(i+.5)/10,delta=height*.05,x=s*.802
        L.rod(gun,f(x,t-delta,-.246),f(x,t,-.509),.042,5)
        L.rod(gun,f(x,t,-.509),f(x,t+delta,-.246),.042,5)
        rect(metal,s*.941,t,.094,.034,.307,.287)
        L.rod(silver,f(s*.952,t,.155),f(s*.981,t,.155),.039,6)
      }
    }
    for(let i=0;i<14;i++) {
      const d=height*(i+.5)/14
      rect(panel,0,d,.249,1.511,height/14-.014,.066)
      rect(edge,0,d,.286,.059,height/14-.048,.018)
      rect(gun,0,d,-.286,1.395,.061,.081)
      if(i%2)rect(metal,0,d,-.348,.234,.18,.059)
    }
    for(const j of [0,1]) {
      const d=j?height-.125:.125
      rect(metal,0,d,.278,1.745,.243,.036)
      rect(edge,0,d,.307,1.486,.093,.026)
      for(const s of sides)L.rod(gun,f(.631*s,d,-.059),f(1.022*s,d,-.059),.134,10)
    }
  }
  // Thin black descent platform. Cable rig has its own origin at the mother ship.
  const pod=group('pod',[0,0,-1.4]),cords=group('podCables',[0,26,-1.4])
  // The 2.81 m hatch leaves 65 mm radial clearance around the platform.
  for(const g of [pod,cords])g.scale.set(.9,1,.9)
  for(const [m,a,c,x,y] of [[coal,.014,.089,1.299,1.443],[gun,.089,.137,1.443,1.488],[coal,.137,.294,1.488,1.488],[metal,.294,.308,1.476,1.472],[coal,.308,.32,1.466,1.466]])put(pod,m,a,c,x,y)
  for(const r of [.643,1.211,1.329])ring(pod,gun,[0,.32,0],r,.008,flip,64)
  for(let j=0;j<36;j++) {
    const L=local(pod,z0,j*tau/36)
    L.box(gun,[0,.207,1.485],[.043,.145,.014])
    L.rod(metal,[0,.244,1.49],[0,.244,1.501],.014,5)
    if(j%3===0){
      L.box(metal,[0,.074,.755],[.067,.071,1.07])
      L.box(tube,[0,.101,1.455],[.141,.017,.024])
    }
  }
  for(let j=0;j<4;j++) {
    const a=tau*(j+.5)/4,L=local(pod,z0,a),M=local(cords,z0,a)
    L.box(gun,[0,.341,1.365],[.214,.054,.178])
    L.box(metal,[0,.381,1.365],[.097,.083,.092])
    L.ring(silver,[0,.471,1.365],.066,.018,z0,13)
    L.ring(gun,[0,.576,1.365],.066,.019,[0,pi/2,0],13)
    L.rod(metal,[0,.613,1.365],[0,.826,1.365],.052,8,.031)
    for(const s of sides)L.rod(metal,[s*.081,.338,1.365],[s*.081,.39,1.365],.021,6)
    M.rod(metal,[0,0,1.365],[0,-1,1.365],.022,8)
    M.rod(gun,[.012,0,1.365],[.012,-1,1.365],.011,5)
  }

  // Stage band. Fixed black risers stay behind the moving apron. The layout and
  // hardware are plausible substitutes wherever the concert sight lines are obscured.
  const piano=group('piano',[-24,0,3.1]),drums=group('drums',[24,0,3.1])
  const lacquer=[0x202635,.37,.183,.039],ebony=[0x0b0e14,.26,.31],
        maple=[0xa26b3a,.18,.41],white=[0xf1eae0,.16,.32],chrome=[0xa3b6cd,.76,.24],
        pad=[0x2c3041,.16,.5,.045],film=[0xbbc3d0,.23,.45],shell=[0x8f2042,.51,.235],
        foil=[0xdf994f,.68,.27],indicator=[0x19ffd0,.12,.27,1.44],red=[0xe52029,.21,.38,.37],
        cable=[0x080b11,.08,.69]
  // Rounded rails and lip mouldings are modelled instead of thick black outlines.
  function soft(w,h,d,r=.007) {
    const x=w/2,y=h/2,z=d/2
    const sh=new T.Shape()
    sh.moveTo(-x+r,-y);sh.lineTo(x-r,-y);sh.quadraticCurveTo(x,-y,x,-y+r)
    sh.lineTo(x,y-r);sh.quadraticCurveTo(x,y,x-r,y);sh.lineTo(-x+r,y)
    sh.quadraticCurveTo(-x,y,-x,y-r);sh.lineTo(-x,-y+r);sh.quadraticCurveTo(-x,-y,-x+r,-y)
    const bvel=Math.min(.0025,r*.34,z*.32)
    return new T.ExtrudeGeometry(sh,{depth:d-2*bvel,bevelSize:bvel,bevelThickness:bvel,bevelSegments:1,curveSegments:3}).translate(0,0,-z+bvel)
  }
  function keys(L,x,y,z,w,count=88){
    const low=count===88?21:36,black=v=>[1,3,6,8,10].includes(v%12)
    let whites=0
    for(let j=0;j<count;j++)if(!black(j+low))whites++
    const pitch=w/whites
    L.box(red,[x,y+.002,z-.077],[w,.009,.008])
    let n=0
    for(let j=0;j<count;j++) {
      let u=x+n*pitch-w/2
      if(black(j+low)){
        L.box(ebony,[u,y+.008,z-.027],[pitch*.565,.0178,.09])
        L.box(lacquer,[u,y+.016,z-.025],[pitch*.512,.002,.085])
      }else{
        L.box(white,[u+pitch/2,y-.009,z],[pitch-.00093,.018,.141])
        n++
      }
    }
  }
  const L=local(piano,[0,0,.54],.399)
  // 2.7 m grand. The bent rim and raised lid use a common spline outline.
  const shape=new T.Shape()
  shape.moveTo(-.764,.01);shape.lineTo(.763,.01);shape.lineTo(.763,.691)
  shape.bezierCurveTo(.76,1.097,.289,1.07,.096,1.481)
  shape.bezierCurveTo(-.106,1.856,.14,2.254,-.209,2.408)
  shape.bezierCurveTo(-.452,2.523,-.757,2.397,-.764,2.222)
  shape.lineTo(-.764,.01)
  const lidgeo=h=>new T.ExtrudeGeometry(shape,{depth:h,bevelEnabled:true,bevelSize:.004,bevelThickness:.0032,bevelSegments:2,curveSegments:14}).rotateX(-pi/2)
  L.add(lacquer,lidgeo(.062),[0,.627,0])
  L.add(maple,lidgeo(.026),[0,.711,-.032],z0,[.961,1,.957])
  const rim=shape.getPoints(15)
  for(let j=0;j<rim.length-1;j++) {
    const a=rim[j],d=rim[j+1],dist=a.distanceTo(d)
    if(dist<1e-5)continue
    const x=(a.x+d.x)/2,z=-(a.y+d.y)/2,t=Math.atan2(d.y-a.y,d.x-a.x)
    L.box(lacquer,[x,.844,z],[dist+.006,.322,.043],[0,t,0])
    L.box(brass,[x,.989,z],[dist+.004,.004,.044],[0,t,0])
    L.box(ebony,[x,1.002,z],[dist+.005,.016,.051],[0,t,0])
    L.box(brass,[x*.924,.788,.95*z-.04],[dist*.966+.011,.072,.052],[0,t,0])
  }
  L.add( lacquer,lidgeo(.026).translate(.778,0,0).rotateZ(.529).translate(-.778,0,0),[0,1.02,0])
  L.box(lacquer,[-.119,1.471,-.149],[1.535,.022,.287],[0,0,.529])
  for(const z of [-.163,-.891,-1.78,-2.08]) {
    L.box(gold,[-.784,.995,z],[.016,.047,.082])
    L.rod(brass,[-.785,1.015,z-.042],[-.785,1.015,z+.042],.009,8)
  }
  L.box(gold,[.674,.996,-.542],[.069,.019,.081])
  L.rod(lacquer,[.673,1.005,-.543],[.326,1.663,-.645],.018,10,.013)
  L.ball(gold,[.326,1.663,-.645],[.024,.021,.024],7)
  L.add(lacquer,soft(1.527,.067,.328,.014),[0,.657,.09])
  L.box(lacquer,[0,.812,.018],[1.239,.141,.068])
  L.box(gold,[0,.859,.053],[1.215,.003,.002])
  L.box(gold,[0,.79,.053],[1.214,.003,.002])
  L.box(ebony,[0,.704,.149],[1.283,.027,.195])
  L.box(gold,[0,.687,.253],[1.456,.003,.003])
  keys(L,0,.741,.16,1.224)
  for(const x of [-.698,.698]) {
    L.add(lacquer,soft(.138,.105,.243,.012),[x,.738,.114])
    L.box(gold,[x,.777,.239],[.067,.004,.006])
  }
  // Cross-strung plate, nine sound holes, treble string banks and bass crossover.
  L.box(brass,[0,.817,-.224],[1.38,.046,.147])
  for(let i=-4;i<=4;i++){
    L.rod(ink,[i*.149,.839,-.215],[i*.149,.844,-.215],.041,14)
    L.ring(gold,[i*.149,.844,-.215],.041,.0036,flip,14)
  }
  for(const [x,z] of [[-.616,2.12],[-.463,2.292],[-.17,1.785],[.221,1.218],[.621,.903]]){
    const q=x*.97-.011
    L.rod(brass,[x,.896,-.275],[q,.896,-z],.017,8,.015)
    for(const [a,b] of [[x,-.275],[q,-z]])L.rod(gold,[a,.737,b],[a,.902,b],.024,8)
  }
  for(let i=0;i<88;i++){
    const t=i/87,x=-.574+1.148*t,q=x+(i<25?.159:-.123)*(1-t)
    const z=-2.31+1.49*t**.78,h=i<25?.882:.865,n=i<12?1:i<25?2:3
    for(let j=0;j<n;j++) {
      const dd=(j-(n-1)*.5)*.00367
      L.rod(i<25?brass:chrome,[x+dd,h,-.091-.011*j],[q+dd,h,z],i<25?.00111:.00061,4)
    }
    for(const [p,a] of [[x,-.091],[q,z]])L.rod(gold,[p,h-.021,a],[p,h+.014,a],.0041,6)
    if(i<73)L.box(ebony,[x,h+.009,-.388],[.011,.023,.081])
  }
  L.box(lacquer,[0,1.03,-.051],[1.12,.024,.082])
  L.box(gold,[0,1.045,-.023],[1.085,.003,.004])
  for(const h of [.029,.209])L.box(lacquer,[0,1.027+h,-.071-.24*h],[1.106,.047,.022],[-.236,0,0])
  for(const x of [-.534,-.361,-.194,-.052,.052,.194,.361,.534])L.box(lacquer,[x,1.146,-.101],[.031,.154,.019],[-.236,0,0])
  for(const [x,z] of [[-.652,.012],[.652,.012],[-.388,-2.228]]) {
    const leg=new T.CylinderGeometry(.093,.045,.519,4).rotateY(pi/4)
    L.add(lacquer,leg,[x,.367,z])
    for(const [y,w] of [[.137,.073],[.566,.126],[.609,.139]])L.box(gold,[x,y,z],[w,.008,w])
    L.box(brass,[x,.09,z],[.08,.027,.078])
    for(const s of sides){
      const w=x+.034*s
      L.rod(gold,[w-.012,.04,z],[w+.012,.04,z],.038,15)
      L.ring(ebony,[w,.04,z],.036,.004,[0,pi/2,0],16)
      L.rod(brass,[w-.014,.04,z],[w+.014,.04,z],.016,10)
    }
  }
  for(const s of sides) {
    L.box(lacquer,[s*.091,.366,-.101],[.042,.548,.066])
    L.rod(brass,[s*.078,.121,-.101],[s*.17,.625,-.617],.009,8)
    for(const q of sides) {
      L.box(lacquer,[s*.31,.218,.705+q*.161],[.052,.433,.052])
      L.box(gold,[s*.31,.016,.705+q*.161],[.054,.03,.054])
    }
    L.rod(ebony,[s*.34,.39,.705],[s*.391,.39,.705],.032,14)
  }
  L.add(lacquer,soft(.26,.095,.114,.02),[0,.129,-.097])
  for(const x of [-.052,0,.052]) {
    L.rod(gold,[x,.094,-.092],[x,.636,-.092],.008,7)
    L.rod(brass,[x,.107,-.051],[x,.079,.102],.012,7)
    L.ball(gold,[x,.078,.117],[.022,.012,.054],8)
  }
  L.add(lacquer,soft(.726,.078,.409,.024),[0,.397,.705])
  L.add(pad,soft(.742,.072,.413,.032),[0,.457,.705])
  for(let i=-3;i<=3;i++)for(let j=-1.5;j<=1.5;j++)L.ball(ebony,[i*.094,.493,.705+j*.09],[.008,.005,.008],6)
  function tripod(W,x,z,h=.93,r=.234) {
    W.rod(chrome,[x,.124,z],[x,h*.64,z],.015,8)
    W.rod(silver,[x,h*.567,z],[x,h,z],.011,8)
    for(const y of [.136,.232,h*.639])W.rod(gun,[x,y-.012,z],[x,y+.013,z],.022,7)
    W.rod(chrome,[x,h*.639,z],[x+.052,h*.639,z],.006,6)
    for(let j=0;j<3;j++) {
      const t=tau*(j+.171)/3,a=x+sin(t)*r,b=z+cos(t)*r
      W.rod(metal,[x,.231,z],[a,.021,b],.009)
      W.rod(chrome,[x,.133,z],[a*.747+x*.253,.075,b*.747+z*.253],.005,5)
      W.ball(ebony,[a,.021,b],[.02,.023,.02],6)
    }
  }
  const D=local(drums)
  D.add(ebony,soft(2.859,.03,2.478,.014),[0,.014,.029])
  D.box(pad,[0,.029,.029],[2.814,.003,2.42])
  // Hoop and tension rod placement uses the true drum tilt, including the bass drum.
  function drum(p,r,h,t,kick=false) {
    const [x,y,z]=p,c=cos(t),s=sin(t),dr=(a,b,d)=>[x+a,y+b*c-d*s,z+b*s+d*c]
    const n=kick?10:8,b=h/2
    D.rod(shell,dr(0,-b,0),dr(0,b,0),r,36)
    for(const sign of sides) {
      const v=sign*b
      D.rod(kick?ebony:film,dr(0,v,0),dr(0,v+.0055*sign,0),r-.004,32)
      D.ring(chrome,dr(0,v,0),r,.0085,[t+pi/2,0,0],32)
      D.ring(gun,dr(0,v-.012*sign,0),r+.001,.004,[t+pi/2,0,0],32)
      for(let i=0;i<n;i++) {
        const a=tau*(i+.24)/n,f=(y,d=r+.012)=>dr(d*sin(a),sign*y,d*cos(a))
        D.rod(chrome,f(b+.009),f(h*.138),.0039,5)
        D.rod(silver,f(b+.005),f(b+.014),.006,6)
        D.rod(chrome,f(h*.136),f(h*.307),.009,7)
        D.rod(gun,f(h*.227),f(h*.227,r-.003),.013,7)
      }
    }
    D.box(gold,dr(0,0,r+.001),[.047,.036,.004],[t,0,0])
    if(kick) {
      D.ring(brass,dr(0,b+.005,0),r-.014,.003,z0,36)
      D.rod(coal,dr(.137,b+.005,.084),dr(.137,b+.009,.084),.05,20)
      D.ring(metal,dr(.137,b+.01,.084),.051,.0032,z0,18)
      D.ring(white,dr(0,b+.007,-.129),.064,.002,z0,30)
      for(let k=-3;k<=3;k++)D.box(white,dr(k*.011,b+.008,-.129),[.005,.074-.014*Math.abs(k),.002])
    }
  }
  drum([0,.334,.169],.2794,.451,pi/2,true)
  drum([-.152,.826,.086],.127,.19,-.318)
  drum([.165,.812,.08],.1524,.218,-.318)
  drum([.313,.689,-.29],.1778,.134,-.114)
  drum([-.512,.553,-.186],.203,.367,0)
  D.rod(chrome,[0,.56,.034],[0,.773,.034],.018,10)
  for(const s of sides){
    D.rod(chrome,[0,.737,.034],[s*.155,.774,.055],.016,8)
    D.rod(chrome,[s*.262,.281,.274],[s*.395,.046,.347],.011,7)
    D.ball(ebony,[s*.395,.047,.347],[.02,.023,.016],7)
  }
  for(let j=0;j<3;j++){
    const a=tau*(j+.117)/3,x=-.512+.217*sin(a),z=-.186+.217*cos(a)
    D.rod(chrome,[x,.049,z],[x,.563,z],.009,6)
    D.rod(ebony,[x,.029,z],[x,.074,z],.014,6)
  }
  tripod(D,.313,-.29,.625,.154)
  D.box(gun,[0,.059,-.18],[.081,.019,.246])
  D.rod(chrome,[0,.067,-.105],[0,.306,-.087],.006,7)
  D.ball(white,[0,.313,-.086],.028,8)
  for(const s of sides)D.rod(maple,[.251+s*.067,.773,-.427],[.396-s*.06,.755,-.13],.005,7)
  for(const [j,[x,z,h,r,rx,rz]] of [
    [-.751,.19,1.064,.251,-.191,.157],[-.524,.537,1.29,.217,-.297,.227],
    [.55,.446,1.271,.224,-.244,-.244],[.697,-.093,.978,.178,-.052,0],[-.141,.519,1.11,.126,-.171,-.035]
  ].entries()) {
    tripod(D,x,z,h+.036)
    for(const q of (j===3?[0,-.026]:[0])) {
      const g=new T.LatheGeometry([[.006,.061],[.017,.058],[r*.198,.049],[r*.34,.022],[r*.625,.013],[r*.88,.007],[r,0],[r,.002]].map(v=>new T.Vector2(...v)),36)
      D.add(foil,g,[x,h+q,z],[rx,0,rz])
      const spin=new T.Quaternion().setFromEuler(new T.Euler(rx,0,rz)).multiply(new T.Quaternion().setFromEuler(new T.Euler(...flip)))
      const rot=new T.Euler().setFromQuaternion(spin).toArray().slice(0,3)
      for(let k=0;k<2;k++)D.ring(brass,[x,h+q+.006+.005*k,z],r*(.895-k*.19),.0012,rot,32)
    }
    D.rod(chrome,[x,h+.025,z],[x,h+.094,z],.006,8)
    D.rod(ebony,[x,h+.059,z],[x,h+.078,z],.015,8)
    D.box(metal,[x,h+.087,z],[.041,.009,.009])
  }
  tripod(D,0,-.693,.508,.199)
  D.rod(ebony,[0,.478,-.693],[0,.543,-.693],.162,24)
  D.rod(pad,[0,.542,-.693],[0,.573,-.693],.167,24,.156)
  D.ring(chrome,[0,.491,-.693],.165,.003,flip,22)
  function boom(W,x,z,h,s) {
    tripod(W,x,z,h,.252)
    const x1=x+s*.474,y=h+.224,q=z-.236
    W.rod(ebony,[x-s*.214,h-.104,z+.105],[x1,y,q],.012,7)
    W.rod(gun,[x-s*.214,h-.104,z+.105],[x-s*.133,h-.063,z+.063],.024,7)
    W.rod(metal,[x1,y+.011,q],[x1,y-.056,q],.018,8)
    W.rod(ebony,[x1,y-.038,q],[x1+s*.033,y-.172,q-.037],.015,8,.019)
    W.ball(gun,[x1+s*.034,y-.169,q-.039],[.024,.029,.025],9)
    W.add(cable,curve([[x1,y+.008,q],[x1-s*.147,y-.108,q+.048],[x,h-.027,z],[x-.038,h*.816,z+.034],[x+.06,h*.36,z-.02],[x,.04,z],[x+s*.164,.036,z-.147]],.0045,4,19))
  }
  for(const s of sides)boom(D,s*.987,.573,1.436,-s)
  boom(L,-.999,.104,1.243,1)
  // Split piano and drum islands each have an independent keyboard station,
  // speaker enclosures, patch panel, line-level rack and mic return.
  for(const [g,s] of [[piano,-1],[drums,1]]) {
    const K=local(g,[s*2.309,0,-.051],-s*.324)
    for(const z of [-.178,.152]){
      for(const q of sides){
        K.box(gun,[0,.417,z],[.039,1.141,.033],[0,0,q*.753])
        K.box(ebony,[.381*q,.041,0],[.062,.062,.55])
        K.box(gun,[.365*q,.811,0],[.036,.045,.466])
        for(const k of sides)K.box(pad,[q*.381,.034,k*.267],[.072,.067,.071])
      }
    }
    K.rod(metal,[0,.417,-.218],[0,.417,.202],.047,11)
    K.add(ebony,soft(1.218,.084,.382,.016),[0,.87,.013])
    K.box(s===1?oxblood:lapis,[0,.911,-.077],[1.201,.024,.199])
    K.box(ebony,[0,.916,.106],[.912,.017,.149])
    keys(K,0,.939,.106,.904,61)
    K.box(ebony,[0,.93,-.066],[.208,.023,.107])
    K.box(lily,[0,.944,-.066],[.179,.008,.078])
    for(const j of sides)for(let k=0;k<9;k++){
      const q=j*(.154+k*.048)
      K.rod(gun,[q,.922,-.102],[q,.949,-.102],.012,7)
      K.box(j<0?indicator:red,[q,.927,-.051],[.017,.006,.009])
      K.box(gun,[q,.926,-.02],[.022,.009,.017])
      if(k%4===0)K.box(white,[q,.929,-.126],[.017,.002,.004])
    }
    for(let j=0;j<5;j++){
      const x=.473+j*.023
      K.box(ebony,[x,.924,.079],[.008,.008,.088])
      K.box(metal,[x,.935,.075+sin(j)*.034],[.018,.016,.028])
    }
    const cab=local(g,[s*3.787,0,-.441],-s*.326)
    cab.add(ebony,soft(.823,1.238,.612,.037),[0,.685,0])
    cab.box(pad,[0,.683,.309],[.784,1.193,.021])
    for(const q of sides)for(const h of [.347,1.007]){
      const y=h,x=q*.391
      cab.box(metal,[x,y,.278],[.054,.149,.04])
      cab.box(gun,[q*.413,y,.036],[.023,.108,.169])
      cab.box(coal,[q*.427,y,.035],[.012,.083,.142])
    }
    for(const h of [.382,.979]){
      cab.ring(ebony,[0,h,.31],.268,.024,z0,28)
      cab.rod(coal,[0,h,.322],[0,h,.351],.261,28,.193)
      cab.rod(pad,[0,h,.352],[0,h,.327],.196,28,.081)
      cab.ball(ebony,[0,h,.329],[.082,.082,.026],9)
      for(let i=0;i<8;i++){
        const a=tau*i/8
        cab.rod(metal,[.277*sin(a),h+.277*cos(a),.326],[.277*sin(a),h+.277*cos(a),.338],.008,5)
      }
    }
    for(let j=-18;j<=18;j++)cab.box(gun,[j*.02,.684,.36],[.004,1.172,.004])
    for(let j=-27;j<=27;j++)cab.box(gun,[0,.684+j*.021,.361],[.735,.003,.004])
    for(const x of [-.31,.31])for(const z of [-.223,.223])cab.rod(ebony,[x,.001,z],[x,.079,z],.046,8)
    cab.add(gun,soft(.738,.242,.48,.019),[0,1.442,-.039])
    cab.box(ebony,[0,1.442,.206],[.707,.194,.027])
    for(let j=0;j<9;j++){
      const x=(j-4)*.071
      cab.rod(metal,[x,1.487,.219],[x,1.487,.256],.018,7)
      cab.box(j<6?indicator:red,[x,1.428,.226],[.012,.012,.009])
      cab.box(pad,[x,1.398,.223],[.031,.012,.006])
    }
    // Road case and distribution box at the back edge of each riser.
    const R=local(g,[-s*1.825,0,-1.341],s*.437)
    R.box(coal,[0,.441,0],[.602,.765,.588])
    for(const q of sides){
      R.box(metal,[q*.301,.442,.29],[.014,.76,.019])
      R.box(metal,[0,.442+q*.378,.29],[.605,.016,.017])
      for(const z of sides){
        R.box(metal,[q*.294,.109,.278*z],[.036,.069,.035])
        R.rod(ebony,[q*.251,.038,.235*z],[q*.281,.038,.235*z],.038,8)
      }
    }
    for(let n=0;n<7;n++){
      const y=.139+n*.1
      R.box(gun,[0,y,.299],[.558,.083,.027])
      R.box(ebony,[0,y,.318],[.237,.061,.021])
      for(const q of sides){
        R.rod(chrome,[q*.148,y,.317],[q*.148,y,.342],.016,7)
        R.box(indicator,[q*.216,y,.319],[.047,.011,.007])
      }
      for(let j=0;j<6;j++)R.box(j<4?indicator:amber,[(j-2.5)*.031,y,.331],[.023,.009,.003])
    }
    for(let j=0;j<3;j++){
      const x=.476-j*.031
      K.rod(metal,[x,.869,-.181],[x,.869,-.233],.009,7)
      const lead=[K.point([x,.869,-.23]),K.point([x,.773,-.321]),K.point([.339,.14,-.367]),K.point([.44,.018,-.493]),[s*2.96,.012,-.87-j*.042],[s*2.45,.012,-1.308-j*.072],[s*.721,.013,-1.965-j*.047],R.point([-.21+j*.061,.015,-.329]),R.point([-.21+j*.061,.17,-.328]),R.point([-.21+j*.061,.37,-.302])]
      const route=curve(lead,.008,5,50)
      const coords=route.attributes.position
      for(let v=0;v<coords.count;v++)coords.setY(v,Math.max(.001,coords.getY(v)))
      mesh(g,cable,route)
    }
    for(let j=0;j<3;j++)K.ring(cable,[-.286+j*.021,.009+j*.014,-.583],.217+j*.017,.007,flip,22)
  }
}
