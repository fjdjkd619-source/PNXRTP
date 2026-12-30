#!/usr/bin/env python3
"""Compare semantic content and projected winners across two stopped, separately CRC-verified v4 test WALs.
Read-only. Does not verify CRC or compare LevelDB bytes: use VerifySmokePersistence for that first.
Within-record last write, across-record lexicographically smallest full stableId, as in PlacementProjection.
"""
import argparse, collections, hashlib, json, mmap, os, struct, sys

def frames(path):
    with open(path,'rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
        i=seq=0
        def string(k,end):
            n=struct.unpack_from('>i',m,k)[0]
            if not 0<=n<=1048576 or k+4+n>end: raise ValueError('bad string length')
            return m[k+4:k+4+n],k+4+n
        while i<len(m):
            magic,n=struct.unpack_from('>II',m,i);v,t,s=struct.unpack_from('>BBQ',m,i+8)
            seq+=1;end=i+8+n
            if magic!=0x50584a31 or v!=4 or s!=seq or not 10<=n<=64*1024*1024 or end+4>len(m):raise ValueError(f'bad frame {seq}')
            world,k=string(i+18,end)
            if t==1:
                seed,x,z=struct.unpack_from('>qii',m,k);feat,k=string(k+16,end);name,k=string(k,end)
                if k+24>end:raise ValueError('short placement key')
                ox,oy,oz,rot,ordinal=struct.unpack_from('>iiiiq',m,k)
                yield t,world,(x,z),(seed,feat,name,ox,oy,oz,rot,ordinal),m[i+18:end],m[k+24:end]
            elif t in (2,3,4):
                pos=struct.unpack_from('>ii',m,k);receipt=string(k+8,end)[0] if t==4 else b''
                yield t,world,pos,None,b'',receipt
            else:raise ValueError(f'unknown event {t}')
            i=end+4

def closure(pos,reach):
    r=(reach+15)//16
    return {(pos[0]+x,pos[1]+z) for x in range(-r,r+1) for z in range(-r,r+1)}

def scan(path,reach):
    counts=collections.Counter();starts={};done=set();ack={};world=None
    for t,w,pos,_,raw,body in frames(path):
        if world is None:world=w
        if w!=world:raise ValueError('mixed world keys')
        counts[t]+=1
        if t==3:
            if pos in starts:raise ValueError('duplicate start')
            starts[pos]=hashlib.sha256()
        elif t==1:
            if pos not in starts or pos in done:raise ValueError('placement outside anchor session')
            starts[pos].update(raw)
        elif t==2:
            if pos not in starts or pos in done:raise ValueError('invalid completion')
            done.add(pos)
        else:
            if pos in ack or not closure(pos,reach)<=done:raise ValueError('duplicate/premature ack')
            ack[pos]=body
    return world,counts,{p:starts[p].hexdigest() for p in done},ack,len(starts)-len(done)

def writes(body):
    n=struct.unpack_from('>i',body,0)[0];q=4
    if not 0<=n<=2000000:raise ValueError('bad write count')
    for _ in range(n):
        x,y,z,l,size=struct.unpack_from('>iiiBi',body,q);q+=17
        if not 1<=size<=65536 or q+size>len(body):raise ValueError('bad state')
        yield (x,y,z,l),body[q:q+size];q+=size

def physical(path,changed,targets):
    blobs=collections.defaultdict(collections.Counter);blocks=collections.defaultdict(dict);winners={}
    for t,w,pos,key,_,body in frames(path):
        if t!=1:continue
        seed,feat,name,ox,oy,oz,rot,ordinal=key
        if pos in changed:blobs[pos][(feat,name,ox,oy,oz,rot,hashlib.sha256(body).digest())]+=1
        local={}
        for cell,state in writes(body):
            if pos in changed:blocks[pos][cell]=state
            if (cell[0]>>4,cell[2]>>4) in targets:local[cell]=state
        if local:
            ident=hashlib.sha256(b'\x1f'.join([w,str(seed).encode(),str(pos[0]).encode(),str(pos[1]).encode(),feat,name,*[str(x).encode() for x in (ox,oy,oz,rot,ordinal)]])).digest()
            for cell,state in local.items():
                if cell not in winners or ident<winners[cell][0]:winners[cell]=(ident,state)
    return blobs,blocks,{p:v[1] for p,v in winners.items()}

def diff(a,b):
    return a.keys()-b.keys(),b.keys()-a.keys(),{p for p in a.keys()&b.keys() if a[p]!=b[p]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('old');p.add_argument('new');p.add_argument('--max-mib',type=int,default=256,help='max size of each diagnostic WAL (1..1024 MiB)');p.add_argument('--old-reach',type=int,default=80);p.add_argument('--new-reach',type=int,default=80);p.add_argument('--center',type=int,nargs=2,default=(0,0));p.add_argument('--require-equal',action='store_true',help='require same full anchor sets/content, 21 complete projections and five matching receipts');a=p.parse_args()
    if not all(0<=r<=256 for r in (a.old_reach,a.new_reach)):p.error('test reaches must be 0..256')
    if not 1<=a.max_mib<=1024 or any(not 0<os.path.getsize(k)<=a.max_mib*1024*1024 for k in (a.old,a.new)):p.error('input exceeds selected file budget or is empty')
    ow,oc,oh,oa,ou=scan(a.old,a.old_reach);nw,nc,nh,na,nu=scan(a.new,a.new_reach)
    if ow!=nw:raise ValueError('different world identities')
    common=oh.keys()&nh.keys();changed={q for q in common if oh[q]!=nh[q]}
    x,z=a.center;five={(x,z),(x-1,z),(x+1,z),(x,z-1),(x,z+1)}
    targets={(x+i,z+j) for x,z in five for i in (-1,0,1) for j in (-1,0,1)}
    targets={t for t in targets if closure(t,a.old_reach)<=oh.keys() and closure(t,a.new_reach)<=nh.keys()}
    ar,ab,ap=physical(a.old,changed,targets);br,bb,bp=physical(a.new,changed,targets)
    labels=('first_only','second_only','different_state');tally=collections.Counter();positions=set();bd=md=0;features=collections.Counter()
    for pos in changed:
        bd+=ar[pos]!=br[pos]
        for k,n in (ar[pos]-br[pos]).items():features[('first',k[1].decode())]+=n
        for k,n in (br[pos]-ar[pos]).items():features[('second',k[1].decode())]+=n
        ds=diff(ab[pos],bb[pos]);md+=any(ds)
        for label,cells in zip(labels,ds):tally[label]+=len(cells);positions.update(cells)
    per=collections.defaultdict(collections.Counter)
    for cells,label in zip(diff(ap,bp),labels):
        for x,y,z,l in cells:per[(x>>4,z>>4)][label]+=1
    receipts=all(t in oa and t in na and oa[t]==na[t] for t in five)
    equal=not ou and not nu and oh.keys()==nh.keys() and not changed and len(targets)==21 and not per and receipts
    print(json.dumps({'scope':'stopped v4 semantic test; CRC/LevelDB separately required','old_frames':dict(oc),'new_frames':dict(nc),'unfinished':[ou,nu],'common_completed_anchors':len(common),'matching_anchor_content':len(common)-len(changed),'differing_anchor_content':len(changed),'different_placement_multisets_ignoring_ordinal':bd,'different_last_per_anchor_block_maps':md,'per_anchor_cell_delta':dict(tally),'distinct_changed_cell_positions':len(positions),'affected_structure_payloads':[(side,name,n) for (side,name),n in features.most_common(30)],'complete_lighting_projection_targets':len(targets),'physical_winner_differences_by_target':{f'{x},{z}':dict(c) for (x,z),c in sorted(per.items())},'five_target_receipts_match':receipts,'five_target_winners_match':five<=targets and not bool(five&per.keys()),'full_repeat_match':equal},indent=2))
    if a.require_equal and not equal:return 1
    return 0
if __name__=='__main__':sys.exit(main())
