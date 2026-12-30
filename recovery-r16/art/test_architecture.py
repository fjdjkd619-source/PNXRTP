"""Reproducible actual art geometry, disjoint serializer, route and native proof ledger."""
import collections,hashlib,json,tempfile,unittest
from pathlib import Path
import numpy as np
from architecture import cuboids,metrics,write_script
from compose import DESIGNS
from preview import route_audit
from terrain_clearance import clear_supported_paths
HERE=Path(__file__).resolve().parent
class ArtGeometryTest(unittest.TestCase):
 def test_known_source_geometry_and_routes(self):
  records=json.loads((HERE/'manifest.json').read_text())['structures'];self.assertEqual(set(records),set(DESIGNS))
  for sid,fn in DESIGNS.items():
   with self.subTest(sid=sid):
    v=fn()
    if 'terrain_clearance' in records[sid]:
     self.assertEqual(clear_supported_paths(v),records[sid]['terrain_clearance'])
    info=metrics(v);self.assertEqual(info['voxel_sha256'],records[sid]['voxel_sha256']);self.assertEqual(info['explicit_cells'],records[sid]['explicit_cells']);self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
    # Exact disjoint boxes, no duplicated or lost cells.
    a=np.zeros_like(v.a);r=v.radius;lo=v.low
    for x0,y0,z0,x1,y1,z1,m in cuboids(v):
     arr=a[y0-lo:y1-lo+1,z0+r:z1+r+1,x0+r:x1+r+1];self.assertFalse(np.any(arr));arr[:]=v.ids[m]
    self.assertTrue(np.array_equal(a,v.a))
    with tempfile.TemporaryDirectory() as tmp:
     p=Path(tmp)/'test.tesf';write_script(v,p);self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),records[sid]['script_sha256'])
 def test_native_ledger_complete(self):
  import csv
  manifest=json.loads((HERE/'manifest.json').read_text())
  inputs=json.loads((HERE/'evidence/inputs.json').read_text())
  self.assertEqual(inputs['candidate_tree_sha256'],manifest['candidate_tree_sha256'])
  rows=list(csv.DictReader((HERE/'evidence/native.tsv').read_text().splitlines(),delimiter='\t'));records=json.loads((HERE/'manifest.json').read_text())['structures'];self.assertEqual(len(rows),len(records)*8)
  for row in rows:
   r=records[row['id']];self.assertEqual(row['result'],'PASS');self.assertEqual(row['guard'],'COMPLETED');self.assertEqual(int(row['matched_native_cells']),r['explicit_cells']);self.assertEqual(int(row['occupied_nonair']),r['occupied_nonair'])
  self.assertEqual(len({(r['id'],r['seed'],r['rotation']) for r in rows}),len(rows))
if __name__=='__main__':unittest.main()
