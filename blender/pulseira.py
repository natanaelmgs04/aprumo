"""molda a pulseira do relogio no pulso do manequim: grava public/solidos/relogio_pulso.glb: pulseira.py x"""
from molde import *
import json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S0,ESC=.010,.92; P=json.load(open(os.path.join(R,'public/modelos/pontos.json'))); app=lambda v: np.array([v[0],-v[2],v[1]])
W,ex,fo=map(app,(P['pulso'],P['eixo'],P['fora'])); y=np.cross(fo,ex); y/=np.linalg.norm(y); x=np.cross(y,fo)
org=W+ex*S0+fo*.0185
bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(R,'public/modelos/corpo.glb')); vs,fs=[],[]
for o in bpy.data.objects:
    if o.type=='MESH': b=len(vs); vs+=[o.matrix_world@v.co for v in o.data.vertices]; fs+=[[b+i for i in p.vertices] for p in o.data.polygons]
T=BVHTree.FromPolygons(vs,fs); N=72; e2=np.cross(ex,fo); e2/=np.linalg.norm(e2); e1=np.cross(e2,ex); SS=np.linspace(S0-.009,S0+.009,7); PE=np.zeros((7,N))
for k in range(N):
    a=k/N*2*np.pi-np.pi; d=e1*np.cos(a)+e2*np.sin(a)
    for j,s in enumerate(SS):
        h=T.ray_cast(Vector(W+ex*s),Vector(d),.06); PE[j,k]=h[3] or 0
bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(R,'public/solidos/relogio.glb'))
obs=[o for o in bpy.data.objects if o.type=='MESH']; print('NOS',[o.name for o in obs])
tira=[o for o in obs if o.name.split('.')[0] in('strap_long','strap_short','stitching','buckle')]
def polar(o):
    M=np.array(o.matrix_world); c=np.array([v.co for v in o.data.vertices]); L=c@M[:3,:3].T+M[:3,3]
    # o arquivo e lido com Y para cima: volta aos eixos do relogio (X coroa, Y 12h, Z mostrador), em mm
    q=np.stack([L[:,0],L[:,2],-L[:,1]],1) if YUP else L; w=org+ESC*.001*(q[:,:1]*x+q[:,1:2]*y+q[:,2:3]*fo); r=w-W; s=r@ex; u=r-s[:,None]*ex; return M,w,s,np.arctan2(u@e2,u@e1),np.linalg.norm(u,axis=1)
d=[o for o in obs if o.name.startswith('dial')][0]; sz=np.ptp(np.array([d.matrix_world@v.co for v in d.data.vertices]),axis=0); YUP=bool(sz[1]<sz[2]); print('dial',sz,'YUP',YUP)
dentro=np.full(N,9.); ang=np.linspace(-np.pi,np.pi,N,endpoint=False)
for o in tira:
    if 'strap' in o.name:
        _,_,_,t,r=polar(o); k=((t+np.pi)/(2*np.pi)*N).astype(int)%N; np.minimum.at(dentro,k,r)
ok=dentro<9; dentro=np.interp(ang,ang[ok],dentro[ok],period=2*np.pi); liso=lambda v,n: np.convolve(np.r_[v[-n:],v,v[:n]],np.ones(2*n+1)/(2*n+1),'valid')
g=np.degrees(np.abs(ang)); peso=np.clip((g-38)/25,0,1); DD=[]   # inclinada como o braco: mais justa em cima, mais aberta perto da mao
inc=np.clip((PE[-1]-PE[0])/(SS[-1]-SS[0]),0,.9); meio=np.max(PE-inc[None]*(SS-S0)[:,None],axis=0); inc=liso(inc,3); meio=np.maximum(liso(meio,3),meio)+.0007
for s in SS: DD.append((meio+inc*(s-S0)-liso(dentro,1))*peso)
DD=np.array(DD); pele=PE.max(0); D=DD[3]
print('pele mm',(pele*1000).round(0)[::4]); print('tira mm',(dentro*1000).round(0)[::4]); print('ajuste',(D*1000).round(1)[::4])
for o in tira:
    M,w,s,t,r=polar(o); f=np.clip((s-SS[0])/(SS[-1]-SS[0]),0,1); dr=np.interp(t,ang,DD[0],period=2*np.pi)*(1-f)+np.interp(t,ang,DD[-1],period=2*np.pi)*f; u=(w-W)-s[:,None]*ex; w2=w+u/r[:,None]*dr[:,None]; q=(w2-org)/(ESC*.001); q=np.stack([q@x,q@y,q@fo],1); L=np.stack([q[:,0],-q[:,2],q[:,1]],1) if YUP else q
    inv=np.linalg.inv(M); c=L@inv[:3,:3].T+inv[:3,3]; o.data.vertices.foreach_set('co',c.ravel()); o.data.update()
    try: o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops))
    except Exception as e: print(e)
bpy.ops.export_scene.gltf(filepath=os.path.join(R,'public/solidos/relogio_pulso.glb'),export_format='GLB'); print('OK')
