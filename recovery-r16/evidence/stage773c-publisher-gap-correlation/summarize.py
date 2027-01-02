import json,hashlib,sys
from pathlib import Path
full=json.loads(Path(sys.argv[1]).read_text())
can=json.dumps(full,sort_keys=True,separators=(',',':'))
assert len(can)==541807 and hashlib.sha256(can.encode()).hexdigest()=="f6f97c43510cdff6bb04c442926c42db6f8c70efa3e72c3d1c102ec9427523f8"
corr=full["correlation"];net=full["network"];bar=full["barriers"]
summary={'scope':full['scope'],'artifact':full['artifact'],'archiveSHA256':full['archiveSHA256'],'fullCanonicalReplaySHA256':hashlib.sha256(can.encode()).hexdigest(),'fullCanonicalReplayBytes':len(can),'correlation':{k:v for k,v in corr.items() if k!='arms'},'network':{k:v for k,v in net.items() if k!='arms'},'barriers':{'all':bar['all']},'productionAcceptance':False,'selected':False}
summary['correlation']['arms']={arm:{k:(v if k!='gaps' else [x if i==0 else {q:r for q,r in x.items() if q!='rows'} for i,x in enumerate(v)]) for k,v in item.items() if k not in ('playerRows','groupRows')} for arm,item in corr['arms'].items()}
summary['network']['arms']={arm:{k:(v if k!='rows' else [r for r in v if r['gapSec']]) for k,v in item.items()} for arm,item in net['arms'].items()}
summary['barriers']['arms']=bar['arms']
print(json.dumps(summary,sort_keys=True,separators=(',',':')))
