"""Como motor/render.py, pero con Cycles en CPU (más rápido que EEVEE sin tarjeta gráfica).
python videos/render_cpu.py CARPETA [--prueba] [escena,escena]"""
import sys,os,json,time
sys.dont_write_bytecode=True
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(R,'.claude/skills/animaciones-virales/motor'))
import objetos as O,bpy
a=sys.argv[1:];P=os.path.abspath(a[0]);prueba='--prueba' in a
solo=[x for x in a[1:] if not x.startswith('--')];solo=solo[0].split(',') if solo else None
sys.path.insert(0,P);import escenas as E
V=json.load(open(os.path.join(P,'video.json'),encoding='utf-8'));fps=V['cuadros'];O.PX=360 if prueba else V['ancho'];mal=0
for i,e in enumerate(V['escenas'],1):
    if solo and e['escena'] not in solo: continue
    n=round(e['segundos']*fps);d=os.path.join(P,'prueba' if prueba else 'cuadros',f"{i:02d}-{e['escena']}");os.makedirs(d,exist_ok=True)
    try:
        g=getattr(E,e['escena'])(n);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles
        c.device='CPU';c.samples=8;c.use_adaptive_sampling=True;c.adaptive_threshold=.1;c.use_denoising=True;c.max_bounces=3;s.render.use_persistent_data=True
        if prueba: [os.remove(os.path.join(d,x)) for x in os.listdir(d) if x.endswith('.png')]
        t=time.time();fs=[int(n*.12),n//2,int(n*.88)] if prueba else range(n)
        for f in fs:
            r=os.path.join(d,f'{f+1:04d}.png')
            if not prueba and os.path.exists(r): continue
            g(f);bpy.context.view_layer.update();s.render.filepath=r;bpy.ops.render.render(write_still=True)
        print(f"LISTA {i:02d}-{e['escena']} {(time.time()-t)/len(fs):.1f} s/cuadro",flush=True)
    except Exception:
        import traceback;mal+=1;print('ERROR',e['escena']);traceback.print_exc()
sys.exit(mal)
