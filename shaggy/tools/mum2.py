import torch,torchaudio,time,sys,os
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2)
m=ChatterboxMultilingualTTS.from_pretrained(device='cpu');print('model ready',flush=True)
L={'m1':'फ़्रिज बंद कर! बिजली मुफ़्त आती है क्या?!',
'm2a':'अरे वाह! किताब?','m2b':'रुक! ये कौन सा सब्जेक्ट है?!',
'm3a':'इतना वज़न उठा लेता है!','m3b':'और गैस का सिलेंडर नहीं उठता तुझसे?!',
'm4a':'फिर सो गया!','m4b':'शर्मा जी के बेटे ने, आज दो बैंक लूट लिए!',
'm5a':'बेटा! आते वक़्त, धनिया ले आना।','m5b':'तो झुक के ले आना!',
'm6a':'मर गया?','m6b':'धनिया लाया?',
'm7a':'और तू! तू क्या देख रहा है?!','m7y':'सब्सक्राइब कर!','m7i':'फ़ॉलो कर!'}
P={'p':('refs/angry1.wav',1.1,.30,.8,11),'q':('refs/angry1.wav',1.6,.26,.85,23),'r':('refs/angry2.wav',.9,.35,.75,37),
   's':('refs/angry1.wav',1.3,.35,.7,41),'t':('refs/angry2.wav',1.3,.30,.8,53),'u':('refs/angry1.wav',.8,.4,.7,67)}
ps=sys.argv[1];only=sys.argv[2].split(',') if len(sys.argv)>2 else list(L)
for q in ps:
    for k in only:
        f=f'vo/{k}_{q}.wav'
        if os.path.exists(f):continue
        ref,e,c,T,s=P[q];t0=time.time();torch.manual_seed(s+len(L[k]))
        w=m.generate(L[k],language_id='hi',audio_prompt_path=ref,exaggeration=e,cfg_weight=c,temperature=T)
        torchaudio.save(f,w.cpu(),m.sr);print(k,q,round(w.shape[-1]/m.sr,2),'s in',round(time.time()-t0),flush=True)
print('ALL DONE',flush=True)
