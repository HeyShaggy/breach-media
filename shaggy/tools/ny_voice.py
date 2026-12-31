import torch,torchaudio,time,sys,os
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2);m=ChatterboxMultilingualTTS.from_pretrained(device='cpu');print('ready',flush=True)
M={'nm2':'सारे दोस्त कुएँ में कूदेंगे, तो तू भी कूदेगा?!','nm1':'नहीं! बिल्कुल नहीं!','nm3':'अच्छा ठीक है! आठ बजे तक घर आ जाना!','nm4':'तो टीवी पे देख लेना!','nm5':'हैप्पी न्यू ईयर बेटा! चल, अब सो जा!','nm6y':'और तू! नए साल में सब्सक्राइब कर!','nm6i':'और तू! नए साल में फ़ॉलो कर!'}
J={'nj1':'मम्मी! न्यू ईयर पार्टी में जाऊँ?','nj2':'सारे दोस्त जा रहे हैं!','nj3':'हाँ मम्मी!','nj4':'मम्मी! पार्टी ही बारह बजे है!'}
PM={'p':('refs/angry1.wav',1.1,.30,.8,11),'q':('refs/angry1.wav',1.6,.26,.85,23),'s':('refs/angry1.wav',1.3,.35,.7,41),'r':('refs/angry2.wav',.9,.35,.75,37)}
PJ={'x':(1.2,.30,.8,5),'z':(.9,.38,.72,31),'w':(1.5,.32,.78,71)}
for a in sys.argv[1:]:
    who,ps=a.split(':');ps,_,only=ps.partition('=')
    for q in ps:
        for k,t in (M if who=='M' else J).items():
            if only and k not in only.split(','):continue
            f=f'vo/{k}_{q}.wav'
            if os.path.exists(f):continue
            if who=='M':ref,e,c,T,s=PM[q]
            else:ref='refs/ref_b_panic.wav';e,c,T,s=PJ[q]
            t0=time.time();torch.manual_seed(s+len(t));w=m.generate(t,language_id='hi',audio_prompt_path=ref,exaggeration=e,cfg_weight=c,temperature=T);torchaudio.save(f,w.cpu(),m.sr);print(k,q,round(w.shape[-1]/m.sr,2),'s in',round(time.time()-t0),flush=True)
print('ALL DONE',flush=True)
