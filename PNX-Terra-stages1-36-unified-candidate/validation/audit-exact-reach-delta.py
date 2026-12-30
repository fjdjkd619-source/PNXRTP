#!/usr/bin/env python3
"""Compare transitive effect programs to the actual verified 0.9.56 fixture. Never grants a radius."""
import argparse
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import verify_anchor_reach as legacy

def all_resources(root):
    paths = {f.relative_to(root).as_posix(): f for f in root.rglob('*') if f.suffix.lower() in ('.tesf','.schem','.yaml','.yml')}
    digest = hashlib.sha256()
    for name in sorted(paths):
        source=paths[name]
        if source.is_symlink() or not source.is_file(): raise ValueError(f'not a regular pack entry: {name}')
        digest.update(name.encode()+b'\0'+hashlib.sha256(source.read_bytes()).digest())
    return paths, digest.hexdigest()

def analyze(root, catalog):
    text=catalog.read_text()
    dynamic={l.split('"')[1]:None for l in text.splitlines() if 'Map.entry("' in l and 'RUNTIME_BOUNDED_FALLBACK' in l}
    xb={}
    for line in text.splitlines():
        if 'Map.entry("' not in line or 'RUNTIME_BOUNDED_FALLBACK' in line: continue
        m=re.search(r'profile\("([^"]+)", (-?\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+)',line)
        if not m: raise ValueError('unrecognized static profile')
        xb[m[1]]=max(abs(int(m[n])) for n in (2,4,5,7))
    closure=set()
    _, effects=legacy.check_effects(root,dynamic,closure)
    programs={}
    for f in root.rglob('*'):
        if f.suffix not in ('.tesf','.schem') or f.stem not in closure: continue
        if f.stem in programs: raise ValueError('duplicate resource '+f.stem)
        programs[f.stem]=hashlib.sha256(f.read_bytes()).hexdigest()
    if set(programs)!=closure: raise ValueError('incomplete transitive resource list')
    return dynamic, xb, programs, effects

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--certified-legacy-pack',required=True,type=Path)
    parser.add_argument('--exact-pack',required=True,type=Path)
    parser.add_argument('--exact-catalog',required=True,type=Path)
    args=parser.parse_args()
    base,exact=args.certified_legacy_pack,args.exact_pack
    with contextlib.redirect_stdout(io.StringIO()) as attestation: legacy.verify(base)
    a,old_digest=all_resources(base); b,new_digest=all_resources(exact)
    contract=json.loads(Path(__file__).with_name('exact-r16-v2.acceptance.json').read_text())
    if new_digest!=contract['tree_sha256']: raise ValueError('exact archive tree mismatch')
    if 'archive-sha256:'+new_digest not in args.exact_catalog.read_text(): raise ValueError('wrong catalog provenance')
    old,old_x,oa,oe=analyze(base,legacy.SOURCE/'OrigenBoundsCatalog.java')
    new,new_x,na,ne=analyze(exact,args.exact_catalog)
    changes=sorted(p for p in (a.keys()|b.keys()) if p not in a or p not in b or a[p].read_bytes()!=b[p].read_bytes())
    changed_closure=sorted(i for i in oa.keys()&na.keys() if oa[i]!=na[i])
    print(json.dumps({
        'certified_legacy_verifier':attestation.getvalue().strip(),
        'legacy_tree':old_digest,'exact_tree':new_digest,'legacy_files':len(a),'exact_files':len(b),
        'different_resource_count':len(changes),'legacy_dynamic_roots':len(old),'exact_dynamic_roots':len(new),
        'exact_static_roots':len(new_x),'exact_largest_static_xz_bound':max(new_x.values()),
        'added_dynamic_roots':sorted(new.keys()-old.keys()),'removed_dynamic_roots':sorted(old.keys()-new.keys()),
        'legacy_transitive_program_count':len(oa),'exact_transitive_program_count':len(na),
        'removed_transitive_programs':sorted(oa.keys()-na.keys()),'added_transitive_programs':sorted(na.keys()-oa.keys()),
        'changed_common_transitive_programs':changed_closure, 'changed_common_dynamic_root_count':len(set(changed_closure)&new.keys()),
        'old_effect_sites':oe,'exact_effect_sites':ne,'exact_narrowed_radius_certified':False,
        'meaning':'These are review inputs, not a proof of geometric bounds. Preserve the general envelope.'
    },indent=2,sort_keys=True))
if __name__=='__main__':main()
