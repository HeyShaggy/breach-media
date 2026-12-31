import torch,torchaudio,time
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2);m=ChatterboxMultilingualTTS.from_pretrained(device='cpu')
L={'j1':'हाँ मम्मी! जल्दी बोलो!','j2':'मम्मी! गोलियाँ चल रही हैं!'}
for q,(e,c,T,s) in {'x':(1.2,.30,.8,5),'y':(1.7,.26,.85,19),'z':(.9,.38,.72,31)}.items():
    for k,t in L.items():
        torch.manual_seed(s+len(t));w=m.generate(t,language_id='hi',audio_prompt_path='refs/ref_b_panic.wav',exaggeration=e,cfg_weight=c,temperature=T);torchaudio.save(f'vo/{k}_{q}.wav',w.cpu(),m.sr);print(k,q,round(w.shape[-1]/m.sr,2),'s in',flush=True)
print('ALL DONE',flush=True)
