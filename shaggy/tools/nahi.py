import torch,torchaudio,time
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2);m=ChatterboxMultilingualTTS.from_pretrained(device='cpu')
i=0
for t in ('नहीं!!! नहीं! नहीं!','नहीं!!! कोई पार्टी नहीं!'):
    for ref,e,c,T,s in (('refs/angry1.wav',1.8,.22,.9,3),('refs/angry1.wav',1.3,.30,.8,17),('refs/angry2.wav',1.6,.28,.85,29)):
        t0=time.time();torch.manual_seed(s);w=m.generate(t,language_id='hi',audio_prompt_path=ref,exaggeration=e,cfg_weight=c,temperature=T);f=f'vo/nah{i}.wav';torchaudio.save(f,w.cpu(),m.sr);print(f,t,round(w.shape[-1]/m.sr,2),'s in',round(time.time()-t0),flush=True);i+=1
print('ALL DONE')
