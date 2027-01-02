#!/usr/bin/env python3
"""Replay both immutable Stage731b native artifacts with the exact source-spelling correction.
Run from repository root with only the two downloaded artifact ZIP paths; no writes or network.
"""
import ast, contextlib, hashlib, io, json, pathlib, re, subprocess, sys, zipfile

def pinned(path,want):
    b=pathlib.Path(path).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==want
    return b.decode()

source=pinned('recovery-r16/candidates/stage731-checked-placement-id/analyze.py','61df6300c3dbf7ec18c07eaf38f1d1464151dfd9')
base=pinned('recovery-r16/candidates/stage685-cloud-native-owner-pair/analyze.py','67e16ca0b01cf8b0ac27e2dd116ea5815df53536')
native_fixture=pinned('recovery-r16/candidates/stage706-native-proto-dry-pair/run.py','a97209a7716c073d907522a73ca43414b799df2d')
expected=ast.literal_eval(re.search(r'^    expected=(\(.*\))$',native_fixture,re.M)[1])
assert len(expected)==9
wrong=tuple(x[2:] if x.startswith('    ') else x for x in expected)
assert sum(a!=b for a,b in zip(wrong,expected))==6
original_line=next(line for line in source.splitlines() if "assert n['expectedLines']==" in line)
assert ast.literal_eval(original_line.split('==',1)[1])==list(wrong)
corrected_line="        assert n['expectedLines']=="+repr(list(expected))
assert source.count(original_line)==1
corrected=source.replace(original_line,corrected_line,1)
sourcepath='recovery-r16/candidates/stage685-cloud-native-owner-pair/analyze.py'
gitsha=hashlib.sha1(b'blob '+str(len(base.encode())).encode()+b'\0'+base.encode()).hexdigest();assert gitsha=='67e16ca0b01cf8b0ac27e2dd116ea5815df53536'

def audit(a,expected_sha,expected_size):
    assert hashlib.sha256(a).hexdigest()==expected_sha and len(a)==expected_size
    z=zipfile.ZipFile(io.BytesIO(a));assert z.testzip() is None
    paths=set(z.namelist()); real_read=pathlib.Path.read_text; real_exists=pathlib.Path.exists; real_write=pathlib.Path.write_text; real_co=subprocess.check_output
    def replay(code,overrides={}):
        result={}; errors=[]
        def read(self,*args,**kwargs):
            p=str(self)
            if p==sourcepath:return base
            return overrides.get(p,z.read(p).decode(errors=kwargs.get('errors','strict')))
        def exists(self):return str(self) in paths
        def write(self,data,*args,**kwargs):
            assert str(self)=='pair-evidence/stage731-paired-proof.json';result.update(json.loads(data));return len(data)
        def co(cmd,**kwargs):
            assert cmd==['git','hash-object',sourcepath];return gitsha+'\n'
        pathlib.Path.read_text=read;pathlib.Path.exists=exists;pathlib.Path.write_text=write;subprocess.check_output=co
        sys.argv=['analyze.py','pair-evidence']
        try:
            with contextlib.redirect_stdout(io.StringIO()):exec(compile(code,'stage731-analyze.py','exec'),{'__name__':'audit'})
            good=True
        except AssertionError as e:good=False
        finally:
            pathlib.Path.read_text=real_read;pathlib.Path.exists=real_exists;pathlib.Path.write_text=real_write;subprocess.check_output=real_co
        return good,result
    origok,orig=replay(source);assert not origok and (json.dumps(orig,indent=2)+'\n').encode()==z.read('pair-evidence/stage731-paired-proof.json')
    ok,report=replay(corrected);assert ok and report['functionalPaired'] and report['quietOwnerMeasurementComparable']
    changes=[]
    for key in orig:
        if key=='arms':
            for arm in orig[key]:
                for k in orig[key][arm]:
                    if orig[key][arm][k]!=report[key][arm][k]:changes.append([arm,k,orig[key][arm][k],report[key][arm][k]])
        elif orig[key]!=report[key]:changes.append([key,orig[key],report[key]])
    assert {tuple(c[:2]) for c in changes if c[0] in ('off','on')}=={('off','errors'),('on','errors'),('off','peakMemoryBytes'),('on','peakMemoryBytes')}
    assert {c[0] for c in changes if c[0] not in ('off','on')}=={'functionalPaired','issues'}
    neg={}
    for name,p,v in [
    ('old_wrong_indent','network-preboot.json',json.dumps({**json.loads(z.read('pair-evidence/off/network-preboot.json')),'expectedLines':[x[2:] if x.startswith('    ') else x for x in json.loads(z.read('pair-evidence/off/network-preboot.json'))['expectedLines']]})),
    ('exit_nonzero','exit.txt','1\n'),('oom','cgroup-memory-events.txt','oom 1\noom_kill 0\n'),('oom_kill','cgroup-memory-events.txt','oom 0\noom_kill 1\n'),('peak_oversize','cgroup-memory-peak.txt','6442450945\n'),('wrong_quota','driver.json',json.dumps({**json.loads(z.read('pair-evidence/off/driver.json')),'cgroup':{'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'200000 100000'}})),
    ('wrong_config_sha','network-preboot.json',json.dumps({**json.loads(z.read('pair-evidence/off/network-preboot.json')),'fixturePnxSha':'0'*64})),
    ('wrong_affinity_count','driver.json',json.dumps({**json.loads(z.read('pair-evidence/off/driver.json')),'cpuAffinity':[0,1]}))]:
        good,r=replay(corrected,{'pair-evidence/off/'+p:v});assert not good and 'off: actual cgroup/exit proof failed' in r['issues'];neg[name]='rejected'
    res={'archiveSHA256':hashlib.sha256(a).hexdigest(),'archiveBytes':len(a),'crc':z.testzip(),'originalReplayExact':True,'correctedReplayPass':ok,'changedFields':changes,'negativeControls':neg,'statistics':report['statistics'],'fixedEquivalence':report['fixedEquivalence'],'phaseDetails':{arm:{'driver':report['arms'][arm]['driver'],'fresh': {k:report['arms'][arm]['fresh'][k] for k in ['nativeRawCount','nativePreparedCount','nativePersistedCount','checkedIdReuseLowerBound','checkedIdCompleteRecordsLowerBound','sampleCount','quietMeasurement']},'cold': {k:report['arms'][arm]['cold'][k] for k in ['nativeRawCount','nativePreparedCount','nativePersistedCount','checkedIdReuseLowerBound','checkedIdCompleteRecordsLowerBound','sampleCount','quietMeasurement']}} for arm in ('off','on')}}
    return res
    

if __name__=='__main__':
    args=sys.argv[1:]
    assert len(args)==2,'usage: replay.py seed999.zip seed20261228.zip'
    pins=[('1db3e24d20c7fcfe75e089964cf9e46bd6dcf2dd05055aed3c453362d929baf7',11692657),('ecd1e214d06bfecec4690d6ee819c1b9d3848a26bcdf832e372786576f20dfb0',11692604)]
    for p,(sha,n) in zip(args,pins):
        print(json.dumps(audit(pathlib.Path(p).read_bytes(),sha,n),sort_keys=True))
