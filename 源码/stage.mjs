/* 天外来物 · 0717 | live scene, metres, Y up, +Z towards the audience.
   Seat plan supplies proportions. World dimensions are estimates for previs.
   The moving wall origins are on the front glass, not the rear service frame. */
const pi=Math.PI,tau=2*pi,{sin,cos}=Math,sides=[-1,1],origin=[0,0,0]
const orbit=(a,r,y,z=-1.4)=>[sin(a)*r,y,z+cos(a)*r]
export const panels=[{p:[0,9.6,-10.7],w:24,h:18,ry:0,zone:0}]
export const imagPanels=sides.map((s,i)=>({p:[s*54.3,10.9,2.13],w:12,h:21.3,ry:-s*.17,zone:29+i}))
export const roofEmitters=[],wingEmitters=[],frontEmitters=[],lifts=[{p:[0,0,56],w:7.41,d:9.66}]
for(const sign of sides){
  for(let i=0;i<14;i++){
    const inner=i<4,angle=inner?.96:.112
    const width=inner?2.68:2.73,count=i-(inner?0:4)+.5
    const x=(inner?12.09:19.51)+width*cos(angle)*count
    const z=(inner?-10.58:-1.18)+width*sin(angle)*count
    const zone=1+(sign<0?0:14)+i
    panels.push({p:[sign*x,9.6,z],w:width-.058,h:18,ry:-sign*angle,zone})
    if(!inner)wingEmitters.push({p:[sign*x,19.41,z+.25],n:[-.12*sign,.12,1]})
  }
  // Ten independent rectangular deck saddles per side. The central Ø15 m
  // carousel and the outer runways are entirely clear of this moving bank.
  for(let i=0;i<10;i++)lifts.push({p:[sign*(11.28+i*3.42),0,7.64],w:3.34,d:4.36})
  for(let i=0;i<20;i++)frontEmitters.push({p:[sign*(4.63+i*1.784),.27,11.69],n:[0,.48,1]})
  for(let i=0;i<11;i++)frontEmitters.push({p:[sign*3.62,.24,14.4+i*4.42],n:[.92*sign,.42,.12]})
  for(let i=0;i<5;i++)frontEmitters.push({p:[sign*39.32,.24,14.8+i*4.8],n:[-.54*sign,.64,.62]})
}
for(let i=0;i<32;i++){
  const a=tau*i/32
  roofEmitters.push({p:orbit(a,14.52,23.44),n:[sin(a)*.27,-1,cos(a)*.27]})
}
for(let i=0;i<24;i++){
  const a=tau*i/24
  roofEmitters.push({p:orbit(a,8.19,20.54),n:[-sin(a)*.33,-1,-cos(a)*.33]})
}
const paint=[0x202435,.44,.52],dark=[0x101522,.29,.56],gasket=[0x05080e,.14,.76],
  alloy=[0x66748a,.78,.31],steel=[0x465974,.7,.41],titanium=[0xa7b8d2,.78,.285],
  deck=[0x232939,.6,.328],slate=[0x333e54,.61,.37],gold=[0xaa7031,.65,.36],
  trim=[0xe9f8ff,.16,.24,2.52,'trim'],aLamp=[0xd7e8ff,.18,.27,2.6,'a'],
  bLamp=[0xffecd8,.14,.25,2.36,'b'],white=[0xcdddf7,.25,.31,1.1,'white']
export function buildStage(b){
  const {T,group,box,rod,ball,ring,mesh}=b
  const deckG=group('stageDeck'),rack=group('stageGrid'),roof=group('shipHull',[0,0,-1.4])
  const petals=group('petals',origin,roof)
  const add=(a,b,t=1)=>[a[0]+b[0]*t,a[1]+b[1]*t,a[2]+b[2]*t]
  const half=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2]
  const Y=[0,1,0],ex=new T.Vector3(1,0,0)
  const radial=(a,r,y,x=0)=>[r*sin(a)+x*cos(a),y,r*cos(a)-x*sin(a)]
  const loc=(a,p,x,y,z)=>[p[0]+x*cos(a)+z*sin(a),p[1]+y,p[2]+z*cos(a)-x*sin(a)]
  const wire0=new T.CylinderGeometry(1,1,1,5,1,true)
  const up=new T.Vector3(0,1,0),dvec=new T.Vector3()
  function cable(g,mat,p,q,r=.027){
    dvec.set(q[0]-p[0],q[1]-p[1],q[2]-p[2])
    const m=mesh(g,mat,wire0,half(p,q),origin,[r,dvec.length(),r])
    m.quaternion.setFromUnitVectors(up,dvec.normalize())
  }
  function rail(g,mat,p,q,w,h=w){
    dvec.set(q[0]-p[0],q[1]-p[1],q[2]-p[2])
    const m=box(g,mat,half(p,q),[dvec.length(),w,h])
    m.quaternion.setFromUnitVectors(ex,dvec.normalize())
  }
  function raw(g,mat,pts){
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(pts,3))
    geo.computeVertexNormals()
    return mesh(g,mat,geo)
  }
  // Shell of revolution about Y. Profiles run from the outside lower edge
  // upwards. Independent normals leave the changes of pitch crisp.
  function skin(g,mat,profile,n=72,offset=0,start=0,end=tau){
    const pts=[]
    for(let j=0;j<profile.length-1;j++){
      const [r1,y1]=profile[j],[r2,y2]=profile[j+1]
      for(let i=0;i<n;i++){
        const a=offset+start+(end-start)*i/n,c=offset+start+(end-start)*(i+1)/n
        const p=radial(a,r1,y1),q=radial(c,r1,y1),u=radial(a,r2,y2),v=radial(c,r2,y2)
        pts.push(...p,...q,...u,...q,...v,...u)
      }
    }
    raw(g,mat,pts)
  }
  function band(g,mat,r,y,h,n=96){
    skin(g,mat,[[r,y-h/2],[r,y+h/2]],n)
  }
  // Construct a chamfered plate from two parallel, convex sections.
  function hull(g,mat,lo,hi){
    const a=[],n=lo.length
    for(let i=0;i<n;i++){
      const j=(i+1)%n
      a.push(...lo[i],...hi[i],...lo[j],...lo[j],...hi[i],...hi[j])
      if(i>0&&i<n-1)a.push(...lo[0],...lo[i],...lo[j],...hi[0],...hi[j],...hi[i])
    }
    return raw(g,mat,a)
  }
  function plate(g,mat,angle,cut,height,depth,tilt=0){
    const shape=d=>cut.map(([x,r])=>radial(angle,r,height+r*tilt+d,x))
    return hull(g,mat,shape(0),shape(depth))
  }
  function truss(g,a,b,w,h,step=1.4,r=.068,faces=4){
    const N=Math.max(1,Math.round(Math.hypot(...add(a,b,-1))/step))
    const p=new T.Vector3(...a),q=new T.Vector3(...b),v=q.clone().sub(p).normalize()
    const l=new T.Vector3().crossVectors(v,Math.abs(v.y)>.91?ex:up).normalize(),j=new T.Vector3().crossVectors(v,l)
    const ends=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([x,y])=>l.clone().multiplyScalar(w*x/2).addScaledVector(j,h*y/2).toArray())
    const pos=(i,k)=>add(add(a,add(b,a,-1),k/N),ends[i%4])
    for(let i=0;i<4;i++){
      cable(g,steel,pos(i,0),pos(i,N),r)
      if(i%2&&faces<4)continue
      for(let k=0;k<N;k++)cable(g,alloy,pos(i,k+(k%2)),pos(i+1,k+1-(k%2)),r*.57)
      for(let k=0;k<N;k+=3)cable(g,slate,pos(i,k),pos(i+1,k),r*.72)
    }
  }
  function flange(g,p,w,d,s=steel){
    box(g,s,p,[w,.065,d])
    for(const x of sides)for(const z of sides)
      rod(g,alloy,add(p,[x*(w/2-.076),.033,z*(d/2-.076)]),add(p,[x*(w/2-.076),.093,z*(d/2-.076)]),.049,6)
  }
  // Built-up stage cassettes and fascias, with black skirts, 2 m replaceable
  // runners, recessed strip optics, and rear passageways under the side returns.
  box(deckG,gasket,[0,-1.47,0],[93.78,2.66,23.78])
  box(deckG,deck,[0,-.07,0],[94,.14,24])
  const fascia=(p,angle,length)=>{
    const N=Math.max(1,Math.round(length/1.94)),w=length/N
    const into=(x,y,z)=>loc(angle,p,x,y,z),rot=[0,angle,0]
    box(deckG,dark,into(0,-1.41,-.06),[length,2.68,.1],rot)
    for(let j=0;j<N;j++){
      const x=(j+.5)*w-length*.5
      box(deckG,j%3?paint:slate,into(x,-1.39,.013),[w-.056,2.41,.056],rot)
      box(deckG,gasket,into(x,-1.39,.048),[w-.156,2.24,.05],rot)
      box(deckG,steel,into(x+w*.5,-1.39,.071),[.052,2.62,.069],rot)
      for(const s of sides){
        box(deckG,alloy,into(x+w*.5,-1.39+s*1.02,.11),[.099,.079,.024],rot)
        box(deckG,slate,into(x,-1.39+s*1.048,.081),[w-.167,.021,.023],rot)
      }
      if(!(j%3)){
        box(deckG,slate,into(x,-1.09,.097),[.48,.35,.031],rot)
        for(let i=0;i<4;i++)box(deckG,gasket,into(x,-.992-.065*i,.116),[.37,.037,.016],rot)
      }
      box(deckG,j%3?bLamp:aLamp,into(x,-.246,.091),[w-.104,.072,.068],rot)
    }
    for(const h of [-.082,-.34,-2.552,-2.705])box(deckG,steel,into(0,h,.055),[length,.077,.088],rot)
    box(deckG,trim,into(0,-.085,.103),[length,.029,.028],rot)
  }
  for(const sign of sides){
    fascia([sign*21.45,0,12],0,35.1)
    fascia([sign*47,0,0],sign*pi/2,24)
  }
  fascia([0,0,-12],pi,94)
  for(const x of [-43,0,43]){
    const d=x?24.5:49,w=x?8:7.8
    box(deckG,gasket,[x,-1.46,12+d/2],[w-.22,2.68,d-.2])
    box(deckG,deck,[x,-.06,12+d/2],[w,.12,d])
    fascia([x,0,12+d],0,w)
    for(const side of sides){
      fascia([x+side*w*.5,0,12+d/2],side*pi*.5,d)
      box(deckG,alloy,[x+side*(w/2-.107),.008,12+d/2],[.1,.026,d])
      box(deckG,trim,[x+side*(w/2-.196),.018,12+d/2],[.041,.027,d])
      box(deckG,gasket,[x+side*(w/2-.42),.009,12+d/2],[.253,.022,d])
      for(let i=0;i<Math.floor(d/1.49);i++)
        box(deckG,slate,[x+side*(w/2-.42),.023,12.64+i*1.49],[.212,.019,1.362])
      for(let i=0;i<Math.floor(d/3.024);i++){
        const y=13.52+3.024*i
        box(deckG,slate,[x+side*(w/2-1.24),.006,y],[.024,.012,3])
        box(deckG,gasket,[x+side*(w/2-1.018),.012,y],[.29,.018,.36])
        for(let j=-2;j<=2;j++)box(deckG,alloy,[x+side*(w/2-1.018),.023,y+.062*j],[.214,.011,.017])
      }
    }
    for(let i=1;i<Math.round(d/1.531);i++)
      box(deckG,gasket,[x,.003,12+i*1.531],[w-.3,.006,.021])
    box(deckG,trim,[x,.018,12+d-.164],[w-.33,.02,.033])
  }
  for(const sign of sides){
    box(deckG,alloy,[sign*21.45,.017,11.877],[35.1,.026,.091])
    box(deckG,trim,[sign*21.45,.027,11.827],[35.1,.022,.032])
    for(let i=0;i<12;i++)box(deckG,gasket,[sign*(.4+1.967*i),.003,-.042],[.022,.006,23.85])
    for(let i=0;i<12;i++)box(deckG,gasket,[sign*23.5,.0039,-11.08+2*i],[46.9,.006,.022])
  }
  // The central turntable stays clear for the scenic units. No fixed steps.
  const turntable=group("stageTurntable",[0,0,1])
  for(let i=0;i<3;i++)band(turntable,[alloy,gasket,steel][i],7.48+i*.082,.021,.043)
  for(let i=0;i<72;i++){
    const theta=i*tau/72
    box(turntable,i%6?slate:alloy,radial(theta,7.529,.017),[.614,.027,.119],[0,theta,0])
    if(i%6===0)box(turntable,trim,radial(theta,7.53,.035),[.19,.019,.036],[0,theta,0])
  }
  lifts.forEach(({p,w,d},i)=>{
    const g=group('lift'+i,p)
    box(g,paint,[0,-1.292,0],[w-.13,2.57,d-.13])
    box(g,slate,[0,-.019,0],[w,.084,d])
    box(g,deck,[0,.019,0],[w-.124,.022,d-.124])
    const h=d/2
    for(const sign of sides){
      box(g,steel,[sign*(w/2-.087),-1.27,0],[.071,2.51,d-.12])
      box(g,steel,[0,-1.25,sign*(h-.054)],[w-.116,2.45,.046])
      box(g,gasket,[0,-1.22,sign*(h-.024)],[w-.21,2.26,.022])
      for(let j=0;j<6;j++){
        box(g,sign>0&&j%2===1?aLamp:slate,[0,-.275-j*.38,sign*(h-.007)],[w-.298,.061,.021])
      }
      for(let j=0;j<3;j++)box(g,slate,[(w-.23)*(j*.5-.5),-1.16,sign*(h-.014)],[.052,2.26,.044])
      box(g,alloy,[sign*(w/2-.182),.036,0],[.036,.019,d-.336])
      for(let j=0;j<4;j++)box(g,gasket,[sign*(w/2-.239),.036,(j-1.5)*d*.188],[.054,.018,.146])
    }
  })
  // Carrier towers and load-bearing grid. The speaker hangs and moving heads
  // are authored separately. All legs stand behind the moving screen envelope.
  for(const sign of sides){
    for(const [x,z,h,w] of [[18.68,-9.94,26.62,1.13],[18.68,1.39,25.51,1.055],[47.09,-3.95,22.08,1.18],[47.09,-10.44,22.08,1.18],[12.72,-12.75,25.1,1.23]]){
      const anchor=[sign*x,.1,z],top=[sign*x,h,z]
      truss(rack,anchor,top,w,w,1.56,.101)
      for(const y of [.167,h-.23]){
        flange(rack,[x*sign,y,z],w+.23,w+.24)
        flange(rack,[x*sign,y+.166,z],w+.23,w+.24,paint)
      }
      for(let i=1;i<=6;i++){
        const y=h*i/7
        box(rack,alloy,[x*sign,y,z],[w+.14,.132,w+.14])
        box(rack,dark,[x*sign,y,z+.49*w],[.536,.43,.292])
      }
      for(let j=0;j<3;j++)cable(rack,gasket,[sign*(x-.34+.12*j),.25,z-.52*w],[sign*(x-.34+.12*j),h-.2,z-.52*w],.04+.012*j)
    }
    for(const z of [-10.44,-3.95,-.38])truss(rack,[sign*18.74,20.06,z],[sign*47.08,20.06,z],1.19,1.25,1.72,.086)
    for(const x of [18.68,24.25,29.91,35.58,41.24,47.09]){
      truss(rack,[sign*x,20.84,-11.1],[sign*x,20.84,3.06],.93,.81,1.49,.076,2)
      if(x===18.68)truss(rack,[sign*x,25.06,-10.5],[sign*x,25.06,2.14],1.17,1.05,1.28,.083)
    }
    for(let j=0;j<7;j++){
      const x=sign*(19.58+j*3.81)
      rail(rack,slate,[x,21.24,-10.89],[x+sign*3.78,21.24,2.87],.115)
      rail(rack,steel,[x,21.245,2.87],[x+sign*3.78,21.245,-10.89],.13)
    }
    box(rack,paint,[sign*32.85,21.37,-4.05],[29.66,.179,14.11])
    box(rack,dark,[sign*32.85,20.37,2.97],[29.6,1.96,.129])
    for(const z of [-10.54,1.36]){
      const edge=Math.sqrt(Math.max(1,18**2-(z+1.4)**2))
      truss(rack,[sign*18.64,25.41,z],[sign*(edge-1.54),25.41,z],.94,.74,1.28,.09)
    }
    // A dark wind scrim below the service gantry adds depth to the slats.
    box(rack,gasket,[sign*32.51,9.81,-10.75],[29.4,19.74,.23])
    box(rack,gasket,[sign*16.92,9.79,-10.91],[5.33,19.73,.21])
    box(rack,gasket,[sign*47.68,9.81,-5.64],[.13,19.52,10.76])
    // The two portrait repeater screens stand outside the 28 kinetic leaves.
    const img=imagPanels[sign<0?0:1],{ry}=img
    const imag=(x,y,z)=>loc(ry,[img.p[0],0,img.p[2]],x,y,z)
    box(rack,dark,imag(0,-1.4,-3.71),[12.94,2.79,8.31],[0,ry,0])
    box(rack,gasket,imag(0,10.76,-5.18),[12.29,21.86,.16],[0,ry,0])
    for(const s of sides){
      const x=5.6*s
      truss(rack,imag(x,.02,-1.53),imag(x,22.22,-1.53),1.23,1.25,1.69,.092)
      truss(rack,imag(x,0,-6.13),imag(x,18.11,-1.53),.64,.69,1.81,.068,2)
      box(rack,dark,imag(6.08*s,10.83,-2.65),[.19,21.98,5.29],[0,ry,0])
    }
    for(const h of [1.11,10.86,21.84])truss(rack,imag(-5.61,h,-1.53),imag(5.61,h,-1.53),.76,.76,1.73,.062,2)
    box(rack,slate,imag(0,22.48,-2.18),[12.44,.36,5.11],[0,ry,0])
    // Top catwalk roof and an outboard eye for each safety line.
    for(let j=0;j<6;j++){
      const x=-5.75+j*2.30
      box(rack,alloy,imag(x,22.97,-4),[.035,.94,.049],[0,ry,0])
    }
    for(const h of [22.96,23.41])cable(rack,alloy,imag(-5.75,h,-4),imag(5.75,h,-4),.031)
  }
  truss(rack,[-18.76,20.01,-12.62],[18.76,20.01,-12.62],1.19,1.14,1.37,.088)
  truss(rack,[-18.76,24.69,-12.59],[18.76,24.69,-12.59],1.46,1.12,1.52,.087)
  for(let i=-5;i<=5;i++){
    const x=i*3.41
    cable(rack,alloy,[x,20.22,-12.43],[x,24.01,-12.43],.069)
    cable(rack,gasket,[x+.12,20.22,-12.43],[x+.12,24.02,-12.43],.057)
  }
  ;[...panels,...imagPanels].forEach(({p,w,h,ry,zone})=>{
    const g=group('wall'+zone,p);g.rotation.y=ry
    const wing=zone>0&&zone<=28,wide=zone===0
    box(g,dark,[0,0,-.174],[w+.012,h+.014,.326])
    for(const s of sides){
      box(g,steel,[s*(w/2-.031),0,-.166],[.072,h+.021,.338])
      box(g,slate,[0,s*(h/2-.022),-.195],[w,.079,.378])
      box(g,gasket,[s*(w/2-.121),0,-.396],[.094,h-.017,.189])
    }
    // Rear aluminium chassis, service ducts and paired supply boxes.
    const cols=wide?9:wing?1:5,N=wing?9:8
    for(let c=0;c<cols;c++){
      const x=((c+.5)/cols-.5)*w,dw=w/cols
      box(g,slate,[x,0,-.444],[.143,h,.207])
      for(const s of sides)box(g,steel,[x+s*dw*.382,0,-.382],[.074,h,.125])
      for(let j=0;j<N;j++){
        const y=((j+.5)/N-.5)*h
        box(g,paint,[x,y,-.359],[dw-.189,h/N-.074,.092])
        box(g,steel,[x,y+h/N*.5-.056,-.417],[dw-.039,.077,.108])
        box(g,slate,[x,y,-.537],[.488,.829,.223])
        box(g,gasket,[x,y,-.664],[.319,.311,.037])
        for(let l=-1;l<=1;l++)box(g,steel,[x,y+l*.082,-.69],[.269,.031,.027])
        if((j+c)%2)box(g,white,[x-.157,y+.287,-.657],[.057,.019,.017])
        if(j<N-1)cable(g,gasket,[x+.099,y+.213,-.644],[x+.213,y+h/N-.234,-.643],.026)
      }
    }
    if(!wing)return
    // Head bearing, cross-bolt bearing plate and passive shoe on the deck.
    rod(g,steel,[0,h/2,-.04],[0,h/2+.21,-.04],.294,12)
    rod(g,alloy,[0,-h/2-.236,-.04],[0,-h/2,-.04],.189,10)
    box(g,dark,[0,-h/2-.353,-.04],[.72,.24,.71])
    box(g,steel,[0,-h/2-.513,-.04],[.82,.13,.8])
    const world=(x,y,z)=>loc(ry,[p[0],0,p[2]],x,y,z)
    box(rack,slate,world(0,19,-.06),[.92,.47,.85],[0,ry,0])
    for(const s of sides){
      cable(rack,alloy,world(.33*s,19.13,-.08),world(.33*s,20.19,-.82),.051)
      cable(rack,alloy,world(.33*s,19.05,-.09),world(.33*s,20.22,.43),.043)
      box(rack,steel,world(s*.466,18.989,-.051),[.064,.395,.69],[0,ry,0])
    }
    // Vertical ladder of wash lamps concealed behind the opening blades.
    const dx=0
    box(rack,dark,world(dx,9.61,-1.891),[.559,18.28,.313],[0,ry,0])
    for(const s of sides)box(rack,steel,world(dx+s*.308,9.63,-1.75),[.081,18.46,.112],[0,ry,0])
    for(let i=0;i<12;i++){
      const y=1.04+i*1.532
      const a=world(dx,y,-1.761),b=world(dx,y,-1.603),c=world(dx,y,-1.573)
      rod(rack,alloy,a,b,.214,8)
      rod(rack,i%3===0?bLamp:aLamp,b,c,.143,8)
    }
  })
  // ----------------------------------------------------------------------
  // Carrier. The outer rim is a double row of 64 LED cabinets. Two smaller
  // rings beneath it surround suspended radial blades and a central iris.
  // Origin of the rotating parts is directly above the central stage.
  const polar=(a,r,y)=>radial(a,r,y)
  const pipe=(mat,r,y,h=.067)=>band(roof,mat,r,y,h,128)
  const bandKit=[0x344056,.74,.3],shield=[0x151b2c,.72,.43]
  const metalEdge=[0x8c9cb4,.73,.26],lens=[0xb5ecff,.19,.18,1.96,'trim']
  skin(roof,paint,[[1.72,21.34],[10.33,21.34],[10.93,21.71],[11.26,22.74],[11.76,23.085],[18.26,24.775],
    [18.16,24.96],[18.16,28.012],[18.24,28.16],[17.78,28.54],[15.58,28.54],
    [14.62,28.29],[2.06,28.29],[1.72,28.04],[1.72,21.34]],96)
  skin(roof,slate,[[17.68,24.62],[18.39,24.645],[18.49,24.78],[18.484,24.96],[18.23,25.01]],128)
  skin(roof,slate,[[18.23,28.05],[18.497,28.151],[18.49,28.345],[18.26,28.494],[17.53,28.545]],128)
  for(const [radius,y,h,mat] of [[18.51,24.78,.127,trim],[18.51,28.29,.128,trim],
      [18.329,26.55,.198,gasket],[18.362,26.438,.024,metalEdge],[18.362,26.678,.023,metalEdge],
      [18.319,24.979,.081,gasket],[18.321,28.071,.087,gasket],[18.418,28.466,.049,metalEdge]])pipe(mat,radius,y,h)
  // Slip rings and collector rails occupy the top roof, visible from a high stand.
  for(const r of [2.12,3.57,5.71,9.16,12.89,15.22,17.26]){
    const y=r>15?28.54:28.31
    skin(roof,bandKit,[[r-.08,y],[r-.08,y+.154],[r+.065,y+.154],[r+.065,y]],72)
    band(roof,alloy,r+.063,y+.098,.067,72)
  }
  for(let k=0;k<32;k++){
    const a=(k+.5)*tau/32,rot=[0,a,0]
    solidRotor(a,rot,k)
  }
  function solidRotor(a,rot,k){
    // The radial rib pair returns around the inner hatch.
    for(const d of sides){
      const arm=(r,y)=>radial(a,r,y,d*(.12+.012*r))
      rail(roof,k%2?steel:slate,arm(2.07,28.38),arm(14.64,28.38),.118)
      rail(roof,slate,arm(14.64,28.38),arm(17.61,28.602),.141)
    }
    box(roof,gasket,radial(a,12.391,28.423),[1.345,.208,2.679],rot)
    box(roof,slate,radial(a,12.391,28.54),[1.26,.063,2.614],rot)
    for(let j=0;j<6;j++)box(roof,dark,radial(a,11.48+j*.35,28.585),[1.06,.052,.186],rot)
    box(roof,slate,radial(a,6.6,28.482),[.844,.221,1.31],rot)
    if(k%2===0)box(roof,bLamp,radial(a,6.6,28.602),[.056,.042,1.122],rot)
    for(const d of sides)cable(roof,alloy,radial(a,9.11,28.36,.114*d),radial(a,11.231,28.84,.48*d),.033)
  }
  // Three service belts retain individual LED cassettes, with corner fasteners,
  // suspended strobe modules and the small midpoint catchlights between panels.
  for(let i=0;i<64;i++){
    const a=tau*i/64,rot=[0,a,0],major=!(i%2)
    const b=a+pi/64
    box(roof,major?gasket:paint,radial(a,18.31,26.524),[major?.151:.065,3.101,.188],rot)
    for(const y of [25.728,27.354]){
      for(const sign of sides){
        const height=y+sign*.639
        box(roof,steel,radial(a,18.425,height),[major?.153:.088,.123,.059],rot)
        if(major)box(roof,titanium,radial(a,18.478,height),[.056,.054,.047],rot)
      }
      if(major)box(roof,slate,radial(a,18.419,y),[.116,.481,.088],rot)
    }
    box(roof,gasket,radial(b,18.373,26.549),[1.598,.196,.175],[0,b,0])
    for(let j=0;j<5;j++){
      const t=b+(.0182*(j-2))
      box(roof,j%2===1||i%4?white:bLamp,radial(t,18.478,26.551),[j===2?.172:.079,.072,.056],[0,t,0])
    }
    box(roof,steel,radial(b,17.689,24.671),[1.51,.107,.242],[0,b,0])
    box(roof,paint,radial(b,17.704,24.597),[1.31,.063,.258],[0,b,0])
    for(const s of sides)box(roof,alloy,radial(b,17.7,24.551,.546*s),[.037,.042,.19],[0,b,0])
  }
  // Split wedges beneath the outer canopy. Clear dark bays separate the radial
  // trusses. A swivel seat sits at every roofEmitter coordinate.
  for(let j=0;j<32;j++){
    const a=j*tau/32,rot=[0,a,0],slope=.26
    const pos=(r,u=0,dy=0)=>radial(a,r,23.074+(r-11.76)*slope+dy,u)
    const pa=(j+.5)*tau/32
    const cut=[[-.733,11.87],[.733,11.87],[1.162,16.99],[1.098,17.45],[.794,17.72],[-.794,17.72],[-1.098,17.45],[-1.162,16.99]]
    plate(roof,j%2?shield:dark,pa,cut,19.882,.073,.26)
    plate(roof,slate,pa,[[-.287,12.86],[.287,12.86],[.393,16.36],[-.393,16.36]],19.873,.026,.26)
    for(const d of sides){
      rail(roof,alloy,pos(11.621,d*.258,-.276),pos(17.83,d*.377,-.276),.058)
      rail(roof,bandKit,pos(11.62,d*.258,-.066),pos(17.83,d*.377,-.066),.078)
      for(let k=0;k<7;k++){
        const p=t=>pos(11.622+t*.877,d*(.26+t*.016),-.054-(t%2)*.217)
        cable(roof,steel,p(k),p(k+1),.032)
      }
    }
    for(let k=0;k<6;k++){
      const r=12.08+k*1.034
      rail(roof,slate,pos(r,-.353,-.164),pos(r,.353,-.164),.096)
      if(k===2||k===3)continue
      const p0=pos(r,0,-.178),q=pos(r,0,-.382)
      rod(roof,dark,p0,q,.201,8,.172)
      rod(roof,j%4?bLamp:aLamp,q,add(q,Y,-.038),.119,8)
    }
    box(roof,paint,pos(14.52,0,-.234),[.67,.217,1.579]).rotation.set(-Math.atan(slope),a,0,"YXZ")
    rod(roof,slate,[14.52*sin(a),23.445,14.52*cos(a)],[14.52*sin(a),23.706,14.52*cos(a)],.263,8)
  }

  // Twin luminous circles outline the nested annulus under the outer bowl.
  skin(roof,shield,[[9.7,21.051],[10.778,21.051],[10.99,21.18],[11.07,21.452],
    [11.428,22.577],[11.57,22.987],[11.497,23.04],[10.93,22.817],[10.539,21.444],[9.7,21.293]],112)
  for(const [r,y,h,m] of [[10.989,21.115,.144,trim],[11.01,21.302,.108,titanium],
    [11.584,23.014,.142,trim],[11.566,22.793,.079,metalEdge],[11.31,22.17,.098,slate],
    [10.13,21.031,.124,steel],[9.716,21.205,.091,alloy]])pipe(m,r,y,h)
  for(let j=0;j<64;j++){
    const a=j*tau/64
    rail(roof,slate,radial(a,11,21.329),radial(a,11.536,22.93),.087)
    if(j%2===0){
      rail(roof,gasket,radial(a,11.11,21.63),radial(a,11.43,22.61),.272)
      for(let i=0;i<4;i++)box(roof,steel,radial(a,11.21+.066*i,21.82+.207*i),[.313,.049,.086],[0,a,0])
    }
  }
  // Radial inner array. Stationary ladder trusses alternate with the eight
  // blade shapes of the illuminated iris, driven as one balanced rotating rig.
  for(let k=0;k<8;k++){
    const a=k*tau/8
    for(const d of sides){
      const edge=x=>radial(a,x,20.89,d*(.31+x*.071))
      cable(roof,alloy,edge(2.22),edge(9.93),.056)
      cable(roof,metalEdge,add(edge(2.22),Y,.345),add(edge(9.93),Y,.345),.068)
      for(let j=0;j<10;j++){
        const pos=t=>add(edge(2.224+.773*t),Y,t%2?.345:0)
        cable(roof,steel,pos(j),pos(j+1),.035)
      }
    }
    for(let j=0;j<6;j++){
      const r=2.913+1.193*j
      rail(roof,slate,radial(a,r,21.03,-.33-.071*r),radial(a,r,21.03,.33+.071*r),.143)
      for(const d of sides){
        const p=radial(a,r,20.98,d*(.18+r*.039))
        rod(roof,paint,p,add(p,Y,-.315),.22,10,.171)
        rod(roof,j%3?aLamp:white,add(p,Y,-.322),add(p,Y,-.359),.137,10)
        ring(roof,alloy,add(p,Y,-.339),.167,.013,[pi/2,0,0],12)
      }
    }
  }
  for(let i=0;i<24;i++){
    const a=i*tau/24
    rod(roof,steel,radial(a,8.19,20.59),radial(a,8.19,21.37),.168,8)
    box(roof,dark,radial(a,8.19,20.716),[.442,.126,.398],[0,a,0])
  }
  const blade=[[-.316,2.65],[.316,2.65],[.51,2.94],[.947,8.33],[.891,8.87],
    [.646,9.25],[-.646,9.25],[-.891,8.87],[-.947,8.33],[-.51,2.94]]
  for(let j=0;j<8;j++){
    const a=(j+.5)*tau/8,center=5.81
    const inset=(y,x)=>blade.map(([u,r])=>[u*x,(r-center)*y+center])
    const y0=18.34,sl=.137
    plate(petals,alloy,a,blade,y0,.59,sl)
    plate(petals,dark,a,inset(.986,.933),y0-.033,.068,sl)
    plate(petals,lens,a,inset(.969,.861),y0-.065,.039,sl)
    plate(petals,aLamp,a,inset(.913,.652),y0-.069,.037,sl)
    plate(petals,bLamp,a,inset(.852,.386),y0-.074,.033,sl)
    plate(petals,lens,a,inset(.842,.255),y0-.081,.023,sl)
    for(const d of sides){
      const pos=(r,h,u=0)=>radial(a,r,y0+r*sl+h,d*(.536+(r-3)*.076+u))
      rail(petals,gasket,pos(2.996,.31),pos(8.34,.31),.21)
      rail(petals,alloy,pos(2.99,.587),pos(8.34,.587),.087)
      rail(petals,trim,pos(2.996,.153,.068),pos(8.34,.153,.068),.068)
      for(let k=0;k<6;k++){
        const r=3.13+.993*k
        rail(petals,steel,pos(r,.095,.069),pos(r,.51,.069),.083)
        cable(petals,slate,pos(r,.579),pos(r,.93),.053)
      }
      for(const r of [3.27,5.769,8.138]){
        const u=d*(.18+r*.045)
        const q=radial(a,r,y0+r*sl+.578,u)
        rod(petals,alloy,q,radial(a,r,20.145,u),.086,8)
        rod(petals,paint,q,add(q,Y,Math.min(.496,20.153-q[1])),.128,8)
      }
    }
    box(petals,alloy,radial(a,8.956,19.946),[1.36,.138,.224],[0,a,0])
    for(const d of sides)box(petals,white,radial(a,9.245,19.817,d*.317),[.391,.062,.041],[0,a,0])
  }
  // Multi-level central hatch, lifter housing and cable guides. The opening
  // stays visually hollow, allowing the drop unit to emerge from the core.
  skin(petals,slate,[[1.565,18.343],[1.964,18.343],[2.311,18.787],[2.381,20.028],[2.753,20.644],
    [2.718,20.992],[1.593,21.292],[1.565,18.343]],64)
  for(const [r,y,h,m] of [[1.583,18.333,.052,alloy],[2.02,18.483,.129,bLamp],
      [2.317,18.796,.152,steel],[2.342,19.103,.103,trim],[2.464,20.121,.081,alloy],
      [2.697,20.651,.13,aLamp]]){
    band(petals,m,r+.04,y,h,64)
  }
  for(let i=0;i<24;i++){
    const a=tau*i/24
    box(petals,steel,radial(a,2.37,19.537),[.287,.794,.229],[0,a,0])
    box(petals,gasket,radial(a,2.484,19.531),[.19,.643,.068],[0,a,0])
    box(petals,i%3?bLamp:white,radial(a,2.528,19.68),[.094,.158,.026],[0,a,0])
    rod(petals,steel,radial(a,1.81,18.393),radial(a,1.81,18.213),.091,8)
    rod(petals,lens,radial(a,1.81,18.211),radial(a,1.81,18.179),.071,8)
    cable(roof,gasket,radial(a,1.604,21.337),radial(a,1.604,27.841),.051)
  }
  // Bearing tracks below the static lanterns keep the rotating sections
  // mechanically connected but avoid running tie rods through the luminaires.
  for(const r of [3.27,5.769,8.138]){
    skin(petals,slate,[[r-.108,20.087],[r+.103,20.087],[r+.103,20.194],
                       [r-.108,20.194],[r-.108,20.087]],88)
    band(petals,steel,r+.109,20.147,.042,88)
    for(let i=0;i<8;i++){
      const a=(i+.5)*tau/8
      box(petals,alloy,radial(a,r,20.108),[r*.091+.47,.135,.183],[0,a,0])
    }
  }
  // Service area, access stairs and aluminium railings behind the moving wall.
  box(deckG,paint,[0,-1.41,-13.37],[41,2.74,2.83])
  box(deckG,slate,[0,-.055,-13.37],[41,.095,2.83])
  for(const s of sides){
    const x=15.61*s
    for(let i=0;i<16;i++){
      const y=-.175*i,z=-14.93-.326*i
      box(deckG,paint,[x,y-.064,z],[2.042,.104,.337])
      box(deckG,alloy,[x,y-.056,z-.163],[2.046,.113,.042])
      box(deckG,dark,[x,y-.003,z],[1.94,.018,.244])
    }
    for(const side of sides){
      const run=(y,d,z=-14.775)=>[x+side*1.027,y-2.8*d,z-5.216*d]
      rail(deckG,steel,run(-.164,0),run(-.164,1),.18,.109)
      for(const h of [.529,1.09])cable(deckG,alloy,run(h,0),run(h,1),.036)
      for(let i=0;i<5;i++)cable(deckG,alloy,run(-.191,i/4),run(1.101,i/4),.039)
    }
    for(const [x1,x2] of [[0,14.58],[16.64,20.5]]){
      for(const y of [.54,1.09])cable(deckG,alloy,[x1*s,y,-14.752],[x2*s,y,-14.752],.037)
      const n=Math.ceil((x2-x1)/1.86)
      for(let j=0;j<=n;j++){
        const a=s*(x1+(x2-x1)*j/n)
        cable(deckG,steel,[a,-.09,-14.752],[a,1.095,-14.752],.038)
      }
    }
  }
  // Mounting hardware shares the exact world-space axes of the programmed
  // fixtures in house.mjs. The exposed lens is left for the lighting engine.
  for(const {p,n} of [...frontEmitters,...wingEmitters]){
    const fixed=p[1]>12,angle=Math.atan2(n[0],n[2]),rot=[0,angle,0]
    const axis=new T.Vector3(...n).normalize().toArray(),local=(x,y,z)=>loc(angle,p,x,y,z)
    const end=t=>add(p,axis,t)
    const axisX=[cos(angle),0,-sin(angle)],axisY=[-sin(angle)*axis[1],Math.hypot(axis[0],axis[2]),-cos(angle)*axis[1]]
    const at=(x,y,z)=>add(add(end(z),axisX,x),axisY,y)
    if(fixed){
      for(const s of sides)cable(rack,alloy,local(s*.259,.15,0),local(s*.259,.827,-.134),.044)
      box(rack,paint,local(0,.699,-.052),[.766,.163,.297],rot)
      box(rack,steel,local(0,.833,-.129),[.744,.107,.217],rot)
    }else{
      const y=p[1]
      box(deckG,gasket,local(0,-y+.037,0),[.663,.059,.349],rot)
      box(deckG,slate,local(0,-y+.084,0),[.631,.048,.326],rot)
      for(const side of sides)box(deckG,steel,local(side*.255,-y+.121,0),[.071,.053,.249],rot)
      box(deckG,white,local(.162,-y+.086,.176),[.086,.018,.008],rot)
      for(let j=0;j<5;j++)box(deckG,gasket,local(-.16-j*.022,-y+.092,.165),[.014,.036,.009],rot)
    }
    const g=fixed?rack:deckG
    for(const sign of sides){
      box(g,paint,local(sign*.273,fixed?.105:-.075,.001),[.064,fixed?.281:.214,.148],rot)
      rod(g,steel,local(sign*.194,0,0),local(sign*.308,0,0),.088,9)
      rod(g,alloy,local(sign*.308,0,0),local(sign*.332,0,0),.057,8)
      rod(g,titanium,local(sign*.332,0,0),local(sign*.343,0,0),.027,6)
    }
    rod(g,slate,end(-.25),end(-.206),.235,10,.253)
    rod(g,dark,end(-.251),end(-.285),.211,10,.178)
    rod(g,alloy,end(.102),end(.123),.222,10)
    rod(g,steel,end(.182),end(.207),.218,10)
    for(let j=0;j<9;j++){
      const a=tau*j/9
      cable(g,paint,at(.251*cos(a),.251*sin(a),-.194),at(.232*cos(a),.232*sin(a),-.08),.016)
      if(j%3===0)rail(g,slate,at(.155*cos(a),.155*sin(a),-.287),end(-.288),.026)
    }
  }
  // Suspended K-series-shaped curved arrays. The bodies are supplied by
  // house.mjs. Here we add the carrying beams, shackles, pins and jumpers.
  for(const s of sides)for(const k of [0,1]){
    const x=s*(k?48.63:17.7),z=k?4.5:2.3,theta=-s*.12
    const o=[x,0,z],pt=(u,y,d)=>loc(theta,o,u,y,d)
    const H=k?21.58:24.52
    truss(rack,pt(0,H,-3.6),pt(0,H,.904),.647,.698,.86,.059)
    for(const u of [-.51,.51]){
      cable(rack,alloy,pt(u,18.707,.423),pt(.23*u,H-.16,.343),.042)
      cable(rack,steel,pt(u,18.707,-.453),pt(.23*u,H-.19,-.23),.048)
      box(rack,alloy,pt(u,18.591,0),[.139,.226,1.266],[0,theta,0])
      for(const d of [-.446,.433]){
        box(rack,steel,pt(u,18.731,d),[.176,.168,.196],[0,theta,0])
        rod(rack,alloy,pt(u-.132,18.741,d),pt(u+.132,18.741,d),.058,8)
      }
    }
    box(rack,slate,pt(0,18.514,0),[1.276,.077,.974],[0,theta,0])
    box(rack,steel,pt(0,18.577,.557),[1.347,.078,.096],[0,theta,0])
    cable(rack,gasket,pt(.211,18.518,-.506),pt(.259,H,-.52),.064)
    for(let i=0;i<16;i++){
      const a=i*.009,y=18.2-i*.54
      const f=(u,h,d)=>[x+u*cos(theta)+d*sin(theta),
        y+h*cos(a)-sin(a)*(d*cos(theta)-u*sin(theta)),z+h*sin(a)+cos(a)*(d*cos(theta)-u*sin(theta))]
      for(const side of sides){
        const u=side*.628
        box(rack,steel,f(u,0,-.29),[.034,.457,.152],[a,theta,0])
        box(rack,slate,f(u,.016,.33),[.036,.398,.086],[a,theta,0])
        rod(rack,alloy,f(u,0,.33),f(u+side*.052,0,.33),.035,6)
        rod(rack,alloy,f(u,.141,-.29),f(u+side*.05,.141,-.29),.037,6)
        box(rack,paint,f(side*.491,0,.511),[.022,.459,.023],[a,theta,0])
        if(i%2===0)box(rack,steel,f(side*.532,.122,.532),[.049,.042,.019],[a,theta,0])
      }
      box(rack,slate,f(0,-.021,-.527),[.427,.294,.061],[a,theta,0])
      box(rack,alloy,f(0,-.156,.524),[.121,.042,.017],[a,theta,0])
      if(i<15){
        const q=f(.082,-.076,-.565),mid=f(.141,-.242,-.72),u=f(.128,-.476,-.588)
        cable(rack,gasket,q,mid,.025);cable(rack,gasket,mid,u,.025)
        box(rack,steel,f(.644,-.233,-.28),[.059,.19,.044],[a,theta,0])
      }
    }
  }
}

