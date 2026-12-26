"""refaz so as pecas pedidas e fotografa: ver.py saida peca[,peca] esconder[,..]|- az,x,y,z,altura ..."""
import json; from molde import *; from paleto import paleto; from camisa import camisa; from calca import calca; from loafer import loafer; from colete import colete
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=S+'/look.blend'); bpy.context.scene.world=None
with bpy.data.libraries.load(S+'/corpo.blend') as (x,y): y.objects=['corpo']
cb=y.objects[0]; bpy.context.scene.collection.objects.link(cb); bpy.context.view_layer.update(); m=bpy.data.materials; J=json.load(open(S+'/juntas.json')); T=Tronco(); B=Braco(cb); velho=bpy.data.objects['corpo']; pele=velho.data.materials[0] if velho.data.materials else None
bpy.data.objects.remove(velho); bm=bmesh.new(); bm.from_mesh(cb.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.462 and not(v.co.z>1.32 and abs(v.co.x)<.10)],context='VERTS'); 
from colete import *
def vestido(*ns):
    V=[];F=[]
    for n in ns:
        o=bpy.data.objects[n]; b=len(V); V+=[o.matrix_world@x.co for x in o.data.vertices]; F+=[[b+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F)
for p in a[1].split(','):
    p,*tp=p.split(':')
    if p in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[p])
    o=juntar(p,{'colete':lambda:colete(T,vestido('calca'),m['la'],m['chifre'],m['forro']),'loafer':lambda:loafer(J,m['couro'],m['sola'],m['forro'],m['meia'],cb),'camisa':lambda:camisa(T,B,m['algodao'],m['madreperola'],*tp),'calca':lambda:calca(cb,m['la'],m['chifre']),'paleto':lambda:paleto(T,B,m['la'],m['chifre'])[0]}[p]()); o.data.calc_loop_triangles(); print('tri',p,len(o.data.loop_triangles))
bm.to_mesh(cb.data); bm.free(); m['la'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.035,.05,.10,1)
for p in a[2].split(','):
    if p!='-' and p in bpy.data.objects: bpy.data.objects[p].hide_render=True
render(a[0],[((v:=list(map(float,q.split(','))))[0],tuple(v[1:4]),v[4]) for q in a[3:]],res=(620,700),amostras=10)
