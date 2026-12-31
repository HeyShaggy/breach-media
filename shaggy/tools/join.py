import json,base64,re,hashlib,glob
D='/tmp/claude-tool-results/5e98fa79-4519-50f4-9dc4-8c254ee5708d/'
ids="bcgcnicrbctp gvuivdenlnbr uhksgwfaqiiv dbhcuyidoipw jwuifjkrcdin fpqjlmntihxe wkegtkwapgie qcaspldmafmx znwnfpbouvpn kroqekpssmtw bffsiirxryqk jnabjclnbcee puxaylmnsvod kvqqzrkhbtht gmybodqfwtsp kdngbsgvjqkx qlgpuexitzdr embrgstujwbj rmxuknkblqze nrcckxsdyklt empjmfryepvz piyaaciajthh ihsydtfuqmzj bhdcckowylyf uqsyptiakyid ddnewmwvidiu gcybigaigrro zdclnssqfvoo ixjehgebnbrz ngbtmldouolx prcedbqovxpa qhrsckqcvhmi".split()
out=b''
for i in ids:
    f=glob.glob(D+f'*javascript_tool-{i}-*.txt')[0];t=''.join(x.get('text','') for x in json.load(open(f)))
    out+=base64.b64decode(re.search(r'@@([A-Za-z0-9+/=]+)@@',t).group(1))
print(len(out),hashlib.sha256(out).hexdigest()[:24]);open('raw/blob.bin','wb').write(out)
idx="""fridge 4884 742 1493701 1609090
book 4326 1494443 1750302 1750302
book 4332 3244745 478156 1886583
press2 4764 3722901 1931275 2377252
bed 4926 5654176 1151607 1228759
shoot 2532 6805783 2487393 3804917
shoot 2550 9293176 2954084 2954084
s2 2568 12247260 2235179 3776601
s2 2586 14482439 2257853 2257853
shoot1_a 0 16740292 895817 895817
shoot2_a 0 17636109 499850 499850
fridge_a 0 18135959 366594 366594"""
init=out[:742]
for l in idx.splitlines():
    n,t,at,have,full=l.split();at,have,full=int(at),int(have),int(full);x=out[at:at+have]
    if n.endswith('_a'):open(f'raw/{n}.bin','wb').write(x);continue
    open(f'raw/{n}_{t}.mp4','wb').write(init+x+b'\0'*(full-have))
