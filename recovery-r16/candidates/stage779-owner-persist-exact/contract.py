import re,sys,pathlib
off,on=(pathlib.Path(p).read_text().splitlines() for p in sys.argv[1:])
assert off==['P121_STAGE779_CONTRACT OFF exact no selected sample']
assert on[-1]=='P121_STAGE779_CONTRACT ON synthetic normal/early/failure/invalid/nonowner exact'
pat=re.compile(r'^P121_STAGE779_PERSIST id=(\d+) startAtMs=(\d+) endAtMs=(\d+) elapsedNs=(\d+) phaseNs=(\d+(?:,\d+){8}) terminal=(\d+) coordinatorReturn=(\d+) originalReturned=(true|false) valid=(true|false)$')
r=[pat.fullmatch(x) for x in on[:-1]]
assert len(r)==4 and all(r)
assert [(int(x[1]),int(x[6]),int(x[7]),x[8],x[9]) for x in r]==[(1,8,2,'true','true'),(2,8,1,'true','true'),(3,2,0,'false','true'),(4,0,0,'false','false')]
for x in r:
 assert 0<int(x[2])<=int(x[3]) and sum(map(int,x[5].split(',')))==int(x[4])
print('P121_STAGE779_SYNTHETIC_PROOF 4 exact rows, default OFF zero, sums exact; not native/runtime acceptance')
