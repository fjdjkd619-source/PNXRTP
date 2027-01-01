"""Exact Stage714 diagnostics plus Stage717 stable sorted raw byte expectations; no water waiver."""
import sys,json,re,subprocess
from pathlib import Path
root=Path(sys.argv[1]);mode=sys.argv[2];assert mode in ('false','true')
p=Path('recovery-r16/candidates/stage714-coastal-be-diagnostic/analyze.py')
assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()=='411a0abcc8cb3f411177475c66d628090640f591'
# Stage714 intentionally exits red for coastal coverage; preserve its complete report.
status=subprocess.run([sys.executable,str(p),str(root),'off']).returncode
d=json.loads((root/'stage714-diagnostic-proof.json').read_text())
expected=json.loads((Path(__file__).parent/'expected.json').read_text())
core=json.loads((root/'core-proof.json').read_text())
issues=[];observations={}
if not d['diagnosticComparable']:issues.append('Stage714 strict diagnostic input/cold/raw/registry gate red')
if not d['waterCoverageIssues'] or d['originalFunctionalPaired'] or status==0:issues.append('original coastal water coverage red not retained')
for arm in ('a','b'):
    if d['arms'][arm]['driver']['core']!=core['core'] or d['arms'][arm]['driver']['arm']!='off':issues.append(arm+' core or dry flag drift')
    observations[arm]={}
    for phase in ('fresh','cold'):
        raw=(root/arm/(phase+'-server.log')).read_text(errors='replace').splitlines()
        flags=[l for l in raw if 'P121_STAGE717_SORT_MODE ' in l]
        if flags!=['P121_STAGE717_SORT_MODE enabled='+mode]*12:issues.append(arm+'/'+phase+' exact loaded sort flag witness')
        ws=d['captureWitness'][arm][phase];obs={}
        if set(ws)!=set(expected):issues.append(arm+'/'+phase+' missing fixed12')
        for c,v in ws.items():
            w=expected[c];canonicalEqual=v['canonicalDigest']==w['canonicalDigest']
            orderEqual=v['originalOrder']==sorted(v['originalOrder'])
            sortedRawEqual=v['rawDigest']==w['rawSortedDigest']
            countLen=v['nativeCount']==w['entityCount'] and v['length']==w['length']
            obs[c]={'expected':w,'actual':v,'canonicalEqual':canonicalEqual,'sortedRawEqual':sortedRawEqual,'absoluteCoordinateOrderEqual':orderEqual,'countAndLengthEqual':countLen}
            if not canonicalEqual or not countLen:issues.append(arm+'/'+phase+' content drift '+c)
            if mode=='true' and (not sortedRawEqual or not orderEqual):issues.append(arm+'/'+phase+' sorted actual raw digest/order mismatch '+c)
        observations[arm][phase]=obs
for label,v in d['fixedEquivalence'].items():
    for diff in v['mismatches']:
        if not (mode=='false' and label.startswith('cross_') and isinstance(diff,list) and diff[1]=='blockEntities'):issues.append(label+' strict parity mismatch '+str(diff))
report={'scope':'native Stage717 local core stable encoded slice candidate; dry writer OFF both, coastal coverage remains red','sortFlag':mode,'productionAcceptance':False,'originalStage714RC':status,'originalWaterCoverageIssues':d['waterCoverageIssues'],'originalFunctionalPaired':d['originalFunctionalPaired'],'candidateNativeOrderingCompatible':not issues,'issues':issues,'coreProof':core,'fixedEquivalence':d['fixedEquivalence'],'observations':observations}
(root/'stage717-ordering-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE717_RESULT',json.dumps({k:v for k,v in report.items() if k!='observations'},sort_keys=True))
assert not issues,'native stable ordering contract failed'
assert not d['originalIssues'],'original coastal coverage/BE acceptance retained; no release'
