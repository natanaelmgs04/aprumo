from molde import *
from mathutils import Matrix
def loafer(juntas,mc,ms,mf,mm,corpo):
    L=.278; n=120; s=np.arange(n)*2*PI/n        # s=0 bico; +x fora
    # solado: contorno (u ao longo, 0 calcanhar 1 bico)
    c=np.cos(s); si=np.sin(s); u=.5+.5*np.sign(c)*np.abs(c)**.88; lar=np.interp(u,[0,.14,.3,.42,.62,.74,.82,1],[.0325,.0335,.0330,.0345,.0415,.0445,.0435,.0425]); lar=g1(lar,1.5,0,True)
    lar=lar*np.sqrt(np.clip(1-(np.clip(u-.76,0,1)/.2405)**2.3,0,1))*np.sqrt(np.clip(1-(np.clip(.15-u,0,1)/.1505)**2.2,0,1))
    x=np.sign(si)*lar; x=np.where(si>0,x*1.04,x*np.interp(u,[0,.35,.5,.75,1],[1,.86,.90,1.0,.9])); x=x-.006*ss(u,.6,1); W=np.stack([x,-(u*L-.062)],-1); W=g1(W,1.6,0,True)
    zp=lambda u:.026-.020*ss(u,.22,.62)+.007*ss(u,.80,1)**1.5   # topo da sola
    uW=(-W[:,1]+.062)/L; zW=zp(uW)
    # boca do sapato
    ub=.288+.250*np.cos(s); xb=np.sign(si)*np.abs(si)**.80*np.interp(ub,[.03,.12,.3,.45,.57],[.018,.0265,.030,.027,.018]); zb=np.interp(ub,[.03,.14,.30,.44,.565],[.080,.072,.064,.072,.084]); O=np.stack([xb,-(ub*L-.062)-.0*xb],-1); O=g1(O,1.2,0,True); zb=g1(zb,3,0,True)
    m=46; q=np.linspace(0,1,m); fr=ss(c,-.1,.75); G=np.zeros((m,n,3))
    for j in range(n):
        f=float(fr[j]); h=q**(1.55+.0*f); h=h*(1-f)+(.16*(1-np.cos(q*PI/2))+.84*q**1.75)*f; 
        zl=1-(1-q)**1.35; zt=(.40*(1-np.exp(-q*5.))/(1-math.exp(-5.))+.60*q**1.25); zf=zl*(1-f)+zt*f; barriga=.0055*np.sin(PI*np.clip(q*1.25,0,1))*(1-f)+.0030*np.sin(PI*np.clip(q*2.4,0,1))*f
        d=W[j]-O[j]*.6-np.array([0,-.02])*.4; d/=np.linalg.norm(d)+1e-9; G[:,j,:2]=W[j]*(1-h)[:,None]+O[j]*h[:,None]+d*barriga[:,None]; G[:,j,2]=zW[j]+(zb[j]-zW[j])*zf
    G=g1(g1(G,1.0,1,True),.8,0)
    N=np.cross(np.roll(G,-1,1)-np.roll(G,1,1),np.gradient(G,axis=0)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
    if (N[m//2,0]@np.array([0,-1,1]))<0: N=-N
    G0=G.copy(); qa=.40+.10*(1-fr); Q=q[:,None]*np.ones((1,n)); av=np.exp(-((Q-qa)/.022)**2)*fr; G=G+N*(.0020*av-.0010*np.exp(-((Q-qa-.045)/.02)**2)*fr)[...,None]
    obs=[espessar(grade('gaspea',G,fechar=True,mat=mc),.0016,1)]
    lc=bpy.data.materials.get('linhacouro') or material('linhacouro',(.012,.012,.013),.6)
    for dq in (.030,):
        L=[];Nn=[]
        for j in [x%n for x in range(-36,37)]:
            i=(qa[0,j] if qa.ndim>1 else qa[j])+dq; i=i*(m-1); i0=int(i); f=i-i0; L.append(G[i0,j]*(1-f)+G[i0+1,j]*f); Nn.append(N[i0,j])
        L=np.array(L); Nn=np.array(Nn); obs.append(pespunte(L+Nn*.0004,Nn,lc,passo=.0036,comp=.0024,larg=.0009,alt=.0006))
    bor=np.array([G[-1]+N[-1]*k+np.array([0,0,h]) for k,h in ((-.0016,0),(-.0008,.0016),(.0008,.0016),(.0018,0),(.0016,-.003))]); obs.append(grade('debrum',bor,fechar=True,mat=mc))
    # tira (penny)
    ids=[j%n for j in range(-27,28)]; pl=[]
    for k in np.linspace(0,1,11):
        ln=[]
        for a,j in enumerate(ids):
            t=abs(a-27)/27; q0=.70+.13*k*(1-.25*t)+.02*(1-t)-.62*t**2.4*(1-.25*k); i=min(max(q0,0),1)*(m-1); i0=min(int(i),m-2); fq=i-i0; ln.append((G0[i0,j]+N[i0,j]*.0026)*(1-fq)+(G0[i0+1,j]+N[i0+1,j]*.0026)*fq)
        pl.append(ln)
    pl=np.array(pl); obs.append(espessar(grade('tira',pl,mat=mc),.0015,1,0)); ce=pl[3:8,20:35]; r=[]
    for a in range(5):
        r.append([ce[a,b]+np.array([0,-.0004,.0011]) for b in range(15) if abs(b-7)<=[2,5,7,5,2][a]] )
    fend=[]; A=pl[4,22:33]; Bb=pl[6,22:33]; md=(A+Bb)/2; w=np.sin(np.linspace(0,PI,11))[:,None]*.75; fend=np.array([md+(A-md)*w,md,md+(Bb-md)*w])+np.array([0,-.0006,.0014]); obs.append(grade('fenda',fend,mat=mf))
    # sola, vira e salto
    def anel(esc,zf): 
        c0=np.array([0,-.075]); d=W-c0; ln=np.linalg.norm(d,axis=1,keepdims=True); return np.c_[c0+d*(1+esc/ln),zf]
    e=np.array([anel(-.004,zW+.0025),anel(.0032,zW+.0022),anel(.0040,zW+.0008),anel(.0040,zW-.0042),anel(.0028,zW-.0058),anel(-.004,zW-.0060),anel(-.045,zW-.0060)]); e[...,2]=np.maximum(e[...,2],.0002); obs.append(grade('sola',e,fechar=True,mat=ms,vira=True))
    hs=[]; mu=np.linspace(0,1,60); sel=np.where(uW<.27)[0]; sel=sel[np.argsort(np.arctan2(W[sel,0],-(W[sel,1]-.0)))] ; ct=W[sel]; fech=np.vstack([ct,np.linspace(ct[-1],ct[0],14)[1:-1]]); c1=fech.mean(0)
    hs=np.array([np.c_[c1+(fech-c1)*k,np.full(len(fech),z)] for z,k in ((.0225,1.075),(.012,1.06),(.0035,1.05),(.0033,1.055),(0.0002,1.055),(.0002,.02))]); obs.append(grade('salto',hs,fechar=True,mat=ms,vira=True))
    pm=np.array([np.c_[W*k+np.array([0,-.04])*(1-k),zW+.004] for k in (1.0,.5,.02)]); obs.append(grade('palmilha',pm,fechar=True,mat=mf))
    o=juntar('sapato',obs); o2=o.copy(); o2.data=o.data.copy(); bpy.context.scene.collection.objects.link(o2); o2.scale=(-1,1,1); ativo(o2); bpy.ops.object.transform_apply(scale=True)
    f=juntas['foot_l']; b=juntas['ball_l']; ax,ay=f[0],f[1]; g=math.radians(9)
    for k,l in ((o,1),(o2,-1)): k.matrix_world=Matrix.Translation((l*(ax+.004),ay-.002,0))@Matrix.Rotation(l*g,4,'Z')
    out=[]
    for k in (o,o2): ativo(k); bpy.ops.object.transform_apply(location=True,rotation=True); out.append(k)
    # meia
    bm=bmesh.new(); bm.from_mesh(corpo.data); bv=BVHTree.FromBMesh(bm); bm.free(); zz=np.linspace(.055,.26,24); M=np.zeros((24,36,3)); cl=juntas['calf_l']
    for i,z in enumerate(zz):
        t=(cl[2]-z)/(cl[2]-cl[5]); t=min(t,1); cc=np.array([cl[0]+(cl[3]-cl[0])*t,cl[1]+(cl[4]-cl[1])*t+.004])
        for j in range(36):
            a=j*PI/18; h=bv.ray_cast(Vector((cc[0],cc[1],max(z,.085))),Vector((math.cos(a),math.sin(a),0)),.12); r=min(h[3] if h[0] is not None else .035,.07)+.002; M[i,j]=(cc[0]+math.cos(a)*r,cc[1]+math.sin(a)*r,z)
    M=g1(M,1,1,True)
    for l in (1,-1): out.append(grade('meia',M*[l,1,1],fechar=True,mat=mm,vira=l<0))
    return out
