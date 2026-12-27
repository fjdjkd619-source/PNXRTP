#!/usr/bin/env python3
"""Package four original 32² engine art assets and a 128² atlas icon; never opens or embeds PastelCuteWorld."""
import argparse,hashlib,json,struct,uuid,zipfile
from pathlib import Path
PATHS=[f'textures/blocks/{s}.png' for s in ('planks_oak','hardened_clay_stained_white','glazed_terracotta_white','amethyst_block')]
HEADER='a5089043-4ad0-4566-aabf-839e1c4fb4f1';MODULE='e7d06534-a1a0-4dd7-b4b2-0fc65ae7cd72'
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('tiles',type=Path);ap.add_argument('new_output',type=Path)
 a=ap.parse_args();root=a.tiles.resolve();o=a.new_output
 if o.suffix!='.mcpack' or o.exists():raise SystemExit('new .mcpack output required')
 ns=PATHS+['pack_icon.png'];payload={}
 for n in ns:
  p=root/n
  if p.is_symlink() or not p.is_file():raise SystemExit('missing regular '+n)
  d=p.read_bytes()
  if d[:8]!=b'\x89PNG\r\n\x1a\n' or d[12:16]!=b'IHDR':raise ValueError(n+' not PNG')
  w=128 if n=='pack_icon.png' else 32
  if struct.unpack_from('>II',d,16)!=(w,w):raise ValueError(n+' dimensions')
  payload[n]=d
 m={'format_version':2,'header':{'name':'Hearthglass | Тёплая мастерская','description':'Тёплый дуб, светлая известка, шиповник на керамике и сумеречный аметист. Отдельное дополнение PNXRTP.','uuid':HEADER,'version':[1,0,0],'min_engine_version':[1,20,0]},'modules':[{'type':'resources','uuid':MODULE,'version':[1,0,0]}]}
 payload['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode()
 with zipfile.ZipFile(o,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(payload.items()):
   info=zipfile.ZipInfo(n,(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,b)
 with zipfile.ZipFile(o) as z:assert z.testzip() is None and set(z.namelist())==set(payload)
 print(json.dumps({'bytes':o.stat().st_size,'sha256':hashlib.sha256(o.read_bytes()).hexdigest(),'header':HEADER,'module':MODULE,'assets':{n:hashlib.sha256(b).hexdigest() for n,b in payload.items()},'shape':'four 32x32 opaque color tiles; atlas icon 128x128; six archive members; zero third-party resources','original_archive_modified':False,'client_visuals_verified':False},indent=2))
if __name__=='__main__':main()
