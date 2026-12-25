import sys,torch,numpy as np,soundfile as sf,librosa
from demucs.pretrained import get_model; from demucs.apply import apply_model
D="productions/004-janhit-mein-jaari/audio/out/"; m=get_model("htdemucs").cuda().eval()
for n in ("song_t1b","song_t4a","song_t1a"):
    y,_=librosa.load(D+f"music/{n}.wav",sr=44100,mono=False); y=np.atleast_2d(y); y=np.vstack([y,y])[:2]; t=torch.tensor(y).float(); r=t.mean(0); q=(t-r.mean())/r.std()
    o=apply_model(m,q[None].cuda(),shifts=2)[0].cpu()*r.std()+r.mean(); i=m.sources.index("vocals"); sf.write(D+f"test/{n}_vox.wav",o[i].mean(0).numpy(),44100); sf.write(D+f"test/{n}_band.wav",(o.sum(0)-o[i]).mean(0).numpy(),44100); print(n)
