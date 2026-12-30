#!/usr/bin/env python3
"""Independent material-blind structural duplication screen for exact composed
voxel witnesses. Exact D4 rotation/reflection/translation equivalence is a
failure. Coarse normalized overlap is review-only; not aesthetic acceptance,
not proof of no conceptual duplicate or natural placement."""
import argparse,gzip,hashlib,itertools,json
from pathlib import Path
import numpy as np

EXCLUDED={'minecraft:air','minecraft:water','minecraft:flowing_water'}
def d4(a):
 for turns in range(4):
  x=np.rot90(a,turns,axes=(0,2));yield x;yield np.flip(x,axis=0)
def bits(a):return np.packbits(np.ascontiguousarray(a).reshape(-1),bitorder='little').tobytes()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('proof',type=Path);p.add_argument('output',type=Path);p.add_argument('--expected',type=int,required=True);p.add_argument('--review-overlap',type=float,default=.84);a=p.parse_args();assert not a.output.exists() and 0<a.review_overlap<1
 manifest=json.loads((a.proof/'manifest.json').read_text());records=manifest['records'];assert len(records)==a.expected and all(k.startswith('fantasy_r16_author_') for k in records); exact={};coarse={};details={};N=24
 for name in sorted(records):
  rows=[];seen=set();count=0
  with gzip.open(a.proof/(name+'.tsv.gz'),'rt',encoding='utf-8') as f:
   for line in f:
    x,y,z,m=line.rstrip('\n').split('\t');q=(int(x),int(y),int(z));assert q not in seen;seen.add(q);count+=1
    if m not in EXCLUDED:rows.append(q)
  assert rows and count==records[name]['metrics']['explicit_cells'], (name,count,records[name]['metrics']['explicit_cells'])
  A=np.asarray(rows,dtype=np.int32);A-=A.min(axis=0);dims=A.max(axis=0)+1;assert np.prod(dims,dtype=np.int64)<=8_000_000
  voxel=np.zeros(tuple(dims),dtype=np.bool_);voxel[A[:,0],A[:,1],A[:,2]]=True
  digests=[hashlib.sha256(np.asarray(r.shape,dtype='<u4').tobytes()+bits(r)).hexdigest() for r in d4(voxel)];h=min(digests);exact.setdefault(h,[]).append(name)
  # Normalized 24^3 occupancy bins. Nonzero count, relative fraction threshold
  # in each physical bin suppress incidental singleton voxels when scaled.
  idx=(A*N)//dims;bins=np.bincount((idx[:,0]*N+idx[:,1])*N+idx[:,2],minlength=N**3).reshape((N,N,N));axis_counts=[np.bincount(np.arange(d)*N//d,minlength=N) for d in dims];cap=axis_counts[0][:,None,None]*axis_counts[1][None,:,None]*axis_counts[2][None,None,:];q=(bins>0)&(bins*5>=cap);q|=(bins>0)&(cap<=3)
  coarse[name]=[int.from_bytes(bits(r),'little') for r in d4(q)];details[name]={'solidVoxels':len(rows),'dims':dims.tolist(),'materialBlindD4Hash':h,'allAuthoredCells':count}
 pairs=[];nearest={}
 for x,y in itertools.combinations(sorted(coarse),2):
  first=coarse[x][0];score=max(((first&z).bit_count()/(first|z).bit_count() if (first|z) else 0.) for z in coarse[y]);
  if score>=a.review_overlap:pairs.append({'a':x,'b':y,'jaccard':round(score,6)})
  for n,o in ((x,y),(y,x)):
   if n not in nearest or score>nearest[n]['jaccard']:nearest[n]={'other':o,'jaccard':score}
 duplicates=[v for v in exact.values() if len(v)>1];result={'scope':'material-blind exact D4 occupancy and coarse normalized overlap screen only; not artistic/natural acceptance','tree':manifest['output_tree'],'roots':len(records),'uniqueExactD4':len(exact),'exactDuplicates':duplicates,'reviewThreshold':a.review_overlap,'reviewPairs':sorted(pairs,key=lambda q:-q['jaccard']),'nearest':{k:{'other':v['other'],'jaccard':round(v['jaccard'],6)} for k,v in nearest.items()},'details':details}
 a.output.write_text(json.dumps(result,indent=2)+'\n');print('AUTHOR_D4_DISTINCTNESS roots',len(records),'unique',len(exact),'reviewPairs',len(pairs));assert not duplicates,duplicates
if __name__=='__main__':main()
