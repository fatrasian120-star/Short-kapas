#!/usr/bin/env python3
"""Alat pendengar narasi: transkrip berwaktu + kekuatan suara per frame (untuk gerak mulut).
pakai: python dengar.py suara.wav folder_model_whisper keluaran.json"""
import sys,json,re,subprocess,numpy as np
wav,model,out=sys.argv[1:4];SR=16000;FPS=24
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',wav,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
log=subprocess.run(['ffmpeg','-i',wav,'-af','silencedetect=noise=-35dB:d=0.16','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
segs=[];p=0
for s,e in zip(st,en):
    if s-p>0.15: segs.append((p,s))
    p=e
if len(a)/SR-p>0.15: segs.append((p,len(a)/SR))
import sherpa_onnx
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=model+'/small-encoder.int8.onnx',decoder=model+'/small-decoder.int8.onnx',tokens=model+'/small-tokens.txt',language='id',task='transcribe',num_threads=2)
kalimat=[]
for s,e in segs:
    x=a[max(0,int((s-.08)*SR)):int((e+.1)*SR)]
    for k in range(0,len(x),SR*28):
        q=r.create_stream();q.accept_waveform(SR,x[k:k+SR*28]);r.decode_stream(q);kalimat.append([round(s+k/SR,2),round(e,2),q.result.text.strip()])
hop=SR//FPS;rms=np.array([np.sqrt(np.mean(a[i:i+hop]**2)) for i in range(0,len(a),hop)])
rms=np.clip((rms-0.01)/(np.percentile(rms,95)-0.01),0,1)
json.dump(dict(fps=FPS,kalimat=kalimat,mulut=[round(float(v),2) for v in rms]),open(out,'w'))
for k in kalimat: print('%6.2f %6.2f %s'%tuple(k))
