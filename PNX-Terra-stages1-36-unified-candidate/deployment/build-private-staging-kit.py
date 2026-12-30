#!/usr/bin/env python3
"""Build a versioned owner-private staging kit ONLY from exact approved inputs. No source download,
live configuration, user world or credential is read. No private payload belongs in Git."""
import argparse,hashlib,json,shutil,subprocess,zipfile,stat
from pathlib import Path
H=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
EXPECTED={'core':'85b7aaaae54c35804ec39d04bd978e0f1eb95d8fefbfb6c61743aa2962bcf496','adapter':'2db9c0c7be74c94714ea9a5df2ae27c7bfa98d1eb424d6c52e16e64cf8a08c34','list_plugin':'b859f46cdcf9c8f3a468cf6cf594cb19231df7d2f714e0e70774ad792fbb3358','pastel':'8a744ea9fd8c403e52be7fcd4457d2b7e593cf606083b10548d49fb5891910b4','overlay':'418084fc25c1df2b3f55f2f834aa4a171ad653d26a2ac88973c691a6d2944f23'}
PACK='6c622a74684d409c5c74ab5bc905cc6f7ed1487fcc46d4e8641d90532b26c3b1'
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in (*EXPECTED,'overworld','licenses','fresh_out'):ap.add_argument(name,type=Path)
 a=ap.parse_args();d=a.fresh_out.absolute()
 if d.exists() or d.is_symlink():raise ValueError('new owner-private destination required')
 for k,v in EXPECTED.items():
  f=getattr(a,k)
  if not f.is_file() or f.is_symlink() or sha(f)!=v:raise ValueError('wrong artifact: '+k)
 pack=a.overworld.resolve(strict=True);files={};h=hashlib.sha256()
 for p in sorted(pack.rglob('*'),key=lambda f:f.relative_to(pack).as_posix()):
  if p.is_symlink():raise ValueError('unexpected pack symlink')
  if p.is_file():n=p.relative_to(pack).as_posix();files[n]=sha(p);h.update(n.encode()+b'\0'+bytes.fromhex(files[n]))
 if len(files)!=1545 or h.hexdigest()!=PACK:raise ValueError('unknown private pack')
 d.mkdir(mode=0o700);bundle=d/'payload';bundle.mkdir(mode=0o700)
 def copy(src,dest):
  p=bundle/dest;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p)
 copy(a.core,'powernukkitx.jar');copy(a.adapter,'plugins/PNX-Terra-1.0.0.jar');copy(a.list_plugin,'plugins/R16StructureRegistry.jar')
 copy(a.pastel,'resource_packs/PastelCuteWorld.mcpack');copy(a.overlay,'resource_packs/PNXRTP-Hearthglass.mcpack')
 for name in files:copy(pack/name,'plugins/PNX-Terra/packs/OVERWORLD/'+name)
 for name in ('start.sh','offline-snapshot.py','OPERATOR_RECOVERY_RU.md','HEARTHGLASS_OVERLAY.md'):copy(H/name,name)
 copy(H/'structure-admin/README-RU.md','docs/STRUCTURE_LIST_RU.md')
 for name in ('PNX-LICENSE.txt','Terra-LICENSE.txt','adapter-LICENSE.txt'):copy(a.licenses/name,'licenses/'+name)
 (bundle/'pnx.yml').write_text('settings:\n  ip: 127.0.0.1\n  port: 19132\n  allowList: true\n  maxPlayers: 2\n  defaultLevelName: world\n  language: eng\nlevel-settings:\n  levelThread: false\n')
 (bundle/'server.properties').write_text('server-ip=127.0.0.1\nserver-port=19132\nwhite-list=true\nxbox-auth=true\nlevel-name=world\n')
 subprocess.run(['bash',str(H/'configure-terra-world.sh'),'--server-root',str(bundle),'--world','world','--seed','20261227'],check=True)
 copy(H/'STAGING_KIT_05_RU.md','README-START-HERE-RU.md')
 (bundle/'MANIFEST.json').write_text(json.dumps({'version':'05-private-owner-only-fresh-staging','core':EXPECTED['core'],'adapter':EXPECTED['adapter'],'packTree':PACK,'privateDataRights':'Do not share or publicly redistribute owner-supplied assets without license verification.','resourcePackHashes':{k:EXPECTED[k]for k in('pastel','overlay')},'optionalListCommand':EXPECTED['list_plugin'],'filesInConfigPack':len(files),'sourceReachDefault':256,'networkBinding':'127.0.0.1:19132','fullProductionAcceptance':False},indent=2)+'\n')
 rows=sorted((f.relative_to(bundle).as_posix(),sha(f))for f in bundle.rglob('*')if f.is_file());(bundle/'SHA256SUMS').write_text(''.join(f'{v}  {n}\n'for n,v in rows))
 output=d/'PNXRTP-Fantasy-R16-05-PRIVATE-FRESH-STAGING.zip'
 with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for name in sorted([n for n,_ in rows]+['SHA256SUMS']):
   f=bundle/name;info=zipfile.ZipInfo(name,date_time=(2026,12,27,0,0,0));info.create_system=3;info.external_attr=((stat.S_IFREG|(0o700 if name.endswith(('.py','.sh')) else 0o600))<<16);info.compress_type=zipfile.ZIP_STORED if name.endswith(('.jar','.mcpack')) else zipfile.ZIP_DEFLATED
   with f.open('rb') as src,z.open(info,'w') as dst:shutil.copyfileobj(src,dst,1<<20)
 with zipfile.ZipFile(output) as z:
  if len(z.infolist())!=len(rows)+1 or z.testzip() is not None or len(set(z.namelist()))!=len(rows)+1:raise IOError('invalid ZIP')
  for name,v in rows:
   with z.open(name) as f:
    if hashlib.file_digest(f,'sha256').hexdigest()!=v:raise IOError('member mismatch: '+name)
  assert z.read('SHA256SUMS')==(bundle/'SHA256SUMS').read_bytes()
 print(json.dumps({'privateArchive':output.name,'sha256':sha(output),'sizeBytes':output.stat().st_size,'members':len(rows)+1,'verifiedEachMember':True,'includesUserWorlds':False,'publicRelease':False},indent=2))
if __name__=='__main__':main()
