import pathlib,hashlib,zipfile,json,os,re,shutil
root=pathlib.Path.cwd();src=root/'latest-r16-fast';proof=root/'latest-r16-fast-proof';dest=root/'final-pack';m=json.loads((proof/'manifest.json').read_text());assert not (proof/'INCOMPLETE').exists() and len(m['records'])==151 and m['output_files']==1893
sha=lambda b:hashlib.sha256(b).hexdigest()
def tree(d):
 h=hashlib.sha256()
 for p in sorted(x for x in d.rglob('*') if x.is_file()):h.update(p.relative_to(d).as_posix().encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
 return h.hexdigest()
assert tree(src)==m['output_tree'];shutil.copytree(src,dest)
old=b'if(material=="minecraft:dirt_with_roots")allowed=true;';new=old+b'if(material=="minecraft:rooted_dirt")allowed=true;';total=0
for r in m['records'].values():
 p=dest/r['script'];raw=p.read_bytes();assert sha(raw)==r['script_sha256'];lines=raw.splitlines(keepends=True);i=next(i for i,line in enumerate(lines) if re.search(rb'(?<![A-Za-z])block\(',line));prefix=b''.join(lines[:i]);suffix=b''.join(lines[i:]);n=prefix.count(old)
 if n:
  assert new not in prefix;p.write_bytes(prefix.replace(old,new)+suffix);assert p.read_bytes().endswith(suffix);total+=n
files=[p for p in dest.rglob('*') if p.is_file()];assert len(files)==1893 and len(list((dest/'structures/fantasy').glob('fantasy_r16_author_*.tesf')))==151 and len(list((dest/'features/fantasy').glob('fantasy_r16_author_*.yml')))==151
assert (dest/'pack.yml').is_file() and all(not p.is_symlink() and p.suffix not in ('.jar','.java','.mcpack') for p in files)
assert tree(dest)=='1374fd73cb00a24bd7a009d51a3ecea3476252362379d8a4a855fbee56da7b8b'
print('R16_CONFIG_PACK_SHA256_TREE',tree(dest),'FILES',len(files),'ALIAS_GUARDS',total)
(root/'pack-export-result.json').write_text(json.dumps({'tree':tree(dest),'files':len(files),'author_source':'8af0e803ed56e144e7fc5c9483cf09926892afd6','aliases':151,'chests':654,'entries':1970,'natural_candidates':58,'lab_only':93,'native_new_content':'not tested'},indent=2))
