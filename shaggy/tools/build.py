# build.py TAKES.json SPEC.json : trims every line, then builds the shot list from the real voice lengths
import json,sys,subprocess,numpy as np,soundfile as sf,itertools
TK=json.load(open(sys.argv[1]));SR=48000
def rd(f,a=None,b=None):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error',*(['-ss',str(a)] if a else []),*(['-to',str(b)] if b else []),'-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64);return x
def tight(key):
    c=TK[key];f=c['f'];w=rd(f,c.get('a'),c.get('b'));gap=c.get('gap',.16);thr=c.get('thr',.055);k=int(.02*SR);r=np.sqrt(np.convolve(w**2,np.ones(k)/k,'same'));on=r>r.max()*thr;E=np.where(np.diff(np.r_[0,on.astype(int),0])!=0)[0].reshape(-1,2);G=[]
    for a,b in E:
        if b-a<.03*SR:continue
        if G and a-G[-1][1]<=(gap+.08)*SR:G[-1][1]=b
        else:G.append([a,b])
    p=int(.045*SR);fd=int(.012*SR);o=[]
    for i,(a,b) in enumerate(G):
        x=w[max(0,a-p):min(len(w),b+p)].copy();x[:fd]*=np.linspace(0,1,fd);x[-fd:]*=np.linspace(1,0,fd);o.append(x)
        if i<len(G)-1:o.append(np.zeros(max(0,int(gap*SR)-2*p)))
    y=np.concatenate(o);out=f'vt/{key}.wav';sf.write('/tmp/_t.wav',y,SR);tp=c.get('tempo',1.);pt=c.get('pitch',1.)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_t.wav','-af',f'rubberband=tempo={tp}:pitch={pt}:formant=preserved' if tp!=1 or pt!=1 else 'anull',out],check=True)
    y,_=sf.read(out);r=np.sqrt(np.convolve(y**2,np.ones(k)/k,'same'));v=np.where(r>r.max()*.06)[0]/SR;return out,float(v[0]),float(v[-1])
VO={k:tight(k) for k in TK};LEN={k:v[2]-v[1] for k,v in VO.items()}
def vo(k,start,who='mum',**kw):
    f,a,b=VO[k];return dict(f=f,at=round(start-a,3),end=round(b+.06,3),who=who,**kw)
W=(1,1,1);Y=(1,.85,.2);R=(1,.30,.32);GR=(.35,1,.55);S=[];X=dict(cyl=.50,dh=.55)
def shot(f,t,d,cx,**k):S.append(dict(f=f,t=round(t,3),d=round(d,3),cx=cx,**k));return S[-1]
# 1 FRIDGE: first frame = head in the open fridge, Mummy already shouting
L=LEN['m1'];d=.05+L+.10
shot('raw/fridge_4884.mp4',4886.88,d,[.430,.398],z=[1.0,1.05],spd=round(min(1.0,2.20/d),3),gamma=1.36,hit=[],shake=[.02],vo=[vo('m1',.05)],sfx=[['door',(4887.80-4886.88)/min(1.0,2.20/d),.55]],face=dict(on=1,h=290,x=888,y=188),labels=[[0,'FRIDGE BAND KAR!',Y,None,dict(now=1)]],out=1)
# 2 BOOK
L=LEN['m2a'];d=.10+L+.07
shot('raw/bookclean_4327.mp4',4328.42-d,d,[.449,.455],z=[1.10,1.22],cy=.70,gamma=1.12,vo=[vo('m2a',.10)],face=dict(mood='sweet',at=0),sfx=[['whoosh',-.10,.5]],**{'in':1})
L=LEN['m2b'];d=.08+L+.20;w=.45*L
shot('raw/book_4326.mp4',4329.05,d,[.537,.533],z=[1.0,1.12],cy=.42,gamma=1.55,blur=.26,hit=[.06+w],vo=[vo('m2b',.08)],face=dict(on=1),sfx=[['scratch',-.20,.55]],labels=[[.08+w,'KAUNSA SUBJECT?!',Y]],out=1)
# 3 BENCH + CYLINDER
La,Lb=LEN['m3a'],LEN['m3b'];b0=.12+La+.12;d=b0+Lb+.16;land=b0+Lb*X.get('cyl',.42)
shot('raw/press2_4764.mp4',4767.45-land,d,[.452,.440],z=[1.0,1.09],gamma=1.24,hit=[land],flash=[land],vo=[vo('m3a',.12),vo('m3b',b0)],cyl=dict(at=round(land,3),x=205,y=1120),face=dict(at=.0),sfx=[['clank',.02,.6],['thud',land,.62]],labels=[[land+.05,'AUR YE?!',Y,None,dict(x=650)]],out=1,**{'in':1})
# 4 BED + FLYING CHAPPAL + SCORE
La,Lb=LEN['m4a'],LEN['m4b'];hit=.08+La+.05;b0=hit+.24;d=b0+Lb+.52
shot('raw/bed_4926.mp4',4926.02,d,[.600,.606],z=[1.0,1.06],gamma=1.30,freeze=round(hit-.02,3),hit=[hit],flash=[hit],vo=[vo('m4a',.08),vo('m4b',b0)],face=dict(at=.0,x=150),chappal=dict(at=round(hit-.46,3),fly=.46,**{'from':[1180,560]},hit=[505,238]),score=dict(at=round(b0+Lb*.44,3),rows=[[round(b0+Lb*.58,3),'SHARMA JI KA BETA','2 BANK',GR],[round(b0+Lb*.97,3),'TU','0 BANK',R]]),sfx=[['spin',hit-.46,.55],['slap',hit,.95],['tick',b0+Lb*.58,.8],['buzz',b0+Lb*.98,.5]],labels=[[0,'PHIR SO GAYA?!',Y,hit+.22]],out=-1,**{'in':-1})
# 5 GUNFIGHT CALL
Lj,Lm=LEN['j1'],LEN['m5a'];ans=.50;d=ans+.06+Lj+.05
shot('raw/shoot_2550.mp4',2551.62,d,[.395,.40],z=[1.06,1.11],cy=1,y1=.944,gamma=1.12,vo=[vo('j1',ans+.06,'jas')],call=dict(st='ring',pop=1,ans=ans),sfx=[['ring',.0,.75],['pick',ans-.02,.7],['gun',.06,.34],['gun',.20,.26],['ric',.34,.7]],**{'in':-1})
t1=2551.62+d
d=.05+Lm+.12;sp=min(1.0,(2555.93-t1)/d);dh=.05+Lm*X.get('dh',.52)
shot('raw/shoot_2550.mp4',t1,d,[.395,.40],z=[1.20,1.28],cy=.80,spd=round(sp,3),y1=.944,gamma=1.12,vo=[vo('m5a',.05,phone=1)],call=dict(st='talk',t0=1),dh=dict(at=round(dh,3),x=215,y=270,h=340),sfx=[['pop',dh,.7],['gun',.05+Lm+.03,.35]])
Lj=LEN['j2'];d=.05+Lj+.08
shot('raw/shoot_2532.mp4',2533.02,d,[.372,.40],z=[1.06,1.12],cy=1,y1=.944,gamma=1.14,hit=[.0],vo=[vo('j2',.05,'jas')],call=dict(st='talk',t0=3,mood='sweet'),sfx=[['gun',.0,.30],['ric',.22,.5],['gun',d-.10,.4]],labels=[[.05+Lj*.28,'GOLIYAAN!!',R]])
L=LEN['m5b'];d=.06+L+.14
shot('raw/s2_2568.mp4',2569.05,d,[.38,.40],z=[1.06,1.13],cy=1,y1=.944,gamma=1.14,vo=[vo('m5b',.06,phone=1)],call=dict(st='talk',t0=5,mood='angry'),sfx=[['ric',.03,.35]],labels=[[.10,'JHUK KE LE AA!',Y]])
# 6 WASTED
d=.78;shot('raw/s2_2586.mp4',2586.12,d,[.628,.655],z=[1.0,1.10],spd=1.65,gamma=1.75,blk=.02,shake=[.0,.16,.34],flash=[.0],call=dict(st='talk',t0=6,mood='sweet'),sfx=[['gun',.0,.75],['gun',.13,.6],['gun',.34,.8]])
La,Lb=LEN['m6a'],LEN['m6b'];a0=.52;b0=a0+La+.26;d=b0+Lb+.20
shot('raw/s2_2586.mp4',2587.56,d,[.5005,.5005],z=[1.0,1.05],gamma=1.20,hit=[.0],vo=[vo('m6a',a0,phone=1),vo('m6b',b0,phone=1)],call=dict(st='talk',t0=7,mood='sweet',to=[730,1085,560,.10,.05]),dh=dict(at=round(b0-.02,3),x=262,y=1120,h=400,q='?',qx=205),sfx=[['boom',.0,.9],['shehnai',.10,.75],['dha',b0+Lb+.03,.7]],labels=[[a0-.05,'MAR GAYA?',W,b0-.06,dict(y=560)],[b0,'DHANIYA LAYA?',Y,None,dict(y=560,s=150)]])
S[-1]['call2']=round(b0,3)
VR=sys.argv[3] if len(sys.argv)>3 else 'yt'
if 'm7a' in LEN:
    La,Lb=LEN['m7a'],LEN['m7'+VR[0]];b0=.08+La+.08;d=b0+Lb+.46
    shot('raw/s2_2586.mp4',2590.0,d,[.5005,.5005],z=[1.05,1.12],gamma=1.1,soft=14,hit=[.0],vo=[vo('m7a',.08),vo('m7'+VR[0],b0)],end=dict(btn=round(b0-.05,3),press=round(Lb*.75,3),text='SUBSCRIBE KAR!' if VR=='yt' else 'FOLLOW KAR!',col=(.92,.10,.14) if VR=='yt' else (.0,.45,.95)),sfx=[['whoosh',-.06,.6],['pop',b0-.05,.6],['tick',b0-.05+Lb*.75,.9],['ding',b0-.02+Lb*.75,.9]],labels=[[.10,'AUR TU?!',W,b0-.10,dict(y=1470,s=170)]])
T=[0]+list(itertools.accumulate(s['d'] for s in S))
i2=2;json.dump(dict(title=['AGAR JASON KI MUMMY','INDIAN HOTI'],bpm=X.get('bpm',116),seed=5,sat=1.15,shots=S,mute=[[0,.10],[T[2]-.20,T[2]+.42],[T[4]+.0,T[4]+.30],[T[5]-.02,T[5]+.52],[T[9],T[11] if len(T)>12 else 99]]),open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
for i,s in enumerate(S):print(i,'%.2f'%T[i],'d %.2f'%s['d'],s['f'][4:-4],'src %.2f-%.2f'%(s['t'],s['t']+s['d']*s.get('spd',1)),[v['f'][3:-4] for v in s.get('vo',[])])
print('TOTAL %.2f'%T[-1])
