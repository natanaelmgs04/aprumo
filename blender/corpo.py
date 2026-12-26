import bpy,sys,os,math; sys.path.insert(0,os.path.dirname(__file__))
from util import *; import numpy as np, bmesh
from mathutils import Matrix
limpar()
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
def criar(peso,musc=.5):
    d=T.get_default_macro_info_dict(); d.update(gender=1.0,age=.5,muscle=musc,weight=peso,proportions=.75,height=.5); d['race']=dict(asian=.2,caucasian=.6,african=.2)
    return H.create_human(mask_helpers=False,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=.1,macro_detail_dict=d)
def congelar(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=bpy.data.objects.new('corpo',me); bpy.context.scene.collection.objects.link(n); n.matrix_world=o.matrix_world
    for g in o.vertex_groups: n.vertex_groups.new(name=g.name)
    return n
def so_corpo(n):
    gi=n.vertex_groups['body'].index
    bm=bmesh.new(); bm.from_mesh(n.data); dl=bm.verts.layers.deform.verify()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if gi not in v[dl]],context='VERTS'); bm.to_mesh(n.data); bm.free()
def medir(n):
    bm=bmesh.new(); bm.from_mesh(n.data); z=[v.co.z for v in bm.verts]; h=max(z)-min(z); bmesh.ops.holes_fill(bm,edges=bm.edges); vol=abs(bm.calc_volume()); bm.free(); return h,vol*(1.72/h)**3*1000
# volume-alvo do manequim, em litros
lo,hi=.2,.5
for _ in range(5):
    p=(lo+hi)/2; b=criar(.12,p); n=congelar(b); so_corpo(n); h,v=medir(n); print('musculo',round(p,3),'litros',round(v,1))
    bpy.data.objects.remove(n); bpy.data.objects.remove(b)
    if v>57.4: hi=p
    else: lo=p
b=criar(.12,p); rig=H.add_builtin_rig(b,'game_engine')
print([x.name for x in rig.data.bones][:60])
ativo(rig); bpy.ops.object.mode_set(mode='POSE')
bpy.context.view_layer.update()
def apontar(nome,d):
    pb=rig.pose.bones[nome]; m=pb.matrix.copy(); pos=m.to_translation(); q=(pb.tail-pb.head).rotation_difference(Vector(d))
    pb.matrix=Matrix.Translation(pos)@q.to_matrix().to_4x4()@Matrix.Translation(-pos)@m; bpy.context.view_layer.update()
for l,s in (('l',1),('r',-1)):
    pb=rig.pose.bones['clavicle_'+l]; d=(pb.tail-pb.head); apontar('clavicle_'+l,(d.x,d.y,d.z-.012*d.length/.15)); pb=rig.pose.bones['upperarm_'+l]; pb.matrix=Matrix.Translation((-s*.014,0,0))@pb.matrix; bpy.context.view_layer.update()
    apontar('upperarm_'+l,(s*.20,.03,-1)); apontar('lowerarm_'+l,(s*.10,-.16,-1)); apontar('hand_'+l,(s*.03,-.14,-1))
    apontar('thigh_'+l,(s*.022,-.02,-1)); apontar('calf_'+l,(s*.012,.05,-1)); apontar('foot_'+l,(s*.16,-1,-.42))
bpy.ops.object.mode_set(mode='OBJECT')
n=congelar(b); so_corpo(n)
m=n.modifiers.new('ss','SUBSURF'); m.levels=2; aplicar(n)
juntas={x.name:list(x.head)+list(x.tail) for x in rig.pose.bones}
z=np.array([v.co.z for v in n.data.vertices]); e=1.72/(z.max()-z.min()); z0=z.min()
xs=np.array([v.co.x for v in n.data.vertices]); 
for v in n.data.vertices: v.co=((v.co.x)*e,v.co.y*e,(v.co.z-z0)*e)
for k,j in juntas.items(): juntas[k]=[j[0]*e,j[1]*e,(j[2]-z0)*e,j[3]*e,j[4]*e,(j[5]-z0)*e]
import json; json.dump(juntas,open(S+'/juntas.json','w'))
for o in (b,rig): bpy.data.objects.remove(o)
n.data.materials.clear(); n.data.materials.append(material('m',(.75,.73,.70),.7)); bpy.ops.wm.save_as_mainfile(filepath=S+'/corpo0.blend')
# cabeca lisa: ovo no lugar das feicoes, fundido com o corpo
hc=[v.co for v in n.data.vertices if v.co.z>1.50]
topo=1.72; queixo=1.497
bm=bmesh.new(); bm.from_mesh(n.data)
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-.02,1.512),plane_no=(0,-.42,1),clear_outer=True)
bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); 
o=bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=48,radius=1)
cz=(topo+queixo)/2; hz=(topo-queixo)/2
def sm(t,a,b): q=min(1,max(0,(t-a)/(b-a))); return q*q*q*(q*(6*q-15)+10)
for v in o['verts']:
    x,y,z=v.co; t=(1-z)/2
    v.co=(x*.0745*(1-.20*sm(t,.3,1)), y*.095*(1-.16*sm(t,.3,1))-.040-.014*sm(t,.2,1), cz+z*hz)
# pescoco
nn=bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=1,radius2=1,depth=1)
for v in nn['verts']:
    k=v.co.z+.5; v.co=(v.co.x*(.056-.002*k), v.co.y*(.058-.002*k)+.000-.034*k, 1.45+.15*k)
bm.to_mesh(n.data); bm.free()
m=n.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.0032; aplicar(n)
g=n.vertex_groups.new(name='liso')
for v in n.data.vertices:
    z=v.co.z; w=max(0,1-abs(z-1.50)/.06)**.5 if abs(v.co.x)<.14 else 0
    if w>0: g.add([v.index],w,'REPLACE')
for (nome,it,f) in (('liso',60,.6),(None,12,.5)):
    m=n.modifiers.new('s','SMOOTH'); m.iterations=it; m.factor=f
    if nome: m.vertex_group=nome
    aplicar(n)
n.data.materials.clear(); n.data.materials.append(material('m',(.75,.73,.70),.7))
ativo(n); bpy.ops.object.shade_smooth(); print('verts',len(n.data.vertices),'alt',max(v.co.z for v in n.data.vertices),'min',min(v.co.z for v in n.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=S+'/corpo.blend')
render('corpo',[(0,(0,0,.88),1.95),(90,(0,0,.88),1.95),(180,(0,0,.88),1.95),(25,(0,-.02,1.5),.6)],amostras=12)

# base do tronco em coordenadas de capsula: r[linha,angulo]
from mathutils.bvhtree import BVHTree
bm=bmesh.new(); bm.from_mesh(n.data)
for sx in (1,-1): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(sx*.166,0,0),plane_no=(sx,0,0),clear_outer=True); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary])
t=BVHTree.FromBMesh(bm); ZC=1.30; NA=180; Y0=-.042
lin=[('c',z) for z in np.linspace(.62,ZC,69)]+[('e',e) for e in np.linspace(1,82,82)]
Q=np.zeros((len(lin),NA))
for i,(k,val) in enumerate(lin):
    for j in range(NA):
        th=2*math.pi*j/NA; e=0 if k=='c' else math.radians(val); c=Vector((0,Y0,val if k=='c' else ZC)); d=Vector((math.sin(th)*math.cos(e),-math.cos(th)*math.cos(e),math.sin(e)))
        h=t.ray_cast(c+d*.6,-d); Q[i,j]=(h[0]-c).dot(d) if h[0] else np.nan
print('sem raio',np.isnan(Q).sum(),'cintura/quadril/peito',[(round(Q[i,0],3),round(Q[i,NA//4],3),round(Q[i,NA//2],3)) for i in (24,42,60)])
np.savez(S+'/tronco.npz',Q=Q,z=np.linspace(.62,ZC,69),el=np.linspace(1,82,82),ZC=ZC,Y0=Y0)

# base dos bracos: capsula em torno de ombro-cotovelo-punho (esquerdo)
bm=bmesh.new(); bm.from_mesh(n.data); t=BVHTree.FromBMesh(bm)
J,E_,W=[Vector(juntas[k][:3]) for k in ('upperarm_l','lowerarm_l','hand_l')]
print('ombro',J,'cotovelo',E_,'punho',W)
np.savez(S+'/braco.npz',J=J,E=E_,W=W)
bpy.ops.wm.save_as_mainfile(filepath=S+'/corpo.blend')
# exporta partes: maos, pes e o resto, para o app esconder o que a roupa cobre
r=n.copy(); r.data=n.data.copy(); r.name='corpo_app'; bpy.context.scene.collection.objects.link(r); m=r.modifiers.new('d','DECIMATE'); m.ratio=50000/(2*len(r.data.polygons)); aplicar(r)
def fica(o,f):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[q for q in bm.faces if not f(q.calc_center_median())],context='FACES'); bm.to_mesh(o.data); bm.free()
ax=(W-E_).normalized(); mao=lambda c:c.z>.5 and abs(c.x)>.18 and (Vector((abs(c.x),c.y,c.z))-W).dot(ax)>-.05; pe=lambda c:c.z<.16; cab=lambda c:c.z>1.462 or (c.z>1.32 and abs(c.x)<.10)
P=[]
for nome,f in (('maos',mao),('pes',lambda c:pe(c) and not mao(c)),('cabeca',lambda c:cab(c)),('tronco',lambda c:not mao(c) and not pe(c) and not cab(c))):
    q=r.copy(); q.data=r.data.copy(); q.name=nome; bpy.context.scene.collection.objects.link(q); fica(q,f); P.append(q)
bpy.ops.object.select_all(action='DESELECT')
for q in P: q.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(R,'public/modelos/corpo.glb'),use_selection=True,export_format='GLB',export_apply=True)
