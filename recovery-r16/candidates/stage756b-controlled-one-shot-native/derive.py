#!/usr/bin/env python3
"""Stage756 exact Stage754 driver/strict derivation; no acceptance relaxation."""
from pathlib import Path
import hashlib,shutil
root=Path("build705");base=root/"stage754-driver";out=root/"stage756-driver";out.mkdir(exist_ok=False)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def derive(name,pin,reps,final):
    s=(base/name).read_text()
    assert sha(s)==pin
    for old,new in reps:
        assert s.count(old)==1,old
        s=s.replace(old,new)
    assert sha(s)==final
    (out/name).write_text(s)
derive("run.py","439f5944ebe0917e4c1de56cb4bced706fe6ad62e49d6ebe05650dc20dbb9c46",[["'-Dpnxterra.stage753.allNearAnchorRank='+str(ARM=='on').lower(),'-Dpnxterra.stage753.allNearAnchorTrace=true',","'-Dpnxterra.stage755.controlledOneShot='+str(ARM=='on' and not COLD).lower(),'-Dpnxterra.stage755.controlledTrace=true',"],["Stage754 exact Stage753 current near-root sparse anchor existing-slot rank only","Stage756 exact Stage755 one-shot only in ON fresh"],["'exact pinned Stage753 fixture overlay'","'exact pinned Stage755 fixture overlay'"],["result['stage754ConfiguredFlags']={'allNearAnchorRank':ARM=='on','allNearAnchorTrace':True,'verifyMirror':True}","result['stage756ConfiguredFlags']={'controlledOneShot':ARM=='on' and not COLD,'controlledTrace':True,'verifyMirror':True}"]],"3cd083bedbd379375b6a53b76286447605547d14804e4f53063b4769ced0c3dd")
derive("strict.py","5fc86f675bfc31507641583fb441d6cb8eaed8acd29a3d17dbaa3a79ffebd732",[["actual native hosted loopback synthetic clients, exact Stage753 current near-root existing-slot rank switch only","actual native hosted loopback synthetic clients, exact Stage755 one-shot control only in ON fresh"],["Only Stage753 all-near rank switch differs; discovery, sparse verify mirror, RLE/header/close/full-inline ON both; both use exact same core/adapter overlay","Only Stage755 one-shot control differs, fresh ON only; discovery, sparse verify mirror, RLE/header/close/full-inline ON both; both use exact same core/adapter overlay"],["paired-stage754-strict.json","paired-stage756-strict.json"],["P121_STAGE754_STRICT_PAIR","P121_STAGE756_STRICT_PAIR"]],"8af8cec6650c142fd827bda6340d51f67cc1ed4cc098c2018af5e00ad49397a9")
shutil.copyfile(base/"fixture_config.py",out/"fixture_config.py")
print("P121_STAGE756_DRIVER exact Stage735b/754 strict gates unchanged, controlled fresh ON only")
