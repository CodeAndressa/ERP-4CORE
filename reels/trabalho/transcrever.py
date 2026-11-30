import json,glob,os,sys,subprocess,numpy as np
from faster_whisper import WhisperModel
B=sys.argv[1]; O=sys.argv[2]
m=WhisperModel('small',device='cpu',compute_type='int8')
fs=sorted(f for f in glob.glob(B+'/**/*',recursive=True) if f.lower().endswith(('.mov','.mp4')))
idx=[]
for i,f in enumerate(fs,1):
    a=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    if len(a)<8000: print(f'v{i:02d} SEM AUDIO/CURTO',os.path.relpath(f,B)); continue
    rms=20*np.log10(max(1e-9,float(np.sqrt((a**2).mean()))))
    segs,_=m.transcribe(a,language='pt',word_timestamps=True,vad_filter=False,initial_prompt='4Core, controle de ponto, REP-P, Portaria 671, relógio de ponto, conformidade.')
    ws=[{'w':w.word.strip(),'s':round(w.start,2),'e':round(w.end,2)} for s in segs for w in (s.words or []) if w.word.strip()]
    json.dump(ws,open(f'{O}/v{i:02d}.words.json','w',encoding='utf-8'),ensure_ascii=False)
    idx.append({'id':f'v{i:02d}','arquivo':os.path.relpath(f,B),'dur':round(len(a)/16000,1),'rms_db':round(rms,1),'texto':' '.join(w['w'] for w in ws)})
    print(f'v{i:02d}',f'{len(a)/16000:.1f}s',f'{rms:.0f}dB',os.path.relpath(f,B)[-60:],'\n    ',idx[-1]['texto'],flush=True)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(len(a)/32000),'-i',f,'-frames:v','1','-vf','zscale=t=linear:npl=100,tonemap=hable,zscale=t=bt709:m=bt709:p=bt709,format=yuv420p,scale=-2:480' if 'MOV' in f else 'scale=-2:480',f'{O}/../frames/v{i:02d}.jpg'])
json.dump(idx,open(f'{O}/../indice.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
