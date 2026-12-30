"""Rebuild the exact already-tested public-release asset from official GitHub Actions artifacts.
Copies original compressed bytes and original ZIP headers; independent of zlib/version.
No code or world runs and no credential is read. Every artifact/JAR/outer ZIP is digest-pinned.
"""
from pathlib import Path
import argparse,zipfile,hashlib,struct,json,io,shutil
sha=lambda b:hashlib.sha256(b).hexdigest()
def file_sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def must(v,msg):
 if not v:raise RuntimeError(msg)
ARTIFACTS={
 'a234':'14ebfa51c2df7bd0a091a7287d167b3f757d33f6f46a7ce88d38907386d4953a',
 'a214':'7a775a5d45c11ed65e066c867629d767b4b75baeb232851ffd6454eead99c43a',
 'a121':'71927f61f11ff2f05cf5409a5a3634b570540326526381f91f02be965f4dfc13'}
TARGET='PNXRTP-Fantasy-R16-P121-PRIVATE-INITIAL-TEST-VALIDATED.zip'
TARGET_SHA='70570ac2060f251475e9ffcdd3445cb69cc1aca094d0fe7330ee04ec5f01b9db'
TARGET_BYTES=130090895

def raw(z,i):
 z.fp.seek(i.header_offset);h=z.fp.read(30);must(h[:4]==b'PK\x03\x04','local header');nl,xl=struct.unpack_from('<HH',h,26);z.fp.seek(i.header_offset+30+nl+xl);return z.fp.read(i.compress_size)
def main():
 p=argparse.ArgumentParser();[p.add_argument(n,type=Path) for n in ('recipe','a234','a214','a121','out')];a=p.parse_args();a.out.mkdir();sources={}
 for key,d in ARTIFACTS.items():must(file_sha(getattr(a,key))==d,'artifact mismatch '+key)
 with zipfile.ZipFile(a.a234) as z,zipfile.ZipFile(a.a214) as y,zipfile.ZipFile(a.a121) as x:
  for key,archive,name in [('coreBase',z,'pnx/powernukkitx.jar'),('adapterBase',y,'author-expanded/PNX-Terra-1.0.0.jar'),('registry',y,'structure-admin/R16StructureRegistry.jar'),('pack',x,'Fantasy-R16-Pass121-CANONICAL.zip')]:
   target=a.out/(key+'.zip');target.write_bytes(archive.read(name));sources[key]=target
 with zipfile.ZipFile(a.recipe) as r:
  meta=json.loads(r.read('recipe.json'));must(set(meta)=={'sourceSha','core','adapter','outer'},'unexpected recipe keys');must(all(file_sha(sources[k])==v for k,v in meta['sourceSha'].items()),'source entry hash mismatch')
  for kind in ('core','adapter','outer'):
   skeleton=io.BytesIO(r.read(kind+'.skeleton'));out=a.out/(TARGET if kind=='outer' else kind+'.jar');configs={k:zipfile.ZipFile(v) for k,v in sources.items() if k in ('coreBase','adapterBase','pack','adapter')}
   try:
    with out.open('xb') as f:
     for gap,ref,mode,member,size in meta[kind]['refs']:
      d=skeleton.read(gap);must(len(d)==gap,'recipe gap truncated');f.write(d)
      if mode=='file':d=sources[ref].read_bytes()
      elif mode=='member':d=configs[ref].read(member)
      elif mode=='raw':z=configs[ref];d=raw(z,z.getinfo(member))
      else:raise RuntimeError('recipe mode')
      must(len(d)==size,'compressed segment length');f.write(d)
     shutil.copyfileobj(skeleton,f)
   finally:
    for z in configs.values():z.close()
   must(file_sha(out)==meta[kind]['sha256'],'reconstructed exact SHA mismatch '+kind);sources[kind]=out;print('EXACT_REBUILT',kind,file_sha(out),out.stat().st_size,flush=True)
  outer=sources['outer'];must(file_sha(outer)==TARGET_SHA and outer.stat().st_size==TARGET_BYTES,'release asset identity mismatch')
  with zipfile.ZipFile(outer) as z:
   must(z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==1983,'archive CRC/inventory');rows={n:h for h,n in (l.split('  ',1) for l in z.read('SHA256SUMS').decode().splitlines())};must(set(z.namelist())==set(rows)|{'SHA256SUMS'} and all(sha(z.read(n))==h for n,h in rows.items()),'inner file checksum');must(all(not n.startswith('worlds/') or n=='worlds/world/config.json' for n in z.namelist()),'no user worlds');must(len([n for n in z.namelist() if n.startswith('resource_packs/') and n.endswith('.mcpack')])==3,'three packs required')
  (a.out/(TARGET+'.sha256')).write_text(TARGET_SHA+'  '+TARGET+'\n');print('RELEASE_ASSET_EXACT_VERIFIED',TARGET,TARGET_BYTES,TARGET_SHA,'1983 files / 3 mcpack',flush=True)
if __name__=='__main__':main()
