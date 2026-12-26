from molde import *
def colete(T,vis,mt,mb,fo):
    """colete de 5 botoes: cada metade e uma tira que sobe pela frente, passa no ombro e desce pelas costas. vis = BVH do que ja esta vestido"""
    lin=bpy.data.materials.get('linhala') or material('linhala',(.006,.010,.026),.9); obs=[]; folga=lambda t,th:np.full(np.shape(t),.0074)
    pt=lambda z,g,off=.008:T.p(z-T.ZC,math.radians(g),off)
    _,cima=casca(T,lambda t,th:np.full(np.broadcast(t,th).shape,.0074)); alto=lambda x,y:cima(x,y)
    VZ=1.222; N=alto(.096,-.012); A=alto(.138,-.012); nv,nu=150,40; M=[]
    def linha(s,pts): return np.stack([np.interp(s,[p[0] for p in pts],[p[1][i] for p in pts]) for i in range(3)],1)
    s=np.linspace(0,4,nv); q=np.linspace(0,1,nu)
    for lado in (1,-1):
        xi=-.013 if lado>0 else .004
        e=lambda z:np.array([xi,pt(z,0)[1],z])
        di=linha(s,[(0,e(.955)),(.98,e(VZ-.004)),(1.06,e(VZ+.006)+[.004,0,0]),(1.4,np.array([.040,-.105,1.310])),(1.7,np.array([.071,-.09,1.380])),(2,N),(2.2,alto(.082,.036)),(2.5,np.array([0,.045,1.440])),(3,pt(1.22,180)),(4,pt(.972,180))])
        do=linha(s,[(0,pt(.985,92)),(1,pt(1.195,92)),(1.18,pt(1.225,74)),(1.45,pt(1.292,56)),(1.75,alto(.137,-.060)),(2,A),(2.25,alto(.139,.036)),(2.55,pt(1.300,128)),(2.85,pt(1.222,108)),(3,pt(1.195,92)),(4,pt(.985,92))])
        k=ss(s,1.02,1.2)*(1-ss(s,2.35,2.5)); di2=g1(di,2.2,0); di=di*(1-k[:,None])+di2*k[:,None]; do2=g1(do,2.6,0); k=ss(s,.9,1.05)*(1-ss(s,2.95,3.1)); do=do*(1-k[:,None])+do2*k[:,None]
        P=di[:,None]*(1-q)[None,:,None]+do[:,None]*q[None,:,None]
        fr=(s<1)[:,None]; P[...,2]+=np.where(fr,(-.052*np.exp(-((q-.30)/.20)**2)+.010*np.exp(-(q/.10)**2))[None]*((1-s)[:,None])**2.2,0)
        P=assenta(T,P,folga,0,1); rad_=lambda X:T.inv(X)[2]; bei=np.maximum(np.maximum(1-ss(q,.05,.25),ss(q,.55,.85))[None]*np.ones((nv,1)),ss(s,1.5,1.8)[:,None]*(1-ss(s,2.9,3.1))[:,None]); D=np.maximum((rad_(assenta(T,P,folga,.0042 if lado>0 else .0030,1,T.bv_camisa))-rad_(P))*bei,(rad_(assenta(T,P,folga,.0040,1,vis))-rad_(P))*(P[...,2]<1.03)); D=np.clip(D,0,.02); D=np.maximum(D,g1(g1(D,3,0),3,1)); D=g1(g1(D,2,0),2,1)
        c=np.array([0,T.Y0,T.ZC]); d=P-c; d=np.where((P[...,2]<=T.ZC)[...,None],d*[1,1,0],d); d/=np.linalg.norm(d,axis=2,keepdims=True); P=P+d*D[...,None]; P=np.stack([g1(g1(P[...,i],1.1,0),.8,1) for i in range(3)],-1)
        P=vincos(T,P,[(.012,1.075,.100,1.115,.0016,.010),(.012,1.028,.105,1.045,.0014,.010)]); P=vincos(T,P,[(.012,1.08,.115,1.095,.0016,.012),(.105,1.27,.070,1.18,.0016,.013)],False)
        P2=assenta(T,P,folga,.0050 if lado>0 else .0042,0,T.bv_camisa); P=P*(1-bei)[...,None]+P2*bei[...,None]; P[s>2.45,0,0]=-.0012
        o=grade('colete',P*[lado,1,1],mat=mt,vira=lado<0,cheio=True); o.data.materials.append(fo); n0=int(np.searchsorted(s,2.02))
        for p in o.data.polygons: p.material_index=1 if p.vertices[0]//nu>=n0 else 0
        vida(o,.0004,20,lado); obs.append(espessar(o,.0020)); M.append(P*[lado,1,1])
    Nn=[normais(m) for m in M]
    for m,n in zip(M,Nn):
        n*=1 if (n*(m-[0,T.Y0,1.2]))[20:60,5:40].sum()>0 else -1; i1=int(np.searchsorted(s,2)); L=np.concatenate([m[2:i1,2],]); obs.append(pespunte(L,n[2:i1,2],lin,passo=.0052,comp=.0018,larg=.0005,alt=.0004)); obs.append(pespunte(m[int(np.searchsorted(s,1.02)):i1,nu-3],n[int(np.searchsorted(s,1.02)):i1,nu-3],lin,passo=.0052,comp=.0018,larg=.0005,alt=.0004))
        # pence e bolso embutido
        jf=int(nu*.50); obs.append(pespunte(m[6:36,jf],n[6:36,jf],lin,passo=.0040,comp=.0041,larg=.0006,alt=.0003))
        ib=int(np.searchsorted(s,.30)); a,b=int(nu*.34),int(nu*.76); w=np.linspace(0,1,5)[:,None,None]; g0,g1_=m[ib,a:b],m[ib,a:b]+[0,0,.013]; W=g0[None]*(1-w)+g1_[None]*w+n[ib,a:b][None]*.0018; W[...,2]+=np.linspace(0,.010,b-a)[None]; obs.append(espessar(grade('lenco',W,mat=mt,cheio=True),.0014,0,1))
    m=M[0]; n=Nn[0]; j=int(np.argmin(abs(m[20,:,0])))
    for z in np.linspace(VZ-.018,1.000,5):
        kk=int(nv/4)-1; p=np.array([0,np.interp(z,m[:kk,j,2],m[:kk,j,1]),z]); obs.append(botao(p+[0,-.0003,0],(0,-1,.04),.0078,mb))
    return obs
