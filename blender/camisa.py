from molde import *
def folha_bv(o):
    """BVH da folha de tecido com normal voltada para fora"""
    me=o.data; V=[v.co.copy() for v in me.vertices]; bv=BVHTree.FromPolygons(V,[list(p.vertices) for p in me.polygons]); nc=o['nc']; P=np.array([list(v) for v in V]).reshape(-1,nc,3); N=np.array([list(v.normal) for v in me.vertices]).reshape(-1,nc,3)
    return bv,(1 if (N*(P-P.mean(1,keepdims=True))).sum()>0 else -1)
def camisa(T,B,mt,mb,tipo='tradicional',punho='duplo'):
    li=bpy.data.materials.get('linha') or material('linha',(.70,.69,.66),.8); me_=bpy.data.materials.get('metal') or material('metal',(.6,.58,.54),.25)
    obs=[]; deg=math.radians; cc=np.array([0,-.004,0])
    # linha do pescoco: baixa na frente, alta atras
    def anel(ps): return np.stack([.0625*np.sin(ps),-.004-.067*np.cos(ps),1.449-.030*np.cos(ps)],-1)
    ps0=deg(21); zV=1.368
    def folga(t,th):
        z=T.ZC+np.minimum(t,0); lado=np.abs(np.sin(th)); return .0052+.0065*np.exp(-((z-1.047)/.026)**2)+.0025*ss(z,1.0,1.03)*(1-ss(z,1.03,1.1))-.0012*ss(lado,.8,.98)*ss(z,1.14,1.28)
    frente_,cima=casca(T,folga); anel=apoiar(anel,cima,.0005,1.492); aN=anel(np.array(ps0)); xN,zN=float(aN[0]),float(aN[2]); ta0=float(T.inv(aN)[0])
    xb=lambda z:-.009+(.009+xN)*ss(z,zV-.004,zN+.012)**.8*1.0
    tf=np.linspace(-.42,ta0,200); thb=[]
    for t in tf:
        lo,hi=-.6,1.3
        for _ in range(24):
            th=(lo+hi)/2; q=T.p(t,th,.0052)
            if q[0]<float(xb(min(q[2],zN))): lo=th
            else: hi=th
        thb.append(th)
    thb=g1(np.array(thb),2,0); tb=lambda t:np.interp(t,tf,thb)
    nu,nv=90,120; u=np.linspace(0,1,nu); v=np.linspace(0,1,nv); ps=ps0+(PI-ps0)*u; AN=anel(ps); AN[:,2]-=.013*(1-ss(u,0,.16)); AN[:,0]+=.009*(1-ss(u,0,.13)); AN[:,1]+=.005*(1-ss(u,0,.13)); ta,tha,ra=T.inv(AN); M=[]
    for lado in (1,-1):
        P=np.zeros((nv,nu,3))
        for j in range(nu):
            t=-.42+(ta[j]+.42)*v; b=tb(np.minimum(t,ta0)); k=ss(v,.80,1); th=(b+u[j]*(PI-b))*(1-k)+tha[j]*k; r=T.r(t,th)+folga(t,th)+(.0012 if lado>0 else 0)*np.exp(-(u[j]/.05)**2)
            r=r*(1-ss(v,.84,1))+ra[j]*ss(v,.84,1); e=np.where(t>0,t/RC,0); z=np.where(t>0,T.ZC,T.ZC+t)
            P[:,j]=np.stack([np.sin(th)*np.cos(e)*r,T.Y0-np.cos(th)*np.cos(e)*r,z+np.sin(e)*r],-1)
        wl=(ss(v,.55,.72)*(1-ss(v,.95,1)))[:,None,None]; P=P*(1-wl)+g1(g1(P,3,0),2.2,1)*wl; q=1 if lado>0 else .8
        P=vincos(T,P,[(.030,1.055,.115,1.110,.0024*q,.012),(.026,1.035,.110,1.050,.0022,.011),(.138,1.265,.060,1.185,.0024*q,.012),(.120,1.160,.055,1.110,.0016,.012)]); P=vincos(T,P,[(.015,1.045,.115,1.085,.0028*q,.013),(.030,1.030,.105,1.035,.0022,.011),(.135,1.290,.070,1.140,.0028,.014),(.100,1.250,.050,1.170,.0016,.013)],False); M.append(P*[lado,1,1])
    # listras a prumo: a largura e medida a partir do centro da frente e do centro das costas, com emenda na lateral
    g=M[0]; du=np.linalg.norm(np.diff(g,axis=1),axis=2); fr=np.concatenate([np.zeros((nv,1)),np.cumsum(du,1)],1); js=int(np.argmin(abs(g[nv//2,:,1]-T.Y0))); U=np.where(np.arange(nu)[None]<=js,fr,.448-(fr[:,-1:]-fr)); vv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=2).mean(1))]
    U=np.concatenate([U,(.896-U)[:,::-1][:,1:]],1); o=grade('tronco',np.concatenate([M[0],M[1][:,::-1][:,1:]],1),np.stack([U,np.tile(vv[:,None],(1,U.shape[1]))],-1),mat=mt)
    caimento(o,lambda q:np.maximum.reduce([ss(q[:,2],1.29,1.37),1-ss(q[:,2],.99,1.03),(q[:,1]<-.03)*(1-ss(np.abs(q[:,0]),.030,.075))]),sobra=.014,dobra=1.0,massa=.15,recuo=.002,suaviza=4.5)
    vida(o,.0005,24,4,lambda q:np.maximum(ss(q[:,2],1.29,1.37),(q[:,1]<-.03)*(1-ss(np.abs(q[:,0]),.030,.075)))); bs=folha_bv(o); T.bv_camisa=bs[0]; obs.append(espessar(o,.0010))
    def pele(x,z,off):
        h=bs[0].ray_cast(Vector((x+1e-5,-.7,z)),Vector((0,1,0))); 
        if h[0] is None or h[0].y>-.01: return frente_(x,z,off)
        n=h[1] if h[1].y<0 else -h[1]; return np.array(h[0]+n*off)
    # vista (carcela) passada a ferro, com pesponto dos dois lados
    zz=np.linspace(.985,zV+.006,90); vx=np.linspace(-.0165,.0165,9); Y=g1(np.array([[pele(x,z,.0012+.0008*(1-(x/.0165)**4))[1] for x in vx] for z in zz]),2.5,0); Y=g1(Y,.8,1); G=np.array([[(x,Y[i,a],z) for a,x in enumerate(vx)] for i,z in enumerate(zz)]); obs.append(espessar(grade('vista',G,mat=mt,cheio=True),.0011,0,1))
    yv=lambda x,z:float(np.interp(x,vx,[np.interp(z,zz,Y[:,a]) for a in range(9)]))-.0011
    for x in (-.0118,.0118): L=np.array([(x,yv(x,z)-.0001,z) for z in zz]); obs.append(pespunte(L,np.tile([0,-1.,0],(len(L),1)),li))
    for z in (1.352,1.268,1.184,1.10,1.02):
        obs.append(botao((0,yv(0,z)-.0002,z),(0,-1,.03),.0053,mb))
        for x in (-.0011,.0011): L=np.array([(x,yv(0,q)-.0001,q) for q in np.linspace(z-.0085,z+.0085,12)]); obs.append(pespunte(L,np.tile([0,-1.,0],(12,1)),li,passo=.0009,comp=.0008,larg=.0011,alt=.0003))
    # colarinho: pe justo ao pescoco + folha que dobra e cai
    an=lambda g:anel(np.array(deg(g))); rad=lambda g:np.array([math.sin(deg(g)),-math.cos(deg(g)),0]); nk,nw=84,22
    gs=np.linspace(15,180,nk); alt=np.interp(gs,[21,45,75,110,150,180],[.018,.019,.018,.025,.032,.033]); alt=g1(alt,4,0)
    base=np.array([an(g) for g in gs]); dobra_=np.array([an(g)-rad(g)*.0012+[0,0,h] for g,h in zip(gs,alt)]); dobra_[:,2]=g1(dobra_[:,2],6,0); dobra_[-1,0]=0
    fl=lambda t,th:folga(t,th); CT=dict(tradicional=[(.0585,1.360),(.0725,1.3805),(.0855,1.4000)],italiana=[(.0800,1.3730),(.0900,1.3890),(.0975,1.4050)],oxford=[(.0560,1.3530),(.0720,1.3770),(.0855,1.4000)])[tipo]; tip=pele(*CT[0],.0030); fd=lambda g:np.array([np.interp(g,gs,dobra_[:,i]) for i in range(3)])
    E=[tip,pele(*CT[1],.0030),pele(*CT[2],.0030),fd(84)+rad(84)*.0185+[0,0,-.043],fd(103)+rad(103)*.0155+[0,0,-.043],fd(125)+rad(125)*.0125+[0,0,-.043],fd(152)+rad(152)*.0105+[0,0,-.043],fd(180)+rad(180)*.010+[0,0,-.043]]
    E=curva(E,nk); E1=assenta(T,E,fl,.0030,1,bs[0]); w=(ss(np.arange(nk),4,16)*(1-ss(np.arange(nk),50,66)))[:,None]; E=assenta(T,E,fl,.0030)*(1-w)+E1*w; E=g1(E,1.6,0); E[0]=tip; E[-1,0]=0
    # linhas da folha: a dobra e percorrida mais devagar na frente
    a=np.linspace(0,1,nk); ga=np.interp(a**1.12,a,gs); Fo=np.array([fd(g) for g in ga]); C=np.zeros((nk,nw,3)); q=np.linspace(0,1,nw)
    for k in range(nk):
        n=np.array([Fo[k,0],Fo[k,1]+.004,0]); n/=np.linalg.norm(n); n=n*.93+np.array([0,0,.36]); arco=((.0062 if tipo=='oxford' else .0038)*np.sin(PI*np.minimum(q*1.0,1)**.55))*(1-.25*q); C[k]=Fo[k]*(1-q)[:,None]+E[k]*q[:,None]+n*arco[:,None]
    Ca=C.copy(); Ca[:,5:]=assenta(T,C[:,5:],fl,.0026,bv=bs[0]); wq=ss(np.arange(nw),5,13)[None,:]; wk=ss(np.arange(nk),3,14)[:,None]; wa=np.maximum(wq,wk)[...,None]; C=C*(1-wa)+Ca*wa
    C=np.stack([g1(g1(C[...,i],1.2,0),1.3,1) for i in range(3)],-1); C[-1,:,0]=0
    tudo=np.concatenate([C,(C*[-1,1,1])[::-1][1:]],0); UVt=lambda G:np.stack([np.tile(np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,-1],axis=0),axis=1))][:,None],(1,G.shape[1])),np.tile(np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0))],(G.shape[0],1))],-1)   # listra desce na gola
    obs.append(espessar(grade('gola',tudo,UVt(tudo),mat=mt,cheio=True),.0015,0,0))
    N=normais(tudo); s_=1 if (N[nk-1,nw//2]@np.array([0,1,0]))>0 else -1; N=N*s_; J=nw-3; q1=2
    L=np.concatenate([tudo[2,3:J+1],tudo[3:-3,J],tudo[-3,3:J+1][::-1]]); Nl=np.concatenate([N[2,3:J+1],N[3:-3,J],N[-3,3:J+1][::-1]]); obs.append(pespunte(L+Nl*.0008,Nl,li))
    if tipo=='oxford':
        for a,b in ((6,1),(-7,-1)): obs.append(botao(tudo[a,nw-6]+N[a,nw-6]*.0004,N[a,nw-6],.0042,mb))
    base=base-np.array([0,0,.013])*(1-ss((gs-21)/159,0,.16))[:,None]+np.array([.009,.005,0])*(1-ss((gs-21)/159,0,.13))[:,None]; bt=np.concatenate([base,(base*[-1,1,1])[::-1][1:]],0); ft=np.concatenate([dobra_,(dobra_*[-1,1,1])[::-1][1:]],0); bt,ft=bt[7:-7],ft[7:-7]; Gp=np.stack([bt*(1-x)+ft*x for x in np.linspace(-.06,1,9)],1); obs.append(espessar(grade('pe',Gp,UVt(Gp),mat=mt,cheio=True),.0016,0,0))
    # costura da pala nas costas
    L=[];Nn=[]
    for x in np.linspace(-.135,.135,70):
        h=bs[0].ray_cast(Vector((x,.6,1.352-.10*x*x)),Vector((0,-1,0)))
        if h[0] is not None: n=h[1] if h[1].y>0 else -h[1]; L.append(np.array(h[0]+n*.0002)); Nn.append(np.array(n))
    obs.append(pespunte(np.array(L),np.array(Nn),li))
    # mangas e punho duplo dobrado com abotoadura
    nf=40; Lb=B.L1+B.L2; CP=Lb-.062; sv=np.r_[np.linspace(-.1175,-.004,15),np.linspace(.002,CP-.014,54),CP-np.array([.010,.0065,.004,.002,0,-.002])]
    def raio(ph,s): return np.interp(max(s,0)/Lb,[0,.12,.3,.5,.75,1],[.058,.056,.050,.045,.041,.037])
    sp=np.linspace(CP-.004,Lb+.006,14); Pp=np.array([B.anel(s,nf,lambda ph,s:.0350,.0032) for s in sp]); Pp=g1(Pp,2.2,1,True); c2=np.array([B.eixo(x)[0] for x in sp])[:,None]; dv=Pp-c2; dv/=np.linalg.norm(dv,axis=2,keepdims=True)
    Pm=np.array([B.anel(s,nf,raio,np.interp(max(s,0),[0,.06,.16],[.0068,.0060,.0045])) for s in sv]); Pm=g1(g1(Pm,1.4,1,True),1.2,0); cen=np.array([B.eixo(max(x,0))[0] for x in sv])[:,None]; Pm=cen+(Pm-cen)*(1-.045*ss(-sv,.045,.105))[:,None,None]
    # dobras do cotovelo, pregas que entram no punho e cabeca da manga costurada no tronco
    s2=sv[:,None]; ph=np.arange(nf)[None]*2*PI/nf; prg=lambda a:np.exp(2.2*(np.sin(a)-1))-.30; cot=np.exp(-((s2-B.L1)/.085)**2); fim=ss(sv,CP-.075,CP-.012)[:,None]
    dob=.0062*prg(s2*105+1.4*np.sin(ph+.4)-.8*ph*(ph<PI))*cot*(.25+.75*np.clip(np.sin(ph+.5),0,1))+.0028*np.sin(s2*64-2.1*ph)*np.exp(-((s2-.10)/.06)**2)+.0026*fim+.0024*np.sin(7*ph+s2*30)*fim+.0030*prg(s2*120+2*np.sin(ph-1.))*np.exp(-((s2-(CP-.055))/.035)**2)
    dv_=Pm-cen; Rm=np.linalg.norm(dv_,axis=2); Pm=cen+dv_*(1+dob/np.maximum(Rm,.01))[...,None]
    t_,th_,r_=T.inv(Pm); alvo=T.r(t_,th_)+folga(t_,th_); h=r_-alvo; XS=.152; alto=ss(Pm[...,2],1.300,1.365); w=ss(Pm[...,0],XS-.010,XS+.006); h2=(-.005)*(1-w)+np.where(h>0,.0010+h*(.12+.88*ss(Pm[...,0],XS,XS+.050)),.0010)*w
    dh=(h2-h)*alto*(s2<.05); c0=np.array([0,T.Y0,T.ZC]); dd=Pm-c0; dd=np.where((t_<=0)[...,None],dd*[1,1,0],dd); dd/=np.linalg.norm(dd,axis=2,keepdims=True); Pm=Pm+dd*dh[...,None]
    boca=Pp[0]-dv[0]*.0022; wb=ss(sv,CP-.0065,CP-.0005)[:,None,None]; Pm=Pm*(1-wb)+(boca[None]+(cen-c2[0]))*wb
    # a boca da manga entra por baixo do tronco em toda a volta, sem fresta nas costas
    def deita(dx,alt):
        Q=Pm[:1]+[-dx,0,0]; t_,th_,r_=T.inv(Q); h_=r_-(T.r(t_,th_)+folga(t_,th_)); d_=Q-c0; d_=np.where((t_<=0)[...,None],d_*[1,1,0],d_); d_/=np.linalg.norm(d_,axis=2,keepdims=True); return Q+d_*np.where(h_>alt,alt-h_,0)[...,None]
    Pm=np.concatenate([deita(.030,-.007),deita(.022,-.0012),deita(.011,.0012),Pm],0); sv=np.r_[sv[0]-.030,sv[0]-.022,sv[0]-.011,sv]
    Pd=np.concatenate([(Pp+dv*.0030),(Pp[-1:]+dv[-1:]*.0024+(c2[-1]-c2[-2])*.12),(Pp[-1:]+dv[-1:]*.0006+(c2[-1]-c2[-2])*.12),(Pp[-1:]-dv[-1:]*.0002)],0)
    for lado in (1,-1):
        o=grade('manga',Pm*[lado,1,1],fechar=True,mat=mt,vira=lado<0,cheio=True)
        caimento(o,lambda q:np.repeat(np.maximum(1-ss(sv,.0,.06),ss(sv,CP-.012,CP-.002)),nf),sobra=.045,dobra=.8,massa=.15,recuo=.002,semente=5+lado,suaviza=2.6); vida(o,.0007,26,lado,lambda q:np.repeat(np.maximum(1-ss(sv,.0,.06),ss(sv,CP-.012,CP-.002)),nf)); fechar_ponta(o,nf); obs.append(espessar(o,.0009))
        obs.append(espessar(grade('punho',Pp*[lado,1,1],fechar=True,mat=mt,vira=lado<0,cheio=True),.0012))
        if punho=='simples':
            Ps=np.concatenate([Pp[:1]+dv[:1]*.0002,Pp+dv*.0016,Pp[-1:]+dv[-1:]*.0010+(c2[-1]-c2[-2])*.12,Pp[-1:]-dv[-1:]*.0002],0); obs.append(grade('punho',Ps*[lado,1,1],fechar=True,mat=mt,vira=lado<0,cheio=True))
            for k in (2,13): L=np.concatenate([Ps[k],Ps[k][:1]]); Nl=np.concatenate([dv[k],dv[k][:1]]); obs.append(pespunte(L*[lado,1,1],Nl*[lado,1,1],li))
            j=nf*3//4+3; obs.append(botao((Ps[8,j]+dv[7,j]*.0002)*[lado,1,1],dv[7,j]*[lado,1,1],.0053,mb)); L=Ps[1:-2,j+5]; obs.append(pespunte(L*[lado,1,1],np.tile(dv[7,j+5]*[lado,1,1],(len(L),1)),li)); continue
        obs.append(grade('punho',Pd*[lado,1,1],fechar=True,mat=mt,vira=lado<0,cheio=True))
        j=nf*3//4+3; p=(Pd[8,j]+dv[8,j]*.0012)*[lado,1,1]; n=dv[8,j]*[lado,1,1]; bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=.0062,depth=.0032); a_=bpy.context.object; m=a_.modifiers.new('b','BEVEL'); m.width=.0009; m.segments=2; aplicar(a_); a_.data.materials.append(me_); a_.matrix_world=__import__('mathutils').Matrix.LocRotScale(Vector(p),Vector(n).to_track_quat('Z','Y'),(1,1,1)); ativo(a_); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.shade_smooth_by_angle(angle=.6); obs.append(a_)
    return obs
