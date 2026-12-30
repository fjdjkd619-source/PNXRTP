#!/usr/bin/env python3
"""Verify operator adaptation on a stopped disposable extraction of an actual
previously accepted private initial kit. Does not launch a server."""
import argparse,hashlib,subprocess,tempfile,zipfile,sys,shutil
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('scratch',type=Path);a=p.parse_args()
tool=Path(__file__).resolve().parents[1]/'deployment/prepare-separate-test-network.py'
root=Path(tempfile.mkdtemp(prefix='network-operator-exact-',dir=a.scratch)).resolve()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
 with zipfile.ZipFile(a.archive) as z:
  assert z.testzip() is None and all('..' not in Path(i.filename).parts and not Path(i.filename).is_absolute() for i in z.infolist());z.extractall(root)
 original={p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
 def run(port=19144):return subprocess.run([sys.executable,str(tool),str(root),'--bind','0.0.0.0','--port',str(port)],capture_output=True,text=True)
 assert run(65535).returncode==2
 (root/'worlds/world/db').mkdir();assert run().returncode==2;(root/'worlds/world/db').rmdir()
 cfg=root/'pnx.yml';raw=cfg.read_bytes();cfg.write_bytes(raw+b'\n');assert run().returncode==2;cfg.write_bytes(raw)
 j=run();assert j.returncode==0,j.stderr;print(j.stdout.strip())
 new={p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
 assert set(new)-set(original)=={'NETWORK-OPERATOR-CHANGE.json'}
 assert {k for k in original if original[k]!=new[k]}=={'pnx.yml','server.properties','SHA256SUMS'}
 assert run().returncode==2 and all(sha(root/n)==h for h,n in (line.split('  ',1) for line in (root/'SHA256SUMS').read_text().splitlines()))
 assert 'allowList: true' in cfg.read_text() and 'xboxAuth: true' in cfg.read_text()
 print('ACTUAL_KIT_NETWORK_OPERATOR_CONTRACT_PASS exact input files',len(original),'4 explicit negative controls; 2 config edits only; no server started')
finally:shutil.rmtree(root)
