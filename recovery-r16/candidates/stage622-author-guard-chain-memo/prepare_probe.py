from pathlib import Path
import subprocess
p=Path("network-exp/run.py")
expected="62572719c6710dbedbcb1c7dedabd6359f74661e"
actual=subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
assert actual==expected,("Stage610 exact driver changed",actual,expected)
s=p.read_text()
a="'-Dpnxterra.fixture.startupInventoryTrace=true'"
b=a+",'-Dpnxterra.fixture.packStartupTiming=true','-Dpnxterra.fixture.packStartupSampling=false','-Dpnxterra.fixture.authorGuardChainMemo='+str(os.environ['PNX_GUARD_MEMO']=='on').lower(),'-Dpnxterra.fixture.authorGuardChainMemoTrace=true'"
assert s.count(a)==2
p.write_text(s.replace(a,b))
compile(p.read_text(),str(p),"exec")
print("P121_GUARD_CHAIN_DRIVER_PINNED two native command lines; stationary reuses cold args")
