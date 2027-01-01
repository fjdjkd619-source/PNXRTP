"""Exact compiled standalone overlay onto Stage671b's already assembled adapter."""
from pathlib import Path
import hashlib,json,runpy,subprocess,zipfile,re
P=Path("recovery-r16/candidates/stage671-nexuz-hardware-kit/overlay-core.py")
assert subprocess.check_output(["git","hash-object",str(P)],text=True).strip()=="9240e1c7774c8ad4fb0356d880361fd4427fea11"
overlay=runpy.run_path(str(P))["overlay"]
root=Path("build-candidate/hot-classes")
jar=Path("build-candidate/production-candidate-adapter.jar")
target=jar.with_suffix(".jar.stage676")
base="org/powernukkitx/terra/delegate/PNXServerWorld.class"
helper="org/powernukkitx/terra/delegate/OwnerStableViews"
expected={base,helper+".class",helper+"$Factory.class",helper+"$Shadow.class"}
sha=lambda b:hashlib.sha256(b).hexdigest()
originalJarSHA=sha(jar.read_bytes())
assert not target.exists()
assert not any(f.is_symlink() for f in root.rglob("*"))
compiled={f.relative_to(root).as_posix():f.read_bytes() for f in root.rglob("*.class")}
assert expected<=set(compiled)
with zipfile.ZipFile(jar) as old:
    original={e.filename:sha(old.read(e)) for e in old.infolist()}
    assert len(original)==len(old.namelist())
    assert base in original
    assert not (expected-{base})&set(original)
    # Full ASM semantic proof was performed from both actual class files; retain BASELINE bytes regardless of debug differences.
    nested={}
    for line in Path("build-candidate/stage679-nested-proof.log").read_text().splitlines():
        match=re.fullmatch(r"P121_STAGE679_NESTED_EXACT (\S+) baseline=([0-9a-f]{64}) recompiled=([0-9a-f]{64}) semantic=([0-9a-f]{64})",line)
        assert match and match[1] not in nested, line
        nested[match[1]]=match.groups()[1:]
    assert set(nested)==set(compiled)-expected
    for name in set(compiled)-expected:
        assert name.startswith(base[:-6]+"$") and name in original and nested[name][0]==original[name] and nested[name][1]==sha(compiled[name]),("unproven unrelated/nested compiler diff",name)
d={k:compiled[k] for k in expected}
overlay(jar,target,d)
with zipfile.ZipFile(target) as new:
    result={e.filename:sha(new.read(e)) for e in new.infolist()}
    assert len(result)==len(new.namelist())
diff={k for k in set(original)&set(result) if original[k]!=result[k]}
added=set(result)-set(original)
assert diff=={base} and added==expected-{base} and not set(original)-set(result)
assert all(result[k]==sha(v) for k,v in d.items())
proof={"scope":"only original stable anchor adapter wrapper changed; no core, WAL, publication, auth, reach, pack or addons changed relative to the Stage671b build",
       "baselineAdapterSHA256":originalJarSHA,"candidateAdapterSHA256":sha(target.read_bytes()),"changed":sorted(diff),
       "added":sorted(added),"unchangedOriginalEntries":len(original)-len(diff),
       "semanticRecompiledNested":nested,"retainedBaselineNested":sorted(set(compiled)-expected),
       "oldMainSHA256":original[base],"newMainSHA256":result[base],"runtimeAcceptance":False}
Path("build-candidate/stage679-adapter-proof.json").write_text(json.dumps(proof,indent=2)+"\n")
target.replace(jar)
print("P121_STAGE679_ADAPTER_EXACT",json.dumps(proof,sort_keys=True))
