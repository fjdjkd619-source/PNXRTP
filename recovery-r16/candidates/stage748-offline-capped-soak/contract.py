#!/usr/bin/env python3
"""Stage748 exact fixture-only delta and geometry contracts; no native execution."""
import ast,hashlib,json,subprocess
from pathlib import Path
CHANGES=json.loads(r'''[["seed=int(sys.argv[5]);assert seed in (999,20261228)\norder=(False,True) if seed==999 else (True,False)\n# Reverse both Stage742 orders; compare only within a same-runner seed pair.","seed=int(sys.argv[5]);assert seed==999\nprior_report_path=Path(sys.argv[6]).resolve()\norder=(True,False)\n# Representative slower seed999, reverse Stage747 order; compare only within the same runner.\nRADIUS=192\nCURSOR_COUNT=441\nFRESH_DEADLINE=3000\nCOLD_DEADLINE=900\nr=RADIUS//16\nEXPECTED_CURSOR={f'{x},{z}' for x in range(-r,r+1) for z in range(-r,r+1) if x*x+z*z<=r*r}\nassert len(EXPECTED_CURSOR)==CURSOR_COUNT"],["assert os.environ.get(\"GITHUB_ACTIONS\")==\"true\", \"Stage747 may run only in isolated GitHub Actions fixtures\"","assert os.environ.get(\"GITHUB_ACTIONS\")==\"true\", \"Stage748 may run only in isolated GitHub Actions fixtures\""],["assert candidate.is_file() and sha(candidate)=='058eefcd837c17d57c656e9e15e0634566c61f9a4a2348dad625b3dc3eab3e14'","assert candidate.is_file() and sha(candidate)=='058eefcd837c17d57c656e9e15e0634566c61f9a4a2348dad625b3dc3eab3e14'\nassert prior_report_path.is_file() and sha(prior_report_path)=='228377b40e8d042ba70a88c5bc180500e47cf3818332bd4902bd6e5d0d0cea1d'\nprior=json.loads(prior_report_path.read_text())\nassert prior['seed']==999 and prior['exactFreshRawAckCommon']==113 and not prior['productionAcceptance']\nprior_durable=prior['arms']['on']['fresh']['nativeDurability']\nprior_off=prior['arms']['off']['fresh']['nativeDurability']\nassert prior_durable['acks']==prior_off['acks'] and prior_durable['raw']==prior_off['raw'] and prior_durable['receiptSha256']==prior_off['receiptSha256']\nassert len(prior_durable['acks'])==len(prior_durable['raw'])==113 and set(prior_durable['acks'])==set(prior_durable['raw'])<=EXPECTED_CURSOR"],["nexuz-bench-stage747-","nexuz-bench-stage748-"],["group.name.startswith('pnx-r16-stage747-')","group.name.startswith('pnx-r16-stage748-')"],["group=CGROOT/f\"pnx-r16-stage747-","group=CGROOT/f\"pnx-r16-stage748-"],["P121_STAGE747_CGROUP_ATTACHED; shift","P121_STAGE748_CGROUP_ATTACHED; shift"],["rows.count('P121_STAGE747_CGROUP_ATTACHED')","rows.count('P121_STAGE748_CGROUP_ATTACHED')"],["'radiusBlocks':96,'expectedUniqueCursorTargets':113","'radiusBlocks':RADIUS,'expectedUniqueCursorTargets':CURSOR_COUNT"],["'rtpgen radius 96'","f'rtpgen radius {RADIUS}'"],["end=begin+900","end=begin+(FRESH_DEADLINE if phase=='fresh' else COLD_DEADLINE)"],["assert record['persistedObservations']>=113,record","assert record['persistedObservations']>=CURSOR_COUNT,record"],["                expected={f'{x},{z}' for x in range(-6,7) for z in range(-6,7) if x*x+z*z<=36}\n                actual=record['nativeDurability'];assert len(expected)==113 and expected==set(actual['raw'])==set(actual['acks'])","                actual=record['nativeDurability'];assert len(EXPECTED_CURSOR)==CURSOR_COUNT and EXPECTED_CURSOR==set(actual['raw'])==set(actual['acks'])\n                # Preserve exact raw/ACK across the inner 113 previously observed targets, not merely within this pair.\n                assert actual['receiptSha256']==prior_durable['receiptSha256'] and actual['ackWorlds']==prior_durable['ackWorlds']\n                assert {k:actual['raw'][k] for k in prior_durable['raw']}==prior_durable['raw']\n                assert {k:actual['acks'][k] for k in prior_durable['acks']}==prior_durable['acks']\n                record['priorStage747InnerRawAckExact']=len(prior_durable['raw'])"],["assert a['raw']==b['raw'] and a['acks']==b['acks'] and len(a['raw'])>=113","assert a['raw']==b['raw'] and a['acks']==b['acks'] and len(a['raw'])==CURSOR_COUNT"],["Order-balanced exact Stage738 plugin and actual 3CPU quota/6GiB cgroup/0 swap, sequential same runner both speed4 within each seed; no clients/foreground/Nexuz/mobile/production claim","Larger representative seed999 offline radius192 circle441 soak, exact Stage738 plugin and actual 3CPU quota/6GiB cgroup/0 swap, sequential same runner both speed4; no clients/foreground/Nexuz/mobile/production claim"],["'exactFreshRawAckCommon':len(a['raw']),'offEntriesPerSecond'","'exactFreshRawAckCommon':len(a['raw']),'priorStage747InnerRawAckExact':x['priorStage747InnerRawAckExact']==y['priorStage747InnerRawAckExact']==113,'radiusBlocks':RADIUS,'offEntriesPerSecond'"],["paired-stage747.json","paired-stage748.json"],["P121_STAGE747_OFFLINE_PAIR","P121_STAGE748_OFFLINE_PAIR"],["'priorStage747InnerRawAckExact':x['priorStage747InnerRawAckExact']==y['priorStage747InnerRawAckExact']==113,","'priorStage747InnerRawAckExact':x['priorStage747InnerRawAckExact'],"],["assert a['raw']==b['raw'] and a['acks']==b['acks'] and len(a['raw'])==CURSOR_COUNT","assert a['raw']==b['raw'] and a['acks']==b['acks'] and len(a['raw'])==CURSOR_COUNT\nassert x['priorStage747InnerRawAckExact']==y['priorStage747InnerRawAckExact']==113"],["assert len(prior_durable['acks'])==len(prior_durable['raw'])==113 and set(prior_durable['acks'])==set(prior_durable['raw'])<=EXPECTED_CURSOR","PRIORS={f'{x},{z}' for x in range(-6,7) for z in range(-6,7) if x*x+z*z<=36}\nassert len(PRIORS)==113 and set(prior_durable['acks'])==set(prior_durable['raw'])==PRIORS and PRIORS<=EXPECTED_CURSOR"]]''')
def verify(source,base):
    assert hashlib.sha1(('blob %d\0'%len(base.encode())).encode()+base.encode()).hexdigest()=='b5dd5dfc5ec3d31381a7d6d74e9d29a637227195'
    assert hashlib.sha256(source.encode()).hexdigest()=='89bfe206785e0c83cb8642a226f71e4c633625f9547137e05d94b8b0b084bd95'
    derived=base
    for old,new in CHANGES:
        assert derived.count(old)==1,old
        derived=derived.replace(old,new,1)
    assert source==derived
    reverse=source
    for old,new in reversed(CHANGES):
        assert reverse.count(new)==1,new
        reverse=reverse.replace(new,old,1)
    assert reverse==base
    original=ast.parse(base);candidate=ast.parse(source)
    def functions(tree):
        return {node.name:ast.dump(node,include_attributes=False) for node in tree.body if isinstance(node,ast.FunctionDef)}
    a,b=functions(original),functions(candidate)
    for name in ('sha','exact_replace','crc','stopped_native','status_summary','cgroup_limits','group_snapshot','stopped_group_proof','actual_java_membership'):
        assert a[name]==b[name]
    for name in ('cgroup_read','in_capped_fixture'):
        assert a[name].replace('pnx-r16-stage747-','pnx-r16-stage748-')==b[name]
    r=12
    circle={(x,z) for x in range(-r,r+1) for z in range(-r,r+1) if x*x+z*z<=r*r}
    inner={(x,z) for x in range(-6,7) for z in range(-6,7) if x*x+z*z<=36}
    assert len(circle)==441 and len(inner)==113 and inner<circle
    assert (12,0) in circle and (0,-12) in circle and (12,1) not in circle
    assert all((-x,z) in circle and (z,x) in circle for x,z in circle)
    shell=[n.value for n in ast.walk(candidate) if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'P121_STAGE748_CGROUP_ATTACHED; shift' in n.value]
    assert len(shell)==1;subprocess.run(['bash','-n','-c',shell[0]],check=True)
    print("P121_STAGE748_FIXTURE_DELTA_CONTRACT_PASS exactInverse=true radiusTargets=441 priorInner=113 exactPriorWalParser=true exactQuotaGuard=true nativeNotRun=true")
if __name__=='__main__':
    here=Path(__file__).resolve().parent
    verify((here/'offline-native.py').read_text(),(here.parent/'stage747-offline-capped-repeat'/'offline-native.py').read_text())
