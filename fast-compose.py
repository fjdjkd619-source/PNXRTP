import sys, pathlib, json, hashlib, subprocess, ast, inspect, re
root=pathlib.Path.cwd(); art=root/'art-source/recovery-r16/art';sys.path.insert(0,str(art))
import compose_quality_cloudbarley_moonrift_sunring_author_overlay as latest
import compose_initial_author_overlay as initial
latest.configure()
repo=root/'art-source'; rev='82f2e2839cd3dcadbdeb19f998795c0621273e6a'; current='8af0e803ed56e144e7fc5c9483cf09926892afd6'
assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()==current
old_profiles=json.loads(subprocess.check_output(['git','-C',str(repo),'show',rev+':recovery-r16/art/source_profiles.v1.json']))['profiles']; oldp={p['profileId']:p for p in old_profiles}
profiles=json.loads((art/'source_profiles.v1.json').read_text())['profiles'];newp={p['profileId']:p for p in profiles};assert oldp.keys()==newp.keys()
changed_paths=set(subprocess.check_output(['git','-C',str(repo),'diff','--name-only',rev,current,'--','recovery-r16/art'],text=True).splitlines())
allowed=lambda p: pathlib.Path(p).name.startswith(('compose_quality_','flagship_','test_','ART_','FANTASY_')) or p.endswith('source_profiles.v1.json')
assert all(allowed(p) for p in changed_paths),changed_paths
changed_mods={pathlib.Path(p).stem for p in changed_paths if p.endswith('.py') and pathlib.Path(p).name.startswith('flagship_')}
old_manifest=json.loads((root/'ci-artifact/author-expanded/composed-manifest.json').read_text()); alias_delta=json.loads((root/'ci-artifact/author-expanded/evidence/alias-delta.json').read_text())['changed']; cache=root/'quality32-cache'
assert old_manifest['output_tree']=='137642f6c24a8a4c551092b05d15e4f1d5012b829f267b398d0dbcff5f01345b'
sha=lambda b:hashlib.sha256(b).hexdigest(); reuse={}
for pid,p in newp.items():
 alias='fantasy_r16_author_'+pid;r=old_manifest['records'][alias];src=repo/p['sourcePath'];old=oldp[pid]
 if p!=old or p['gitBlobSha1']!=r['source_blob_sha1'] or src.relative_to(repo).as_posix() in changed_paths:continue
 # No reuse when this module imports an edited flagship dependency.
 imports=set()
 for n in ast.walk(ast.parse(src.read_text())):
  if isinstance(n,ast.Import):imports.update(x.name.split('.')[0] for x in n.names)
  elif isinstance(n,ast.ImportFrom) and n.module:imports.add(n.module.split('.')[0])
 if imports&changed_mods:continue
 assert r['source_path']==p['sourcePath'] and r['loot_companion']==p['lootCompanionPath'] and r['loot_sha256']==sha((repo/p['lootCompanionPath']).read_bytes())
 assert r['mode']==initial.mode_for(pid) and r['biome']==initial.NATURAL.get(pid)
 s=(cache/r['script']).read_bytes(); assert sha(s)==r['script_sha256']; f=(cache/r['feature_path']).read_bytes();assert sha(f)==r['feature_sha256']
 if r['script'] in alias_delta:
  d=alias_delta[r['script']];assert sha(s)==d['new']; lines=s.splitlines(keepends=True); i=next(i for i,l in enumerate(lines) if re.search(rb'(?<![A-Za-z])block\(',l)); pref=b''.join(lines[:i]);suffix=b''.join(lines[i:]);assert sha(suffix)==d['unchangedGeometryActorSuffixSHA256'];marker=b'if(material=="minecraft:dirt_with_roots")allowed=true;';fix=marker+b'if(material=="minecraft:rooted_dirt")allowed=true;';assert pref.count(fix)==d['aliasGuardOccurrences'];s=pref.replace(fix,marker)+suffix;assert sha(s)==d['old']
 r=dict(r);r['script_sha256']=sha(s);reuse[pid]=(r,s,f)
print('CACHE_EXACT_REUSE',len(reuse),'RECOMPOSE',len(newp)-len(reuse),sorted(set(newp)-set(reuse)),flush=True)
assert len(reuse)>=110 and len(newp)-len(reuse)>=30
initial._EXACT_REUSE=reuse
source=inspect.getsource(initial.compose)
needle='        module=load_module(src,pid)\n';assert source.count(needle)==1
source=source.replace(needle,'''        if pid in _EXACT_REUSE:
            r,script_bytes,feature_bytes=_EXACT_REUSE[pid]
            spath=r["script"];fpath=r["feature_path"]
            require(spath not in original and fpath not in original,"alias clobbers base")
            (output/spath).write_bytes(script_bytes);(output/fpath).write_bytes(feature_bytes);added|={spath,fpath}
            if r["biome"]:
                bpath=biome_map[r["biome"]][0];require(bpath==r["biome_path"],"biome path drift");append_biome_ref(output/bpath,feature);changed.add(bpath)
            actor_proof=r["actors"]
            total_chest+=sum(a["type"]=="Chest" for a in actor_proof);total_entries+=sum(a.get("entries",0) for a in actor_proof)
            total_spawners+=sum(a["type"]=="MobSpawner" for a in actor_proof);total_trials+=sum(a["type"]=="TrialSpawner" for a in actor_proof);total_vaults+=sum(a["type"]=="Vault" for a in actor_proof)
            records[alias]=r;print("CACHE_PROFILE",alias,flush=True);continue
        module=load_module(src,pid)
''')
exec(compile(source,'<exact-cache-compose>','exec'),initial.__dict__)
initial.compose(root/'ci-artifact/content-pack/terra-overworld-fantasy',root/'latest-r16-fast',root/'latest-r16-fast-proof',root/'latest-r16-fast.zip')
