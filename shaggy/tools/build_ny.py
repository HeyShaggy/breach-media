# build_ny.py TAKES.json SPEC.json yt|ig : New Year special (Jason asks Mummy for the party)
import json,sys,itertools
src=open('build.py').read().split('W=(1,1,1)')[0];exec(src)          # rd, tight, VO, LEN, vo()
VR=sys.argv[3] if len(sys.argv)>3 else 'yt'
W=(1,1,1);Y=(1,.85,.2);R=(1,.30,.32);GR=(.35,1,.55);S=[]
def shot(f,t,d,cx,**k):S.append(dict(f=f,t=round(t,3),d=round(d,3),cx=cx,**k));return S[-1]
B='raw/bridgeall_4080.mp4';CL='raw/club_2562.mp4';YA='raw/yacht_2118.mp4';CO='raw/couchall_24.mp4';HIT=4088.27
PH=dict(x=846,y=322,h=560,rot=.06)
now=lambda:sum(s['d'] for s in S)
def call(mood,**k):return dict(st='talk',mood=mood,t0=round(now()+21,2),**{**PH,**k})
# 1 CLUB
L=LEN['nj1'];d=.05+L+.05
shot(CL,2562.0,d,[.60,.585],z=[1.0,1.08],y1=.885,gamma=1.34,sat=1.02,spd=round(min(1.0,1.60/d),3),hit=[.0],vo=[vo('nj1',.05,'jas')],call=call('sweet'),sfx=[['club',.0,.48,round(d,3)]],labels=[[0,'PARTY MEIN JAUN?',Y,None,dict(now=1)]])
# 2 NAHI
L=LEN['nm1'];d=.05+L+.12;h2,h3=round(.05+L*.33,3),round(.05+L*.66,3)
shot(CL,2563.50,d,[.50,.50],z=[1.10,1.16],y1=.885,gamma=1.1,sat=.10,freeze=99,hit=[.0],shake=[.0,h2,h3],flash=[.0],vo=[vo('nm1',.05)],slam=dict(at=-.02,h=860,y=610,steps=[[h2,1.16],[h3,1.34]],**{'from':[846,280,200]}),sfx=[['scratch',-.10,.7],['boom',.0,.8],['boom',h2,.8],['boom',h3,1.0]],labels=[[.02,'NAHI!',R,h2,dict(s=250,y=1500)],[h2,'NAHI!!',R,h3,dict(s=300,y=1490,r=.04)],[h3,'NAHI!!!',R,None,dict(s=360,y=1475,r=-.05)]])
# 3 YACHT
L=LEN['nj2'];d=.05+L+.05
shot(YA,2121.12,d,[.40,.44],z=[1.0,1.06],y0=.055,gamma=1.12,spd=round(min(1.0,1.20/d),3),vo=[vo('nj2',.05,'jas')],call=call('angry'),sfx=[['whoosh',-.08,.5]],labels=[[.05+L*.10,'SAB JA RAHE HAIN!',W,None,dict(w=900,s=126)]],**{'in':1},out=1)
# 4 HOT TUB = the well
L=LEN['nm2'];d=.05+L+.10
shot(YA,2118.10,d,[.50,.52],z=[1.0,1.14],y0=.055,gamma=1.18,spd=round(min(1.0,1.98/d),3),hit=[round(.05+L*X4,3)] if (X4:=.62) else [],vo=[vo('nm2',.05)],call=call('angry',h=640,y=350),sfx=[['boom',.05+L*X4,.7]],labels=[[.05+L*.30,'KUEN MEIN?!',Y,round(.05+L*X4,3)],[round(.05+L*X4,3),'TU BHI KOODEGA?!',R]],**{'in':1})
# 5-9 BRIDGE: one continuous take, he argues on the phone, hits a truck, hangs on the rail, falls
L5,L6=LEN['nm3'],LEN['nj4'];d6=.05+L6+.02;d5=.08+L5+.06;t6=HIT-d6;t5=t6-d5
shot(B,t5,d5,[.505,.505],z=[1.0,1.06],y0=.09,gamma=1.34,flash=[.0],vo=[vo('nm3',.08)],call=call('sweet'),sfx=[['engine',.0,.8,round(d5+d6,3)],['pop',.08+L5*.50,.6]],labels=[[round(.08+L5*.46,3),'8 BAJE TAK GHAR!',Y]])
shot(B,t6,d6,[.505,.505],z=[1.06,1.15],y0=.09,gamma=1.34,vo=[vo('nj4',.05,'jas')],call=call('sweet'),sfx=[['skid',d6-.20,.55]],labels=[[round(.05+L6*.30,3),'PARTY 12 BAJE HAI!',R]])
e7=4089.38;s7=1.12;d=(e7-HIT)/s7
shot(B,HIT,d,[.56,.47],z=[1.05,1.0],y0=.09,gamma=1.42,spd=s7,hit=[.0],flash=[.0,.06],shake=[.0,.16,.34],call=call('angry'),sfx=[['crash',.0,1.0],['clank',.42,.8],['door',.62,.8]],labels=[[.02,'DHADAAAM!!',Y,.78,dict(s=170)]])
L=LEN['nm4'];d=.12+L+.02
shot(B,e7,d,[.48,.47],z=[1.02,1.10],cy=.62,y0=.09,gamma=1.42,spd=round(min(1.05,1.36/d),3),vo=[vo('nm4',.12)],call=call('angry',h=640,y=350),sfx=[['creak',.0,.55]],labels=[[round(.12+L*.18,3),'TV PE DEKH LE!',Y]])
t9=e7+d*S[-1]['spd'];e9=4092.70;s9=1.62;d=(e9-t9)/s9
shot(B,t9,d,[.46,.545],z=[1.06,1.0],y0=.09,gamma=1.42,spd=s9,sfx=[['fall',.0,.95,round(d,3)]])
d=.92;shot(B,e9,d,[.50,.47],z=[1.0,1.05],y0=.09,gamma=1.45,spd=1.35,hit=[.0],shake=[.0,.12],sfx=[['splash',.0,1.0],['glub',.42,.8]],labels=[[.0,'CHHAPAAK!',W,None,dict(s=170)]])
# 10 COUCH: our countdown on his TV
n,st=.0,.5;hny=n+3*st;d=hny+.62;tv=dict(n3=n,step=st,hny=hny,hat=1,blow=[[hny+.26,.62]])
shot(CO,24.2,d,[.3755,.3755],z=[.875,.90],cy=1.0,gamma=1.5,js=205,tv=dict(tv),sfx=[['beep',.0,.55,.13,1],['beep',st,.55,.13,1],['beep',2*st,.55,.13,1],['beepH',hny,.5,.5,1],['crowd',hny+.02,1.0,2.4,1],['fw',hny-.20,.8,1.5,1],['fw',hny+.22,.7,1.5,1],['fw',hny+.62,.6,1.5,1],['blower',hny+.26,.62,.62]])
La,Lb=LEN['nm5a'],LEN['nm5b'];b0=.05+La+.22;off=b0+Lb+.03;d2=off+.66
shot(CO,24.2+d,d2,[.3755,.3755],z=[.90,.925],cy=1.0,gamma=1.5,js=205,tv=dict(tv,u0=round(d,3),off=round(d+off,3),dark=round(d+off,3),blow=[[hny+.26,.62],[round(d+off+.20,3),.34]]),vo=[vo('nm5a',.05),vo('nm5b',b0)],face=dict(at=.0,x=790,y=292,h=420,mood='sweet',turn=round(b0-.03,3)),sfx=[['pop',.0,.6],['tvoff',off,.9],['blower',off+.20,.40,.34]],labels=[[round(b0+Lb*.30,3),'AB SO JA!',Y]])
# 11 END
L7=LEN['nm6'+VR[0]];b0=.10;d=b0+L7+.46
shot(CO,28.0,d,[.3755,.3755],z=[.93,1.0],cy=1.0,gamma=1.1,soft=14,js=205,tv=dict(tv,u0=3.0),hit=[.0],vo=[vo('nm6'+VR[0],b0)],end=dict(btn=round(b0+L7*.36,3),press=round(L7*.58,3),text='SUBSCRIBE KAR!' if VR=='yt' else 'FOLLOW KAR!',col=(.92,.10,.14) if VR=='yt' else (.0,.45,.95)),sfx=[['whoosh',-.06,.6],['pop',b0+L7*.36,.6],['tick',b0+L7*.94,.9],['ding',b0+.03+L7*.94,.9]],labels=[[.08,'AUR TU?!',W,round(b0+L7*.34,3),dict(y=1470,s=170)]])
T=[0]+list(itertools.accumulate(s['d'] for s in S))
json.dump(dict(title=['NEW YEAR PARTY vs','INDIAN MUMMY'],bpm=118,seed=5,sat=1.15,shots=S,mute=[[0,T[2]-.02],[T[6]-.25,T[12]]]),open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
for i,s in enumerate(S):print(i,'%.2f'%T[i],'d %.2f'%s['d'],s['f'][4:-4],'src %.2f-%.2f'%(s['t'],s['t']+s['d']*s.get('spd',1)),[v['f'][3:-4] for v in s.get('vo',[])])
print('TOTAL %.2f'%T[-1])
