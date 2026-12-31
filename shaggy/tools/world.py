# world.py in out mean_mult range_mult [tilt_db] : change pitch level and liveliness, keep the same speaker
import sys,numpy as np,soundfile as sf,pyworld as pw,librosa,scipy.signal as ss
def shape(x,sr,mean=1.0,rng=1.0,tilt=0.0,warp=1.0):
    x=x.astype(np.float64);f0,t=pw.harvest(x,sr,f0_floor=90,f0_ceil=600,frame_period=5);f0=pw.stonemask(x,f0,t,sr);sp=pw.cheaptrick(x,f0,t,sr);ap=pw.d4c(x,f0,t,sr)
    v=f0>0;m=np.exp(np.log(f0[v]).mean());g=f0.copy();g[v]=np.clip(np.exp(np.log(m*mean)+(np.log(f0[v])-np.log(m))*rng),100,620)
    if warp!=1:
        n=sp.shape[1];ix=np.arange(n)/warp;sp=np.array([np.interp(ix,np.arange(n),r) for r in sp]);
    if tilt:
        fr=np.linspace(0,sr/2,sp.shape[1]);G=10**(tilt*np.clip(np.log2(np.maximum(fr,200)/800),0,2.2)/10);sp=sp*G
    y=pw.synthesize(g,sp,ap,sr,5);return y/np.abs(y).max()*.9
if __name__=='__main__':
    x,sr=sf.read(sys.argv[1]);x=x if x.ndim==1 else x[:,0]
    y=shape(x,sr,float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]) if len(sys.argv)>5 else 0,float(sys.argv[6]) if len(sys.argv)>6 else 1);sf.write(sys.argv[2],y,sr)
