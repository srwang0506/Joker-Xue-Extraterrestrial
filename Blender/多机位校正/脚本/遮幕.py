# Kill the spill behind the two bright screen groups. The centre remains an open mesh.
velvet=coating('后挡  /  黑色阻光绒','0a0c11',.0,.955,.00064)
p=velvet.node_tree.nodes.get('Principled BSDF');p.inputs['Specular IOR Level'].default_value=.095
for side in [-1,1]:
 s=Part()
 for a,b,n in [((18.36,-5.51),(46.95,-1.98),83),((46.95,-1.98),(47.16,2.2),12),((18.36,-5.51),(12.99,-19.2),41)]:
  def pt(i,y,depth=0):
   t=i/(n*8);fold=(.098+.014*sin(t*29))*cos(i*pi*.25)
   return (side*(a[0]+t*(b[0]-a[0])),y,a[1]+t*(b[1]-a[1])+fold+depth)
  s.start(velvet);k=len(s.v)
  for u in range(n*8+1):
   s.v.extend([pt(u,-.12),pt(u,19.48)])
   if u:
    j=k+(u-1)*2;s.face((j,j+1,j+3,j+2),True)
  for y in [19.48,19.63]:s.rod(iron,pt(0,y),pt(8*n,y),.065,10)
  for u in range(0,n*8,8):
   s.rod(iron,pt(u,19.3),pt(u,19.76),.024,6)
   if u%24==0:s.rod(alloy,pt(u,19.72),pt(u,20.26,.52),.029,6)
 obj(('左' if side<0 else '右')+'翼  /  吊轨、绒幕与侧遮',s.mesh('翼屏后挡'),wing,root)
for m in cards:
 for n in m.node_tree.nodes:
  if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.162,.181,.207,1.)
# Use the same ring dimmer for both sets of content.
for m in D.materials:
 if not m.name.startswith(('LED ','换屏 ')) or not m.node_tree:continue
 t=m.node_tree;led=t.nodes.get('发光')
 if not led or not led.inputs[1].is_linked:continue
 feed=led.inputs[1].links[0].from_socket
 which=attribute(t,'主舷',-572,-822)
 dimmer=value(t,'adjust-1',{'adjust':'47 舷幕亮度'},-586,-1044)
 select=mathop(t,'ADD',1,mathop(t,'MULTIPLY',which,dimmer,-302,-864),-97,-734)
 t.links.new(mathop(t,'MULTIPLY',select,feed,96,-601),led.inputs[1])

