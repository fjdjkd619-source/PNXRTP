#!/usr/bin/env python3
from pathlib import Path
import subprocess,sys,ast
pins={
 "src/main/java/org/powernukkitx/Player.java":"976db7fed2c78df63d727f07da51903c833a9d3a",
 "src/main/java/org/powernukkitx/level/Level.java":"22cc152d6cf79edda366f2273e81d165e3587266",
 "src/main/java/org/powernukkitx/Server.java":"323def17e5b06aa633ad45f84e8138d850f595d9",
 "src/main/java/org/powernukkitx/math/Vector3.java":"3055f712faf9bda4a34968ea03b72ea4120db1dd",
 "recovery-r16/candidates/stage659-native-survival-edge-motion/NativeTerraOfflineSpawnProbe.java":"ae6d53b5966fd9e98814c6ce88d1dec966811ba2",
 "recovery-r16/candidates/stage659-native-survival-edge-motion/R16NetworkReadinessProbe.java":"256f7fe421283261babb5551fbc60755a44a8a51",
}
for path,sha in pins.items():
    assert subprocess.check_output(["git","hash-object",path],text=True).strip()==sha,path
p=Path(sys.argv[1])
assert subprocess.check_output(["git","hash-object",str(p)],text=True).strip()=="8b979b54b17890bd15c0691cd11fba89a0dc4050"
s=p.read_text()
old="'-Dpnx.terra.captureGenerationIdentity=true',"
new=old+"'-Dpnxterra.fixture.stage670SpawnTrace=true',"
assert s.count(old)==2 and new not in s
s=s.replace(old,new)
ast.parse(s)
p.write_text(s)
print("P121_STAGE670_SOURCE_PINS",len(pins),"exactFreshColdFlags=2")
