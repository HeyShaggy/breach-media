# remove the small "EXAMINE" button prompt from the book shot (4327.0-4328.45)
import subprocess,numpy as np,cv2
n=int(1.46*60);p=subprocess.run(['ffmpeg','-v','error','-ss','1.0','-i','raw/book_4326.mp4','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(p,np.uint8).reshape(-1,1080,1920,3).copy();print(len(F))
def white(x):h=x.astype(np.int16);mn=h.min(2);mx=h.max(2);return ((mn>150)&(mx-mn<42)).astype(np.uint8)
i0=int((4328.1-4327.0)*60);roi=(850,600,170,60);t=white(F[i0][roi[1]:roi[1]+roi[3],roi[0]:roi[0]+roi[2]]);ys,xs=np.where(t);print('text box',xs.min()+roi[0],xs.max()+roi[0],ys.min()+roi[1],ys.max()+roi[1])
x0,x1,y0,y1=xs.min()+roi[0],xs.max()+roi[0],ys.min()+roi[1],ys.max()+roi[1];T=white(F[i0][y0:y1+1,x0:x1+1]).astype(np.float32);pos={i0:(x0,y0,1.)}
for rng in(range(i0-1,-1,-1),range(i0+1,len(F))):
    px,py=x0,y0
    for i in rng:
        a,b=max(0,px-26),max(0,py-26);w=white(F[i][b:b+T.shape[0]+52,a:a+T.shape[1]+52]).astype(np.float32);r=cv2.matchTemplate(w,T,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(r)
        if v>.42:px,py=a+l[0],b+l[1];pos[i]=(px,py,v)
k=0
for i in range(len(F)):
    if i not in pos:
        near=[j for j in pos if abs(j-i)<=4]
        if not near:continue
        pos_=pos[min(near,key=lambda j:abs(j-i))]
    else:pos_=pos[i]
    px,py,_=pos_;m=np.zeros((1080,1920),np.uint8);s=(slice(py-5,py+T.shape[0]+5),slice(px-6,px+T.shape[1]+6));loc=F[i][s];med=cv2.medianBlur(loc,21);d=np.abs(loc.astype(np.int16)-med).max(2);m[s]=((white(loc)>0)|(d>34)).astype(np.uint8)
    m=cv2.dilate(m,np.ones((5,5),np.uint8));F[i]=cv2.inpaint(F[i],m,5,cv2.INPAINT_TELEA);k+=1
print('cleaned',k,'first/last',min(pos),max(pos))
q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-crf','8','raw/bookclean_4327.mp4'],stdin=subprocess.PIPE);q.stdin.write(F.tobytes());q.stdin.close();q.wait()
