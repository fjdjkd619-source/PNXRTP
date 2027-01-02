#!/usr/bin/env python3
"""Stage752 exact Stage751 fixture driver derivation, rank hard OFF both; original strict gates unchanged."""
from pathlib import Path
import hashlib,shutil
root=Path("build705");base=root/"stage751-driver";out=root/"stage752-driver";out.mkdir(exist_ok=False)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def derive(name,pin,reps,final):
    s=(base/name).read_text();assert sha(s)==pin
    for old,new in reps:
        assert s.count(old)==1,old
        s=s.replace(old,new)
    assert sha(s)==final
    (out/name).write_text(s)
derive("run.py","e52e64db58992071845188c6de2fee50fe5283c5d6017efd211179a700ceb0ee",[["'-Dpnxterra.stage749.anchorRank='+str(ARM=='on').lower(),'-Dpnxterra.stage749.anchorRankTrace=true',","'-Dpnxterra.stage749.anchorRank=false','-Dpnxterra.stage749.anchorRankTrace=true','-Dpnxterra.stage752.refusalTrace=true',"],["Stage751 exact Stage749 anchor existing-slot rank only; sparse verify mirror ON both, native hosted loopback; controlled cold resume retains same world and seed, no Nexuz or release","Stage752 Stage749 bounded first refusal diagnostic; rank hard OFF both, sparse verify mirror ON both, native hosted loopback; controlled cold resume retains same world and seed, no Nexuz or release"],["result['stage751ConfiguredFlags']={'anchorRank':ARM=='on','anchorRankTrace':True,'verifyMirror':True}","result['stage752ConfiguredFlags']={'anchorRank':False,'anchorRankTrace':True,'refusalTrace':True,'verifyMirror':True}"]],"3bce3d6112850c8e3d324b0e70c29bed50ee8953683782d2059877025bde4b29")
derive("strict.py","df7615d4fb511ca22b3be8f709b4415bd26998958c3e9330fe8dd89f605db980",[["actual native hosted loopback synthetic clients, exact Stage749 existing-slot rank switch only; Stage712 verify mirror ON both, local auth+identity only; no phone/Nexuz or release","actual native hosted loopback synthetic clients, Stage752 bounded Stage749 refusal diagnostic rank hard OFF both; Stage712 verify mirror ON both, local auth+identity only; no phone/Nexuz or release"],["Only Stage749 rank differs; sparse verify mirror, RLE/header/close/full-inline ON both; both use exact same core/adapter overlay","Stage749 rank hard OFF both; Stage752 bounded refusal diagnostic, sparse verify mirror, RLE/header/close/full-inline ON both; both use exact same core/adapter overlay"],["(base/'paired-stage751-strict.json')","(base/'paired-stage752-strict.json')"],["P121_STAGE751_STRICT_PAIR","P121_STAGE752_STRICT_PAIR"]],"babc4a9e0453dbb401ec3f6f85b2529bc2e8151b6db32c97d02ad0131feb514f")
shutil.copyfile(base/"fixture_config.py",out/"fixture_config.py")
print("P121_STAGE752_DRIVER original Stage735b/751 strict native gates unchanged, rank hard OFF and diagnostic ON both")
