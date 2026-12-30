#!/usr/bin/env python3
"""Explicit operator-only network adaptation of a pristine PRIVATE initial-test kit.
No deployment, no world migration, no auth/allow-list relaxation. Verify the
complete original archive inventory first, then change only listening address
and allocated UDP port in two configs. Keep original MANIFEST as provenance."""
import argparse,hashlib,ipaddress,json,os,re,sys
from pathlib import Path
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,msg):
 if not ok:raise ValueError(msg)
def verify(root):
 require(root.is_dir() and not root.is_symlink() and root.resolve()==root,'canonical separate directory required')
 require(not any((root/p).exists() or (root/p).is_symlink() for p in ('server.lock','engine','plugins/PNX-Terra/journal','worlds/world/db','NETWORK-OPERATOR-CHANGE.json')),'not a pristine separate kit')
 require((root/'worlds').is_dir() and {p.name for p in (root/'worlds').iterdir()}=={'world'} and {p.name for p in (root/'worlds/world').iterdir()}=={'config.json'},'world directory is not config-only')
 require(all((root/p).is_file() and not (root/p).is_symlink() for p in ('MANIFEST.json','SHA256SUMS','pnx.yml','server.properties','powernukkitx.jar','plugins/PNX-Terra-1.0.0.jar','worlds/world/config.json')),'required kit files missing')
 m=json.loads((root/'MANIFEST.json').read_text())
 require(m.get('privateOwnerOnly') is True and m.get('includesExistingWorlds') is False and m.get('productionAcceptance') is False and m.get('immutableNewWorldProfile') is True,'not this private version-bound initial kit')
 require(m.get('status')=='initial-test-only' and m.get('testOnlyEngineFlagsEnabled') is False,'not a verified ordinary initial-test kit')
 expected={}
 for line in (root/'SHA256SUMS').read_text().splitlines():
  h,n=line.split('  ',1);p=Path(n);require(re.fullmatch(r'[0-9a-f]{64}',h) and n not in expected and not p.is_absolute() and p.as_posix()==n and '..' not in p.parts,'invalid checksum path')
  f=root/p;require(f.is_file() and not f.is_symlink() and f.resolve()==f and sha(f)==h,'checksum mismatch: '+n);expected[n]=h
 actual=set()
 for p in root.rglob('*'):
  require(not p.is_symlink() and (p.is_file() or p.is_dir()),'nonregular kit path')
  if p.is_file():actual.add(p.relative_to(root).as_posix())
 require(actual==set(expected)|{'SHA256SUMS'},'unexpected file inventory')
 require(expected['powernukkitx.jar']==m['core'] and expected['plugins/PNX-Terra-1.0.0.jar']==m['adapter'],'engine provenance mismatch')
 return m,expected
def replaced(src,pattern,replacement,label):
 dst,n=re.subn(pattern,replacement,src,flags=re.M);require(n==1,'unexpected exact network field: '+label);return dst
def apply(root,bind,port):
 root=root.absolute();require(root.resolve()==root,'canonical path required')
 ip=ipaddress.ip_address(bind);require(ip.version==4 and not ip.is_multicast and not ip.is_link_local,'use a concrete IPv4 listener or 0.0.0.0')
 require(1024<=port<=65534,'allocated UDP port must be 1024..65534')
 m,expected=verify(root)
 p=root/'pnx.yml';s=root/'server.properties';a=p.read_text();b=s.read_text()
 require(re.search(r'^  allowList: true$',a,re.M) and re.search(r'^  xboxAuth: true$',a,re.M) and re.search(r'^white-list=true$',b,re.M) and re.search(r'^xbox-auth=true$',b,re.M),'auth/allow-list not enabled')
 aa=replaced(a,r'^  ip: 127\.0\.0\.1$',f'  ip: {ip}','pnx.ip')
 aa=replaced(aa,r'^  port: 19132$',f'  port: {port}','pnx.port')
 bb=replaced(b,r'^server-ip=127\.0\.0\.1$',f'server-ip={ip}','properties.ip')
 bb=replaced(bb,r'^server-port=19132$',f'server-port={port}','properties.port')
 # Do not silently add an unallocated second socket; server config is IPv4.
 require(re.search(r'^  allowList: true$',aa,re.M) and re.search(r'^  xboxAuth: true$',aa,re.M),'auth changed')
 receipt={'scope':'operator-selected IPv4 listener only; original archive was loopback tested. Not evidence of real client/host acceptance.','bind':str(ip),'port':port,'originalManifestSHA256':sha(root/'MANIFEST.json'),'originalChecksumsSHA256':sha(root/'SHA256SUMS'),'generationInputsUnchanged':True,'changes':{}}
 for n,old,new in [('pnx.yml',a,aa),('server.properties',b,bb)]:
  h=hashlib.sha256(new.encode()).hexdigest();receipt['changes'][n]={'oldSHA256':expected[n],'newSHA256':h};expected[n]=h
 # Do not overwrite any live or existing network-config result; failed run can
 # be recovered by extracting the pristine zip, not editing an existing world.
 verify(root)
 p.write_text(aa);s.write_text(bb)
 rec=root/'NETWORK-OPERATOR-CHANGE.json';rec.write_text(json.dumps(receipt,indent=2)+'\n');expected[rec.name]=sha(rec)
 (root/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(expected.items())))
 require(all(sha(root/n)==h for n,h in expected.items()),'post-write checksum mismatch')
 print('SEPARATE_TEST_NETWORK_PREPARED',str(ip),port,'auth+allow-list unchanged; no world started')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('kit',type=Path);p.add_argument('--bind',required=True);p.add_argument('--port',required=True,type=int);a=p.parse_args()
 try:apply(a.kit,a.bind,a.port)
 except (ValueError,OSError) as exc: p.exit(2,f'Refused: {exc}\n')
