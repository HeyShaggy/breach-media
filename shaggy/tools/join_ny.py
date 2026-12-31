import json,base64,re,hashlib,glob
D='/tmp/claude-tool-results/5e98fa79-4519-50f4-9dc4-8c254ee5708d/'
first="jyascjticdxh ukkimzgwvpjn gkbnyxchdsgq tsttbmufqqgs ppbdnaxvayzh ofdxgyqnxxey omemttrtulsz ggvjonlmnuhv drwkjkgbdpta fvmabgadjind".split();P={}
rd=lambda f:''.join(x.get('text','') for x in json.load(open(f)))
B=lambda t:base64.b64decode(re.search(r'@@([A-Za-z0-9+/=]+)@@',t).group(1))
for i,k in enumerate(first):P[i]=B(rd(glob.glob(D+f'*javascript_tool-{k}-*.txt')[0]))
for f in glob.glob(D+'*javascript_tool-*.txt'):
    t=rd(f);m=re.search(r'##NY(\d+)##',t)
    if m:P[int(m.group(1))]=B(t)
print(sorted(P)==list(range(29)));out=b''.join(P[i] for i in range(29));print(len(out),hashlib.sha256(out).hexdigest()[:24]=='918cd3259c1b7f1b76f406ed')
I={}
for l in """init_C 0 742 742
init_A 742 742 742
init_D 1484 742 742
club_2562 2226 1117826 4036637
yacht_2118 1120052 2974121 3782957
bridge_4080 4094173 2653924 2653924
bridge_4086 6748097 3221568 3221568
bridge_4092 9969665 3027445 4699500
couch_24 12997110 2125452 2125452
couch_30 15122562 1591104 1591104""".splitlines():
    n,a,h,f=l.split();a,h,f=int(a),int(h),int(f);x=out[a:a+h]
    if n.startswith('init'):I[n[-1]]=x;continue
    s={'club':'A','yacht':'A','bridge':'C','couch':'D'}[n.split('_')[0]];open(f'raw/{n}.mp4','wb').write(I[s]+x+b'\0'*(f-h))
