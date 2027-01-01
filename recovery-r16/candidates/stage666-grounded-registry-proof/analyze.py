#!/usr/bin/env python3
"""Stage666: require actual native ITEM startup prerequisite in both grounded arms."""
import json,re,sys
from pathlib import Path
PATTERN=re.compile(r'^P121_REGISTRY_ITEM_(GATE|ENTRY|RESULT) (.*)$')
EXPECTED=[
 ('GATE',{'enabled':'true','prerequisites':'3'}),
 ('ENTRY',{'enabled':'true','blockDone':'true','blockFailed':'false'}),
 ('RESULT',{'enabled':'true','success':'true'}),
]
def phase(s):
    rows=[];malformed=[]
    for line in s.splitlines():
        if 'P121_REGISTRY_ITEM_' not in line: continue
        m=PATTERN.fullmatch(line)
        if not m:
            malformed.append(line);continue
        try:
            pieces=[x.split('=',1) for x in m.group(2).split()]
            fields=dict(pieces)
            if len(fields)!=len(pieces) or not all(k and v for k,v in pieces):
                raise ValueError('duplicate or empty marker field')
        except ValueError:
            malformed.append(line);continue
        rows.append((m.group(1),fields))
    ready=('Opening server on' in s and 'Done (' in s)
    fatal=('Fatal server startup/runtime failure' in s and 'org.powernukkitx.registry.ItemRegistry' in s)
    return {'rows':rows,'malformed':malformed,'nativeReady':ready,'fatalRegistryStack':fatal,
            'pass':rows==EXPECTED and not malformed and ready and not fatal}

def actual(base):
    out={};issues=[]
    for mode in ('off','on'):
        out[mode]={}
        for state,file in (('fresh','server.log'),('cold','cold-server.log')):
            p=base/mode/file
            result=phase(p.read_text(errors='replace') if p.is_file() else '')
            out[mode][state]=result
            if not result['pass']:
                issues.append({'mode':mode,'phase':state,'reason':'exact prerequisite/readiness witness failed'})
    payload={'scope':'native registry BLOCK completion before ITEM entry; same proven dependency enabled in both grounded motion arms; independent native startup proof, not survival or Nexuz acceptance','arms':out,'issues':issues}
    (base/'registry-dependency-actual.json').write_text(json.dumps(payload,indent=2))
    print('P121_STAGE666_REGISTRY_ACTUAL',json.dumps(payload,sort_keys=True))
    assert not issues,issues

def selftest():
    good='\n'.join('P121_REGISTRY_ITEM_'+kind+' '+' '.join(k+'='+v for k,v in fields.items()) for kind,fields in EXPECTED)+'\nOpening server on\nDone (1s)!\n'
    assert phase(good)['pass']
    bad=[good.replace('prerequisites=3','prerequisites=2'),
         good.replace('blockDone=true','blockDone=false'),
         good.replace('blockFailed=false','blockFailed=true'),
         good.replace('success=true','success=false'),
         good.replace('enabled=true','enabled=false'),
         good.replace('blockDone=true','blockDone=false blockDone=true'),
         good.replace('Opening server on','Not ready'),
         good.replace('Done (1s)!','Still starting'),
         good+'Fatal server startup/runtime failure org.powernukkitx.registry.ItemRegistry\n',
         good+'P121_REGISTRY_ITEM_ENTRY enabled=true blockDone=true blockFailed=false\n',
         good.replace('P121_REGISTRY_ITEM_GATE','bad P121_REGISTRY_ITEM_GATE'),
         good.replace('P121_REGISTRY_ITEM_RESULT enabled=true success=true\n',''),
         '\n'.join([good.splitlines()[1],good.splitlines()[0],*good.splitlines()[2:]]),
         '']
    assert all(not phase(x)['pass'] for x in bad)
    print('P121_STAGE666_REGISTRY_CONTRACT exact=true negatives='+str(len(bad)))
if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: analyze.py --selftest | pair-evidence')
    if sys.argv[1]=='--selftest': selftest()
    else: actual(Path(sys.argv[1]))
