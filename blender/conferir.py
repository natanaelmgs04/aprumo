"""confere medidas e se alguma peca visivel fura a peca de cima, em todas as combinacoes: conferir.py x [parte da camisa]"""
from molde import *
arg=sys.argv[sys.argv.index('--')+1:]; falhas=0
def ok(c,t):
    global falhas; falhas+=not c; print('PASSA' if c else 'FALHA',t)
def abre(n): bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(R,'public/modelos',n+'.glb')); return [o for o in bpy.data.objects if o.type=='MESH']
V=np.array([list(o.matrix_world@v.co) for o in abre('corpo') for v in o.data.vertices]); h=V[:,2].max()-V[:,2].min()
ok(1.715<=h<=1.725,f'altura {h:.4f}'); ok(abs(V[:,2].min())<.003,'pes no chao'); ok(abs(V[:,0].max()+V[:,0].min())<.006,'centrado')
cam=['camisa-'+x for x in ('tradicional-duplo','tradicional-simples','italiana-simples','oxford-simples')]; BV={};P={};H={}
for n in ['paleto','colete','calca','loafer']+cam:
    vs=[];fs=[];oc=[];t=0;uv=True
    for q in abre(n):
        me=q.data; me.calc_loop_triangles(); t+=len(me.loop_triangles); b=len(vs); vs+=[q.matrix_world@v.co for v in me.vertices]; fs+=[[b+i for i in l.vertices] for l in me.loop_triangles]; uv&=len(me.uv_layers)>1
        o=np.zeros((len(me.vertices),2)); 
        if uv:
            a=np.empty(len(me.loops)*2,dtype=np.float32); me.uv_layers[1].data.foreach_get('uv',a); L=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get('vertex_index',L); o[L]=a.reshape(-1,2)
        oc.append(o)
    ok(t<92000,f'{n} {t} triangulos'); ok(uv,n+' com tecido e mascara'); BV[n]=BVHTree.FromPolygons(vs,fs); P[n]=np.array([list(v) for v in vs]); H[n]=np.concatenate(oc)
def fura(d,f,canal,sel):
    p=P[d]; m=sel(p)&(H[d][:,canal]<.98); p=p[m]; p=p[::max(1,len(p)//7000)]; k=0; pior=[]
    for x in p:
        c=Vector((0,-.042,min(x[2],1.30))); d_=Vector(x)-c; d_.normalize(); i=BV[f].ray_cast(Vector(x)-d_*.0004,-d_,.014); e=BV[f].ray_cast(Vector(x)+d_*.0002,d_,.06)
        if i[0] is not None and e[0] is None: k+=1; pior.append(x)
    r=100*k/max(1,len(p)); ok(r<=.6,f'{d} furando {f}: {r:.2f}% de {len(p)}'+('' if r<=.6 else f' perto de {np.median(pior,0).round(2)}'))
frente=lambda x0,z0,z1:(lambda p:(np.abs(p[:,0])<x0)&(p[:,2]>z0)&(p[:,2]<z1))
fura('calca','paleto',1,frente(.2,.80,1.2)); fura('calca','colete',0,frente(.16,.93,1.2)); fura('colete','paleto',1,frente(.13,.9,1.33))
for n in cam: fura(n,'paleto',1,frente(.13,1.01,1.35)); fura(n,'colete',0,frente(.125,1.0,1.30)); fura(n,'calca',0,lambda p:(p[:,2]<.985)&(np.abs(p[:,0])<.16))
for n in cam:
    p=P[n]; p=p[(p[:,2]>1.30)&(np.abs(p[:,0])>.10)&(np.abs(p[:,0])<.26)&(H[n][:,1]<.98)][::3]; k=0
    for x in p:
        s=np.sign(x[0]); k+=any(BV['paleto'].ray_cast(Vector(x)+d*.0004,d,.5)[0] is None and BV[n].ray_cast(Vector(x)+d*.004,d,.5)[0] is None for d in (Vector((0,0,1)),Vector((s*.7,0,.7)),Vector((s*.4,-.6,.7)),Vector((s*.4,.6,.7))))
    r=100*k/len(p); ok(r<=.6,f'{n} aparecendo no ombro do paleto: {r:.2f}%')
sys.exit(1 if falhas else 0)
