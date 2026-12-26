from pathlib import Path
import bpy,os,time
basefolder=Path(__file__).resolve().parent
def apply(name,shared=False):
 path=basefolder/(name+'.py')
 now=time.time()
 print('START',name,flush=True)
 exec(compile(path.read_text(),str(path),'exec'),globals() if shared else {'__file__':str(path),'__name__':'__main__'})
 bpy.context.view_layer.update()
 print('APPLIED',name,round(time.time()-now,2),flush=True)
for module in os.environ.get('BUILD','base rig house screen atmosphere ship deck horse tower tracking polish 镜头 finish').split():
 apply(module,module not in ('ship','deck','horse'))

