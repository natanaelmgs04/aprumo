from molde import *
def calca(corpo,mt,mb):
    bm=bmesh.new(); bm.from_mesh(corpo.data); bv=BVHTree.FromBMesh(bm); bm.free(); nf=60; ZW=1.005; ph=np.arange(nf)*2*PI/nf
    def corta(z,cx,cy):                                  # raio da pele em volta da perna
        r=np.zeros(nf)
        for j,a in enumerate(ph):
            d=Vector((math.cos(a),math.sin(a),0)); h=bv.ray_cast(Vector((cx,cy,z)),d,.25); r[j]=h[3] if h[0] is not None else .0
        return r
    def centro(z):
        P=[]; 
        for x in np.linspace(.02,.20,37):
            h=bv.ray_cast(Vector((x,-.4,z)),Vector((0,1,0))); g=bv.ray_cast(Vector((x,.4,z)),Vector((0,-1,0)))
            if h[0] is not None and g[0] is not None: P.append((x,h[0].y,g[0].y))
        P=np.array(P); return (P[:,0].min()+P[:,0].max())/2,(P[:,1].min()+P[:,2].max())/2
    TR=Tronco(); q=np.linspace(-.52,-.26,60)[:,None]; a_=np.linspace(-PI,PI,181)[None]; Pt=TR.p(q,a_,.0110); mm_=181; bt=BVHTree.FromPolygons([Vector(p) for p in Pt.reshape(-1,3)],[(i*mm_+j,i*mm_+j+1,(i+1)*mm_+j+1,(i+1)*mm_+j) for i in range(59) for j in range(180)])
    ZC=.775; zs=np.r_[np.linspace(.040,.20,30),np.linspace(.212,ZW,72)]; cx0,cy0=centro(ZC-.03); R_=[]; C_=[]
    cxk,cyk=centro(.47); cxa,cya=centro(.12)
    for z in zs:
        cx=np.interp(z,[.05,.12,.47,ZC-.03,.9,ZW],[cxa,cxa,cxk,cx0,.080,.075]); cy=np.interp(z,[.05,.12,.47,ZC-.03,.9,ZW],[cya-.006,cya-.004,cyk,cy0,-.02,-.03]); C_.append((cx,cy)); R_.append(corta(max(z,.10),cx,cy))
    C_=g1(np.array(C_),4,0); R_=np.array(R_); P=np.zeros((len(zs),nf,3))
    for i,z in enumerate(zs):
        cx,cy=C_[i]; sk=corta(max(z,.10),cx,cy); sk=sk+np.interp(z,[0,ZC,ZW],[.007,.008,.0085]); wt=float(ss(z,ZC+.005,ZC+.07))
        if wt>0:
            tr=np.array([(h[3] if (h:=bt.ray_cast(Vector((cx,cy,z)),Vector((math.cos(a),math.sin(a),1e-4)),.4))[0] is not None else 0) for a in ph]); sk=np.where(tr>0,np.maximum(sk,sk*(1-wt)+tr*wt),sk)
        lim=.0008-.0148*float(ss(z,ZC-.005,ZC+.03))
        if z>ZC-.02: sk=np.where((np.cos(ph)<0)&(cx+np.cos(ph)*sk<lim),(cx-lim)/np.maximum(-np.cos(ph),1e-3),sk)
        perna=1-float(ss(z,ZC-.10,ZC+.03))
        a=np.interp(z,[0,.10,.30,.47,.62,ZC],[.053,.053,.056,.061,.071,.079]); b=np.interp(z,[0,.10,.30,.47,.62,ZC],[.083,.082,.082,.084,.091,.097])
        alvo=(np.abs(np.cos(ph)/a)**1.75+np.abs(np.sin(ph)/b)**1.75)**(-1/1.75)
        r=np.maximum(sk,alvo*perna)
        # vinco: ponta na frente e atras
        vin=np.exp(-(((ph-1.5*PI+PI)%(2*PI)-PI)/.12)**2)*ss(z,.98,.80)+.8*np.exp(-(((ph-.5*PI+PI)%(2*PI)-PI)/.16)**2)*(1-ss(z,.62,.80)); r=r+.0060*vin
        # quebra sobre o sapato, joelho e cavalo
        br=np.exp(-((z-.115)/.045)**2); fz=np.clip(-np.sin(ph),0,1); zq=.150+.018*np.cos(ph)*fz; r=r+(.0066*np.exp(-((z-zq)/.021)**2)-.0055*np.exp(-((z-zq+.036)/.016)**2))*(.12+.88*fz**1.2)+.0028*np.sin(z*62+2*ph)*np.exp(-((z-.47)/.09)**2)
        r=r+.0032*np.sin((z*70)-3.2*np.cos(ph))*np.exp(-((z-ZC+.015)/.06)**2)*(np.sin(ph)<.3)
        x=cx+np.cos(ph)*r; y=cy+np.sin(ph)*r
        k=float(ss(z,ZC-.05,ZC+.02)); x=np.where(x<lim,x*(1-k)+lim*k,x)
        P[i]=np.stack([x,y,np.full(nf,z)+((.053*np.clip(-np.sin(ph),0,1)**1.8-.006*np.clip(np.sin(ph),0,1))*(1-ss(z,.04,.24)))],-1)
    P[...,:2]=g1(g1(P[...,:2],1.2,0),.8,1,True); 
    obs=[]
    for l in (1,-1):
        o=grade('perna',P*[l,1,1],fechar=True,mat=mt,vira=l>0,cheio=True)
        caimento(o,lambda q:ss(q[:,2],ZC-.05,ZC+.04),sobra=.022,quadros=32,dobra=2.2,massa=.35,ruido=.0018,semente=8+l,suaviza=2.0); vida(o,.0007,17,l); obs.append(espessar(o,.0018))
    # cos: contorno externo
    w=P[-1]; ext=w[(w[:,0]>.002)]; a=np.arctan2(ext[:,0],-(ext[:,1]+.03)); ext=ext[np.argsort(a)]; ext=np.vstack([[0,ext[0,1],0],ext,[0,ext[-1,1],0]]); lo=np.vstack([ext,(ext*[-1,1,1])[::-1][1:-1]]); lo=g1(lo,1.0,0,True); c=np.array([0,-.03,0])
    W=np.array([(lo-c)*[k,k,0]+c+[0,0,z] for z,k in ((ZW-.034,1.018),(ZW-.02,1.017),(ZW-.004,1.012),(ZW+.002,1.006))]); obs.append(espessar(grade('cos',W,fechar=True,mat=mt),.0022,1)); yb=W[1][:,1].min(); obs.append(botao((0,yb-.0005,ZW-.018),(0,-1,0),.0085,mb))
    # passadores do cinto e bolso faca, para a calca sem paletó
    lin=bpy.data.materials.get('linhala') or material('linhala',(.006,.010,.026),.9); wm=W[1]; an_=np.arctan2(wm[:,0],-(wm[:,1]+.03))
    for g in (24,-24,78,-78,136,-136,180):
        d=np.array([math.sin(math.radians(g)),-math.cos(math.radians(g)),0]); t_=np.array([-d[1],d[0],0]); i=np.argmin(np.abs((an_-math.radians(g)+PI)%(2*PI)-PI)); r_=[float((W[k][i]-c)@d) for k in range(4)]
        G=np.array([[c*[1,1,0]+d*r+t_*x+[0,0,z] for x in np.linspace(-.0045,.0045,4)] for r,z in ((r_[0]+.0006,ZW-.043),(r_[0]+.0034,ZW-.039),(r_[1]+.0046,ZW-.026),(r_[1]+.0046,ZW-.012),(r_[2]+.0036,ZW-.002),(r_[3]+.0008,ZW+.0035))]); obs.append(espessar(grade('passador',G,mat=mt,cheio=True),.0011,0,0))
    dg=bpy.context.evaluated_depsgraph_get(); pv=[BVHTree.FromObject(o,dg) for o in obs[:2]]
    for l,b_ in zip((1,-1),pv):
        L=[];Nn=[]
        for z,g in zip(np.linspace(.968,.815,46),np.radians(np.linspace(62,86,46))):
            d=Vector((l*math.sin(g),-math.cos(g),0)); h=b_.ray_cast(Vector((0,-.03,z))+d*.5,-d)
            if h[0] is not None: L.append(np.array(h[0]+d*.0004)); Nn.append(np.array(d))
        if len(L)>5: obs.append(pespunte(np.array(L),np.array(Nn),lin,passo=.0040,comp=.0041,larg=.0010,alt=.0004))
    # braguilha
    F=[]
    for z in np.linspace(.83,ZW-.034,16):
        i=np.argmin(abs(zs-z)); g=P[i]; g=g[g[:,1]<C_[i][1]]; g=g[np.argsort(g[:,0])]; F.append([(x,np.interp(x,g[:,0],g[:,1])-.0017,z) for x in np.linspace(.001,.034*min(1,((z-.822)/.05)**.5),6)])
    obs.append(espessar(grade('vista',np.array(F),mat=mt),.001,1,0)); return obs
