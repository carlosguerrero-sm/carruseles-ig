from maquina import *
def _t(f): return f/FPS
INI=((-6.2,4.3,16.5),(-1.75,1.0,.3)); FIN=((17.5,4.2,8.5),(8.0,.8,0)); LUGAR=(-2.95,SUELO,1.75)
def gancho(n):
    estudio(); M=Maquina(); Y=Mecanico(LUGAR,.56)
    def g(f):
        u=f/n; k=suave((u-.30)/.55); M.girar(_t(f)); a=2.5*m.sin(m.pi*k); z=.9*max(0,u-.8)/.2
        camara(Ve(mezcla(INI[0],FIN[0],k))+Ve((-z,a*.6-z*.3,a*1.6-z*.6)),mezcla(INI[1],FIN[1],k),50); Y.pose(f,'senala',True); frente(Y,.10)
    return g
def roto(n):
    estudio(); M=Maquina(); Y=Mecanico((8.95,SUELO,2.30),.56); e=vacio((0,0,0),Y.B[1]['mu'])
    pega([toro((0,1.70,0),.74,.075,mat('FFC61A',.3,.6,met=.6),(0,0,0)),cil((0,.62,0),.10,.75,mat('6B3A1E',.4,.5),X90,.02)],e)
    def g(f):
        u=f/n; M.girar(_t(f)); camara(mezcla((20.5,3.6,9.2),(19,3.2,8),suave(u)),(8.40,.62,.95),52); frente(Y,.05); Y.pose(f,'quieto',True)
        k=salida((u-.14)/.3); Y.ca.rotation_euler.y+=.45*k; Y.brazo(1,mezcla((.95,1.7,.4),(1.02,2.46,.98),k),'puño',mezcla((.1,-1,.4),(1,.10,.05),k),(0,.1,1),(.3,-1,0))
    return g
def etapa(n):
    estudio(); M=Maquina(color_final=None); q=[Rotulo(str(i+1),(0,0,0),.40,AZUL if i%2==0 else ROJO) for i in range(12)]
    def g(f):
        u=f/n; M.girar(_t(f)); camara(mezcla((-11.5,14.5,8.5),(-11,15.5,7.5),suave(u)),(3.2,.0,.75),44)
        for i in range(12):
            a=.16+.055*i; k=tramo(u,a,.06); pinta(M.M[i],'6A7080','FFC61A',k,.3*k)
            q[i].e.location=M.c[i]+Ve((0,.0,0))+(s.camera.location-M.c[i]).normalized()*1.5+Ve((0,.55,0)); q[i].pon(rebote((u-a)*5))
    return g
def primeras(n):
    estudio(); M=Maquina(4,None); Q=[Rotulo('MOTOR: 200 por minuto',(0,0,0),.40,AZUL),Rotulo('RUEDA 1: 15 segundos',(0,0,0),.40,'C81E32'),Rotulo('RUEDA 2: 12 min 30 s',(0,0,0),.40,'0E7A5C')]; T=[.02,.36,.70]
    def g(f):
        u=f/n; M.girar(_t(f)); j=sum(u>=x for x in T)-1; camara(mezcla((-5.5,4.2,15),(-3,4.6,16),suave(u)),(-.35,.75,.5),52)
        for i,x in enumerate(Q): en_pantalla(x.e,.5,.15,.085,rebote((u-T[i])*6) if i==j else 0)
        for i in(0,1): v=float(j==i+1); pinta(M.M[i],LATON,'FFC61A',v,.35*v)
    return g
def _reloj():
    e=vacio(); N=mat(TINTA); P=[cil((0,0,0),.75,.12,mat(BLANCO,.5,.2,emi=.2),(0,0,0),.03),toro((0,0,.03),.75,.08,mat(AZUL),(0,0,0))]
    for i in range(12): a=m.pi*i/6; P.append(caja((.6*m.sin(a),.6*m.cos(a),.08),(.04,.12,.02),N,.005,(0,0,-a)))
    h=vacio((0,0,.1),e); mi=vacio((0,0,.13),e); pega([caja((0,.17,0),(.09,.38,.03),N,.01)],h); pega([caja((0,.25,0),(.05,.54,.03),mat(ROJO),.01)],mi); pega(P,e); return e,h,mi
def _hoja_cal():
    e=vacio(); P=[caja((0,0,0),(1.35,1.4,.1),mat(BLANCO,.5,.2,emi=.2),.04),caja((0,.54,.02),(1.35,.36,.1),mat(ROJO),.04)]; pega(P,e)
    t=texto('1',(0,-.16,.08),.62,mat(TINTA),al='CENTER',rot=(0,0,0)); t.parent=e; c=texto('SEMANA',(0,.54,.09),.21,mat(BLANCO,emi=.6),al='CENTER',rot=(0,0,0)); c.parent=e; return e,t,c
def quinta(n):
    estudio(); M=Maquina(8,None); T=[.0,.36,.66]; W=[2,3,4]
    Q=[Rotulo(t,(0,0,0),.40,c) for t,c in(('RUEDA 3: 10 horas',AZUL),('RUEDA 4: 3 semanas','0E7A5C'),('RUEDA 5: 3 años','C81E32'))]; R_,h,mi=_reloj(); K,num,cab=_hoja_cal()
    def g(f):
        u=f/n; M.girar(_t(f)); j=sum(u>=x for x in T[1:]); c0=M.c[W[j]]; ce=c0+Ve((0,(.35,1.0,.35)[j],0)); v=(u-T[j])*2; camara(ce+Ve(((5.5-v,3.4,13),(7.5-v,3.0,-12),(-5+v,3.4,-13))[j]),ce,50)
        for i,x in enumerate(Q):
            en_pantalla(x.e,.5,.265,.085,rebote((u-T[i]-.02)*6) if i==j else 0); pinta(M.M[W[i]],LATON,'FFC61A',float(i==j),.4*(i==j))
        en_pantalla(R_,.5,.135,.092,rebote((u-.03)*6) if j==0 else 0); en_pantalla(K,.5,.135,.098,1 if j else 0)
        a=-2*m.pi*10.4*u/T[1]; mi.rotation_euler.z=a; h.rotation_euler.z=a/12
        if j: v=(u-T[j])/((T+[1])[j+1]-T[j]); num.data.body=str(min(3,1+int(v*3.6))); cab.data.body='SEMANA' if j==1 else 'AÑO'
    return g
def sexta(n):
    estudio(); M=Maquina(6,LATON); a=Rotulo('AÑO 2026',(0,0,0),.40,AZUL,ancho=2.7); ce=M.c[5]
    def g(f):
        u=f/n; M.girar(_t(f)); camara(ce+Ve((10.5-1.5*u,3.4,7)),ce+Ve((0,.55,0)),56); k=tramo(u,.12,.7)
        w=M.W[5]; w.rotation_euler.z=-2*m.pi*k                          # tiempo acelerado: 149 años = una vuelta
        pinta(M.M[5],LATON,'7A3414',k); I=M.M[5].node_tree.nodes['Principled BSDF'].inputs; I['Metallic'].default_value=.75-.7*k; I['Roughness'].default_value=.27+.6*k; I['Coat Weight'].default_value=.6*(1-k)
        a.t.data.body=f'AÑO {2026+round(149*k)}'; en_pantalla(a.e,.5,.14,.12)
    return g
def doce(n):
    estudio(); M=Maquina(); ce=M.c[11]; G=vacio(ce+Ve((-9,2.2,-6))); random.seed(7)
    cols=[mat(h,.5,0,emi=1) for h in('E8EEFF','4F86FF','FFB347','B45CFF')]; base=[]
    for c in cols: b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); o=b.context.object; o.data.materials.append(c); o.location=(0,-500,0); base.append(o.data)
    for i in range(1300):
        q=random.random()**.6; br=i%2; a=br*m.pi+q*5.2+random.gauss(0,.22); d=.3+q*6.2; o=b.data.objects.new('e',random.choice(base)); s.collection.objects.link(o)
        o.location=(d*m.cos(a)+random.gauss(0,.12),d*m.sin(a)+random.gauss(0,.12),random.gauss(0,.12)); o.scale=(random.uniform(.015,.045),)*3; o.parent=G
    nu=bola((0,0,0),.5,mat('FFC45A',emi=.9),(1,1,.5)); nu.parent=G; t=Rotulo('2 BILLONES DE AÑOS',(0,0,0),.40,'C81E32')
    Y=Mecanico((9.0,SUELO,2.25),.56)
    def g(f):
        u=f/n; M.girar(_t(f)); camara(ce+Ve((13.2-1.4*suave(u),2.4,8.6-.6*u)),ce+Ve((.25,.85,.95)),49); frente(Y,.12); Y.pose(f,'quieto' if u<.24 else 'sorpresa')
        G.rotation_euler=s.camera.rotation_euler; G.rotation_euler.rotate_axis('X',-.9); G.rotation_euler.rotate_axis('Z',1.6*u)
        en_pantalla(t.e,.5,.12,.092,rebote((u-.27)*5))
    return g
def cemento(n):
    estudio(); M=Maquina(4); ce=M.c[3]; gr=mat('9AA0A8',.95,0); al=2.75
    q=caja((ce.x+.25,SUELO+al/2,ce.z),(1.5,al,2.5),gr,.06); mo=mat('B4783C',.8,.05)
    F=[caja((ce.x+.25,SUELO+.62,ce.z+sg*1.32),(1.7,1.25,.1),mo,.02) for sg in(1,-1)]+[caja((ce.x+1.07,SUELO+.62,ce.z),(.1,1.25,2.7),mo,.02)]
    ch=cil((0,0,0),.13,1,gr,X90,0)
    def g(f):
        u=f/n; M.girar(_t(f)); k=tramo(u,.12,.5); q.scale.y=max(.001,k*.62); q.location.y=SUELO+al*k*.62/2
        camara(mezcla((11,6.5,11),(6,11.5,-16),suave((u-.52)/.34)),mezcla((1.5,.4,.4),(-.05,.1,.3),suave((u-.52)/.34)),54)
        a,c=max(SUELO+al*k*.62,5.2-20*max(0,u-.10)),5.2-22*max(0,u-.62); ch.location=(ce.x+.68,(a+max(a,c))/2,ce.z+.25); ch.scale=(1+.12*m.sin(f*2.1),1+.12*m.cos(f*1.7),max(.001,c-a)) if u>.10 and c>a else (.0001,)*3
    return g
def fuerza(n):
    estudio(); global SUELO; ac=mat(ACERO,.24,.6,met=.9); ne=mat('3A4150',.4,.4,met=.5); mt=mat(LATON,.27,.6,met=.75)
    T=vacio((0,2.3,0)); mo=Motor((-.45,2.3,0),False); t=tornillo(ac); t.parent=T; w=rueda(mt); w.parent=T; w.location=(0,C,0); y=2.3+C
    entre((0,y,-.4),(0,y,1.5),.085,ac); tam=cil((0,y,.95),.42,.8,mat('1F55FF',.35,.5),(0,0,0),.03); [cil((0,y,z),.56,.08,ne,(0,0,0),.02) for z in(.52,1.38)]
    caja((-.8,1.62,-.1),(4.2,.22,1.0),ne,.05); [caja((x,-.5,-.1),(.26,4.1,.5),ne,.04) for x in(-2.7,1.1)]; caja((0,2.7,-.42),(.3,2.0,.16),ne,.03); caja((-.8,-2.65,.3),(6,.25,3.6),mat('2A3350',.45,.4),.06)
    B=vacio(); pega([caja((0,0,0),(1.9,1.7,1.3),mat('6B7486',.5,.4,met=.4),.08),toro((0,1.0,0),.17,.05,ac,(0,0,0)),caja((0,.0,.66),(1.9,.5,.02),mat('FFC61A',.5,.2),.005),texto('2 TONELADAS',(0,0,.70),.235,mat(TINTA),al='CENTER',rot=(0,0,0))],B)
    cu=cil((0,0,0),.035,1,ac,X90,0)
    def g(f):
        u=f/n; p=2*m.pi*RPM/60*_t(f); mo.girar(p); t.rotation_euler.x=p; w.rotation_euler.z=-p/50; tam.rotation_euler.z=-p/50
        yb=-1.62+.42*p/50*1.0; B.location=(.42,yb,.95); a,c=yb+1.1,y; cu.location=(.42,(a+c)/2,.95); cu.scale.z=c-a
        camara((-4+3*suave(u),3,27),(-.7,-.1,.2),53)
    return g
def cierre(n):
    estudio(); M=Maquina(); Y=Mecanico(LUGAR,.56)
    def g(f):
        u=f/n; k=suave(u/.5); M.girar(_t(f)-n/FPS); a=2.5*m.sin(m.pi*k)
        camara(Ve(mezcla(FIN[0],INI[0],k))+Ve((0,a*.6,a*1.6)),mezcla(FIN[1],INI[1],k),50); Y.pose(f,'pregunta' if u<.90 else 'senala',True); frente(Y,.10)
    return g