import subprocess,sys,zipfile,io,json,hashlib,gzip,struct,re,statistics
expected=['e4a9cf616b4b98c590bca05fcaec387c5c20375b16a2c738ef81b7f190b781af','613f6a4ca78377a4c2be7d6b09c91124476e3ad2b11f267353ebdbbf3c9dd272']
H=lambda x:hashlib.sha256(x).hexdigest()
tbl=[]
for n in range(256):
 for i in range(8): n=(n>>1)^(0x82f63b78 if n&1 else 0)
 tbl.append(n)
def crc(data):
 c=0xffffffff
 for b in data:c=tbl[(c^b)&255]^(c>>8)
 return c^0xffffffff
assert crc(b'123456789')==0xe3069283
out={}
for i,u in enumerate(sys.argv[1:]):
 b=subprocess.check_output(['curl','-fsSL',u]); assert H(b)==expected[i];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
 j=json.loads(z.read('pair-evidence/stage745-paired-proof.json')); assert j['functionalPaired'] and j['quietOwnerMeasurementComparable'] and not j['selected'] and not j['issues']
 jar=z.read('stage745-output/PNX-Terra-Stage745-TEST.jar');assert H(jar)=='bf26b1fd1a23fd6996333e04567421f234c2b11d877ff0d4e361e964d9a3b2e4'; inner=zipfile.ZipFile(io.BytesIO(jar));assert inner.testzip() is None
 for name,h in [('JournalShardedIndex','7011a7159d0d96ef2f36dbd727aecc44827b5b4be4b0b4fd3f690607d65c380e'),('LegacyAsciiKey745','d30aa3311f3adaa99b0c265fe3864228d9c5433ccd6a4881366ec6270fcc5645')]: assert H(inner.read('org/powernukkitx/terra/crosschunk/journal/'+name+'.class'))==h
 c0=[l for l in z.read('pair-evidence/contract-frozen.log').decode().splitlines() if l.startswith('CONTRACT ')];s0=z.read('pair-evidence/native-shard-frozen.log'); assert b'CONTRACT PASS' in s0 and len(c0)==3
 for arm in ['off','on','on-quiet']:
  assert c0==[l for l in z.read('pair-evidence/contract-'+arm+'.log').decode().splitlines() if l.startswith('CONTRACT ')]
  assert s0==z.read('pair-evidence/native-shard-'+arm+'.log')
 aa={}; rr={}; pre={}; metrics={}; phases={}
 for arm in ('off','on'):
  d=json.loads(z.read(f'pair-evidence/{arm}/driver.json'));seed=d['seed']; assert d['cpuAffinity']==[0,1,2] and d['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'}
  assert z.read(f'pair-evidence/{arm}/exit.txt').strip()==b'0';ev=dict(x.split() for x in z.read(f'pair-evidence/{arm}/cgroup-memory-events.txt').decode().splitlines());assert all(ev[k]=='0' for k in ('oom','oom_kill')); peak=int(z.read(f'pair-evidence/{arm}/cgroup-memory-peak.txt')); assert peak<=6442450944
  for p in d['phases']:
   ph=p['phase'];key=(arm,ph);assert p['success'] and p['graceful'] and p['exit']==0; r=p['physicalWalArchive']; summary=p['stoppedWal']; prefix=f'pair-evidence/{arm}/{ph}-stopped-native'
   gz=z.read(prefix+'.wal.gz'); raw=gzip.decompress(gz); pol=z.read(prefix+'.generation-policy'); assert len(raw)==r['rawBytes'] and H(raw)==r['rawSHA256'] and H(gz)==r['gzipSHA256'] and H(pol)==r['policySHA256']; off=frames=0; acks={}
   while off<len(raw):
    magic,n=struct.unpack_from('>II',raw,off); assert magic==0x50584a31 and n>=14 and off+12+n<=len(raw)
    pay=raw[off+8:off+8+n];assert crc(pay)==struct.unpack_from('>I',raw,off+8+n)[0];v,k,seq=struct.unpack_from('>BBq',pay);frames+=1;assert v==4 and seq==frames
    if k==4:
     wl=struct.unpack_from('>i',pay,10)[0];assert pay[14:14+wl].decode()==f'world|{seed}|dimension=0';x,y,dl=struct.unpack_from('>iii',pay,14+wl);dig=pay[26+wl:].decode('ascii');assert dl==64==len(dig) and re.fullmatch('[a-f0-9]{64}',dig);coord=f'{x},{y}';assert coord not in acks or acks[coord]==dig;acks[coord]=dig
    off+=12+n
   assert frames==summary['frames'] and len(acks)==summary['totalAcks']==13 and {k:acks[k] for k in summary['fixedAcks']}==summary['fixedAcks'];aa[key]=acks
   log=z.read(f'pair-evidence/{arm}/{ph}-server.log').decode();rows={}
   for k,line in re.findall(r'P121_STAGE685 (ARMED|GEN_BEGIN|REQUEST|READY|GEN_DONE|JOURNAL|PROOF|MEASURE|DONE) (.*)',log):rows.setdefault(k,[]).append(dict(re.findall(r'(\w+)=([^\s]+)',line)))
   assert len(rows['PROOF'])==len(rows['READY'])==12 and len(rows['MEASURE'])==36
   assert all(x['exact']==x['lighting']==x['available']=='true' and x['pending']=='false' for x in rows['READY'])
   assert all(x['digest']==x['ack']==acks[x['x']+','+x['z']] for x in rows['PROOF'])
   rr[key]={x['x']+','+x['z']:tuple(x[k] for k in ('digest','ack','raw','biome','blockEntities','extra','records','sections')) for x in rows['PROOF']}
   assert len(rr[key])==12 and sum(int(x[-2]) for x in rr[key].values())>=100
   pr=re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',log);fixedpre={x+','+y:(n,dig) for x,y,n,dig in pr if x+','+y in rr[key]};pre[key]=fixedpre
   assert len(fixedpre)==(12 if ph=='fresh' else 0)
   if ph=='cold':
    for tok in ('prepared','persisted'):
     for x,y in re.findall(r'Cross-chunk target '+tok+r' chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]',log):assert x+','+y not in rr[key]
   marks=re.findall(r'^P121_STAGE745_KEY_DECODE path=(\w+) enabled=(\w+) tid=(\d+)$',log,re.M);assert len(marks)==1 and marks[0]==('ascii' if arm=='on' else 'legacy',str(arm=='on').lower(),rows['GEN_BEGIN'][0]['ownerTid'])
   assert all(all(x[k]=='0' for k in ('inFlight','pending','suspended')) and x['digest']==rr[key][x['x']+','+x['z']][0] and x['ownerTid']==marks[0][2] for x in rows['MEASURE'])
   stats={k:[sum(int(x[k]) for x in rows['MEASURE']),statistics.median(int(x[k]) for x in rows['MEASURE'])] for k in ('wallNs','cpuNs','allocBytes')};metrics[key]=stats;phases[str(key)]={'frames':frames,'rawBytes':len(raw),'rawSHA':H(raw),'policySHA':H(pol),'fullAckMapSHA':H(json.dumps(acks,sort_keys=True).encode()),'recordSum':sum(int(x[-2]) for x in rr[key].values()),'metrics':stats,'gen':rows['GEN_DONE'][0],'peak':peak,'driverWall':p['wallSeconds']}
 assert all(m==rr[('off','fresh')] for m in rr.values()) and pre[('off','fresh')]==pre[('on','fresh')];assert all(aa[(arm,'fresh')]==aa[(arm,'cold')] for arm in ('off','on'))
 assert aa[('off','fresh')]==aa[('on','fresh')]
 out[str(seed)]={'artifactSHA':H(b),'phases':phases,'fixedRawAckEqual':True,'freshPrephysicsEqual':True,'fullACKMapAll4Equal':True,'statistics':j['statistics']}
print(json.dumps(out))
