"""Mecánico del canal en 3D: cabeza blanca, gorra y overol azules, contorno negro. Mira hacia +Z; pies en el origen; mide unos 5."""
from objetos import *
from objetos import _fin
AZ,AZ2,BL_,NG='1457C8','0D3F9A','FFFFFF','0B0D12'
def _malla(V,F,mt,suav=True):
    me=b.data.meshes.new('m'); me.from_pydata([tuple(v) for v in V],[],F); me.update(); o=b.data.objects.new('m',me); s.collection.objects.link(o)
    me.materials.append(mt)
    for p in me.polygons: p.use_smooth=suav
    return o
def _tinta():
    """material de contorno: solo se ve por el borde"""
    a=b.data.materials.new('tinta'); a.use_nodes=True; t=a.node_tree; t.nodes.clear(); N=t.nodes.new
    g,m1,tr,em,ou=N('ShaderNodeNewGeometry'),N('ShaderNodeMixShader'),N('ShaderNodeBsdfTransparent'),N('ShaderNodeEmission'),N('ShaderNodeOutputMaterial')
    em.inputs[0].default_value=lin(NG); lp,ma,su=N('ShaderNodeLightPath'),N('ShaderNodeMath'),N('ShaderNodeMath'); su.operation='SUBTRACT'; su.inputs[0].default_value=1; ma.operation='MAXIMUM'; t.links.new(lp.outputs['Is Camera Ray'],su.inputs[1]); t.links.new(su.outputs[0],ma.inputs[0]); t.links.new(g.outputs['Backfacing'],ma.inputs[1]); t.links.new(ma.outputs[0],m1.inputs[0]); t.links.new(em.outputs[0],m1.inputs[1]); t.links.new(tr.outputs[0],m1.inputs[2]); t.links.new(m1.outputs[0],ou.inputs[0]); return a
def _torno(perfil,mt,ex=1,ez=1,N=48):
    """superficie de revolución alrededor de Y; perfil=[(radio,y),…]"""
    V=[(r*ex*m.sin(2*m.pi*j/N),y,r*ez*m.cos(2*m.pi*j/N)) for r,y in perfil for j in range(N)]
    F=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(perfil)-1) for j in range(N)]
    F+=[tuple(range(N))[::-1],tuple(range((len(perfil)-1)*N,len(perfil)*N))]
    o=_malla(V,F,mt); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def _curva(P,n=14):
    """suaviza un perfil con Catmull-Rom"""
    Q=[P[0]]+list(P)+[P[-1]]; R=[]
    for i in range(1,len(Q)-2):
        for k in range(n):
            t=k/n; R.append(tuple(.5*((2*Q[i][c])+(-Q[i-1][c]+Q[i+1][c])*t+(2*Q[i-1][c]-5*Q[i][c]+4*Q[i+1][c]-Q[i+2][c])*t*t+(-Q[i-1][c]+3*Q[i][c]-3*Q[i+1][c]+Q[i+2][c])*t**3) for c in(0,1)))
    return R+[P[-1]]
class Mecanico:
    def __init__(o,pos=(0,0,0),tam=1,contorno=.028):
        o.e=vacio(pos); o.e.scale=(tam,)*3; o.tam=tam; o.con=contorno; o.az=mat(AZ,.55,.12); o.az2=mat(AZ2,.6,.1); o.bl=mat(BL_,.45,.2,emi=.10); o.ng=mat(NG,.5,.1); o.ti=_tinta()
        o.cu=vacio((0,0,0),o.e); o._cuerpo(); o.ca=vacio((0,3.72,0),o.cu); o._cabeza(); o.B={}
        for sg in(-1,1): o._brazo(sg)
        o.boca('sonrisa'); o.pose(0,'quieto')
    def _c(o,q,g=None):
        """añade el contorno"""
        md=q.modifiers.new('T','SOLIDIFY'); md.thickness=(g or o.con); md.offset=1; md.use_flip_normals=True; md.use_rim=False; md.material_offset=1
        q.data.materials.append(o.ti); return q
    # ---------- cuerpo
    def _cuerpo(o):
        P=[]
        P.append(o._c(_torno(_curva([(.50,1.30),(.66,1.42),(.70,1.75),(.70,2.15),(.66,2.55),(.50,2.86),(.26,3.0)]),o.az,1,.76)))
        for sg in(-1,1):
            P.append(o._c(_torno(_curva([(.33,.30),(.35,.42),(.33,.9),(.36,1.35),(.34,1.62)]),o.az,1,1))); P[-1].location=(sg*.36,0,0); P[-1].rotation_euler.z=sg*.05
            P.append(o._c(cil((sg*.345,.36,0),.365,.16,o.az2,X90,.04)))
            z=o._c(bola((sg*.38,.17,.16),.36,o.ng,(1,.62,1.45))); P.append(z); P.append(o._c(losa((sg*.38,.03,.16),.74,1.10,.10,o.bl,.34,.02)))
        P.append(o._c(_torno([(.30,2.82),(.31,2.95),(.29,3.10),(.27,3.18)],o.bl,1,.9)))                       # camiseta
        fr=lambda x,y:.76*(.70 if y<2.3 else .70-.22*((y-2.3)/.6)**2)*m.sqrt(max(.05,1-(x/.72)**2))
        for sg in(-1,1):                                                                                    # solapas, bolsillos
            V=[(sg*.05,2.52,0),(sg*.34,2.70,0),(sg*.40,2.98,0),(sg*.20,3.02,0)]; V=[(x,y,fr(x,y)+.07-(.10 if y>2.9 else 0)) for x,y,_ in V]; q=_malla(V,[(0,1,2,3)] if sg>0 else [(3,2,1,0)],o.az2,False); q.modifiers.new('g','SOLIDIFY').thickness=.05; P.append(q)
            for y,h in((2.22,.34),):
                x=sg*.33; q=caja((x,y,fr(x,y)-.0),(.36,h,.09),o.az,.03,(0,sg*.42,0)); P.append(o._c(q,.02)); q=caja((x,y+.13,fr(x,y)+.03),(.38,.10,.09),o.az2,.02,(0,sg*.42,0)); P.append(q)
        V=[(x,y,fr(x,y)+.035) for x,y in((0,2.50),(.12,2.66),(.27,2.84),(.30,2.96),(0,2.96),(-.30,2.96),(-.27,2.84),(-.12,2.66))]; P.append(_malla(V,[tuple(range(8))],o.bl,False))
        P.append(caja((.33,2.50,fr(.33,2.5)+.0),(.28,.11,.08),mat(BL_,.5,0,emi=.4),.015,(-.22,.40,0)))         # etiqueta con nombre
        P.append(tubo([(0,y,fr(0,y)+.012) for y in(1.45,1.8,2.2,2.55)],.014,o.ng))                             # cierre
        P.append(o._c(_torno([(.71,1.60),(.725,1.63),(.725,1.75),(.71,1.78)],o.az2,1,.77),.02))                 # cintura
        pega(P,o.cu)
    # ---------- cabeza
    def _en(o,x,y,k=1.0): return Ve((x,y,m.sqrt(max(.0,1-x*x-y*y))))*k
    def _calca(o,sup,inf,x0,x1,mt,k,N=26,M=8):
        """pega sobre la cabeza la figura que hay entre dos curvas"""
        V=[];F=[]
        for i in range(N+1):
            x=x0+(x1-x0)*i/N; a,c=inf(x),sup(x)
            for j in range(M+1): V.append(o._en(x,a+(c-a)*j/M,k))
        for i in range(N):
            for j in range(M): p=i*(M+1)+j; F.append((p,p+M+1,p+M+2,p+1))
        return _malla(V,F,mt)
    def _cabeza(o):
        C=o.ca; o.gc=vacio((0,.0,0),C); P=[o._c(bola((0,0,0),1,o.bl),.034)]
        ro=mat('B3202C',.5,.1,emi=.1); le=mat('F4727F',.5,.2,emi=.15); di=mat(BL_,.4,.2,emi=.35); osc=mat('3A0A10',.7,0)
        o.ojos=[]
        for sg in(-1,1):
            x,y=sg*.26,.03; e=vacio(o._en(x,y,.985),C); n=o._en(x,y); X=Ve((0,1,0)).cross(n).normalized(); e.rotation_euler=Matrix((X,n.cross(X),n)).transposed().to_euler()
            pega([bola((0,0,0),1,o.ng,(.115,.185,.05)),bola((.035,.075,.045),1,di,(.036,.05,.02)),bola((-.035,-.07,.045),1,di,(.018,.024,.012))],e); o.ojos.append(e)
        o.cejas=[]
        for sg in(-1,1): e=vacio((0,0,0),C); pega([tubo([o._en(sg*(.15+.08*i),.275+.05*m.sin(m.pi*(i+.6)/3.6),1.015) for i in range(4)],.024,o.ng)],e); o.cejas.append(e)
        o.bocas={}
        def grupo(n,L): g=vacio((0,0,0),C); pega(L,g); o.bocas[n]=L
        def arco(x0,w,y,h): return lambda x:y+h*(1-((x-x0)/w)**2)
        cm=[tubo([o._en(sg*(.41+.05*m.cos(t)),-.17+.09*m.sin(t),1.01) for t in(-1.2,-.4,.4,1.3)],.017,o.ng) for sg in(-1,1)]  # comisuras
        su=lambda x:-.215-.10*(1-(x/.42)**2)
        def ab(h): return lambda x:-.215-(.10+h)*(max(0,1-(x/.42)**2))**.72
        def boca_ab(h):
            I=ab(h); L=[o._calca(lambda x:su(x*.93)+.03,lambda x:I(x*.93)-.035,-.45,.45,o.ng,1.008),o._calca(su,I,-.41,.41,osc,1.013)]
            L.append(o._calca(lambda x:su(x),lambda x:max(I(x),su(x)-.095),-.37,.37,di,1.018)); L.append(o._calca(lambda x:max(I(x)+.01,-.215-.10-h+.15*max(0,1-(x/.24)**2)),lambda x:I(x)+.012,-.235,.235,le,1.018)); return L
        grupo('abierta',boca_ab(.32)); grupo('media',boca_ab(.17))
        g=lambda x:-.215-.27*(max(0,1-(x/.42)**2))**.8
        L=[o._calca(lambda x:su(x*.93)+.03,lambda x:g(x*.93)-.03,-.45,.45,o.ng,1.008),o._calca(su,g,-.41,.41,di,1.014),tubo([o._en(x,(su(x)+g(x))/2,1.018) for x in(-.38,-.2,0,.2,.38)],.010,o.ng)]; L+=[tubo([o._en(x,su(x),1.018),o._en(x,g(x),1.018)],.007,o.ng) for x in(-.2,0,.2)]; grupo('sonrisa',L)
        el=lambda r,hh:(lambda x:-.33+hh*m.sqrt(max(0,1-(x/r)**2)),lambda x:-.33-hh*m.sqrt(max(0,1-(x/r)**2)))
        a,c=el(.185,.225),el(.15,.19); grupo('o',[o._calca(*a,-.185,.185,o.ng,1.008),o._calca(*c,-.15,.15,osc,1.013),o._calca(lambda x:-.40+.03*(1-(x/.12)**2),c[1],-.115,.115,le,1.017)])
        o.com=cm; P+=cm; pega(P,C)
        # gorra ladeada
        G=o.gc; G.location=(0,.03,-.03); G.rotation_euler=(-.36,.40,-.05); R=1.075; H=[]
        pf=[(R*m.cos(t),R*m.sin(t)*1.0) for t in [.30+(m.pi/2-.31)*i/22 for i in range(23)]]
        H.append(o._c(_torno([(pf[0][0]-.05,pf[0][1]-.03)]+pf,o.az),.034)); H.append(o._c(_torno([(1.045,.24),(1.06,.26),(1.05,.40),(1.03,.42)],o.az2),.02)); H.append(bola((0,R,0),.085,o.az2,(1,.6,1)))
        for i in range(6): a=2*m.pi*(i+.5)/6; H.append(tubo([(R*1.006*m.cos(t)*m.sin(a),R*1.006*m.sin(t),R*1.006*m.cos(t)*m.cos(a)) for t in(.42,.75,1.08,1.35,1.55)],.010,o.az2))
        V=[];F=[];N=30;M=10
        for cap in(0,1):
            for i in range(N+1):
                a=-1.22+2.44*i/N; largo=.66*(max(0,m.cos(a*1.27)))**.8
                for j in range(M+1): t=j/M; r_=.99+largo*t; V.append((r_*m.sin(a),.29+.05*cap-.26*t*t*.62-.30*(m.sin(a)**2)*t*.35,r_*m.cos(a)))
        k=(N+1)*(M+1)
        for i in range(N):
            for j in range(M): p=i*(M+1)+j; F.append((p,p+1,p+M+2,p+M+1)); F.append((k+p,k+p+M+1,k+p+M+2,k+p+1))
        bo=[j for j in range(M+1)]+[i*(M+1)+M for i in range(1,N+1)]+[N*(M+1)+j for j in range(M-1,-1,-1)]
        F+=[(x,k+x,k+y,y) for x,y in zip(bo,bo[1:])]; q=_malla(V,F,o.az2); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(q.data); bm.free(); H.append(o._c(q,.034)); pega(H,G)
    # ---------- brazos y guantes
    def _brazo(o,sg):
        seg=lambda r1,r2:o._c(_torno([(r1*.85,-.5),(r1,-.47),(r2,.47),(r2*.85,.5)],o.az)); H=o._c(bola((0,0,0),.235,o.az)); K=o._c(bola((0,0,0),.20,o.az)); U,A=seg(.215,.20),seg(.20,.20); mu=vacio((0,0,0),o.cu)
        pega([H,K,U,A],o.cu); pu=o._c(cil((0,.0,0),.225,.15,o.az2,X90,.03)); pv=o._c(cil((0,.12,0),.165,.12,o.bl,X90,.03)); pega([pu,pv],mu); ma={}
        def dedo(p,q,r=.082): p,q=Ve(p),Ve(q); d=(q-p); z=o._c(_torno([(.02,-r)]+[(r*m.cos(t),r*m.sin(t)) for t in(-1.2,-.8,-.4,0)]+[(r,d.length)]+[(r*m.cos(t),d.length+r*m.sin(t)) for t in(.4,.8,1.2)]+[(.02,d.length+r)],o.bl,N=20),.022); z.location=p; z.rotation_euler=d.to_track_quat('Y','Z').to_euler(); return z
        # mano: +Y hacia los dedos, +Z es el dorso, pulgar hacia -sg X
        s_=-sg; palma=lambda:o._c(bola((0,.36,0),.235,o.bl,(1,1.05,.62)))
        ma['abierta']=[palma()]+[dedo((x,.50,0),(x*1.75,.80-abs(x)*.25,.0)) for x in(-.15,0,.15)]+[dedo((s_*.17,.30,0),(s_*.40,.50,0))]
        cer=lambda xs:[dedo((x,.52,-.02),(x,.47,-.20),.088) for x in xs]
        ma['punta']=[palma(),dedo((s_*.13,.50,0),(s_*.15,.98,0),.085)]+cer((-s_*.03,-s_*.17))+[dedo((s_*.17,.30,-.05),(s_*.10,.46,-.20))]
        ma['pulgar']=[palma()]+cer((-.17,0,.17))+[dedo((s_*.16,.36,0),(s_*.50,.42,0),.092)]
        ma['puño']=[palma()]+cer((-.17,0,.17))+[dedo((s_*.17,.30,-.05),(s_*.02,.40,-.22))]
        for L in ma.values(): pega(L,mu)
        o.B[sg]=dict(H=H,K=K,U=U,A=A,mu=mu,ma=ma)
    def _tramo(o,q,a,c):
        d=c-a; q.location=(a+c)/2; q.rotation_mode='QUATERNION'; q.rotation_quaternion=d.to_track_quat('Y','Z'); q.scale=(1,d.length,1)
    def brazo(o,sg,mano,forma='puño',dedos=None,dorso=(0,0,1),codo=None):
        """sg=-1 es el brazo de la izquierda de la pantalla. mano=(x,y,z) de la muñeca; dedos=dirección a la que apuntan"""
        B=o.B[sg]; h=Ve((sg*.60,2.62,0)); w=Ve(mano); L1,L2=.72,.68; d=w-h
        if d.length>L1+L2-.01: w=h+d.normalized()*(L1+L2-.01); d=w-h
        a=(L1*L1-L2*L2+d.length_squared)/(2*d.length); al=m.sqrt(max(0,L1*L1-a*a)); po=Ve(codo or (sg*.8,-.6,-.2)); po=(po-po.project(d)).normalized(); k=h+d.normalized()*a+po*al
        B['H'].location=h; B['K'].location=k; o._tramo(B['U'],h,k); o._tramo(B['A'],k,w); y=Ve(dedos).normalized() if dedos else (w-k).normalized(); z=Ve(dorso); z=(z-z.project(y)).normalized(); x=y.cross(z)
        B['mu'].location=w; B['mu'].rotation_euler=Matrix((x,y,z)).transposed().to_euler()
        for n,L in B['ma'].items():
            for q in L: q.hide_render=(n!=forma)
    def boca(o,n):
        for k,L in o.bocas.items():
            for q in L: q.hide_render=(k!=n)
        for q in o.com: q.hide_render=(n=='o')
    def pose(o,f,n='quieto',habla=False,mirar=(0,0)):
        """quieto, senala (derecha de la pantalla), arriba, sorpresa, pulgar, pregunta, lupa"""
        t=f/12; r=m.sin(t*2.6); o.cu.location=(0,.02*r,0); o.cu.rotation_euler=(0,0,.012*m.sin(t*1.7)); o.ca.location=(0,3.80+.025*m.sin(t*2.6+.6),0); o.ca.rotation_euler=(-mirar[1]*.35+.03*m.sin(t*3.1),mirar[0]*.5,.05*m.sin(t*1.9))
        ce,gi,oj=0,0,1; ab=(-1.02,1.62+.02*r,.18)
        o.brazo(-1,ab,'puño',(-.05,-1,.1),(-1,0,.3)); o.brazo(1,(1.02,1.62-.02*r,.18),'puño',(.05,-1,.1),(1,0,.3)); bo='sonrisa'
        if n=='senala': o.brazo(1,(1.62,2.72+.04*r,.72),'punta',(1,.12,.25),(0,.2,1),(.2,-1,0)); bo='abierta'; ce=.03
        if n=='arriba': o.brazo(1,(1.22,3.55+.05*r,.55),'punta',(.05,1,.05),(0,0,1),(1,-.4,0)); bo='abierta'; ce=.04
        if n=='sorpresa':
            for sg in(-1,1): o.brazo(sg,(sg*1.00,2.98,.62),'abierta',(sg*-.02,1,.12),(sg*1,0,.55),(sg*1,-1,.2))
            bo='o'; ce=.12; oj=1.18; o.ca.rotation_euler.z*=.4
        if n=='pulgar': o.brazo(1,(1.18,2.62+.05*r,.72),'pulgar',(.10,.05,1),(-1,0,0),(.8,-1,0))
        if n=='pregunta':
            for sg in(-1,1): o.brazo(sg,(sg*1.42,2.45+.05*r,.55),'abierta',(sg*1,.45,.3),(0,-1,.5),(sg*.2,-1,0))
            bo='abierta'; ce=.07; gi=.10
        if n=='lupa': o.brazo(1,(1.30,2.55+.04*r,.75),'puño',(.4,.6,.6),(1,0,.3),(.4,-1,0)); bo='media'; ce=.02; o.ca.rotation_euler.y+=.25
        if habla: bo=('abierta','media','abierta','media','sonrisa','media')[int(f*.55)%6]
        o.boca(bo); o.ca.rotation_euler.z+=gi
        for e in o.cejas: e.location=(0,ce,0)
        p=.08 if f%46 in(20,21) else 1
        for e in o.ojos: e.scale=(oj,oj*p,1)
