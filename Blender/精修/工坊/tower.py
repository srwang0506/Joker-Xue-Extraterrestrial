# Eight auxiliary towers, service carriage, outriggers and light baffles.
ct=collection('19  /  欲望之塔 · 检修与斜面灯箱')
ctrl('39 斜塔灯面',1.,0,2,'八座塔的像素条及顶灯，原升降动画独立')
def lit_tower(mat,j):
 return glow('塔臂  /  段 %02d'%j,'ffbcc6',1.9,mat,{'k':'39 斜塔灯面','t':'phase'},f'k*(.41+.27*cos(t*1.81-{j*.95:.4f})+.21*cos(t*.68+{j*.34:.3f}))')
tile=[lit_tower('a' if j%4 else 'b',j) for j in range(14)]
def towerchild(ob):
 for prop in ('hide_render','hide_viewport'):
  drive(ob,prop,'(u if m else v)<.001',{'m':'07 机构手动接管','u':'09 灯塔升起','v':'tower'})
 return ob
s=Part();z=Part();rails=Part()
stem=math.atan2(6.82,7.181);L=math.hypot(6.82,7.181)
Rx=Matrix.Rotation(-stem,3,'X')
def at(x,y,v):return V((0,.389,0))+Rx@V((x,y,v))
for j in range(14):
 b=L/14;y=(j+.5)*b
 for side in [-1,1]:
  dx=side*.394
  s.block(iron,at(dx,y,.296),(.703,b-.019,.028),Rx)
  s.block(tile[j],at(dx,y,.313),(.683,b-.035,.009),Rx)
  for div in range(1,6):
   yy=y-b/2+div*b/6
   s.block(iron,at(dx,yy,.321),(.688,.007,.007),Rx)
  s.block(alloy,at(.784*side,y,.284),(.037,b-.011,.041),Rx)
  for delta in [-.182,.182]:
   s.block(bright,at(.815*side,y+delta,.303),(.051,.115,.017),Rx)
   s.rod(iron,at(.814*side,y+delta,.312),at(.814*side,y+delta,.323),.016,6)
  z.block(iron,at(side*.963,y,.042),(.03,b-.03,.415),Rx)
  z.block(alloy,at(side*.982,y,.088),(.021,b*.69,.089),Rx)
  for k in range(7):
   z.block(rubber,at(side*.996,y-.154+k*.051,.088),(.009,.026,.07),Rx)
  for score in [-.238,.238]:z.rod(bright,at(side*.981,y+score,.125),at(side*.994,y+score,.125),.025,6)
  rails.rod(iron,at(side*.676,b*j,-.277),at(side*.676,b*j+b,-.65),.027,8)
  rails.rod(alloy,at(side*.676,b*j,-.601),at(side*.676,b*j+b,-.293),.026,8)
 rails.rod(iron,at(-.68,y,-.591),at(.68,y,-.591),.036,8)
for d in [-1,1]:
 for row in (-.315,-.601):
  rails.rod(alloy,at(d*.676,.01,row),at(d*.676,L-.2,row),.048,12)
 for yy in [.25,L-.25]:
  z.rod(iron,at(d*.908,yy,0),at(d*1.031,yy,0),.165,24)
  z.rod(bright,at(d*1.024,yy,0),at(d*1.069,yy,0),.118,24)
  z.rod(iron,at(d*1.067,yy,0),at(d*1.082,yy,0),.067,12)
 for x in [.784,.863]:
  rails.block(iron,(d*x,.166,-.315),(.053,.32,1.688))
 for pz in [-.96,.31]:
  z.block(alloy,(d*.828,.393,pz),(.246,.052,.162))
  for dx in [-.071,.071]:z.rod(bright,(d*.828+dx,.408,pz),(d*.828+dx,.442,pz),.027,6)
 rails.block(rubber,(d*.553,.219,.54),(.806,.184,.027))
 for j in range(9):rails.block(alloy,(d*(.27+.058*j),.234,.558),(.018,.121,.018),Matrix.Rotation(-d*.36,3,'Z'))
 for j in range(2):
  rails.rod(iron,(d*.67,.342,-1.03),at(d*.67,2.51,-.602),.093,16)
  rails.rod(bright,at(d*.67,2.51,-.61),at(d*.67,3.26,-.65),.067,16)
  break
data=[(s.mesh('每坡二十八块  /  灯箱阵列'),'灯箱',.002),(z.mesh('侧边格栅和电机罩'),'检修罩',.004),(rails.mesh('斜面背架与轴脚'),'双弦梁',.003)]
for i in range(8):
 a=tau*(i+.5)/8;par=O['tower'+str(i)]
 for m,n,r in data:towerchild(inst('T%02d  /  '%(i+1)+n,m,ct,par,ang=a,r=r))
 for d in [-1,1]:
  towerchild(curve('T%02d  /  拖链'%i,[[(d*.43,.4,-.938),(d*.45,.511,-1.505),at(d*.44,1.84,-.815),at(d*.44,4.37,-.737),at(d*.44,7.89,-.742),at(d*.44,9.5,-.633)]],.041,cab,ct,par,ang=a))
s=Part()
for height in [.59,2.56,4.71,6.84,8.82]:
 for dy in [-.21,.176]:
  s.block(iron,(0,height+dy,2.356),(.597,.063,.076))
  for x in [-.204,.204]:tube(s,bright,x,height+dy,2.39,2.416,.018,6)
 s.block(iron,(.259,height,2.379),(.041,.316,.051))
for y in [1.5,3.51,5.685,7.75]:
 for d in [-1,1]:
  s.block(iron,(d*.162,y,2.265),(.03,1.28,.078))
 for i in range(6):
  s.block(iron,(0,y+i*.18-.51,2.263),(.295,.124,.041))
  s.block(tile[2+i],(0,y+i*.18-.51,2.296),(.214,.031,.025))
for y in [8.981,9.046]:s.block(alloy,(0,y,2.208),(.553,.056,.201))
s.block(iron,(0,9.094,2.214),(.563,.058,.217))
towercolumn=s.mesh('主柱  /  二十四分之一灯栅')
for j in range(24):towerchild(inst('主柱  /  驱动节 %02d'%(j+1),towercolumn,ct,O['spire'],ang=j*tau/24,r=.004))

