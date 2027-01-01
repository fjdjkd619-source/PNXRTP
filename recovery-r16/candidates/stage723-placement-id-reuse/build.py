"""Exact frozen artifact bytecode overlay, fixture only."""
import hashlib, pathlib, struct, subprocess, sys, zipfile
base=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
here=pathlib.Path(__file__).resolve().parent
core=base/'powernukkitx.jar';adapter=base/'plugins/PNX-Terra-1.0.0.jar'
sha=lambda b:hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert file_sha(core)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert file_sha(adapter)=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
prefix='org/powernukkitx/terra/crosschunk/journal/'
pins={
'PlacementJournal':'7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731',
'PlacementJournal$PreparedPlacement':'89185e096894604d8f2d3e8d1e1047718875dc92f6d22056caaf13d08489b25d',
'PlacementKey':'1c0b386708257d26ae0da9d5d1548de3f02189545848303ec6ba30cd2a4f81f7',
'PlacementRecord':'351b47d3d83159c6f43de439102e42c3f781333e4cb8c9363da57c7fa25f492f',
'JournalShardedIndex$Mutation':'38278d1f1cb89515f256df59896a6394aca21b50c4895195d5516cd18e635899',
'ChunkPos':'7afb5acedf359a0f31a475ef991b34807feb9d0f650636ff5e4da55c575926a3'}
with zipfile.ZipFile(adapter) as z:
    assert len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None
    assert all(sha(z.read(prefix+k+'.class'))==v for k,v in pins.items())
    original=z.read(prefix+'PlacementJournal.class')
transform=out/'transform';classes=out/'overlay-classes';contracts=out/'contracts'
for d in (transform,classes,contracts):d.mkdir()
subprocess.run(['javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',str(core),'-d',str(transform),str(here/'Patch723.java')],check=True)
subprocess.run(['java','-cp',str(transform)+':'+str(core),'Patch723',str(adapter),str(classes)],check=True)
subprocess.run(['javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',str(adapter)+':'+str(core),'-d',str(classes),str(here/'Stage723PlacementIdReuse.java')],check=True)
# Compare exact raw method_info bytes for every other method. Because ASM ClassWriter
# was initialized from the reader, original constant-pool indexes remain stable.
def items(data):
    pos=8
    def take(n):
        nonlocal pos
        v=data[pos:pos+n];assert len(v)==n;pos+=n;return v
    def u(n):return int.from_bytes(take(n),'big')
    count=u(2);cp={};i=1
    while i<count:
        t=u(1)
        if t==1:cp[i]=take(u(2))
        elif t in (3,4):take(4)
        elif t in (5,6):take(8);i+=1
        elif t in (7,8,16,19,20):take(2)
        elif t in (9,10,11,12,17,18):take(4)
        elif t==15:take(3)
        else:raise ValueError(t)
        i+=1
    cp_end=pos
    take(6);take(2*u(2))
    def members():
        result={}
        for _ in range(u(2)):
            start=pos;access=u(2);name=cp[u(2)];desc=cp[u(2)];attrs={}
            for _ in range(u(2)):
                attr=cp[u(2)];v=take(u(4));attrs[attr]=v
            result[(name,desc)]=(data[start:pos],attrs)
        return result
    return members(),members(),cp_end
changed=(classes/(prefix+'PlacementJournal.class')).read_bytes()
old_fields,old_methods,_=items(original);new_fields,new_methods,_=items(changed)
target=(b'appendPlacementGroupForTest',b'(Ljava/util/List;)Ljava/util/List;')
assert old_fields==new_fields and old_methods.keys()==new_methods.keys()
assert all(old_methods[k]==new_methods[k] for k in old_methods if k!=target)
old_code=old_methods[target][1][b'Code']
n=struct.unpack_from('>I',old_code,4)[0]
assert n==1426 and sha(old_code[8:8+n])=='b9977e82feb964be6b5c3791686973117732bc2bd7490a6c78f1f63c02739e40'
assert old_methods[target]!=new_methods[target]
changes={x.relative_to(classes).as_posix():x.read_bytes() for x in classes.rglob('*.class')}
assert set(changes)=={prefix+'PlacementJournal.class',prefix+'Stage723PlacementIdReuse.class'},set(changes)
output=out/'PNX-Terra-Stage723-CLOUD-TEST.jar'
with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(output,'x') as b:
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for k in sorted(changes.keys()-set(a.namelist())):b.writestr(k,changes[k],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(adapter) as a,zipfile.ZipFile(output) as b:
    assert b.testzip() is None and len(set(b.namelist()))==len(b.namelist())
    assert set(b.namelist())-set(a.namelist())=={prefix+'Stage723PlacementIdReuse.class'}
    assert set(a.namelist())<=set(b.namelist())
    diff={n for n in a.namelist() if sha(a.read(n))!=sha(b.read(n))}
    assert diff=={prefix+'PlacementJournal.class'},diff
    assert all(sha(b.read(prefix+k+'.class'))==v for k,v in pins.items() if k!='PlacementJournal')
(out/'stage723-adapter.sha256').write_text(file_sha(output)+'\n')
subprocess.run(['javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',str(output)+':'+str(core),'-d',str(contracts),str(here/'Stage723Contract.java'),str(here/'Stage723ColdProbe.java')],check=True)
print('P121_STAGE723_BUILD checkedMethods='+str(len(old_methods)-1)+' candidateSHA='+file_sha(output)+' exactOnlyGroupAndHelper=true')
