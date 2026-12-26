from molde import *
def paleto(T,B,mt,mb):
    obs=[]; ZB=1.055
    # contorno do pescoco do paleto
    def anelp(ps): return np.stack([.081*np.sin(ps),-.018-np.where(np.cos(ps)<0,.090,.082)*np.cos(ps),1.447-.014*np.cos(ps)],-1)
    def folga(t,th):
        z=T.ZC+np.minimum(t,0); lado=np.abs(np.sin(th))
        f=.0142+.0045*np.exp(-((z-1.06)/.07)**2)+.004*ss(z,1.14,1.26)*(1-lado)+.006*(1-ss(z,.80,.98))+.003*np.exp(-((z-.90)/.07)**2)
        return f-.002*ss(t,.02,.12)*lado-.0030*ss(lado,.80,.98)*ss(z+np.maximum(t,0),1.14,1.28)        # ombreira
    frente_,cima=casca(T,folga); anelp=apoiar(anelp,cima,.004,1.494)
    ps0=math.radians(68); tt,tht,rt=T.inv(anelp(np.array(ps0)))
    ROLO=float(tt)
    zN=float(anelp(np.array(ps0))[2]); xN=float(anelp(np.array(ps0))[0])
    def xborda(z):
        s=np.clip((ZB-.01-z)/.285,0,1); up=np.clip((z-ZB)/(zN-ZB),0,1)
        return -.014+.012*s+.050*s**3.4+(.014+xN)*(.88*up+.12*up**2)
    tfine=np.linspace(-.54,ROLO,240)
    th_b=[]
    for t in tfine:
        lo,hi=-.6,1.45
        for _ in range(26):
            th=(lo+hi)/2; q=T.p(t,th,.013); 
            if q[0]<float(xborda(min(q[2],zN)))+.004*float(ss(q[2],ZB+.02,ZB+.06)): lo=th
            else: hi=th
        th_b.append(th)
    th_b=np.array(th_b); tb=lambda t:np.interp(t,tfine,g1(th_b,2.0,0))
    nu,nv=98,150
    def frente(t,u,extra=0.):                       # u 0 borda ... 1 costura das costas
        th=tb(t)+u*(PI-tb(t)); return T.p(t,th,folga(t,th)+extra),th
    u=np.linspace(0,1,nu)**1.0; v=np.linspace(0,1,nv)
    # topo de cada coluna: segue o anel do pescoco
    ps=ps0+(PI-ps0)*u; AN=anelp(ps); ta,tha,ra=T.inv(AN)
    hem=-.535+.010*np.exp(-(u*PI*.12/.012)**1.1)+.004*(1-np.cos(u*PI))
    metades=[]
    for lado in (1,-1):
        P=np.zeros((nv,nu,3)); 
        for j in range(nu):
            t=hem[j]+(ta[j]-hem[j])*v; th0=tb(np.minimum(t,ROLO))+u[j]*(PI-tb(np.minimum(t,ROLO))); k=ss(v,.86,1.0); th=th0*(1-k)+tha[j]*k
            r=T.r(t,th)+folga(t,th)+(.0026 if lado>0 else 0)*np.exp(-(u[j]*PI*.12/.03)**2); r=r*(1-ss(v,.90,1))+ra[j]*ss(v,.90,1)
            e=np.where(t>0,t/RC,0); z=np.where(t>0,T.ZC,T.ZC+t)
            P[:,j]=np.stack([np.sin(th)*np.cos(e)*r,T.Y0-np.cos(th)*np.cos(e)*r,z+np.sin(e)*r],-1)
        # caimento: tensao suave no botao e ondas da saia
        z=P[...,2]; x=P[...,0]; fr=P[...,1]<T.Y0
        onda=.0016*np.sin((x*34+(z-ZB)*58))*np.exp(-((z-ZB)/.05)**2)*np.exp(-(x/.09)**2)*fr
        P[...,1]-=onda; saia=ss(.95-z,0,.17); ang=np.arctan2(P[...,0],-(P[...,1]-T.Y0)); P[...,0]+=np.sin(ang)*.0018*saia*np.sin(ang*5+.6); P[...,1]-=np.cos(ang)*.0018*saia*np.sin(ang*5+.6)
        q=1 if lado>0 else .8
        P=vincos(T,P,[(.012,1.066,.105,1.135,.0030*q,.011),(.015,1.052,.120,1.062,.0026,.011),(.014,1.040,.110,.985,.0028*q,.012),(.143,1.300,.128,1.150,.0036,.012)])
        P=vincos(T,P,[(.015,1.118,.120,1.085,.0026,.013),(.020,1.075,.125,1.068,.0030*q,.013),(.018,1.035,.115,1.045,.0022,.012),(.130,1.320,.098,1.150,.0042,.015),(.105,1.300,.070,1.200,.0020,.014)],False)
        if lado<0: P[...,0]*=-1
        metades.append(P)
    P=np.concatenate([metades[0],metades[1][:,::-1][:,1:]],1); cb=np.abs(np.arange(P.shape[1])-(nu-1)); P[...,1]-=.0016*np.exp(-(cb/1.3)**2)
    o=grade('tronco',P,mat=mt); bpy.context.view_layer.update()
    caimento(o,lambda q:np.maximum.reduce([ss(q[:,2],1.27,1.36),(q[:,1]<-.03)*ss(q[:,2],1.03,1.09)*(1-ss(np.abs(q[:,0]),.085,.125)),(q[:,1]<-.03)*(1-ss(np.abs(q[:,0]),.018,.045))*ss(q[:,2],.80,.93)]),sobra=.034,dobra=2.6,massa=.35,semente=2,suaviza=2.4); vida(o,.0006,16,2)
    obs.append(espessar(o,.0026))
    from mathutils.bvhtree import BVHTree as BV
    dg=bpy.context.evaluated_depsgraph_get(); bms=[BV.FromObject(o,dg) for o in obs]
    def proj(x,z,off):                             # projeta pela frente na superficie do paleto
        h=bms[0].ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))
        if h[0] is None: return None
        n=h[1]; n=n if n.y<0 else -n; return np.array(h[0]+n*off)
    def remendo(pts,off,mat,e=.0016,sub=1):        # pts[n,m,2] em (x,z) de frente
        n,m=pts.shape[:2]; P=np.array([[proj(*pts[i,j],off if np.isscalar(off) else off[i,j]) for j in range(m)] for i in range(n)]); return P
    # lapelas e gola: curvas continuas sobre uma casca lisa do peito
    zg=1.385; np_,nq=64,24
    zz=np.linspace(ZB+.004,zN,80); RL=np.array([frente_(float(xborda(z))+.001,z,.0065+.004*float(ss((z-ZB)/(zN-ZB),0,.4))) for z in zz]); RL=g1(RL,2.5,0); RL[:,0]=[float(xborda(z))+.001 for z in zz]; RL[:,2]=zz
    rolo=lambda z:np.array([np.interp(z,zz,RL[:,i]) for i in range(3)])
    ZT=lambda q:zg+.008-.020*q
    P=np.zeros((np_,nq,3))
    for i in range(np_):
        p=i/(np_-1); w=.086*(1-(1-p)**1.7)*(1+.07*math.sin(PI*p))
        for j in range(nq):
            q=j/(nq-1); z=ZB+.004+p*(ZT(q)-ZB-.004); r=rolo(z); x=r[0]+q*w
            s_=frente_(x,z,.0036); d=q*w; k=math.exp(-(d/.016)**2); y=s_[1]*(1-k)+min(r[1],s_[1])*k-.0035*float(ss(d,0,.008))*k; P[i,j]=(x,y,z)
    P[...,1]=g1(g1(P[...,1],1.5,0),.9,1)
    P0=P.copy(); uvl=np.stack([np.tile(np.linspace(0,.085,nq),(np_,1)),np.tile(np.linspace(0,.33,np_)[:,None],(1,nq))],-1)
    for lado in (1,-1):
        Pn=P*[lado,1,1]; Pn[...,1]-=.0022*(lado>0)*np.exp(-((Pn[...,2]-ZB)/.03)**2); obs.append(espessar(grade('lapela',Pn,uvl,mat=mt,vira=lado<0),.0024,1,1))
    deg=math.radians; an=lambda g:anelp(np.array(deg(g))); rad=lambda g:np.array([math.sin(deg(g)),-math.cos(deg(g)),0])
    def ombro(g,comp,off,alto=.019):
        topo=an(g)+[0,0,alto]; c=None
        if g>=118:
            r=Vector(rad(g)); o_=Vector((an(g)[0]*0,-.018,topo[2]-comp*.92)); h=bms[0].ray_cast(o_+r*.35,-r); return np.array(h[0]+r*(off+.001))
        for l in np.linspace(.075,.004,280):
            p=an(g)+rad(g)*l; c=pousa(p[0],p[1],off)
            if c is not None and np.linalg.norm(c-topo)<=comp: return c
        return an(g)+rad(g)*.01
    def pousa(x,y,off):
        h=bms[0].ray_cast(Vector((x if abs(x)>1e-3 else 1e-3,y,2)),Vector((0,0,-1))); return np.array(h[0])+np.array([0,0,off]) if h[0] is not None else None
    F=[rolo(zg-.004)+[0,-.001,0],rolo(1.405)+[0,-.001,0],rolo(1.425)+[0,-.001,.002],an(74)+rad(74)*.0045+[0,0,.007],an(92)+rad(92)*.0045+[0,0,.009],an(118)+rad(118)*.002+[0,0,.015],an(150)+[0,0,.022],an(180)+[0,0,.024]]
    xt=float(xborda(zg))+.047; lg=lambda g,w,h:assenta(T,an(g)+rad(g)*w+[0,0,.012-h],folga,.0048,1,bms[0]); G_=[frente_(xt,zg-.004,.0062),frente_(xt+.012,zg+.032,.0055),lg(80,.036,.022),lg(100,.035,.026),lg(122,.032,.037),lg(150,.022,.049),lg(180,.018,.052)]
    nk,nw=80,18; fo,cai=curva(F,nk),curva(G_,nk); fo=g1(fo,2,0); cai=g1(cai,2,0); fo[-1,0]=cai[-1,0]=0
    w=ss(np.arange(nk),2,9)[:,None]; cai=cai*(1-w)+assenta(T,cai,folga,.0040,1,bms[0])*w; cai=g1(cai,1.6,0); cai=cai*(1-w)+assenta(T,cai,folga,.0020,1,bms[0])*w; cai=g1(cai,.8,0); cai[-1,0]=0
    C=np.zeros((nk,nw,3))
    for k in range(nk):
        a_=fo[k]; b_=cai[k]; r=np.array([a_[0],a_[1]+.02,0]); r/=np.linalg.norm(r)+1e-9; f=float(ss(k/nk,.10,.42)); nn=np.array([0,-1,.15])*(1-f)+(r*.75+np.array([0,0,.65]))*f; nn/=np.linalg.norm(nn)
        for j in range(nw):
            q=j/(nw-1); C[k,j]=a_*(1-q)+b_*q+nn*(.0058+.0004*f)*math.sin(PI*q**.75)
    # apoio: nunca abaixo da casca
    C[8:,5:]=assenta(T,C[8:,5:],folga,.0034,bv=bms[0]); C=np.stack([g1(g1(C[...,i],1.0,0),.8,1) for i in range(3)],-1); C[-1,:,0]=0
    C=np.concatenate([C,(C*[-1,1,1])[::-1][1:]],0); n2=len(C)
    obs.append(espessar(grade('gola',C,np.stack([np.tile(np.linspace(0,.05,nw),(n2,1)),np.tile(np.linspace(0,.5,n2)[:,None],(1,nw))],-1),mat=mt),.0026,1,0))
    ft=np.concatenate([fo,(fo*[-1,1,1])[::-1][1:]],0); cc=np.array([0,-.018,0]); pe=(ft-cc)*[.955,.955,1]+cc-np.array([0,0,.034])
    Pi=np.stack([ft*(1-q)+pe*q for q in np.linspace(0,1,7)],1)[22:-22]; obs.append(espessar(grade('pe',Pi,mat=mt),.002,1,0))
    # bolsos
    def radial(lado,t,th,off):
        z=T.ZC+t; d=Vector((lado*math.sin(th),-math.cos(th),0)); h=bms[0].ray_cast(Vector((0,T.Y0,z))+d*.6,-d); return np.array(h[0]+d*off)
    for lado in (1,-1):
        n,m=14,34; A=np.zeros((n,m,2))
        P=np.zeros((n,m,3))
        for i in range(n):
            for j in range(m):
                q=j/(m-1); p=i/(n-1); th=math.radians(34)+q*math.radians(58); t=(.945-T.ZC)-.012*(-q+.5)*-1-p*.050; ed=min(q,1-q)*(.150); h=.0035-.0012*(1-ss(ed,0,.008))*1
                uu=(th-float(tb(t)))/(PI-float(tb(t))); th2=th; P[i,j]=radial(lado,t,th2,h-.001+.0006*p)
        obs.append(espessar(grade('aba',P,mat=mt,vira=lado>0),.0022,1,0))
    n,m=8,26; P=np.zeros((n,m,3))
    for i in range(n):
        for j in range(m):
            q=j/(m-1);p=i/(n-1); P[i,j]=proj(.082+q*.092,1.232+.012*q+p*.022,.0022)
    obs.append(espessar(grade('lenco',P,mat=mt),.0018,1,0))
    # mangas
    ns,nf=68,48; CMP=B.L1+B.L2-.012; sv=np.r_[np.linspace(-.1175,-.004,18),np.linspace(.002,CMP,ns-18)]
    def raio(ph,s):
        k=max(s,0)/CMP; base=np.interp(k,[0,.12,.3,.5,.75,1],[.064,.063,.059,.0535,.048,.0430]); return base*(1+.10*math.sin(ph)**2*(1 if k>.4 else .3))
    Pm=np.array([B.anel(s,nf,raio,np.interp(max(s,0)/CMP,[0,.2,.5,1],[.0125,.0110,.010,.0095])) for s in sv]); Pm=g1(g1(Pm,1.6,1,True),1.4,0)
    s2=sv[:,None]; ph=np.arange(nf)[None]*2*PI/nf; cot=np.exp(-((s2-B.L1)/.075)**2)
    prg=lambda a:np.exp(2.2*(np.sin(a)-1))-.30; dob=.0068*prg(s2*98+1.5*np.sin(ph+.4)-.8*ph*(ph<PI))*cot*(.20+.80*np.clip(np.sin(ph+.5),0,1)**1.3)+.0030*np.sin(s2*60-2.1*ph)*np.exp(-((s2-.10)/.06)**2)
    cen=np.array([B.eixo(max(q,0))[0] for q in sv])[:,None]; dv=(Pm-cen); Pm=cen+dv*(1+dob/np.maximum(np.linalg.norm(dv,axis=2),.01))[...,None]
    # cabeca da manga: cruza a ombreira num corte limpo, com leve ressalto depois da costura
    t_,th_,r_=T.inv(Pm); alvo=T.r(t_,th_)+folga(t_,th_); h=r_-alvo; XS=.157; alto=ss(Pm[...,2],1.325,1.375); w=ss(Pm[...,0],XS-.010,XS+.007)
    h2=(-.006)*(1-w)+np.maximum(h,.0016*np.exp(-((Pm[...,0]-XS)/.02)**2))*w; dh=(h2-h)*alto*(s2<.05); c0=np.array([0,T.Y0,T.ZC]); dd=Pm-c0; dd=np.where((t_<=0)[...,None],dd*[1,1,0],dd); dd/=np.linalg.norm(dd,axis=2,keepdims=True); Pm=Pm+dd*dh[...,None]
    lin=bpy.data.materials.get('linhala') or material('linhala',(.006,.010,.026),.9)
    M=[]
    for lado in (1,-1):
        P=Pm.copy(); P[...,0]*=lado; o=grade('manga',P,fechar=True,mat=mt,vira=lado<0,cheio=True)
        caimento(o,lambda q:np.repeat(1-ss(sv,.02,.10),nf),sobra=.050,dobra=1.4,massa=.3,ruido=.002,semente=3+lado,suaviza=2.0); vida(o,.0008,20,lado,lambda q:np.repeat(1-ss(sv,.02,.10),nf)); M.append(o)
        V=np.array([list(v.co) for v in o.data.vertices]).reshape(-1,nf,3); cv=V.mean(1); j=nf-11
        for a in range(4):
            s0=CMP-.030-.0135*a; p=np.array([np.interp(s0,sv,V[:,j,i]) for i in range(3)]); n=p-np.array([np.interp(s0,sv,cv[:,i]) for i in range(3)]); n/=np.linalg.norm(n); obs.append(botao(p+n*.0002,n,.0074,mb))
        L=V[ns//4:,nf-8]; Nv=L-cv[ns//4:]; Nv/=np.linalg.norm(Nv,axis=1,keepdims=True); obs.append(pespunte(L,Nv,lin,passo=.0040,comp=.0041,larg=.0007,alt=.0004)); fechar_ponta(o,nf); obs.append(espessar(o,.0022))
    # costuras: pence, lateral, meio das costas, ponto picado da lapela, casas
    def desenha(pts,larg=.0005,passo=.0040,comp=.0041):
        L=[];Nn=[]
        for x,y,z in pts:
            d=Vector((x,y-T.Y0,0)).normalized(); h_=bms[0].ray_cast(Vector((0,T.Y0,z))+d*.6,-d)
            if h_[0] is not None: L.append(np.array(h_[0]+d*.0002)); Nn.append(np.array(d))
        obs.append(pespunte(np.array(L),np.array(Nn),lin,passo=passo,comp=comp,larg=larg,alt=.0003))
    for l in (1,-1):
        desenha([(l*math.sin(a),-math.cos(a)+T.Y0,z) for z,a in zip(np.linspace(.955,1.185,50),np.radians(np.linspace(47,41,50)))])
        desenha([(l*math.sin(a),-math.cos(a)+T.Y0,z) for z,a in zip(np.linspace(.80,1.225,80),np.radians(np.interp(np.linspace(.80,1.225,80),[.8,1.05,1.225],[122,126,118])))])
        Pk=P0*[l,1,1]; Lp=np.concatenate([Pk[3:-3,nq-3],Pk[-3,2:nq-3][::-1]])+[0,-.0004,0]; obs.append(pespunte(Lp,np.tile([0,-1.,0],(len(Lp),1)),lin,passo=.0062,comp=.0016,larg=.0005,alt=.0004))
    desenha([(0.0001,1,z) for z in np.linspace(.80,1.40,110)])
    cs=np.array([P0[-7,a] for a in range(nq-9,nq-4)])*[-1,1,1]+[0,-.0006,0]; obs.append(pespunte(curva(cs,24),np.tile([0,-1.,0],(24,1)),lin,passo=.0008,comp=.0009,larg=.0022,alt=.0005))
    # botoes
    for z in (ZB,ZB-.108):
        x=.0 if z==ZB else .004; p=proj(x+.004,z,0); q=proj(x+.004,z+.004,0); obs.append(botao(p,(0,-1,.05),.0105,mb))
    return obs,M,Pm,sv
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=S+'/corpo.blend'); corpo=bpy.data.objects['corpo']
    mt=material('la',(.016,.026,.066),.78,.25,.25); mb=material('chifre',(.02,.015,.012),.35); material('furo',(.002,.002,.002),.9)
    T=Tronco(); B=Braco(corpo); obs,M,_,_=paleto(T,B,mt,mb)
    render('paleto',[(0,(0,0,1.12),.86),(35,(0,0,1.12),.86),(90,(0,0,1.12),.86),(180,(0,0,1.12),.86),(10,(0.02,-.05,1.36),.36)],res=(480,620),amostras=14)
