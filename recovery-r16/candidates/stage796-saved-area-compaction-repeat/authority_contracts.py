#!/usr/bin/env python3
"""Stage796 independent parser synthetic positive/negative, no native or host."""
import hashlib,io,struct,sys,zlib
import authority as a
import proof

def string(s):
    b=s.encode('utf-8');return struct.pack('>i',len(b))+b

def data(b):return struct.pack('>i',len(b))+b

def event(t,seq,x=0,z=0,world=proof.WORLD):
    return struct.pack('>Bq',t,seq)+string(world)+struct.pack('>ii',x,z)+(string('a'*64) if t==4 else b'')

def placement(seq):
    # Same exact v4/Checkpoint.writePlacement field order, all four intent families.
    return (struct.pack('>Bq',1,seq)+string(proof.WORLD)+struct.pack('>qii',999,0,0)+string('a:feature')+string('a:structure')
      +struct.pack('>iiiiq',0,70,0,1,7)
      +struct.pack('>i iiiB',1,0,70,0,0)+data(b'canonical-state')
      +struct.pack('>i iii',1,0,70,0)+string('Chest')+data(b'canonical-nbt')
      +struct.pack('>i iiiB',1,0,70,0,1)
      +struct.pack('>i',1)+bytes(range(16))+string('minecraft:pig')+struct.pack('>dddff',.5,70.,.5,0.,0.)+data(b''))

def frame(logical):
    b=b'\x04'+logical
    return struct.pack('>II',0x50584a31,len(b))+b+struct.pack('>I',a.crc_fn()(b))

def checkpoint(events,water=None,zbytes=None):
    raw=struct.pack('>qi',len(events) if water is None else water,len(events))+b''.join(events)
    payload=zlib.compress(raw) if zbytes is None else zbytes
    head=struct.pack('>III',0x50584350,2,len(payload))
    return head+payload+hashlib.sha256(head+payload).digest()

def verify(cp,tail):
    return a.authority(io.BytesIO(cp) if cp is not None else None,io.BytesIO(tail),sys.argv[1] if len(sys.argv)>1 else None)

def refuses(f):
    try:f()
    except (AssertionError,ValueError,UnicodeError,zlib.error,struct.error):return
    raise AssertionError('negative unexpectedly accepted')

events=[event(3,1),placement(2),event(2,3),event(4,4)]
cp=checkpoint(events)
tail=frame(event(3,5,1,1))
x=verify(cp,tail)
assert x['frames']==5 and x['uniqueLogicalIdentities']=={'1':1,'2':1,'3':2,'4':1}
assert x['acks']=={'0,0':'a'*64} and x['checkpoint']['watermark']==4 and x['tail']['firstSequence']==5
assert x['logicalSHA256']==hashlib.sha256(b''.join(events)+event(3,5,1,1)).hexdigest()
assert verify(cp,b'')['frames']==4 and verify(cp,b'')['tail']['frames']==0
assert verify(None,b''.join(frame(v) for v in events))['acks']=={'0,0':'a'*64}
assert x['sha256']!=verify(cp,b'')['sha256']
for bad in (cp[:-1],cp[:-1]+bytes([cp[-1]^1]),cp+b'\0',checkpoint(events,water=5),
            checkpoint([event(3,1),event(2,3)]),checkpoint([event(3,1),event(3,2)])):
    refuses(lambda:verify(bad,b''))
concat=zlib.compress(struct.pack('>qi',4,4)+b''.join(events))+zlib.compress(b'hidden')
refuses(lambda:verify(checkpoint(events,zbytes=concat),b''))
for bad in (tail[:-1],tail[:-1]+bytes([tail[-1]^1]),frame(event(3,4,1,1)),
            frame(event(3,6,1,1)),frame(event(3,5,0,0)),frame(event(4,5,0,0)),
            frame(event(3,5,1,1,'wrong')),frame(event(3,5,1,1)+b'\0')):
    refuses(lambda:verify(cp,bad))
# Truncated placement and invalid bounded intent count/layer are refused by exact parsing.
refuses(lambda:verify(checkpoint([event(3,1),placement(2)[:-1]]),b''))
prefix=(struct.pack('>Bq',1,1)+string(proof.WORLD)+struct.pack('>qii',999,0,0)+string('a:feature')+
        string('a:structure')+struct.pack('>iiiiq',0,70,0,1,7))
refuses(lambda:verify(checkpoint([prefix+struct.pack('>i',2_000_001)]),b''))
refuses(lambda:verify(checkpoint([prefix+struct.pack('>i iiiB',1,0,70,0,2)+data(b'x')+struct.pack('>iii',0,0,0)]),b''))
admit='[INFO] P121_STAGE794_CANONICAL_ADMITTED events=450,021 maximum=243,901 heapBytes=82,718,528'
pub='[INFO] Canonical ordered history checkpoint published without external sort at watermark 450,021'
row=a.compactions(admit+'\n'+pub);assert len(row)==1 and row[0]['reservedBytes']==82718528
for log in (admit,pub,admit+'\n'+admit+'\n'+pub,admit.replace('82,718,528','1')+'\n'+pub,
            admit+'\n'+pub.replace('450,021','450,022'),admit+'\n'+pub+'\nProcess-wide journal heap admission denied'):
    refuses(lambda:a.compactions(log))
assert not a.compactions('')
assert proof.play_persistence(x,x,'',{})['savedOnlyEvidencePass']
assert not proof.play_persistence(x,verify(cp,b''),'',{})['savedOnlyEvidencePass']
print('P121_STAGE796_AUTHORITY_CONTRACTS_PASS checkpointSHA=true strictZlib=true tailCRC=true exactSequence=true uniqueIdentities=true emptyTail=true pairedCompaction=true noNative=true')
