"""Moldes sobre o manequim. S(t,th): t<=0 altura (z=ZC+t); t>0 calota do ombro (elevacao=t/RC)."""
import bpy,bmesh,math,os,sys; sys.path.insert(0,os.path.dirname(__file__))
from util import *; import numpy as np
from mathutils.bvhtree import BVHTree
PI=math.pi; RC=.19
def ss(x,a,b): q=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return q*q*(3-2*q)
def g1(A,s,ax,wrap=False):
    n=int(4*s)+1; k=np.exp(-.5*(np.arange(-n,n+1)/s)**2); k/=k.sum()
    P=np.pad(A,[(n,n) if i==ax else (0,0) for i in range(A.ndim)],mode='wrap' if wrap else 'edge')
    return np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),ax,P)
class Tronco:
    def __init__(s):
        d=np.load(S+'/tronco.npz'); Q=d['Q'].copy(); s.z=d['z']; s.el=np.radians(d['el']); s.ZC=float(d['ZC']); s.Y0=float(d['Y0']); n=Q.shape[1]
        for r in Q:
            b=np.isnan(r)
            if b.any(): x=np.arange(n); r[b]=np.interp(x[b],x[~b],r[~b],period=n)
        s.pele=Q.copy(); th=np.arange(n)*2*PI/n; nz=len(s.z)
        for i in range(nz):                                # tecido nao entra em concavidades
            p=np.c_[np.sin(th),np.cos(th)]*Q[i][:,None]; D=np.linspace(0,2*PI,360,endpoint=False); U=np.c_[np.sin(D),np.cos(D)]
            H=(p@U.T).max(0); C=U@U.T
            for j in range(n):
                c=np.cos(D-th[j]); m=c>.05; Q[i,j]=(H[m]/c[m]).min()
        # pescoco nao puxa a roupa para cima
        for k,e in enumerate(s.el): Q[nz+k]=np.minimum(Q[nz+k],.178/np.maximum(np.sin(e),.5))
        s.t=np.r_[s.z-s.ZC,s.el*RC]
        T=np.linspace(s.t[0],s.t[-1],260); G=np.stack([np.interp(T,s.t,Q[:,j]) for j in range(n)],1)
        G=g1(g1(G,3.2,0),2.2,1,True); s.T=T; s.G=G; s.n=n
    def r(s,t,th):
        t=np.asarray(t,float); th=np.asarray(th,float)%(2*PI); a=np.clip((t-s.T[0])/(s.T[1]-s.T[0]),0,len(s.T)-1.001); i=a.astype(int); f=a-i; b=th/(2*PI)*s.n; j=b.astype(int)%s.n; h=b-np.floor(b); k=(j+1)%s.n
        return (s.G[i,j]*(1-h)+s.G[i,k]*h)*(1-f)+(s.G[i+1,j]*(1-h)+s.G[i+1,k]*h)*f
    def p(s,t,th,off=0.):
        t,th=np.broadcast_arrays(np.asarray(t,float),np.asarray(th,float)); e=np.where(t>0,t/RC,0); z=np.where(t>0,s.ZC,s.ZC+t); r=s.r(t,th)+off
        return np.stack([np.sin(th)*np.cos(e)*r,s.Y0-np.cos(th)*np.cos(e)*r,z+np.sin(e)*r],-1)
    def inv(s,P):
        P=np.asarray(P,float); d=P-np.array([0,s.Y0,s.ZC]); th=np.arctan2(d[...,0],-d[...,1])%(2*PI); h=np.hypot(d[...,0],d[...,1]); return np.where(d[...,2]<=0,d[...,2],np.arctan2(d[...,2],h)*RC),th,np.where(d[...,2]<=0,h,np.linalg.norm(d,axis=-1))
def grade(nome,P,uv=None,fechar=False,mat=None,vira=False,cheio=False):
    if not cheio and (P.shape[0]*P.shape[1]>7500 or 2600<P.shape[0]*P.shape[1]<6000):
        a=np.unique(np.r_[np.arange(0,P.shape[0],2),P.shape[0]-1]); b=np.arange(0,P.shape[1],2)
        if not fechar: b=np.unique(np.r_[b,P.shape[1]-1])
        P=P[a][:,b]; uv=uv[a][:,b] if uv is not None else None
    n,m=P.shape[:2]; V=P.reshape(-1,3); F=[]
    for i in range(n-1):
        for j in range(m if fechar else m-1):
            k=(j+1)%m; q=(i*m+j,i*m+k,(i+1)*m+k,(i+1)*m+j); F.append(q[::-1] if vira else q)
    me=bpy.data.meshes.new(nome); me.from_pydata(V.tolist(),[],F); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o)
    o['nc']=m; o['fechado']=int(fechar)
    if uv is None:
        du=np.linalg.norm(np.diff(P,axis=1),axis=2); dv=np.linalg.norm(np.diff(P,axis=0),axis=2)
        uv=np.stack([np.tile(np.r_[0,np.cumsum(du.mean(0))],(n,1)),np.tile(np.r_[0,np.cumsum(dv.mean(1))][:,None],(1,m))],-1)
    L=me.uv_layers.new(name='UVMap'); U=uv.reshape(-1,2)
    passo=(uv[0,-1,0]-uv[0,-2,0]) if fechar else 0
    for p in me.polygons:
        ids=list(p.vertices); u=[U[i].copy() for i in ids]
        if fechar and max(i%m for i in ids)-min(i%m for i in ids)>1:
            for a,i in enumerate(ids):
                if i%m==0: u[a][0]=U[i+m-1][0]+passo
        for a,l in enumerate(p.loop_indices): L.data[l].uv=u[a]
    if mat: me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    return o
def espessar(o,e=.0018,sub=0,desloc=-1):
    if sub and len(o.data.polygons)<230: m=o.modifiers.new('ss','SUBSURF'); m.levels=sub; m.render_levels=sub
    m=o.modifiers.new('so','SOLIDIFY'); m.thickness=e; m.offset=desloc; m.use_even_offset=False; aplicar(o); ativo(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50)); return o
def juntar(nome,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); obs[0].name=nome; return obs[0]
def botao(p,nrm,raio=.0095,mat=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=raio,depth=.0034); o=bpy.context.object; bm=bmesh.new(); bm.from_mesh(o.data)
    f=max((f for f in bm.faces if len(f.verts)>4),key=lambda f:f.calc_center_median().z)
    a=bmesh.ops.inset_region(bm,faces=[f],thickness=raio*.22); bmesh.ops.translate(bm,verts=f.verts,vec=(0,0,-.0009)); bm.to_mesh(o.data); bm.free()
    m=o.modifiers.new('b','BEVEL'); m.width=.0006; m.segments=1; aplicar(o)
    furos=[]
    for a in range(4):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=raio*.11,depth=.0006,location=(math.cos(a*PI/2+PI/4)*raio*.27,math.sin(a*PI/2+PI/4)*raio*.27,.0009)); q=bpy.context.object; q.data.materials.append(bpy.data.materials['furo']); furos.append(q)
    o.data.materials.append(mat); o=juntar('botao',[o]+furos)
    q=Vector(nrm).to_track_quat('Z','Y'); o.matrix_world=__import__('mathutils').Matrix.LocRotScale(Vector(p)+Vector(nrm).normalized()*.0022,q,(1,1,1)); ativo(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    for f in o.data.polygons: f.use_smooth=len(f.vertices)==4 and False
    return o
class Braco:
    """capsula em torno do braco esquerdo; s<0 calota do ombro, s em metros ao longo do braco"""
    def __init__(b,corpo):
        d=np.load(S+'/braco.npz'); b.J,b.E,b.W=d['J'],d['E'],d['W']; b.L1=np.linalg.norm(b.E-b.J); b.L2=np.linalg.norm(b.W-b.E)
        bm=bmesh.new(); bm.from_mesh(corpo.data); bm.transform(corpo.matrix_world); b.bvh=BVHTree.FromBMesh(bm); bm.free()
    def eixo(b,s):
        d1=(b.E-b.J)/b.L1; d2=(b.W-b.E)/b.L2; k=float(ss(s,b.L1-.09,b.L1+.09)); d=d1*(1-k)+d2*k; d/=np.linalg.norm(d)
        if s<b.L1-.09: c=b.J+d1*s
        elif s>b.L1+.09: c=b.E+d2*(s-b.L1)
        else:
            q=(s-b.L1+.09)/.18; A=b.J+d1*(b.L1-.09); C=b.E+d2*.09; c=(1-q)**2*A+2*q*(1-q)*b.E+q*q*C
        return c,d
    def quadro(b,d):
        f=np.array([0,-1.,0]); f=f-d*np.dot(f,d); f/=np.linalg.norm(f); o=np.cross(f,d); o/=np.linalg.norm(o)
        return f,(o if o[0]>0 else -o)         # frente, fora
    def anel(b,s,n,raio,folga):
        """raio(phi) minimo e folga sobre a pele; phi=0 fora, pi/2 frente"""
        P=[]; c,d=b.eixo(max(s,0)); f,o=b.quadro(d); el=0 if s>=0 else min(-s/.075,PI/2)
        for j in range(n):
            ph=2*PI*j/n; v=(o*math.cos(ph)+f*math.sin(ph))*math.cos(el)-d*math.sin(el)
            h=b.bvh.ray_cast(Vector(c),Vector(v),.12) ; r=raio(ph,s)
            if h[0] is not None and h[3]<.085: r=max(r,h[3]+folga)
            P.append(c+v*r)
        return np.array(P)
def curva(C,n):
    """Catmull-Rom centripeta por pontos de controle, n amostras"""
    C=np.asarray(C,float); C=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]]); k=[0]
    for i in range(1,len(C)): k.append(k[-1]+max(np.linalg.norm(C[i]-C[i-1]),1e-6)**.5)
    out=[]
    for u in np.linspace(k[1],k[-2],n):
        i=min(max(np.searchsorted(k,u,'right')-1,1),len(C)-3); t0,t1,t2,t3=k[i-1:i+3]; a,b,c,d=C[i-1:i+3]
        A1=(t1-u)/(t1-t0)*a+(u-t0)/(t1-t0)*b; A2=(t2-u)/(t2-t1)*b+(u-t1)/(t2-t1)*c; A3=(t3-u)/(t3-t2)*c+(u-t2)/(t3-t2)*d
        B1=(t2-u)/(t2-t0)*A1+(u-t0)/(t2-t0)*A2; B2=(t3-u)/(t3-t1)*A2+(u-t1)/(t3-t1)*A3; out.append((t2-u)/(t2-t1)*B1+(u-t1)/(t2-t1)*B2)
    P=np.array(out); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=np.linspace(0,L[-1],n); return np.stack([np.interp(s,L,P[:,i]) for i in range(3)],1)
def apoiar(anel,cima,folga,teto):
    a=np.linspace(0,PI,91); p=anel(a); z=p[:,2].copy()
    for i,q in enumerate(p):
        c=cima(q[0],q[1],folga)
        if c is not None: z[i]=max(z[i],min(c[2],teto))
    lis=lambda q,s:g1(np.r_[q[::-1],q[1:],q[::-1][1:]],s,0)[90:181]; z0=z.copy(); z=lis(z0,7)
    for _ in range(4): z=z+lis(np.maximum(z0-z,0),6)*1.4
    def novo(ps): r=anel(ps).copy(); r[...,2]=np.interp(ps,a,z); return r
    return novo
def aliviar(o,alvo):
    o.data.calc_loop_triangles(); n=len(o.data.loop_triangles)
    if n<=alvo: return n
    r=o.copy(); r.data=o.data.copy(); bpy.context.scene.collection.objects.link(r)
    m=o.modifiers.new('d','DECIMATE'); m.ratio=alvo/n*.97; m.use_collapse_triangulate=True
    m=o.modifiers.new('t','DATA_TRANSFER'); m.object=r; m.use_loop_data=True; m.data_types_loops={'CUSTOM_NORMAL'}; m.loop_mapping='POLYINTERP_NEAREST'; aplicar(o); bpy.data.objects.remove(r); o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def caimento(o,pino,sobra=.02,quadros=26,dobra=1.2,massa=.25,recuo=.003,ruido=.0012,semente=1,solto=.008,suaviza=2,inverte=False):
    """simula o tecido sobre o proprio molde (recuado): sobra = fracao de tecido a mais, que vira dobra; nunca entra mais que `recuo`"""
    from mathutils import noise
    me=o.data; P=np.array([list(v.co) for v in me.vertices]); nc=o['nc']; N=np.array([list(v.normal) for v in me.vertices]); G=P.reshape(-1,nc,3); fora=(G-G.mean(1,keepdims=True)).reshape(-1,3); sg=1 if (N*fora).sum()>0 else -1; N=N*sg
    c=o.copy(); c.data=o.data.copy(); bpy.context.scene.collection.objects.link(c)
    for i,v in enumerate(c.data.vertices): v.co=P[i]-N[i]*recuo
    if sg<0: c.data.flip_normals()
    c.modifiers.new('col','COLLISION'); c.collision.thickness_outer=.001; c.collision.thickness_inner=.02; c.collision.use_normal=True; c.collision.cloth_friction=8
    w=np.clip(pino(P),solto,1); g=o.vertex_groups.new(name='pino')
    for i,x in enumerate(w):
        g.add([i],float(x),'REPLACE')
        if x<.9: me.vertices[i].co=Vector(P[i])+Vector(N[i])*(ruido*(1+noise.noise(Vector(P[i])*22+Vector((semente*7.3,0,0)))))*float(1-x)
    m=o.modifiers.new('pano','CLOTH'); s=m.settings; s.quality=6; s.mass=massa; s.tension_stiffness=s.compression_stiffness=30; s.shear_stiffness=10; s.bending_stiffness=dobra; s.tension_damping=s.compression_damping=15; s.bending_damping=1.; s.air_damping=3
    s.vertex_group_mass='pino'; s.pin_stiffness=1; s.shrink_min=-sobra; s.shrink_max=-sobra
    k=m.collision_settings; k.use_collision=True; k.distance_min=.0015; k.collision_quality=3; k.use_self_collision=False
    sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=quadros; m.point_cache.frame_start=1; m.point_cache.frame_end=quadros
    for f in range(1,quadros+1): sc.frame_set(f)
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); Q=np.array([list(v.co) for v in ev.data.vertices]); o.modifiers.remove(m); o.vertex_groups.clear(); bpy.data.objects.remove(c)
    D=Q-P; dn=(D*N).sum(1); D=D-dn[:,None]*N; dt=np.linalg.norm(D,axis=1,keepdims=True); D=D*np.minimum(1,.006/np.maximum(dt,1e-9)); teto=.016; dn=np.clip(dn,-recuo,None); dn=np.where(dn>0,teto*np.tanh(dn/teto),dn); D=D+dn[:,None]*N
    D=D.reshape(-1,nc,3); f=o['fechado']
    if suaviza: D=g1(g1(D,suaviza*.45,0),suaviza*.45,1,bool(f))
    D=D.reshape(-1,3)*(1-ss(w,.9,1))[:,None]; d=(D*N).sum(1); print('caimento',o.name,'dobra mm p5/p50/p95',(np.percentile(d,[5,50,95])*1000).round(1))
    for i,v in enumerate(me.vertices): v.co=P[i]+D[i]
    me.update(); sc.frame_set(1); return o
def casca(T,folga,t0=-.54,t1=.27):
    t=np.linspace(t0,t1,170)[:,None]; th=np.linspace(-PI,PI,241)[None]; P=T.p(t,th,folga(t,th)); n,m=P.shape[:2]
    F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]
    bv=BVHTree.FromPolygons([Vector(p) for p in P.reshape(-1,3)],F)
    def de_frente(x,z,off=0.):
        for dz in (0,.004,.01,.02,.04):
            h=bv.ray_cast(Vector((x+1e-5,-.7,z-dz)),Vector((0,1,0)))
            if h[0] is not None: break
        nn=h[1] if h[1].y<0 else -h[1]; p=np.array(h[0]+nn*off); p[2]+=dz; return p
    def de_cima(x,y,off=0.):
        h=bv.ray_cast(Vector((x if abs(x)>1e-3 else 1e-3,y,2)),Vector((0,0,-1))); return np.array(h[0])+np.array([0,0,off]) if h[0] is not None else None
    return de_frente,de_cima

def pespunte(L,N,mat,passo=.0031,comp=.0021,larg=.00045,alt=.00035):
    """pontos de costura ao longo da linha L, com normais N"""
    L=np.asarray(L,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; V=[];F=[]
    for a in np.arange(.001,s[-1]-comp,passo):
        p,q=[np.array([np.interp(x,s,L[:,i]) for i in range(3)]) for x in (a,a+comp)]; n=np.array([np.interp(a,s,N[:,i]) for i in range(3)]); n/=np.linalg.norm(n)+1e-9; t=q-p; t/=np.linalg.norm(t)+1e-9; w=np.cross(n,t)*larg/2; b=len(V); m=(p+q)/2+n*alt
        V+=[p-w,p+w,m-w*1.2,m+w*1.2,q-w,q+w]; F+=[(b,b+1,b+3,b+2),(b+2,b+3,b+5,b+4)]
    me=bpy.data.meshes.new('linha'); me.from_pydata([list(v) for v in V],[],F); o=bpy.data.objects.new('linha',me); bpy.context.scene.collection.objects.link(o); me.uv_layers.new(name='UVMap'); me.materials.append(mat); return o
def normais(G):
    n=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); return n/(np.linalg.norm(n,axis=2,keepdims=True)+1e-9)
def assenta(T,P,folga,off,puxa=0.,bv=None):
    """leva pontos para fora da superficie do molde (+off); puxa=1 tambem traz de volta quem flutua"""
    P=np.asarray(P,float); t,th,r=T.inv(P); alvo=T.r(t,th)+folga(t,th)+off; c=np.array([0,T.Y0,T.ZC]); d=P-c; d=np.where((t<=0)[...,None],d*[1,1,0],d); d/=np.linalg.norm(d,axis=-1,keepdims=True)+1e-9
    if bv is not None:
        real=np.zeros(r.shape)
        for i in np.ndindex(r.shape):
            o_=Vector((0,T.Y0,P[i][2] if t[i]<=0 else T.ZC)); h=bv.ray_cast(o_+Vector(d[i])*.45,-Vector(d[i])); real[i]=.45-h[3]+off if h[0] is not None and h[3]<.42 else 0
        alvo=np.where(real>0,real,alvo)
    f=alvo-r; return P+d*np.where(f>0,f,f*puxa)[...,None]
def vida(o,amp,esc,sem=0,pino=None):
    """irregularidade fina do pano: tira a cara de plastico liso"""
    from mathutils import noise
    N=[v.normal.copy() for v in o.data.vertices]; P=np.array([list(v.co) for v in o.data.vertices]); w=1-np.clip(pino(P),0,1) if pino else np.ones(len(P))
    for v,n,k in zip(o.data.vertices,N,w): q=v.co*esc+Vector((sem*3.1,0,0)); v.co+=n*amp*float(k)*(noise.noise(q)+.5*noise.noise(q*2.1))
    o.data.update()
def vincos(T,P,lista,frente=True):
    """dobras de tracao: (x0,z0,x1,z1,altura,largura) nas coordenadas vistas de frente ou de tras; crista com um vale de cada lado"""
    d=P-np.array([0,T.Y0,0]); d[...,2]=0; d/=np.linalg.norm(d,axis=-1,keepdims=True)+1e-9; lado=(P[...,1]<T.Y0) if frente else (P[...,1]>T.Y0); x=np.abs(P[...,0]); z=P[...,2]; H=np.zeros(x.shape)
    for x0,z0,x1,z1,a,w in lista:
        L=math.hypot(x1-x0,z1-z0); ux,uz=(x1-x0)/L,(z1-z0)/L; s=((x-x0)*ux+(z-z0)*uz)/L; n=-(x-x0)*uz+(z-z0)*ux+.10*L*np.sin(PI*np.clip(s,0,1)); w2=w*(.7+.6*np.clip(s,0,1)); q=n/w2
        H+=a*(1.25*np.exp(-q*q)-.55*np.exp(-((q-1.7)/1.1)**2)-.40*np.exp(-((q+1.8)/1.2)**2))*ss(s,-.05,.25)*(1-ss(s,.55,1.05))
    return P+d*(H*lado)[...,None]
def fechar_ponta(o,nf):
    """fecha o topo da manga depois da simulacao (antes, os pontos juntos desestabilizam o pano)"""
    v=o.data.vertices; m=sum((v[i].co for i in range(nf)),Vector())/nf
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.pointmerge(bm,verts=[bm.verts[i] for i in range(nf)],merge_co=m); bm.to_mesh(o.data); bm.free(); o.data.update()
