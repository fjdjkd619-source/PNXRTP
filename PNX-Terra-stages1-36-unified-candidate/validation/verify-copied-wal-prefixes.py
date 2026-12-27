#!/usr/bin/env python3
"""Read a STOPPED separately verified WAL; write only new, bounded test fixtures in an empty scratch root."""
import argparse,hashlib,os,pathlib as P,struct,subprocess,tempfile
def sha(x):return hashlib.sha256(x).hexdigest()
p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=P.Path);p.add_argument('output',type=P.Path);p.add_argument('--java',required=True,type=P.Path);p.add_argument('--core',required=True,type=P.Path);p.add_argument('--adapter',required=True,type=P.Path);p.add_argument('--profile-force',action='store_true',help='optional JDK FileForce counts on clean replay only')
a=p.parse_args();a.output.mkdir(exist_ok=False);source=P.Path(__file__).with_name('RecoverPrefixProbe.java').resolve()
with a.source.open('rb') as f:raw=f.read(4*1024*1024)
offset=0
for seq in range(1,1026):
 if offset+18>len(raw):raise ValueError('input must include 1025 complete frames within 4 MiB')
 magic,n,version,t,sequence=struct.unpack_from('>IIBBQ',raw,offset);end=offset+12+n
 if magic!=0x50584a31 or version!=4 or sequence!=seq or end>len(raw) or n<10:raise ValueError('invalid test source')
 if seq==512:mid=offset+18+3
 if seq==1024:prefix=raw[:end]
 if seq==1025:tail=raw[offset:end]
 offset=end
for case,cut in [('clean',0),('three-magic-bytes',3),('torn-payload',len(tail)//2),('torn-checksum',len(tail)-1),('complete-interior-crc',0)]:
 doc=prefix+tail[:cut];bad=case=='complete-interior-crc'
 if bad:doc=doc[:mid]+bytes([doc[mid]^0x40])+doc[mid+1:]
 d=P.Path(tempfile.mkdtemp(prefix='copied-wal-'+case+'-',dir=a.output)).resolve()
 (d/'fixture-marker').write_text('isolated-prefix-probe-v1\n'+str(d)+'\n');(d/'fixture.pnxterra.wal').write_bytes(doc)
 cmd=[str(a.java),'-Xms256m','-Xmx2560m','-XX:ActiveProcessorCount=1','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-cp',str(a.adapter.resolve())+os.pathsep+str(a.core.resolve()),str(source),str(d),'1024',str(len(prefix)),sha(prefix),str(cut),'-bad-' if bad else sha(tail[:cut])]
 if a.profile_force and case=='clean':cmd.insert(1,'-Dpnxterra.probe.profileForce=true')
 result=subprocess.run(cmd,capture_output=True,text=True);(a.output/(case+'.log')).write_text(result.stdout+result.stderr)
 if result.returncode:raise SystemExit(case+' failed; inspect '+str(a.output/(case+'.log')))
 print(case,result.stdout.strip(),flush=True)
