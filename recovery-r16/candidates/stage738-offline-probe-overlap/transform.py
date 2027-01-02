#!/usr/bin/env python3
"""Stage738: exact Stage686 overlay, explicit offline speed4 post-issue read overlap."""
from pathlib import Path
import hashlib,json,sys,shutil
root=Path(sys.argv[1])
here=Path(__file__).resolve().parent
main=root/'src/main/java/ru/leshaxarisha/pnxrtp'
tests=root/'src/test/java/ru/leshaxarisha/pnxrtp'
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
original={main/'PNXRTP.java':'2467dc394136f6bef06670844df2abe545b7f1d6',tests/'PrefetchContracts.java':'f6c7c7542547b4ba7b970147c2d5c79160ab9eca'}
for p,pin in original.items(): assert blob(p)==pin,(p,blob(p))
source=main/'PNXRTP.java'
changes=json.loads(r'''[["    private boolean nearCorridor;","    private boolean nearCorridor;\n    private static final boolean STAGE738_OFFLINE_PROBE_PIPELINE=Boolean.getBoolean(\"pnxrtp.stage738.offlineProbePipeline\");"],["    private void generatorTick() {","    private boolean stage738MayPipeline(int memory,int interval,int cap){\n        return STAGE738_OFFLINE_PROBE_PIPELINE && Stage738ProbePipeline.eligible(mode==Mode.SPAWN,speed,memory,interval,\n                getServer().getOnlinePlayers().isEmpty(),pending.size(),cap,probe!=null);\n    }\n\n    private void generatorTick() {"],["            boolean nearPriority=admission.nearOnly();\n            if(ready!=null&&ready.level()==level&&ready.epoch()==epoch){\n                for(var entry:ready.results().entrySet()){","            boolean nearPriority=admission.nearOnly();\n            boolean pipelineIssued=false;\n            if(ready!=null&&ready.level()==level&&ready.epoch()==epoch){\n                readyEntries: for(var entry:ready.results().entrySet()){"],["                            waitReason=\"выдан запрос \"+coord;\n                            return;","                            waitReason=\"выдан запрос \"+coord;\n                            // Same native entry cadence/owner admission. Only a read-only next\n                            // snapshot can overlap the newly issued independent native work.\n                            if(!stage738MayPipeline(memory,interval,cap))return;\n                            pipelineIssued=true;break readyEntries;"],["            if(tickCounter-lastIssuedTick<interval||pending.size()>=cap||probe!=null){waitReason=\"ограничение частоты/незавершённых запросов\";return;}","            if((!pipelineIssued&&tickCounter-lastIssuedTick<interval)||pending.size()>=cap||probe!=null){waitReason=\"ограничение частоты/незавершённых запросов\";return;}\n            if(pipelineIssued&&!stage738MayPipeline(memory,interval,cap))return;"],["            probe=CompletableFuture.supplyAsync(()->readStorage(level,planEpoch,snapshot),reads);\n            waitReason=\"проверка LevelDB\";","            probe=CompletableFuture.supplyAsync(()->readStorage(level,planEpoch,snapshot),reads);\n            if(pipelineIssued)getLogger().info(\"P121_STAGE738_PIPELINE_READ tick=\"+tickCounter+\" pending=\"+pending.size()+\" cap=\"+cap+\" candidates=\"+snapshot.size()+\" memory=\"+memory);\n            waitReason=\"проверка LevelDB\";"]]''')
s=source.read_text()
for old,new in changes:
    assert s.count(old)==1,old
    s=s.replace(old,new)
source.write_text(s)
assert blob(source)=='2ab7dad953a08598b55698f80fe63afaff04ee35',blob(source)
p=tests/'PrefetchContracts.java'
s=p.read_text();old='        Stage686Contracts.verify();'
assert s.count(old)==1
p.write_text(s.replace(old,old+'\n        Stage738Contracts.verify();'))
for dest in (main/'Stage738ProbePipeline.java',tests/'Stage738Contracts.java'):
    assert not dest.exists(),dest
    shutil.copyfile(here/dest.name,dest)
print("P121_STAGE738_EXACT_SOURCE pinned Stage686 delta only in producer read overlap")
