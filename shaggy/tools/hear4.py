# transcript with word times, pitch, and speech quality (DNSMOS) for each take
import sys,subprocess,numpy as np,librosa,os,warnings;warnings.filterwarnings('ignore')
from faster_whisper import WhisperModel
import onnxruntime as ort,speechmos
P=os.path.dirname(speechmos.__file__)+'/dnsmos_models/sig_bak_ovr.onnx';ses=ort.InferenceSession(P,providers=['CPUExecutionProvider'])
def mos(x):
    n=int(9.01*16000);y=np.tile(x,int(np.ceil(n/len(x))))[:n].astype(np.float32)[None];s,b,o=ses.run(None,{'input_1':y})[0][0]
    f=lambda c,v:np.poly1d(c)(v);return f([-0.08397278,1.22083953,0.0052439],s),f([-0.06766283,1.11546468,0.04602535],o)
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=2)
for f in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(x,language='hi',beam_size=5,word_timestamps=True,condition_on_previous_text=False);w=[(y.word.strip(),y.start,y.end) for z in s for y in (z.words or [])]
    end=w[-1][2] if w else len(x)/16000;z=x[:int((end+.15)*16000)]
    f0=librosa.yin(z,fmin=110,fmax=520,sr=16000,frame_length=1024);e=librosa.feature.rms(y=z,frame_length=1024,hop_length=256)[0][:len(f0)];g=f0[:len(e)][e>e.max()*.2];sg,ov=mos(z)
    print('%-9s %.2fs f0 %d/%d mos %.2f/%.2f |'%(f.split('/')[-1][:-4],len(x)/16000,np.median(g),np.percentile(g,90),sg,ov),' '.join('%s[%.2f-%.2f]'%q for q in w),flush=True)
