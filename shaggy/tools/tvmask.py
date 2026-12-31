import cv2,numpy as np,subprocess
W,H=1920,1080
p=subprocess.run(['ffmpeg','-v','error','-i','raw/couchall_24.mp4','-vf','fps=8,scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(p[:len(p)//(W*H*3)*W*H*3],np.uint8).reshape(-1,H,W,3);print(F.shape)
G=F.astype(np.float32).mean(3);sd=G.std(0);np.save('tmp/sd.npy',sd)
v=np.clip(sd*4,0,255).astype(np.uint8);cv2.imwrite('fr/ny/sd.jpg',v)
cv2.imwrite('fr/ny/couch0.jpg',F[2]);med=np.median(F[::3],0).astype(np.uint8);cv2.imwrite('fr/ny/med.png',med)
# crop of TV region at full res
cv2.imwrite('fr/ny/tv_a.png',F[2][560:980,600:1230]);cv2.imwrite('fr/ny/tv_sd.png',cv2.resize(v[560:980,600:1230],None,fx=1,fy=1))
