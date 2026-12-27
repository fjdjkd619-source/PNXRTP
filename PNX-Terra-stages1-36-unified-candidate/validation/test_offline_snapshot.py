import fcntl,hashlib,importlib.util,json,os,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'deployment'/'offline-snapshot.py'
spec=importlib.util.spec_from_file_location('offline_snapshot',P);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class TestOfflineSnapshot(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.t=Path(self.temp.name);self.root=self.t/'stopped';self.root.mkdir()
  for d in ['worlds/world/db','plugins/PNX-Terra/journal','empty','resource_packs']:(self.root/d).mkdir(parents=True)
  (self.root/'server.lock').write_bytes(b'');(self.root/'worlds/world/db/CURRENT').write_bytes(b'MANIFEST-0031\n');(self.root/'plugins/PNX-Terra/journal/fixture.wal').write_bytes(bytes(range(256))*31)
  (self.root/'start.sh').write_text('#!/bin/sh\nexit 0\n');(self.root/'start.sh').chmod(0o700);self.a=self.t/'backup.zip';self.out=self.t/'new-server'
 def backup(self):return mod.backup(self.root,self.a,0)
 def test_roundtrip(self):
  os.mkfifo(self.root/'console.in');base=self.backup();self.assertEqual(base,mod.verify(self.a));self.assertEqual(base,mod.restore(self.a,self.out,0));self.assertTrue((self.out/'empty').is_dir());self.assertTrue((self.out/mod.READY).is_file());self.assertFalse((self.out/mod.INCOMPLETE).exists());self.assertFalse((self.out/'console.in').exists());self.assertFalse((self.out/'server.lock').exists());self.assertTrue(os.access(self.out/'start.sh',os.X_OK))
  for f in self.root.rglob('*'):
   if f.is_file() and f.name!='server.lock':self.assertEqual(f.read_bytes(),(self.out/f.relative_to(self.root)).read_bytes())
 def test_cannot_read_active_server(self):
  proc=subprocess.Popen([sys.executable,'-c','import fcntl,sys; f=open(sys.argv[1],"r+b");fcntl.lockf(f,fcntl.LOCK_EX);print("LOCKED",flush=True);sys.stdin.buffer.read(1)',str(self.root/'server.lock')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
  try:
   self.assertEqual(proc.stdout.readline(),b'LOCKED\n')
   with self.assertRaises((BlockingIOError,OSError)):self.backup()
   self.assertFalse(self.a.exists())
  finally:proc.communicate(b'x',timeout=5);proc.stdout.close()
 def test_never_overwrite(self):
  self.backup();initial=self.a.read_bytes()
  with self.assertRaises(ValueError):self.backup()
  self.assertEqual(initial,self.a.read_bytes());self.out.mkdir();(self.out/'owned').write_text('mine')
  with self.assertRaises(ValueError):mod.restore(self.a,self.out,0)
  self.assertEqual((self.out/'owned').read_text(),'mine')
 def test_separate_destination(self):
  with self.assertRaises(ValueError):mod.backup(self.root,self.root/'bad.zip',0)
  self.backup()
  with self.assertRaises(ValueError):mod.restore(self.a,self.root/'extra-dir',0)
  self.assertFalse((self.root/'extra-dir').exists())
 def test_disk_reserve(self):
  with self.assertRaises(ValueError):mod.backup(self.root,self.a,1024**4+1)
  self.assertFalse(self.a.exists())
 def test_no_symlinks_or_pipes(self):
  (self.root/'other').symlink_to(self.t)
  with self.assertRaises(ValueError):self.backup()
  (self.root/'other').unlink();os.mkfifo(self.root/'unknown-pipe')
  with self.assertRaises(ValueError):self.backup()
 def test_missing_data_or_lock(self):
  (self.root/'server.lock').unlink()
  with self.assertRaises(OSError):self.backup()
 def test_altered_archive_denied_without_destination(self):
  self.backup();bad=self.t/'altered'
  with zipfile.ZipFile(self.a) as a,zipfile.ZipFile(bad,'x') as out:
   for item in a.infolist():
    v=a.read(item);out.writestr(item,v.replace(b'MANIFEST-0031',b'MANIFEST-0032') if item.filename=='data/worlds/world/db/CURRENT' else v)
  with self.assertRaises(ValueError):mod.restore(bad,self.out,0)
  self.assertFalse(self.out.exists())
 def test_reject_incomplete_source(self):
  (self.root/mod.INCOMPLETE).touch()
  with self.assertRaises(ValueError):self.backup()
 def test_stale_fifo_lock_and_archive_refuse_before_read(self):
  (self.root/'server.lock').unlink();os.mkfifo(self.root/'server.lock')
  result=subprocess.run([sys.executable,str(P),'backup',str(self.root),str(self.a)],capture_output=True,timeout=2)
  self.assertNotEqual(result.returncode,0);self.assertIn(b'regular file required',result.stderr);self.assertFalse(self.a.exists())
  os.mkfifo(self.a);result=subprocess.run([sys.executable,str(P),'verify',str(self.a)],capture_output=True,timeout=2)
  self.assertNotEqual(result.returncode,0);self.assertIn(b'regular file required',result.stderr)
 def test_open_only_the_captured_parent(self):
  old=mod.inventory(self.root);name='worlds/world/db/CURRENT';d=self.root/'worlds/world/db';d.rename(self.root/'saved-db');d.symlink_to(self.root/'saved-db',target_is_directory=True)
  with self.assertRaises((OSError,ValueError)):
   with mod.source_file(self.root,name,old):self.fail('replaced parent accepted')
 def test_member_changed_to_pipe_does_not_read(self):
  name='worlds/world/db/CURRENT';old=mod.inventory(self.root);p=self.root/name;p.unlink();os.mkfifo(p)
  with self.assertRaises((ValueError,OSError)):
   with mod.source_file(self.root,name,old):self.fail('nonregular source opened for reading')
 def test_manifest_controls(self):
  for name in ('../outside','a/../b','/root','a//b','a\\b','server.lock','city/\x00'):
   with self.subTest(name=name),self.assertRaises(ValueError):mod.safe(name)
if __name__=='__main__':unittest.main()
