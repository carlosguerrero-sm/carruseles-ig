"""Tren de tornillos sin fin 50:1. Cada etapa: tornillo en el eje X local y rueda de 50 dientes encima, eje Z local."""
from objetos import *
from objetos import _fin,_mira
import os as _os,sys as _sys
_sys.path.insert(0,_os.environ.get('CANAL') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from mecanico import Mecanico
FPS=12; RPM=200; R,r=1.0,.24; C=R+r; L=D=1.62; H=.075; PASO=2*m.pi*R/50; SUELO=-1.5
ACERO='AEB6C6'; LATON='E0A028'; ROJO_F='E5283C'
def malla(bm,mt,bis=0):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=b.data.meshes.new('M'); bm.to_mesh(me); bm.free()
    o=b.data.objects.new('M',me); s.collection.objects.link(o); return _fin(o,mt,bis,2)
def rueda(mt,z=50,rad=R,g=.26,h=H,marca=True):
    """rueda dentada con ventanas (radios), marca pintada y cubo"""
    e=vacio(); bm=bmesh.new(); p=2*m.pi/z; N=z*6; ext=[]
    for i in range(z):
        for d,q in((-.30,-h),(-.22,-.2*h),(-.12,h*.8),(.12,h*.8),(.22,-.2*h),(.30,-h)): ext.append(((i+d)*p,rad+q))
    ri=rad*.76; A=[];B=[]
    for zz in(-g/2,g/2):
        A.append([bm.verts.new((q*m.cos(a),q*m.sin(a),zz)) for a,q in ext]); B.append([bm.verts.new((ri*m.cos(a),ri*m.sin(a),zz)) for a,q in ext])
    for i in range(N):
        j=(i+1)%N; bm.faces.new((A[0][i],A[0][j],A[1][j],A[1][i])); bm.faces.new((B[0][i],B[0][j],B[1][j],B[1][i]))
        for k in(0,1): bm.faces.new((A[k][i],A[k][j],B[k][j],B[k][i]))
    P=[malla(bm,mt,.008),cil((0,0,0),rad*.3,g*1.15,mt,(0,0,0),.02)]
    for i in range(5):
        a=2*m.pi*i/5+.3; P.append(caja((m.cos(a)*rad*.53,m.sin(a)*rad*.53,0),(rad*.52,rad*.15,g*.7),mt,.02,(0,0,a)))
    if marca:
        bl=mat(BLANCO,.4,.4,emi=.35); a=2*m.pi/5+.3
        for sg in(1,-1): P.append(caja((m.cos(a)*rad*.6,m.sin(a)*rad*.6,sg*g*.37),(rad*.5,rad*.07,.03),bl,.01,(0,0,a)))
    return pega(P,e)
def tornillo(mt,largo=1.0):
    e=vacio(); bm=bmesh.new(); A=40; q=14; K=int(largo/PASO*q); F=[]
    for i in range(K+1):
        x=-largo/2+largo*i/K; fila=[]
        for j in range(A):
            t=2*m.pi*j/A; c=.5+.5*m.cos(2*m.pi*(x/PASO-t/(2*m.pi))); al=r-H+2*H*suave((c-.2)/.6)
            fila.append(bm.verts.new((x,al*m.cos(t),al*m.sin(t))))
        F.append(fila)
    for i in range(K):
        for j in range(A): bm.faces.new((F[i][j],F[i][(j+1)%A],F[i+1][(j+1)%A],F[i+1][j]))
    bm.faces.new(F[0]); bm.faces.new(F[-1]); return pega([malla(bm,mt)],e)
def entre(p,q,g,mt):
    p,q=Ve(p),Ve(q); b.ops.mesh.primitive_cylinder_add(vertices=24,radius=g,depth=(q-p).length,location=(p+q)/2)
    o=b.context.object; o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler(); return _fin(o,mt,.01)
def soporte(p,mt):
    x,y,z=p; return [entre((x,SUELO,z),(x,y,z),.07,mt),bola(p,.13,mt),losa((x,SUELO+.05,z),.42,.42,.1,mt,.08,.02)]
class Motor:
    """motor eléctrico con el eje hacia +X, que termina en p"""
    def __init__(o,p,suelo=True):
        x,y,z=p; o.e=vacio((x-1.35,y,z)); az=mat('0E9F6E',.35,.5); os_=mat(TINTA,.5,.3); RX=(0,m.pi/2,0)
        P=[cil((0,0,0),.56,1.25,az,RX,.06),cil((-.68,0,0),.5,.16,os_,RX,.05),cil((.68,0,0),.42,.14,os_,RX,.04)]
        for i in range(14):
            a=2*m.pi*i/14; P.append(caja((0,.57*m.cos(a),.57*m.sin(a)),(1.05,.10,.05),az,.015,(a,0,0)))
        P.append(caja((.05,.66,0),(.5,.28,.42),os_,.05))
        if suelo: P.append(caja((0,(SUELO-y)/2-.2,0),(.9,abs(SUELO-y)-.4,.62),os_,.04))
        pega(P,o.e); o.g=vacio((.92,0,0),o.e); L_=[cil((0,0,0),.30,.16,METAL(),RX,.03),cil((.25,0,0),.09,.5,METAL(),RX,.01)]
        bl=mat(ROJO,.4,.4,emi=.5); L_.append(caja((.0,.2,0),(.18,.24,.09),bl,.02)); L_.append(caja((.09,.12,0),(.02,.3,.09),bl,.005)); pega(L_,o.g)
    def girar(o,phi): o.g.rotation_euler.x=phi
class Maquina:
    def __init__(o,etapas=12,color_final=ROJO_F,base=True):
        o.n=etapas; ac=mat(ACERO,.24,.6,met=.9); ne=mat('3A4150',.4,.4,met=.5); o.M=[]; o.W=[]; o.T=[]; o.c=[]
        o.motor=Motor((-.45,0,0))
        for k in range(1,etapas+1):
            q=(k-1)//2; x=q*L; z=0 if q%2==0 else D; ot=D-z
            F=vacio((x,0,z) if k%2 else (x,C,ot))
            if k%2==0: F.rotation_euler=Matrix(((0,0,1),(0,-1,0),(1,0,0))).to_euler()
            mt=mat(color_final if k==etapas and color_final else LATON,.27,.6,met=.75); o.M.append(mt)
            t=tornillo(ac); t.parent=F; w=rueda(mt); w.parent=F; w.location=(0,C,0); o.T.append(t); o.W.append(w)
            if k%2:
                o.c.append(Ve((x,C,z))); sg=1 if z else -1
                entre((x,C,z+sg*.5),(x,C,ot-sg*.62),.085,ac); soporte((x,C,z+sg*.42),ne)
            else:
                o.c.append(Ve((x,0,ot))); fin=x+(L+.4 if k<etapas else .55); entre((x-.3,0,ot),(fin,0,ot),.085,ac)
                soporte((x+.80 if k<etapas else x+.42,0,ot),ne)
        if base:
            X=(etapas-1)//2*L; losa(((X-2.4)/2+.25,SUELO-.12,D/2),X+5.4,4.6,.24,mat('2A3350',.45,.4),.35,.05)
    def girar(o,seg,extra=1):
        """giro real a 200 vueltas por minuto; extra acelera todo por igual"""
        p=2*m.pi*RPM/60*seg*extra; o.motor.girar(p)
        for t,w in zip(o.T,o.W): t.rotation_euler.x=p; p=-p/50; w.rotation_euler.z=p
def pinta(mt,h0,h1,k,emi=0):
    I=mt.node_tree.nodes['Principled BSDF'].inputs; A,B=lin(h0),lin(h1); c=[x+(y-x)*k for x,y in zip(A,B)]
    I['Base Color'].default_value=c; I['Emission Color'].default_value=c; I['Emission Strength'].default_value=emi
def estudio():
    aire()
    for o in list(s.collection.objects):
        if o.type=='LIGHT': b.data.objects.remove(o)
    luz((-6,11,11),2300,7,q=(3,0,0)); luz((14,8,9),1500,6,'CFE0FF',(4,0,0)); luz((4,9,-10),1900,7,'9FC3FF',(4,0,0)); luz((-8,3,4),500,4,'FFE3B0')
def camara(pos,mira,lente=60,sub=-.05):
    c=s.camera.data; c.lens=lente; c.shift_y=sub; _mira(pos,mira)
def mezcla(a,c,k): return tuple(x+(y-x)*k for x,y in zip(a,c))
class Rotulo:
    """texto que siempre mira a la cámara, sobre una placa"""
    def __init__(o,t,p,tam=.4,color=TINTA,tinta=BLANCO,ancho=None):
        o.e=vacio(p); w=ancho or tam*.62*len(t)+tam*.8
        pl=losa((0,0,0),w,tam*1.6,.05,mat(color,.6,.1,emi=.25),tam*.4,.01); pl.rotation_euler.x=m.pi/2
        o.t=texto(t,(0,0,.05),tam,mat(tinta,.6,0,emi=.8),al='CENTER',rot=(0,0,0)); pega([pl,o.t],o.e)
        for x in(pl,o.t): x.visible_shadow=False
    def pon(o,k=1,t=None):
        if t is not None: o.t.data.body=t
        o.e.rotation_euler=s.camera.rotation_euler; visible(o.e,k)
def en_pantalla(o,x,y,tam=1,k=1,prof=4):
    """coloca un objeto pegado a la pantalla: x,y de 0 a 1 (y=0 arriba); tam = fracción del alto por unidad"""
    c=s.camera; h=prof*24/c.data.lens; M_=c.rotation_euler.to_matrix()
    o.location=Ve(c.location)+M_@Ve(((x-.5)*h*9/16,(.5-y+c.data.shift_y)*h,-prof)); o.rotation_euler=c.rotation_euler; visible(o,k*tam*h)

def frente(o,px,pz=None):
    """gira al mecánico hacia la cámara (px = giro extra)"""
    d=s.camera.location-o.e.location; o.e.rotation_euler.y=m.atan2(d.x,d.z)+px
