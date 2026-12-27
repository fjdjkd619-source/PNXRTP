#!/usr/bin/env python3
"""Verify the immutable R16-v2 horizontal write certificate; never infer a cap for new packs."""
import argparse, hashlib, importlib.util, json, math, sys
from pathlib import Path
import yaml
import verify_anchor_reach as old
spec=importlib.util.spec_from_file_location('compare_reach',Path(__file__).with_name('audit-exact-reach-delta.py'))
delta=importlib.util.module_from_spec(spec); spec.loader.exec_module(delta)
req=old.require
TREE='8c5ba0a2dc72a7b1e5078095abf6d5372678b4a78e56437c37e231ed48501e06'
CATALOG='70e9be6999edf081a7a713345c752fcb9880d25399d1682a57eef6d94f08cd08'
ROOTS='61853235e8f39a14763227e305a34b6ae42671ee9fe78e9ffe0119330939cd7a'
def verify(base, pack, catalog):
    old.verify(base)
    files,tree=delta.all_resources(pack); req(tree==TREE and len(files)==1545,'unreviewed exact pack')
    req(hashlib.sha256(catalog.read_bytes()).hexdigest()==CATALOG,'unreviewed exact catalog')
    before,_,a,_=delta.analyze(base,old.SOURCE/'OrigenBoundsCatalog.java')
    dynamic,statics,b,effects=delta.analyze(pack,catalog)
    evidence=json.loads(Path(__file__).with_name('exact-r16-v2.reach-delta.json').read_text())
    changed=sorted(n for n in a.keys() & b.keys() if a[n]!=b[n])
    req(changed==evidence['changed_common_transitive_programs'] and len(changed)==70,'unreviewed edits')
    req(len(b)==182 and effects=={'block':666,'structure':255,'state':5}, 'effect graph changed')
    req(len(statics)==276 and max(statics.values())==46,'static extents changed')
    req(dynamic.keys()-before.keys()=={'acacia_tree_procedural','dendriform_coral_procedural'}
        and before.keys() <= dynamic.keys(),'root delta')
    req(sorted(b.keys()-a.keys())==['acacia_tree_procedural','dendriform_coral_procedural','spruce_leaves']
        and a.keys()-b.keys()=={'birch_leaves_clump'},'child delta')
    req(hashlib.sha256(b''.join(k.encode()+b'\0' for k in sorted(dynamic))).hexdigest()==ROOTS,'dynamic roots')
    bconf=yaml.safe_load((base/'pack.yml').read_text()); conf=yaml.safe_load((pack/'pack.yml').read_text())
    req(conf['stages']==bconf['stages'] and len(conf['stages'])==13
        and all(s['type']=='FEATURE' and s.get('resolution',4) in (1,2,4,8,16) for s in conf['stages']),'stage origins')
    req(conf['samplers']==bconf['samplers'] and conf['functions']==bconf['functions'],'sampler/function routes')
    req({k: p.read_bytes() for k,p in files.items() if k.startswith('math/')}==
        {k:p.read_bytes() for k,p in delta.all_resources(base)[0].items() if k.startswith('math/')},'math sources')
    # The per-group derivations and the exhaustive mapping of the 70 changed programs are in
    # EXACT_R16_XZ_PROOF.md. Unchanged transitive children and audited native structure types
    # retain legacy semantics. Include outward rounding at nesting boundaries.
    caps = old.certified_reaches()
    caps.update(acacia_tree_procedural=16, dendriform_coral_procedural=5, procedural_cobweb=26,
        large_mixed_mushroom_procedural=42, medium_mixed_mushroom_procedural=28)
    for n in ('beetroot_patch','carrot_patch','firefly_bush','melon_patch','potato_patch',
              'pumpkin_patch','sweet_berry_bush_patch','wheat_patch'): caps[n]=7
    req(set(caps)==set(dynamic),'missing root inequality')
    req(max(caps.values())<=64 and max(statics.values())<=64,'no whole-chunk safety margin')
    proof=(old.SOURCE/'PinnedPackReach.java').read_text()
    req(TREE in proof and ROOTS in proof and 'V2_WRITE_REACH = 80;' in proof,'runtime drift')
    print(f'PASS v2 tree={TREE} files=1545 static=276 maxStatic=46 dynamic=115 maxDynamic={max(caps.values())} transitive=182; conservative scheduler=80 (121 anchors, 5-target union=165); reads/budgets unchanged')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('legacy-pack','pack','catalog'):p.add_argument('--'+a,required=True,type=Path)
    args=p.parse_args();verify(args.legacy_pack,args.pack,args.catalog)
