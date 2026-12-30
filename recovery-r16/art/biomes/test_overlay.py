#!/usr/bin/env python3
import os, tempfile, shutil, unittest
from pathlib import Path
from biome_art_recipe import build, apply, tree, ROOT_HASH
HERE=Path(__file__).resolve().parent
@unittest.skipUnless(os.environ.get('R16_BENCH_BASE'),'set R16_BENCH_BASE to an exact restored pack')
class OverlayChecks(unittest.TestCase):
 def setUp(self):self.source=Path(os.environ['R16_BENCH_BASE']);self.assertEqual(tree(self.source),(ROOT_HASH,1557))
 def test_reproducible(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);build(self.source,p/'new-overlay');self.assertEqual((HERE/'manifest.json').read_bytes(),(p/'new-overlay/manifest.json').read_bytes());apply(self.source,p/'new-overlay',p/'candidate');self.assertEqual(tree(p/'candidate'),('3eecc81559a3205e2388f4587e3e31608bdeaf0343b85b5753a34adda219f908',1591))
 def test_tamper_refusal_without_destination(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);build(self.source,p/'overlay');target=next(q for q in (p/'overlay/overlay').rglob('*') if q.is_file());target.write_bytes(target.read_bytes()+b'\n# tampered\n')
   with self.assertRaises(ValueError):apply(self.source,p/'overlay',p/'out')
   self.assertFalse((p/'out').exists())
 def test_overwrite_refusal(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);build(self.source,p/'overlay');(p/'existing').mkdir()
   with self.assertRaises(ValueError):apply(self.source,p/'overlay',p/'existing')
   self.assertEqual(list((p/'existing').iterdir()),[])
if __name__=='__main__':unittest.main()
