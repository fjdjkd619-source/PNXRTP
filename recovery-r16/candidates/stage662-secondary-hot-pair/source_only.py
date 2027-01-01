"""Replay the exact Stage651 Java source edit without its unrelated Stage645 runner mutation."""
from pathlib import Path
import subprocess
from hashlib import sha256
p=Path("recovery-r16/candidates/stage651-stable-view-hot-pair/transform.py")
assert subprocess.check_output(["git","hash-object",str(p)],text=True).strip()=="f3818a9e7a3324b6348950096301b75ec8321434"
script=p.read_text()
suffix='''\nr=P.read_text();old="'-Dpnxterra.fixture.sourceRootPhaseProfile='+os.getenv('PNX_SOURCE_ROOT_PHASE_PROFILE','false'),"
assert r.count(old)==2
P.write_text(r.replace(old,old+"'-Dpnxterra.fixture.stableHotPair='+os.getenv('PNX_STABLE_HOT_PAIR','false'),"))
'''
assert script.endswith(suffix) and script.count(suffix)==1, "Stage651 runner tail changed"
source=script[:-len(suffix)]+"\n"
assert "sourceRootPhaseProfile" not in source and "stableHotPair='+os.getenv" not in source
# Confirm both exact Java preimage and postimage from failed run53158766209, not just anchor counts.
j=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java")
assert sha256(j.read_text().encode()).hexdigest()=="154801bda829ec520be2464f328c101bc93dc4715cd71c75888c789e7dd9df42"
# The pinned prefix performs the original count-checked Java edits, untouched.
exec(compile(source,str(p),"exec"),{})
assert sha256(j.read_text().encode()).hexdigest()=="dcb41496d910905b4b152d58c3ee91de3db20f45c77c48b361c2dfc51f636134"
print("P121_STAGE662_SOURCE_ONLY_STAGE651 exactPinnedPrefix=true omittedRunnerTail=true")
