"""mede no corpo e na camisa onde vao o relogio e as abotoaduras: pontos.py x -> public/modelos/pontos.json (eixos do app, metros)"""
from molde import *
import json
def abre(n): bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(R,'public/modelos',n+'.glb')); return [o for o in bpy.data.objects if o.type=='MESH']
S=os.environ.get('RASCUNHO') or os.path.dirname([p for p in sys.argv if p.endswith('braco.npz')][0])
b=np.load(S+'/braco.npz'); J,E,W=b['J'],b['E'],b['W']; app=lambda p:[round(float(p[0]),5),round(float(p[2]),5),round(float(-p[1]),5)]
vs=[];fs=[]
for o in abre('corpo'):
    o.data.calc_loop_triangles(); k=len(vs); vs+=[o.matrix_world@v.co for v in o.data.vertices]; fs+=[[k+i for i in t.vertices] for t in o.data.loop_triangles]
bv=BVHTree.FromPolygons(vs,fs); d=(W-E)/np.linalg.norm(W-E); print('J',J,'E',E,'W',W)
fora=np.array([d[2]*-1,0,d[0]])*np.sign(-d[2]); fora/=np.linalg.norm(fora); fr=np.cross(d,fora)
for s in (-.03,-.015,0,.008,.016,.024,.034):
    c=W+d*s; r=[]
    for a in np.arange(0,2*PI,PI/6):
        h=bv.ray_cast(Vector(c),Vector(fora*np.cos(a)+fr*np.sin(a)),.12); r.append(round(h[3]*1000,1) if h[0] is not None else None)
    print('s%.3f'%s,r)
sai=dict(pulso=app(W),eixo=app(d),fora=app(fora))
ob=abre('camisa-tradicional-duplo'); print([(o.name,[m.name for m in o.data.materials]) for o in ob]); L=[]
for o in ob:
    nm=[m.name for m in o.data.materials]
    for i,n in enumerate(nm):
        if 'metal' in n.lower():
            P=np.array([list(o.matrix_world@o.data.vertices[v].co) for p in o.data.polygons if p.material_index==i for v in p.vertices])
            for lado in (1,-1):
                Q=P[P[:,0]*lado>0]; c=(Q.min(0)+Q.max(0))/2; u,sv,vt=np.linalg.svd(np.unique(Q.round(6),axis=0)-c); print(lado,c,sv,vt[2]); c0=(W+d*np.dot(c*[lado,1,1]-W,d))*[lado,1,1]; n_=vt[2]*np.sign(np.dot(vt[2],c-c0)); L.append(dict(p=app(c),n=app(n_)))
sai['punho']=L; json.dump(sai,open(os.path.join(R,'public/modelos/pontos.json'),'w')); print(sai)
