# 9:16 cover: real frame + the episode's own graphics
import os,sys,json
sys.argv=['desi.py','layout.json','out/x','a'];os.environ['STILL']='0'
import desi as D,cairocffi as C,numpy as np,cv2,subprocess
D.K=2.0;D.PW,D.PH=2160,3840;D.GY,D.GH=600,2760
def frame(f,t):
    b=float(f.rsplit('_',1)[1].split('.')[0]);x=subprocess.run(['ffmpeg','-v','error','-ss',str(t-b),'-i',f,'-frames:v','1','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout;return np.frombuffer(x[:1920*1080*3],np.uint8).reshape(1080,1920,3)
def cover(out,src=('raw/fridge_4884.mp4',4886.93),cx=.432,z=1.0):
    K=2.0;x=frame(*src);h0=1080/z;w0=h0*1080/1380;x0=np.clip(cx*1920-w0/2,0,1920-w0);y0=(1080-h0)*.4;M=np.float32([[2160/w0,0,-x0*2160/w0],[0,2760/h0,-y0*2760/h0]]);g=cv2.warpAffine(x,M,(2160,2760),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101)
    g=cv2.LUT(g,D.grade(dict(gamma=1.42,con=.05)));sa=1.2;l=np.array([.2126,.7152,.0722]);g=cv2.transform(g,np.float32(np.eye(3)*sa+(1-sa)*np.tile(l,(3,1))));b=cv2.GaussianBlur(g,(0,0),3);g=cv2.addWeighted(g,1.5,b,-.5,0)
    sf=C.ImageSurface(C.FORMAT_RGB24,2160,3840);c=C.Context(sf);c.scale(K,K);gr=C.LinearGradient(0,0,0,1920)
    for p,q in((0,(1,.42,.10)),(.16,(.93,.16,.42)),(.5,(.2,.04,.3)),(.86,(.2,.04,.3)),(1,(.05,.35,.25))):gr.add_color_stop_rgb(p,*q)
    c.set_source(gr);c.paint();sf.flush();a=np.frombuffer(sf.get_data(),np.uint8).reshape(3840,2160,4);a[600:3360,:,0]=g[:,:,2];a[600:3360,:,1]=g[:,:,1];a[600:3360,:,2]=g[:,:,0];sf.mark_dirty()
    D.src(c,D.PINK);c.rectangle(0,292,1080,8);c.rectangle(0,1680,1080,8);c.fill()
    D.text(c,'AGAR JASON KI MUMMY',540,113,86,D.WHT,shadow=8,maxw=940);D.text(c,'INDIAN HOTI',540,222,112,D.YEL,shadow=9,maxw=960,grad=((1,.97,.6),(1,.65,.1)))
    # big shouting Mummy on the left, Jason caught with the bottle
    import math
    X,Y,HH=262,560,440
    for k in range(3):
        r=HH*.55+20+k*32;c.set_line_cap(C.LINE_CAP_ROUND)
        for col,w in((D.INK,25),(D.YEL,13)):D.src(c,col,1-.18*k);c.set_line_width(w);c.arc(X,Y,r,-math.pi*.10,math.pi*.20);c.stroke()
    D.sprite(c,'mum_angry_1',X,Y,HH,rot=-.05)
    D.text(c,'FRIDGE BAND KAR!',540,1555,196,D.YEL,shadow=18,maxw=1000,rot=-.03,grad=((1,.97,.55),(1,.62,.08)))
    sf.flush();o=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(3840,2160,4)[:,:,:3];o=cv2.resize(o,(1080,1920),interpolation=cv2.INTER_AREA);cv2.imwrite(out,o,[1,94])
cover('out/COVER.jpg')
