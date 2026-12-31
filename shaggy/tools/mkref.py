# Mummy reference voice: open Kokoro Hindi voice, scolding text, slightly lowered pitch for an older woman
from kokoro_onnx import Kokoro
import soundfile as sf, subprocess
k=Kokoro('/home/claude/kok/kokoro-v1.0.onnx','/home/claude/kok/voices-v1.0.bin')
T="अरे! कितनी बार बोला है तुझे! सारा दिन बस फ़ोन, फ़ोन, फ़ोन! पढ़ाई का नाम नहीं! आने दे तेरे पापा को, आज सब बताऊँगी! सुन रहा है ना तू?"
for v in('hf_beta','hf_alpha'):
    a,sr=k.create(T,voice=v,speed=1.08,lang='hi');sf.write(f'refs/{v}.wav',a,sr);print(v,len(a)/sr,sr)
    for st in(-1.5,-2.5):
        subprocess.run(['rubberband','-q','-p',str(st),f'refs/{v}.wav',f'refs/{v}_{st}.wav'],check=True)
