"""Independent cold reopen after actual grounded native pair; never Nexuz."""
import base64,hashlib,json,pathlib,re,struct,subprocess,sys
build=pathlib.Path('build698').resolve()
base=pathlib.Path('pair-evidence').resolve()
mode=sys.argv[1]
cg=pathlib.Path(sys.argv[2])
assert mode in ('off','on') and cg.parent==pathlib.Path('/sys/fs/cgroup') and cg.name.startswith('pnx-r16-')
root=build/('paired-'+mode)
marker=root/'.pnxterra-stage695-cloud-test'
assert marker.is_file() and not marker.is_symlink() and marker.read_text()=='PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(root)+'\n'
pair={m:json.loads((base/m/'result.json').read_text()) for m in ('off','on')}
a,b=pair['off'],pair['on']
common=sorted(set(a['raw'])&set(b['raw'])&set(a['acks'])&set(b['acks']),key=lambda k:tuple(map(int,k.split(','))))
targets=[k for k in common if a['raw'][k]==b['raw'][k] and a['acks'][k]==b['acks'][k] and a['raw'][k][0]>0][:12]
assert len(targets)>=9 and not pair[mode]['walError'] and not pair[mode]['rawError'] and not pair[mode]['durableError']
d=pair[mode]
wals=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'))
assert len(wals)==1
wal=wals[0].resolve()
receipt=wal.with_name(wal.name+'.generation-policy')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=sha(wal)
assert sha(receipt)==d['policyAfter']==d['policyBefore']
world=None
# The fresh driver independently CRC-checked every frame. Obtain exact native
# world-key bytes from the first ACK here; never assume name or infer policy.
with wal.open('rb') as f:
    while h:=f.read(8):
        magic,n=struct.unpack('>II',h);assert magic==0x50584a31 and n>=14
        payload=f.read(n);tail=f.read(4);assert len(payload)==n and len(tail)==4
        if payload[1]==4:
            ln=struct.unpack_from('>i',payload,10)[0]
            assert 0<ln<=n-14;world=payload[14:14+ln];break
assert world and hashlib.sha256(world).hexdigest()==receipt.read_text().splitlines()[2]
out=base/mode
expected=out/'stage723-cold-fixed.tsv'
expected.write_text(base64.b64encode(world).decode()+'\n'+'\n'.join(k.replace(',','\t')+'\t'+d['acks'][k] for k in targets)+'\n')
adapter=root/'plugins/PNX-Terra-1.0.0.jar'
core=root/'powernukkitx.jar'
cp=':'.join((str(build/'stage723/contracts'),str(adapter),str(core)))
native=['bash','-ec','printf "%s\\n" "$$" | sudo tee "$1/cgroup.procs" >/dev/null; test "$(cat /proc/$$/cgroup)" = "0::/${1##*/}"; shift; exec "$@"','pnx-cgroup',str(cg)]
with (out/'stage723-cold.log').open('wb') as log:
    subprocess.run(native+['java','-Xverify:all','-Xmx2560m','-XX:ActiveProcessorCount=3','-cp',cp,'org.powernukkitx.terra.crosschunk.journal.Stage723ColdProbe',str(wal),str(expected),str(d['walFrames']),d['policyAfter']],
        cwd=root,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=420)
assert before==sha(wal) and sha(receipt)==d['policyAfter']
witness=re.findall(r'P121_STAGE723_COLD count=(\d+) sequence=(\d+) exactAckProjection=true(?:\s|$)',(out/'stage723-cold.log').read_text())
assert witness==[(str(len(targets)),str(d['walFrames']))]
(out/'stage723-cold.json').write_text(json.dumps({'targets':targets,'walBefore':before,'walAfter':sha(wal),'receiptAfter':sha(receipt),'ackProjectionExact':True,'nativeJournalColdOnly':True},indent=2))
print('P121_STAGE723_COLD_VERIFIED',mode,len(targets))
