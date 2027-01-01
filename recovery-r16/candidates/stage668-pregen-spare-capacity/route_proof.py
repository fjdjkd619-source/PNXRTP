#!/usr/bin/env python3
"""Fixture-only supplementary proof of route coords at existing successful durable call sites."""
from pathlib import Path
import subprocess
from hashlib import sha256
pin=Path("recovery-r16/candidates/stage530-refined-root-raw-equivalence/transform.py")
assert subprocess.check_output(["git","hash-object",str(pin)],text=True).strip()=="1496064cf7819fd73524392a1cddf76195eef4ca"
def extend(path,anchor,extra):
    p=Path(path);s=p.read_text()
    assert s.count(anchor)==1 and extra not in s,(p,s.count(anchor))
    result=s.replace(anchor,anchor+extra)
    assert result.replace(extra,"")==s
    p.write_text(result)
    print("P121_STAGE668_ROUTE_TRACE_SOURCE",p,sha256(s.encode()).hexdigest(),sha256(result.encode()).hexdigest())
# Add telemetry only AFTER exact original native digest/append success. Original fixed proof unchanged.
extend("recovery-r16/candidates/stage366-single-pass-readback/PnxDurableProjectionReadback.java",
'''        if(Boolean.getBoolean("pnxterra.fixture.refinedRootCompare")&&Math.abs((long)proof.chunk.x())<=4&&Math.abs((long)proof.chunk.z())<=4)
            System.out.printf("P121_REFINED_RAW_PROOF x=%d z=%d cells=%d sha=%s%n",proof.chunk.x(),proof.chunk.z(),proof.cells(),proof.sha256());''',
'''
        if(Boolean.getBoolean("pnxterra.fixture.stage668RouteProof")&&Boolean.getBoolean("pnxterra.fixture.refinedRootCompare")&&Math.abs((long)proof.chunk.x())<=32&&Math.abs((long)proof.chunk.z())<=32)
            System.out.println("P121_STAGE668_ROUTE_RAW x="+proof.chunk.x()+" z="+proof.chunk.z()+" cells="+proof.cells()+" sha="+proof.sha256()+" atMs="+System.currentTimeMillis());''')
extend("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator.java",
'''            if(Boolean.getBoolean("pnxterra.fixture.refinedRootCompare")&&Math.abs((long)prepared.target.x())<=4&&Math.abs((long)prepared.target.z())<=4)
                System.out.printf("P121_REFINED_ACK_PROOF x=%d z=%d sha=%s%n",prepared.target.x(),prepared.target.z(),prepared.digest);''',
'''
            if(Boolean.getBoolean("pnxterra.fixture.stage668RouteProof")&&Boolean.getBoolean("pnxterra.fixture.refinedRootCompare")&&Math.abs((long)prepared.target.x())<=32&&Math.abs((long)prepared.target.z())<=32)
                System.out.println("P121_STAGE668_ROUTE_ACK x="+prepared.target.x()+" z="+prepared.target.z()+" sha="+prepared.digest+" atMs="+System.currentTimeMillis());''')
