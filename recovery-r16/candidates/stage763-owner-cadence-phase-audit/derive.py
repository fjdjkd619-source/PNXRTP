#!/usr/bin/env python3
"""Only add Stage763 to exact previously derived metrics probe; no native core/adapter changes."""
from pathlib import Path
import hashlib
BASE_SHA="258a7123aee83562831cd1226bfbd9fc6f72f32e41d09f84d4db0d4f447efb5f"
REPS=[
 (" private long lastSampleNanos;"," private long lastSampleNanos;\n private final Stage763OwnerPhaseProbe ownerPhase763=Stage763OwnerPhaseProbe.create();"),
 ("  lastSampleNanos=now;","  lastSampleNanos=now;\n  ownerPhase763.observe(getServer(),fixtures);"),
 (" @EventHandler public void login(PlayerLoginEvent e)"," @Override public void onDisable(){ownerPhase763.close();}\n @EventHandler public void login(PlayerLoginEvent e)")
]
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def derive(base):
    assert sha(base)==BASE_SHA
    result=base
    for old,new in REPS:
        assert result.count(old)==1,old
        result=result.replace(old,new)
    inverse=result
    for old,new in reversed(REPS):
        assert inverse.count(new)==1,new
        inverse=inverse.replace(new,old)
    assert inverse==base and sha(inverse)==BASE_SHA
    return result
if __name__=="__main__":
    path=Path("build705/R16NetworkReadinessProbe.java")
    result=derive(path.read_text())
    path.write_text(result)
    print("P121_STAGE763_METRICS_INVERSE_EXACT base="+BASE_SHA+" derived="+sha(result)+" nativeCoreAndAdapterUntouched=true")
