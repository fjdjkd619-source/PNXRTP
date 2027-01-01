"""Exact Stage706 native checks and exact Stage714 capture, normal seeds plus separate original low-water coastal diagnostic."""
import hashlib,json,re,struct,subprocess,sys
from pathlib import Path
root=Path(sys.argv[1]);seed=int(sys.argv[2]);assert seed in (999,20261228,7664610908521684819)
coastal=seed==7664610908521684819
Q=Path('recovery-r16/candidates/stage714-coastal-be-diagnostic')
source=Q/'analyze.py'
assert subprocess.check_output(['git','hash-object',str(source)],text=True).strip()=='411a0abcc8cb3f411177475c66d628090640f591'
assert subprocess.check_output(['git','hash-object',str(Q/'nbt.py')],text=True).strip()=='debb01fe0e65d3f377ce83afdc683c4e1f3bacf1'
s=source.read_text()
def once(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b,1)
# Same Stage706 coordinate function and proof checks; parameterize seed, never move or weaken original coastal.
once("coords=ns['coordinates'](7664610908521684819)","coords=ns['coordinates'](SEED)")
once("get('seed')!=7664610908521684819","get('seed')!=SEED")
once("'seed':'7664610908521684819'","'seed':str(SEED)")
once("coastal diagnostic exact native Stage706 adapter; original coverage remains red, no production or speed claim","seed-parameterized exact native Stage706 checker; original coastal gate unchanged, no production or speed claim")
sys.path.insert(0,str(Q))
old=sys.argv;sys.argv=[str(source),str(root),'on'];rc=0
try:
    exec(compile(s,str(source),'exec'),{'__name__':'stage714_seed_parameterized','SEED':seed})
except AssertionError as e:
    if str(e) not in ('coastal diagnostic evidence invalid','original coastal water/BE acceptance stays red; diagnostic is not release'):raise
    rc=1
finally:sys.argv=old
d=json.loads((root/'stage714-diagnostic-proof.json').read_text())
core=json.loads((root/'core-proof.json').read_text())
archivePath=Path('recovery-r16/evidence/stage717-stable-be-slices-exact-native-evidence.json')
assert subprocess.check_output(['git','hash-object',str(archivePath)],text=True).strip()=='6a540ff52c7d577c1f484244699e9ef9a415f292'
archive=json.loads(archivePath.read_text())
expected=archive['expected']
assert archive['runId']==53205538452 and archive['productionAcceptance'] is False
issues=[];observations={}
def must(ok,msg):
    if not ok:issues.append(msg)
must(d['diagnosticComparable'] and not d['diagnosticIssues'],'Stage714 exact native checker diagnostic red')
must(d['nativeRegistryContractsExact'],'all 20 registry outputs must match both arms/restarts')
if coastal:
    want=[f'{a}/{p}: actual water-rich fixed target coverage absent' for a in ('a','b') for p in ('fresh','cold')]
    must(sorted(d['originalIssues'])==sorted(want) and sorted(d['waterCoverageIssues'])==sorted(want) and rc==1 and not d['originalFunctionalPaired'],'original coastal low-water failure not preserved, or new issue')
else:
    must(rc==0 and not d['originalIssues'] and not d['waterCoverageIssues'] and d['originalFunctionalPaired'],'normal native parity original checker red')
for k,v in d['fixedEquivalence'].items():
    must(v['common']==12 and not v['mismatches'],k+' exact native raw/ACK/biome/extra/record parity mismatch')
for k,v in d['semanticComparisons'].items():
    must(v['common']==12 and all(row['rawEqual'] and row['canonicalEqual'] and row['topLevelOrderEqual'] and not row['semanticDiff'] for row in v['details'].values()),k+' raw/canonical/typed value mismatch')
for arm in ('a','b'):
    driver=d['arms'][arm]['driver']
    must(driver['arm']==('off' if arm=='a' else 'on') and driver['core']==core['core'] and driver['seed']==seed and driver['adapter']=='1ec1f6ebd9d01c8e641e695fed9ab00c985d842944c8dd98330d1ff211af8d37',arm+' exact candidate input flags')
    observations[arm]={}
    for phase in ('fresh','cold'):
        label=arm+'/'+phase
        native=d['arms'][arm][phase]
        flags=[l for l in (root/arm/(phase+'-server.log')).read_text(errors='replace').splitlines() if 'P121_STAGE717_SORT_MODE ' in l]
        must(flags==['P121_STAGE717_SORT_MODE enabled=true']*12,label+' reflected stable sort flag missing')
        ws=d['captureWitness'][arm][phase];obs={}
        must(len(ws)==12,label+' incomplete fixed12 BE witness')
        for c,v in ws.items():
            must(v['originalOrder']==sorted(v['originalOrder']),label+' raw native BE coordinate order not stable '+c)
            if coastal:
                w=expected[c]
                prior=archive['baselineNonBE'][c];current=native['proof'][c]
                must(all(current[k]==value for k,value in prior.items()),label+' prior coastal native non-BE raw/ACK/biome/extra/records drift '+c)
                raw=(root/arm/'be-raw'/phase/v['file']).read_bytes()
                actual=json.loads((root/arm/'be-canonical'/phase/(v['file'].rsplit('.',1)[0]+'.json')).read_text())
                must(v['canonicalDigest']==w['canonicalDigest'] and v['rawDigest']==w['rawSortedDigest'] and v['nativeCount']==w['entityCount'] and v['length']==w['length'],label+' archived coastal canonical/sorted raw mismatch '+c)
                must(actual['canonical']=={'presence':'absent' if v['length']==-1 else 'present','entities':archive['canonicalValues'][c]},label+' exact archived coastal typed canonical values mismatch '+c)
                for entity in actual['rawRanges']:
                    point=str(tuple(entity['coords']))
                    must(hashlib.sha256(raw[slice(*entity['rawRange'])]).hexdigest()==archive['sliceHashes'][c][point],label+' archived encoded compound slice drift '+c+point)
            obs[c]=v
        w=native['waterCoverage']
        if seed==20261228:must(w['waterCells']>=1000 and w['waterColumns']>=64,label+' normal seed20261228 water-rich proof below >=1000/64')
        if coastal:must(w=={'waterCells':141,'waterColumns':92},label+' coastal original deficient water count/columns changed unexpectedly')
        workers=native['workerTraceLowerBounds'];trace={k:sum(v[k] for v in workers.values()) for k in ('eligible','taken','wet','total')}
        if phase=='fresh':must(trace['eligible']>0 and trace['wet']>0 and trace['taken']==(trace['eligible'] if arm=='b' else 0),label+' actual worker dry/wet trace missing')
        observations[arm][phase]={'captureWitness':obs,'waterCoverage':w,'workerTraceLowerBounds':trace,'nativeContractCount':len(native['nativeContracts']),'stoppedWal':native['stoppedWal']}
report={'scope':'native Stage717 exact core donor entries + exact Stage706b adapter; combined dry OFF/ON only, stable BE sort ON both, no speed or release claim','seed':seed,'location':'original low-water fixed coastal coords' if coastal else 'unchanged normal fixed coords','productionAcceptance':False,'nativeCombinedExactParity':not issues,'originalCoastalWaterCoverageFailureRetained':coastal and not d['originalFunctionalPaired'] and bool(d['waterCoverageIssues']),'normalWaterRichCoverageClaim':seed==20261228 and not issues,'issues':issues,'fixedEquivalence':d['fixedEquivalence'],'nativeRegistryContractsExact':d['nativeRegistryContractsExact'],'coreProof':core,'observations':observations}
(root/'stage721-combined-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE721_RESULT',json.dumps({k:v for k,v in report.items() if k!='observations'},sort_keys=True))
assert not issues,'combined native exact parity failed'
if coastal:raise AssertionError('original coastal water coverage red intentionally retained; no release')
