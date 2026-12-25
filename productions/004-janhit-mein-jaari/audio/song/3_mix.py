import sys,subprocess as sp,numpy as np,soundfile as sf,librosa,whisper
sys.path.insert(0,"kit"); sys.stdout.reconfigure(encoding="utf8"); import synth as s; from scipy.ndimage import uniform_filter1d
SR=s.SR; D="productions/004-janhit-mein-jaari/audio/out/test/"; P="productions/004-janhit-mein-jaari/out/previews/"; w=whisper.load_model("large-v3-turbo")
hear=lambda y:w.transcribe(librosa.resample(y,orig_sr=SR,target_sr=16000).astype("float32"),language="hi",temperature=0,condition_on_previous_text=False,word_timestamps=True)
def hold(v):  # ghaas: 0.13 s vowel -> 0.36 s, started earlier in the silence before it; everything after 4.63 s stays put
    c=lambda a,b:v[round(a*SR):round(b*SR)].copy(); n=SR//125; r=np.linspace(0,1,n); gh=c(4.40,4.52+n/SR); x=round(.35*SR)
    y=c(4.52,4.63); aa=librosa.util.fix_length(librosa.effects.time_stretch(np.pad(y,2048,mode="reflect"),rate=len(y)/x,n_fft=1024,hop_length=128)[round(2048*x/len(y)):],size=x)
    gh[-n:]*=1-r; aa[:n]*=r; o=v.copy(); e=round(4.63*SR); st=e-x-(len(gh)-n); o[round(4.19*SR)-n:e]=0; o[st:st+len(gh)]+=gh; o[e-x:e]+=aa; return o
for name,n,end in (("chorus-4A","song_t1b",8.9),("chorus-4B","song_t4a",8.9),("chorus-4C","song_t1a",8.9)):
    v,_=librosa.load(D+n+"_vox.wav",sr=SR); b,_=librosa.load(D+n+"_band.wav",sr=SR)
    ws=[(x["word"],round(float(x["start"]),2),round(float(x["end"]),2)) for q in hear(v)["segments"] for x in q["words"]]; print(name,ws[:9])
    if n=="song_22": v=hold(v)
    v=s.filt(v,"high",140); v=v+.7*s.filt(v,"high",2500); e=np.sqrt(np.maximum(uniform_filter1d(v**2,SR//25),0))+1e-4; v*=(e/e.max())**-.4
    k=round(end*SR); v,b=v[:k],b[:k]; r=lambda z:np.sqrt((z[np.abs(z)>.05*np.abs(z).max()]**2).mean()); x=v/r(v)*.2+s.filt(b/r(b)*.09,"low",5000,4); x=s.filt(x,"low",8000,4); x[-SR//4:]*=np.linspace(1,0,SR//4)
    sf.write(D+"../music/"+name+".wav",x*.6/np.abs(x).max(),SR); sf.write(D+"_s.wav",x*.6/np.abs(x).max(),SR); sp.run(["ffmpeg","-v","error","-y","-i",D+"_s.wav","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-b:a","192k",P+name+".mp3"],check=True)
    print("   heard:"," ".join(q["text"] for q in hear(x/np.abs(x).max()*.8)["segments"]))
