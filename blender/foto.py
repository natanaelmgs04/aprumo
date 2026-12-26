from util import *; bpy.ops.wm.open_mainfile(filepath=S+'/look.blend'); a=sys.argv[sys.argv.index('--')+1]
import bmesh
c=bpy.data.objects['corpo']; bm=bmesh.new(); bm.from_mesh(c.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<.75 and abs(v.co.x)<.24 and not (v.co.z>.70 and abs(v.co.x)>.2)],context='VERTS'); bm.to_mesh(c.data); bm.free()
if a=='corpo': render('look',[(0,(0,0,.88),1.9),(35,(0,0,.88),1.9),(90,(0,0,.88),1.9),(180,(0,0,.88),1.9)],amostras=14)
if a=='busto': render('busto',[(0,(0,-.02,1.30),.55),(40,(0,-.02,1.36),.45),(180,(0,0,1.38),.42)],res=(620,700),amostras=14)
if a=='pes': 
    bpy.data.objects['paleto'].hide_render=True; render('semp',[(0,(0,0,.88),1.9),(180,(0,0,.88),1.9)],amostras=12)
    bpy.data.objects['calca'].hide_render=True; bpy.data.objects.remove(c); render('pes',[(20,(.1,-.05,.05),.34,28),(80,(.1,-.05,.05),.30,12),(0,(.0,-.05,.05),.40,60)],res=(600,480),amostras=14)
