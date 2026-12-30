"""Verify exact script identity, independent finite lexical source bounds and operation ceilings.
Run in a candidate tools tree with the explicit 30-hash patch applied. No fallback admission."""
import argparse,sys,json,pathlib,hashlib
p=argparse.ArgumentParser();p.add_argument('tools',type=pathlib.Path);p.add_argument('pack',type=pathlib.Path);p.add_argument('manifest',type=pathlib.Path);p.add_argument('pins',type=pathlib.Path);a=p.parse_args()
sys.path.insert(0,str(a.tools.resolve()));import r16_guarded_flagship_profile as proof,generate_bounds_profiles as g
m=json.loads(a.manifest.read_text());pins=json.loads(a.pins.read_text());assert len(pins)==30;h=hashlib.sha256();files=sorted(f for f in a.pack.rglob('*') if f.is_file());assert len(files)==1893
for f in files:h.update(f.relative_to(a.pack).as_posix().encode()+b'\0'+hashlib.sha256(f.read_bytes()).digest())
assert h.hexdigest()==m['output_tree']=='1374fd73cb00a24bd7a009d51a3ecea3476252362379d8a4a855fbee56da7b8b'
for sid,sha in sorted(pins.items()):
 r=m['records'][sid];b=(a.pack/r['script']).read_bytes();assert hashlib.sha256(b).hexdigest()==sha==r['script_sha256'];v=proof.analyze(b,sid);assert v is not None;bounds,counts=v;writes=counts['block'];reads=counts['getBlock']+writes;assert max(writes,reads)<=g.MAX_OPERATIONS
 def contains(box,target):return all(box[i][0]<=target[i] and box[i][1]>=target[i+3] for i in range(3))
 w=bounds['block'];rr=[(min(a,c),max(b,d)) for (a,b),(c,d) in zip(w,bounds['getBlock'])]
 assert contains(w,r['bounds_all_writes']) and contains(rr,r['guard']['bounds']),sid
 assert max(abs(rr[i][j]) for i in (0,2) for j in (0,1))<=256
 assert r['origin_min']+rr[1][0]>=-64 and r['origin_max']+rr[1][1]<=319
 assert proof.analyze(b+b'\n// unpinned mutation\n',sid) is None
 print(sid,w,rr,writes,reads,sha,flush=True)
print('QUALITY62_EXACT_30_LEXICAL_PROOFS_PASS')
