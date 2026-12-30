#!/usr/bin/env python3
"""One versioned routing correction on a private complete pack copy. Never install live."""
import argparse, hashlib, json, shutil
import yaml
from pathlib import Path
FILES={'biome-distribution/stages/climate/elevation.yml':'0989b1e16603772753d2edd850ce97baaa4a5650ffa8fd8c2ca61e3e9795f2c1','math/samplers/elevation.yml':'d0147ffddd5f0bd0d8ce37ff8022214ecc2439e9b60979119bfed030a214c030','math/functions/interpolation.yml':'d3b1dab51a3d1f041f390f258e514c5f5155ea70ef7cf5eb8419b65231d4bad1','customization.yml':'0329dec1dbd9f71f7e5492aed10ba309790c3206de3aa523416e965fdd5c94b5','biome-distribution/stages/set_biomes_in_climates.yml':'0f634dfd524c3917a4a63004dafaee0e09792cef1934d51f6196ba20a23cf83a'}
TREES={'8c5ba0a2dc72a7b1e5078095abf6d5372678b4a78e56437c37e231ed48501e06','7c34f580fd50565da9349358e1098c64d0f8cd97eb05e12157793624125f89d6'}
def hashes(root):
 h={}
 for f in root.rglob('*'):
  if f.is_symlink():raise ValueError('symlink not supported')
  if f.is_file():h[f.relative_to(root).as_posix()]=hashlib.sha256(f.read_bytes()).digest()
 return h
def tree(h):
 d=hashlib.sha256()
 for n in sorted(h):d.update(n.encode()+b'\0'+h[n])
 return d.hexdigest()
def compose(src,out):
 src=src.resolve(strict=True);out=out.resolve();h=hashes(src);old=tree(h)
 if old not in TREES or len(h)!=1545 or any(h.get(n,b'').hex()!=v for n,v in FILES.items()):raise ValueError('unknown input tree/changed distribution sources')
 if out.exists() or out.is_relative_to(src) or src.is_relative_to(out):raise ValueError('distinct new output outside source required')
 key=next(iter(FILES));st=(src/key).read_text()
 # Compare to the configured actual plateau, not hardcoded one. A disabled (zero)
 # flattening factor must never route every lowland into the FLAT bucket.
 for a,b in [('highlandsThreshold, lowlandsThreshold)','highlandsThreshold, lowlandsThreshold, maxFlattening)'),('      lowlandsThreshold: $customization.yml:elevation-lowlands-threshold','      lowlandsThreshold: $customization.yml:elevation-lowlands-threshold\n        maxFlattening: $customization.yml:flatness-factor'),('            - lowlands\n','            - lowlands\n            - maximum\n'),('if(flatness < 1, -0.25, -0.75)','if(maximum > 0, if(flatness < maximum, -0.25, -0.75), -0.25)')]:
  if st.count(a)!=1:raise ValueError('unrecognized selector')
  st=st.replace(a,b)
 selector=yaml.safe_load(st)['stages'][1]['sampler']
 if selector['variables'].get('maxFlattening')!='$customization.yml:flatness-factor' or 'maxFlattening' in selector or selector['functions']['segment']['arguments'][-1]!='maximum':raise ValueError('invalid native expression variable scope')
 shutil.copytree(src,out);(out/key).write_text(st);new=hashes(out)
 if h.keys()!=new.keys() or [n for n in h if h[n]!=new[n]]!=[key] or hashes(src)!=h:raise RuntimeError('copy mismatch')
 return {'schema':1,'scope':'private diagnostic fresh world; no generation/rarity/certification or live upgrade claim','previousTree':old,'candidateTree':tree(new),'files':len(h),'unchanged':len(h)-1,'changed':key,'before':h[key].hex(),'after':new[key].hex(),'reachCertificateInherited':False}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('new_output',type=Path);a=p.parse_args();print(json.dumps(compose(a.source,a.new_output),indent=2))
