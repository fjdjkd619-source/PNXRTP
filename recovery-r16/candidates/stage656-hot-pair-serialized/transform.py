from pathlib import Path
import subprocess
P=Path("recovery-r16/candidates/stage651-stable-view-hot-pair")
pins={"transform.py":"f3818a9e7a3324b6348950096301b75ec8321434","StableViewHotPair.java":"3095e0cc7f184dc23757b611416674a87bf2d665","StableViewHotPairContracts.java":"bab5ef55b7af56d9f482fe6bcaeaf9f876368a87"}
for name,expected in pins.items():
    assert subprocess.check_output(["git","hash-object",str(P/name)],text=True).strip()==expected,(name,expected)
# Stage651 transform has already executed, and the original source edit anchors remain pinned.
source=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java")
s=source.read_text()
old='System.out.printf("P121_STABLE_HOT_PAIR id=%d n=%d exact=true skipped=%d%n",hotPairId,n,2L*(n-(n<=4?n:4+n/4096)));'
new='System.out.println("P121_STABLE_HOT_PAIR id="+hotPairId+" n="+n+" exact=true skipped="+(2L*(n-(n<=4?n:4+n/4096))));'
assert s.count(old)==1 and new not in s
source.write_text(s.replace(old,new))
print("P121_STAGE656_SERIALIZED_TELEMETRY_TRANSFORM count=1 sourcePins=3")
