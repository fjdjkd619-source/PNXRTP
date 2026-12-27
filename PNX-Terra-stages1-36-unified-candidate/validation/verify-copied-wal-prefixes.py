#!/usr/bin/env python3
"""Read a STOPPED separately verified WAL; write only new, bounded test fixtures in an empty scratch root."""
import argparse,hashlib,os,pathlib as P,struct,subprocess,tempfile,time
def sha(x):return hashlib.sha256(x).hexdigest()
p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=P.Path);p.add_argument('output',type=P.Path);p.add_argument('--java',required=True,type=P.Path);p.add_argument('--core',required=True,type=P.Path);p.add_argument('--adapter',required=True,type=P.Path);p.add_argument('--profile-force',action='store_true',help='optional JDK FileForce counts on clean replay only')
p.add_argument('--group-derived',action='store_true',help='test-only non-public grouped constructor; production remains conservative')
p.add_argument('--crash-during-replay',action='store_true',help='kill private test child then reopen identical copy with residue; requires --group-derived')
a=p.parse_args()
if a.crash_during_replay and not a.group_derived:p.error('interrupt testing requires isolated grouping mode')
a.output.mkdir(exist_ok=False);source=P.Path(__file__).with_name('RecoverPrefixProbe.java').resolve()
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
for case,cut in [('clean',0),('three-magic-bytes',3),('torn-payload',len(tail)//2),('torn-checksum',len(tail)-1),('complete-interior-crc',0)]+([('interrupted-private-replay',0),('interrupted-ready-replay',0),('post-publish-live-append',0)] if a.crash_during_replay else []):
 doc=prefix+tail[:cut];bad=case=='complete-interior-crc'
 if bad:doc=doc[:mid]+bytes([doc[mid]^0x40])+doc[mid+1:]
 d=P.Path(tempfile.mkdtemp(prefix='copied-wal-'+case+'-',dir=a.output)).resolve()
 (d/'fixture-marker').write_text('isolated-prefix-probe-v1\n'+str(d)+'\n');(d/'fixture.pnxterra.wal').write_bytes(doc)
 cmd=[str(a.java),'-Xms256m','-Xmx2560m','-XX:ActiveProcessorCount=1','-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true','-cp',str(a.adapter.resolve())+os.pathsep+str(a.core.resolve()),str(source),str(d),'1024',str(len(prefix)),sha(prefix),str(cut),'-bad-' if bad else sha(tail[:cut])]
 if case=='post-publish-live-append':cmd.insert(1,'-Dpnxterra.probe.exerciseLiveAppend=true')
 if a.group_derived:cmd.insert(1,'-Dpnxterra.probe.groupDerived=true')
 if case.startswith('interrupted-'):
  pub=d/'fixture.pnxterra.wal.indexes/.ready';private=d/'fixture.pnxterra.wal.indexes/.unpublished'
  fork=list(cmd)
  if case=='interrupted-ready-replay':fork.insert(1,'-Dpnxterra.probe.pauseAfterOpen=true')
  with (d/'interrupted-child.log').open('w') as log:
   child=subprocess.Popen(fork,stdout=log,stderr=subprocess.STDOUT);start=time.monotonic()
   try:
    while time.monotonic()-start<45 and child.poll() is None:
     if (case=='interrupted-private-replay' and private.is_dir() and len(list(private.glob('placements/*/*.idx')))>=8) or (case=='interrupted-ready-replay' and (d/'ready-from-process').is_file()):break
     time.sleep(.005)
    else:raise RuntimeError('did not observe controlled interruption window')
    child.kill();child.wait(timeout=10)
    if child.returncode!=-9 or sha((d/'fixture.pnxterra.wal').read_bytes())!=sha(prefix) or pub.exists()!=(case=='interrupted-ready-replay'):raise RuntimeError('interruption evidence mismatch')
   finally:
    if child.poll() is None:child.kill();child.wait()
  print(case,'prior child SIGKILL=-9, authoritative prefix unchanged; reopening same residue',flush=True)
 if a.profile_force and case=='clean':cmd.insert(1,'-Dpnxterra.probe.profileForce=true')
 result=subprocess.run(cmd,capture_output=True,text=True);(a.output/(case+'.log')).write_text(result.stdout+result.stderr)
 if result.returncode:raise SystemExit(case+' failed; inspect '+str(a.output/(case+'.log')))
 if a.group_derived:
  published=d/'fixture.pnxterra.wal.indexes/.ready'
  if published.exists()!=(not bad and case!='post-publish-live-append'):raise RuntimeError('derived-index publication state mismatch')
 print(case,result.stdout.strip(),flush=True)
