"""monta base|camisas  -> blends;  assa pecas|camisas -> sombra por combinacao, mascaras e GLB"""
import json; from molde import *; from paleto import paleto; from camisa import camisa; from calca import calca; from loafer import loafer; from colete import colete
arg=sys.argv[sys.argv.index('--')+1:]; CAM=(('tradicional','duplo'),('tradicional','simples'),('italiana','simples'),('oxford','simples')); D=bpy.data
if arg[0]=='monta':
    bpy.ops.wm.open_mainfile(filepath=S+'/corpo.blend'); corpo=D.objects['corpo']; J=json.load(open(S+'/juntas.json')); M=material
    la=M('la',(.035,.05,.10),.8,.2,.25); alg=M('algodao',(.86,.86,.84),.75,.1,.3); ch=M('chifre',(.02,.015,.012),.35); ma=M('madreperola',(.85,.84,.80),.25); M('furo',(.002,.002,.002),.9); co=M('couro',(.006,.006,.007),.28); so=M('sola',(.006,.006,.006),.5); fo=M('forro',(.015,.013,.012),.8); me=M('meia',(.010,.012,.022),.9)
    T=Tronco(); B=Braco(corpo)
    if arg[1]=='base':
        P={'camisa-tradicional-duplo':juntar('c0',camisa(T,B,alg,ma)),'loafer':juntar('lf',loafer(J,co,so,fo,me,corpo)),'calca':juntar('cl',calca(corpo,la,ch))}
        q=P['calca']; bv=BVHTree.FromPolygons([v.co for v in q.data.vertices],[list(p.vertices) for p in q.data.polygons]); P['colete']=juntar('ct',colete(T,bv,la,ch,fo)); P['paleto']=juntar('pl',paleto(T,B,la,ch)[0])
    else: P={f'camisa-{a}-{b}':juntar(a+b,camisa(T,B,alg,ma,a,b)) for a,b in CAM[1:]}
    for k,o in P.items(): o.name=k; print(k,'tri',aliviar(o,10**9))
    bpy.ops.wm.save_as_mainfile(filepath=f'{S}/m_{arg[1]}.blend')
else:
    bpy.ops.wm.open_mainfile(filepath=S+'/m_base.blend')
    if arg[1]=='camisas':
        with D.libraries.load(S+'/m_camisas.blend') as (x,y): y.objects=[n for n in x.objects if n.startswith('camisa')]
        for o in y.objects: bpy.context.scene.collection.objects.link(o)
    for o in list(D.objects):
        if o.name in('corpo',) or o.type!='MESH': D.objects.remove(o)
    ps={o.name:o for o in D.objects}; print(list(ps)); c0='camisa-tradicional-duplo'
    BV={k:BVHTree.FromPolygons([v.co for v in ps[k].data.vertices],[list(p.vertices) for p in ps[k].data.polygons]) for k in ('paleto','colete')}
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32; w=D.worlds.new('ao'); sc.world=w; w.light_settings.distance=.22
    def sombra(o,com):
        for k,q in ps.items(): q.hide_render=q is not o and k not in com
        c=o.data.color_attributes.get('ao') or o.data.color_attributes.new('ao','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=c; ativo(o); bpy.ops.object.bake(type='AO',target='VERTEX_COLORS'); a=np.empty(len(o.data.vertices)*4,dtype=np.float32); c.data.foreach_get('color',a); A=a[::4].copy()
        E=np.empty(len(o.data.edges)*2,dtype=np.int32); o.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); gr=np.maximum(np.bincount(E.ravel(),minlength=len(A)),1)
        # ponto enterrado dentro de outra parte (AO zero) recebe a sombra dos vizinhos visiveis, senao vaza preto na costura
        ok=A>.02
        for _ in range(14):
            n_=np.bincount(E[:,0],ok[E[:,1]],len(A))+np.bincount(E[:,1],ok[E[:,0]],len(A)); s_=np.bincount(E[:,0],(A*ok)[E[:,1]],len(A))+np.bincount(E[:,1],(A*ok)[E[:,0]],len(A)); n2=(~ok)&(n_>0); A=np.where(n2,s_/np.maximum(n_,1),A); ok=ok|n2
        for _ in range(4): A=.4*A+.6*(np.bincount(E[:,0],A[E[:,1]],len(A))+np.bincount(E[:,1],A[E[:,0]],len(A)))/gr
        return A
    def coberto(o,qual,folga=.016,alc=.03):
        """1 = ponto escondido, longe da borda, por baixo da peca `qual`"""
        b=np.load(S+'/braco.npz'); w=np.linspace(0,1,60)[:,None]; EX=np.concatenate([b['J']*(1-w)+b['E']*w,b['E']*(1-w)+b['W']*w]); r=np.zeros(len(o.data.vertices)); Y0,ZC=-.042,1.30
        for i,v in enumerate(o.data.vertices):
            p=v.co; c=Vector((0,Y0,min(p.z,ZC)))
            if abs(p.x)>.165:
                if qual!='paleto': continue
                q=np.array([abs(p.x),p.y,p.z]); k=np.linalg.norm(EX-q,axis=1).argmin(); c=Vector(EX[k]); c.x*=1 if p.x>0 else -1
                if k in(0,len(EX)-1): continue
            elif p.z<.90: continue
            d=(p-c); d.normalize(); t=Vector((d.y,-d.x,0)); t.normalize(); s=d.cross(t); ok=1
            fo_=folga*(2.6 if qual=='paleto' and p.y<-.03 and abs(p.x)<.11 else 1)
            for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                if BV[qual].ray_cast(p+t*a*fo_+s*b*fo_-d*.018,d,alc+.006)[0] is None: ok=0; break
            r[i]=ok
        return r
    tudo={'pecas':{'paleto':(['calca',c0],)*3,'calca':(['paleto',c0,'loafer'],['loafer',c0],['loafer',c0,'colete']),'loafer':(['calca'],[],['calca']),'colete':(['paleto','calca',c0],['calca',c0],['calca',c0])},'camisas':{n:(['paleto','calca'],['calca'],['calca','colete']) for n in ps if n.startswith('camisa')}}[arg[1]]
    for k,cfg in tudo.items():
        if len(arg)>2 and k not in arg[2:]: continue
        o=ps[k]; feitos={}; canais=[]
        for c in cfg:
            q=tuple(c); feitos[q]=feitos.get(q) if q in feitos else sombra(o,c); canais.append(feitos[q])
        a=np.ones(len(canais[0])*4,dtype=np.float32)
        for i in range(3): a[i::4]=canais[i]
        o.data.color_attributes['ao'].data.foreach_set('color',a)
        m1=coberto(o,'colete') if k=='calca' or k.startswith('camisa') else np.zeros(len(canais[0])); m2=coberto(o,'paleto') if k in('calca','colete') or k.startswith('camisa') else m1*0
        uv=o.data.uv_layers.new(name='oculto'); L=np.empty(len(o.data.loops),dtype=np.int32); o.data.loops.foreach_get('vertex_index',L); uv.data.foreach_set('uv',np.stack([m1[L],m2[L]],1).astype(np.float32).ravel()); o.data.uv_layers.active_index=0
        print(k,'ao',[round(float(x.mean()),2) for x in canais],'oculto',round(float(m1.mean()),2),round(float(m2.mean()),2)); o.hide_render=False; glb(o,k+'.glb')
