#!/usr/bin/env python3
"""Finite diagnostic variant of exact Pass82: denser grid and a common global TOP
intersected with the original clamped surface/solid rules. No script, biome,
legacy feature, lab route, placement guard or dependency reach is altered."""
import argparse,hashlib,json,zipfile,stat
from pathlib import Path,PurePosixPath
import yaml
BASE='0180fb5c798dbd56b00f11e07a46ddc4baa78a29c7fe87b48e9846f54df044cf'
BASE_ZIP='1676a9be3feb37ce2bc6d00ce99b7ac52bd1596f2494840653659722d3bb4533'
def sha(b):return hashlib.sha256(b).hexdigest()
def tree(d):
 h=hashlib.sha256()
 for n,x in sorted(d.items()):h.update(n.encode()+b'\0'+bytes.fromhex(x))
 return h.hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('pack','manifest','output','proof'):p.add_argument(n,type=Path)
 a=p.parse_args();assert not a.output.exists() and not a.proof.exists()
 assert sha(a.pack.read_bytes())==BASE_ZIP;m=json.loads(a.manifest.read_text());assert m['output_tree']==BASE and m['output_files']==1893 and m['new_aliases']==151
 dry={r['feature_path']:r for r in m['records'].values() if r['mode']=='dry_natural'};assert len(dry)==58
 radius=max(max(abs(r['guard']['bounds'][i]) for i in (0,2,3,5)) for r in dry.values());assert radius==66
 width,pad=256,160;assert pad+1>2*radius
 old,new,changes={},{},{}
 with zipfile.ZipFile(a.pack) as z,zipfile.ZipFile(a.output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as out:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==1893
  for n in sorted(z.namelist()):
   i=z.getinfo(n);q=PurePosixPath(n);assert not q.is_absolute() and '..' not in q.parts and not i.is_dir() and stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG)
   raw=z.read(n);old[n]=sha(raw);fixed=raw
   if n in dry:
    r=dry[n];assert old[n]==r['feature_sha256'];f=yaml.safe_load(raw);assert f['id']==r['feature'] and f['type']=='FEATURE';assert f['distributor']=={'type':'PADDED_GRID','width':4096,'padding':256,'salt':59317};assert f['locator']['type']=='AND' and [x['type'] for x in f['locator']['locators']]==['SURFACE','ADJACENT_PATTERN']
    marker=b'    - type: SURFACE\n';assert raw.count(marker)==1 and raw.count(b'  width: 4096\n')==1 and raw.count(b'  padding: 256\n')==1
    # TOP scans global range even when Column clamped; following SURFACE
    # keeps that Y inside the actual provider's current range; original solid
    # adjacent check still applies. All dry features share the same TOP range.
    fixed=raw.replace(b'  width: 4096\n',b'  width: 256\n').replace(b'  padding: 256\n',b'  padding: 160\n').replace(marker,b'    - type: TOP\n      range:\n        min: -63\n        max: 319\n'+marker)
    f['distributor']['width']=width;f['distributor']['padding']=pad;f['locator']['locators'].insert(0,{'type':'TOP','range':{'min':-63,'max':319}});assert yaml.safe_load(fixed)==f
    r['feature_sha256']=sha(fixed);changes[n]={'old':old[n],'new':r['feature_sha256']}
   new[n]=sha(fixed);info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;out.writestr(info,fixed)
 assert tree(old)==BASE and len(changes)==58 and set(changes)=={n for n in old if old[n]!=new[n]}
 with zipfile.ZipFile(a.output) as z:assert z.testzip() is None and len(z.namelist())==1893 and all(sha(z.read(n))==new[n] for n in new)
 m['output_tree']=tree(new);m['exclusiveDryGridDiagnostic']={'oldCell':4352,'candidateCell':width+pad,'densityMultiplier':(4352/(width+pad))**2,'minAxisGap':pad+1,'minPairReadWriteGap':pad+1-2*radius,'maxDryRadius':radius,'changes':changes,'scope':'dry natural candidate only; TOP global surface before original clamped solid filter; historic/lab unchanged; no runtime/site acceptance'}
 a.proof.mkdir();(a.proof/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');(a.proof/'delta.json').write_text(json.dumps(m['exclusiveDryGridDiagnostic'],indent=2)+'\n');print('EXACT_EXCLUSIVE_DRY_GRID_CANDIDATE',tree(new),sha(a.output.read_bytes()),len(changes),'minPairGap',pad+1-2*radius,'density',m['exclusiveDryGridDiagnostic']['densityMultiplier'])
if __name__=='__main__':main()
