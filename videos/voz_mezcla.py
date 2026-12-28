"""Voz A del canal: mezcla gratuita de Kokoro (mitad em_alex, mitad am_fenrir).
.voz/bin/python videos/voz_mezcla.py CARPETA [FACTOR]   (FACTOR: cada escena dura la voz ya medida × FACTOR)"""
import sys,os,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
P=sys.argv[1];F=float(sys.argv[2]) if len(sys.argv)>2 else None;J=os.path.join(P,'video.json');V=json.load(open(J,encoding='utf-8'));D=os.path.join(P,'voz');os.makedirs(D,exist_ok=True)
M=os.environ.get('VOCES','.voz/voces');k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin');Z=.5*k.get_voice_style('em_alex')+.5*k.get_voice_style('am_fenrir')
def di(t,v): return k.create(t,voice=Z,speed=v,lang='es')
for i,e in enumerate(V['escenas'],1):
    y,r=di(e['texto'],1.0);v=1.0;meta=e['voz_segundos']*F if F else None
    if meta:
        for _ in range(3):
            v=float(np.clip(v*len(y)/r/meta,.88,1.12));y,r=di(e['texto'],v)
    s=len(y)/r;sf.write(f'{D}/{i:02d}.wav',y,r,subtype='PCM_16');p=e.get('pausa',.35);n=(meta+p*F) if meta else s+p
    e['voz_segundos']=round(s,3);e['segundos']=round(max(n,s+.2),3);print(f"{i:02d} {e['escena']:9} {s:.2f}s velocidad {v:.2f} escena {e['segundos']}")
V['voz']='mezcla em_alex + am_fenrir';json.dump(V,open(J,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print('TOTAL',round(sum(e['segundos'] for e in V['escenas']),1))
