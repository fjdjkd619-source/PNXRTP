from pathlib import Path
import json,re,sys

base=Path(sys.argv[1])
pattern=re.compile(r'^P121_REGISTRY_ITEM_(GATE|ENTRY|RESULT) (.*)$')
out={}
issues=[]
for mode in ('off','on'):
    out[mode]={}
    for phase,file in (('fresh','server.log'),('cold','cold-server.log')):
        path=base/mode/file
        s=path.read_text(errors='replace') if path.is_file() else ''
        rows=[];malformed=[]
        for line in s.splitlines():
            if 'P121_REGISTRY_ITEM_' not in line:continue
            m=pattern.fullmatch(line)
            if not m:malformed.append(line);continue
            try: fields=dict(x.split('=',1) for x in m.group(2).split())
            except ValueError:malformed.append(line);continue
            rows.append((m.group(1),fields))
        e='true' if mode=='on' else 'false'
        expectedGate={'enabled':e,'prerequisites':'3' if mode=='on' else '2'}
        gate=[r[1] for r in rows if r[0]=='GATE']
        entry=[r[1] for r in rows if r[0]=='ENTRY']
        result=[r[1] for r in rows if r[0]=='RESULT']
        exact=gate==[expectedGate] and len(entry)==1 and set(entry[0])=={'enabled','blockDone','blockFailed'} and entry[0]['enabled']==e and entry[0]['blockDone'] in ('true','false') and entry[0]['blockFailed'] in ('true','false')
        order=[x[0] for x in rows]
        passed=exact and order==['GATE','ENTRY','RESULT'] and result==[{'enabled':e,'success':'true'}] and not malformed
        if mode=='on':
            passed=passed and entry==[{'enabled':e,'blockDone':'true','blockFailed':'false'}]
            if not passed:issues.append((mode,phase,'candidate startup witness incomplete'))
        elif not exact or malformed or order not in (['GATE','ENTRY'],['GATE','ENTRY','RESULT']):
            issues.append((mode,phase,'control startup witness malformed or absent'))
        out[mode][phase]={'rows':rows,'malformed':malformed,'itemInitSuccess':passed,'fatalRegistryStack':('Fatal server startup/runtime failure' in s and 'org.powernukkitx.registry.ItemRegistry' in s),'nativeReady':('Opening server on' in s and 'Done (' in s)}
        if mode=='on' and not out[mode][phase]['nativeReady']:issues.append((mode,phase,'native server not ready'))
payload={'scope':'native registry gate isolated preimage; ON entry must witness successful BLOCK completion, plus actual ready fresh/cold; OFF can fail historically but separate original paired proof gates still apply','actual':out,'issues':issues}
(base/'registry-dependency-actual.json').write_text(json.dumps(payload,indent=2))
print('P121_STAGE657B_REGISTRY_DEPENDENCY_ACTUAL',json.dumps(payload,sort_keys=True))
assert not issues,issues
