"""versoes leves para o cabideiro do closet: achata, simplifica e guarda em public/modelos/leve-*.glb: leves.py x"""
from molde import *
def abre(p): bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(R,p)); return [o for o in bpy.data.objects if o.type=='MESH']
def leve(ent,sai,alvo,fundo=1.):
    obs=abre(ent); obs=[o for o in obs if not any(m.name.split('.')[0] in('linha',) for m in o.data.materials)] or obs
    for o in obs: ativo(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    tot=sum(len(p.vertices)-2 for o in obs for p in o.data.polygons)
    for o in obs:
        t=sum(len(p.vertices)-2 for p in o.data.polygons)
        if t<60: continue
        m=o.modifiers.new('s','WELD'); m.merge_threshold=.00002; aplicar(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,alvo/tot); aplicar(o)
        if fundo<1:
            for v in o.data.vertices: v.co.y=-.03+(v.co.y+.03)*fundo
        for p in o.data.polygons: p.use_smooth=True
    n=sum(len(p.vertices)-2 for o in obs for p in o.data.polygons); bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(R,sai),use_selection=True,export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=True); print('LEVE',sai,tot,'->',n)
for e in ('paleto','camisa-tradicional-duplo','camisa-tradicional-simples','camisa-italiana-simples','camisa-oxford-simples'): leve(f'public/modelos/{e}.glb',f'public/modelos/leve-{e}.glb',9000,.42)
leve('public/modelos/loafer.glb','public/modelos/leve-loafer.glb',7000)
for e,a in (('cabide_terno',3500),('cabide_camisa',2600)): leve(f'public/solidos/{e}.glb',f'public/solidos/{e}.glb',a)
