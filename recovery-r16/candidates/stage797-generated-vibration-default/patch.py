#!/usr/bin/env python3
"""Stage797: change only one frozen native DEFAULT-capture invokestatic operand.

No ASM rewrite, frame recalculation, source rebuild of the target class, or old
WAL mutation. The helper has the identical descriptor and delegates to the original codec.
"""
import copy
import hashlib
import json
import pathlib
import struct
import sys
import zipfile

OWNER = 'org/powernukkitx/terra/delegate/PNXServerWorld'
CODEC = 'org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityNbtCodec'
HELPER = 'org/powernukkitx/terra/crosschunk/journal/pnx/GeneratedVibrationDefaults797'
METHOD = 'captureDefaultBlockEntityIntents'
MD = '(Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;Ljava/util/List;)V'
DESC = '(IIILjava/lang/String;Lorg/powernukkitx/nbt/tag/CompoundTag;)Lorg/powernukkitx/terra/crosschunk/journal/BlockEntityIntent;'
ORIGINAL_ADAPTER = '6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
STAGE796_ADAPTER = '079b54e6a621eba19896df845ecde2bb245c002d08564990abaf3e6b0f89a6f4'
CORE = '89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
TARGET_SHA = '72d2dd58fa110bdc113c79365889af05d99c81001f3ee7d48ba93ef2206a4732'
METHOD_SHA = '9d507da6b6d879099666fe19282bbf2522f33d8659e74fe34394e2e00ffddc19'
CODE_SHA = 'c85ad25ae3a90dc1cc07556bdf19944396036b104cebf5971515f9ed5c5e35ca'
CORE_MEMBERS = {
 'org/powernukkitx/level/vibration/VibrationListenerStorage.class': '37cfcd895797a14d11e40ebb4c54092565b8d2e9e92cce0e964097bf68dc0555',
 'org/powernukkitx/blockentity/BlockEntityID.class': 'be78a177c481bf257e401e1efbec62b3cb48c439e98cef2f567444c77d90abeb',
 'org/powernukkitx/block/BlockSculkSensor.class': '7d6c37d4145c293f0e048b69188dbf2fda2b26c861916f861136629bceb5b015',
 'org/powernukkitx/block/BlockCalibratedSculkSensor.class': '4f7d1d7f771d55d6e42449cc8e6b0dd79681878ac5dc1db7874deb18a3ce6a6c',
 'org/powernukkitx/block/BlockSculkShrieker.class': 'ef2c97b5ded6ff3d479503cfc03fed51f96dd5369a9704dc23a046547589aaf7',
}
def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def u2(n): return struct.pack('>H',n)
def peek2(b,p): return struct.unpack_from('>H',b,p)[0]

class Class:
    def __init__(self,b):
        self.b=b;self.p=8
        assert b[:4]==b'\xca\xfe\xba\xbe'
        count=self.read(2);self.cp=[None]*count;i=1
        while i<count:
            t=self.read(1)
            if t==1:
                size=self.read(2);v=self.take(size)
            elif t in (3,4):
                v=self.take(4)
            elif t in (5,6):
                v=self.take(8)
            elif t in (7,8,16,19,20):
                v=(self.read(2),)
            elif t in (9,10,11,12,17,18):
                v=(self.read(2),self.read(2))
            elif t==15:
                v=(self.read(1),self.read(2))
            else: raise AssertionError(t)
            self.cp[i]=(t,v);i+=2 if t in (5,6) else 1
        self.endcp=self.p
        self.take(6)
        self.take(self.read(2)*2)
        for _ in range(self.read(2)): self.member()
        self.methods={}
        for _ in range(self.read(2)):
            row=self.member();k=(row['name'],row['desc'])
            assert k not in self.methods;self.methods[k]=row
        for _ in range(self.read(2)):
            self.take(2);self.take(self.read(4))
        assert self.p==len(b)
    def take(self,n):
        if self.p+n>len(self.b): raise AssertionError('truncated class')
        v=self.b[self.p:self.p+n];self.p+=n;return v
    def read(self,n): return int.from_bytes(self.take(n),'big')
    def utf(self,i):
        t,v=self.cp[i];assert t==1;return v.decode('utf-8','replace')
    def ref(self,i):
        t,(owner,nt)=self.cp[i];assert t in (10,11)
        ct,(cls,)=self.cp[owner];assert ct==7
        ntkind,(name,desc)=self.cp[nt];assert ntkind==12
        return self.utf(cls),self.utf(name),self.utf(desc)
    def member(self):
        start=self.p;access=self.read(2);name=self.utf(self.read(2));desc=self.utf(self.read(2));code=None
        for _ in range(self.read(2)):
            attr=self.utf(self.read(2));size=self.read(4);offset=self.p
            if attr=='Code':
                assert code is None and size>=12
                n=struct.unpack_from('>I',self.b,offset+4)[0]
                assert offset+8+n<=offset+size
                code=(offset+8,n)
            self.take(size)
        return {'name':name,'desc':desc,'access':access,'raw':self.b[start:self.p],'code':code}
    def body(self,name,desc):
        p,n=self.methods[name,desc]['code'];return self.b[p:p+n]

def patch_bytes(b):
    assert sha(b)==TARGET_SHA
    c=Class(b);r=c.methods[METHOD,MD]
    assert len(c.methods)==46 and r['access']==0xa and sha(r['raw'])==METHOD_SHA
    off,n=r['code'];code=b[off:off+n]
    assert n==169 and sha(code)==CODE_SHA and code[127]==0xb8
    pos=off+128;old=peek2(b,pos)
    assert c.ref(old)==(CODEC,'toIntent',DESC)
    # This frozen fresh-capture method constructs a genuinely empty CompoundTag immediately before the codec.
    assert code[124]==0xb7 and c.ref(peek2(code,125))==('org/powernukkitx/nbt/tag/CompoundTag','<init>','()V')
    # Exact same descriptor/name-and-type. Add only Utf8, Class and Methodref,
    # leaving every preexisting constant-pool entry, stack map, offset and attribute intact.
    pool=len(c.cp);assert pool+3<65535 and c.cp[old][0]==10
    name_type=c.cp[old][1][1]
    helper=HELPER.encode('ascii')
    append=b'\x01'+u2(len(helper))+helper+b'\x07'+u2(pool)+b'\x0a'+u2(pool+1)+u2(name_type)
    out=b[:8]+u2(pool+3)+b[10:c.endcp]+append+b[c.endcp:pos]+u2(pool+2)+b[pos+2:]
    shifted=pos+len(append)
    inverse=out[:8]+u2(pool)+out[10:c.endcp]+out[c.endcp+len(append):shifted]+u2(old)+out[shifted+2:]
    assert inverse==b and sha(out)=='189217d1b04e5372d4d617d32c3024f275c89cb9d88a9194d7b69cc12fb598d0'
    d=Class(out)
    assert d.cp[:pool]==c.cp
    assert d.methods.keys()==c.methods.keys()
    exact=[k for k in c.methods if c.methods[k]['raw']==d.methods[k]['raw']]
    assert set(c.methods)-set(exact)=={(METHOD,MD)} and len(exact)==45
    new_code=d.body(METHOD,MD)
    assert new_code[:128]==code[:128] and new_code[130:]==code[130:]
    assert d.ref(peek2(new_code,128))==(HELPER,'toIntent',DESC)
    # New helper is never referenced by the other 45 methods, including inline
    # Sponge or staged NBT paths: their full original method_info is unchanged.
    return out,{'beforeClassSHA':sha(b),'afterClassSHA':sha(out),'method':METHOD,'descriptor':MD,
                'originalMethodSHA':METHOD_SHA,'originalCodeSHA':CODE_SHA,
                'newCodeSHA':sha(new_code),'changedCodeOperandOffset':128,'oldMethodRef':old,'newMethodRef':pool+2,
                'addedConstantPoolEntries':3,'unchangedFullMethodInfo':len(exact),'rawInverse':True}

def unique(z):
    names=z.namelist()
    assert len(names)==len(set(names))
    return set(names)

def main(core,original,base,compiled,out,proof):
    assert file_sha(core)==CORE and file_sha(original)==ORIGINAL_ADAPTER and file_sha(base)==STAGE796_ADAPTER
    helper=pathlib.Path(compiled).read_bytes()
    hc=Class(helper)
    assert ('toIntent',DESC) in hc.methods and hc.methods['toIntent',DESC]['access']==0x9
    member=OWNER+'.class';newmember=HELPER+'.class'
    with zipfile.ZipFile(core) as cz,zipfile.ZipFile(original) as oz,zipfile.ZipFile(base) as bz:
        assert all(sha(cz.read(n))==v for n,v in CORE_MEMBERS.items())
        for holder in ('SculkSensor','CalibratedSculkSensor','SculkShrieker'):
            cl=Class(cz.read('org/powernukkitx/block/Block'+holder+'.class'))
            code=cl.body('createBlockEntity','()Lorg/powernukkitx/blockentity/BlockEntity'+holder+';')
            assert len(code)==15 and code[1]==0xb8 and cl.ref(peek2(code,2))==('org/powernukkitx/level/vibration/VibrationListenerStorage','createInitialData','()Lorg/powernukkitx/nbt/tag/CompoundTag;')
        names=unique(bz)
        assert member in names and newmember not in names and bz.read(member)==oz.read(member)
        assert sha(bz.read(CODEC+'.class'))=='fcdf57d0f4035e715ba949ed190a4033efd25c34808129070ce1db3a26b182b7'
        assert sha(bz.read('org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityIntentApplier.class'))=='5686ee2ea6135761b24382b485af5f6f0e41449262975a0b5c01906eba58e9b7'
        candidate,info=patch_bytes(bz.read(member))
        assert patch_bytes(bz.read(member))[0]==candidate
        assert not pathlib.Path(out).exists()
        with zipfile.ZipFile(out,'x') as rz:
            for ent in bz.infolist():
                rz.writestr(copy.copy(ent),candidate if ent.filename==member else bz.read(ent))
            helperInfo=zipfile.ZipInfo(newmember,date_time=(1980,1,1,0,0,0));helperInfo.compress_type=zipfile.ZIP_DEFLATED
            rz.writestr(helperInfo,helper)
        with zipfile.ZipFile(out) as rz:
            assert rz.testzip() is None and unique(rz)==names|{newmember}
            diffs=[n for n in names if bz.read(n)!=rz.read(n)]
            assert diffs==[member]
            assert rz.read(newmember)==helper and rz.read(member)==candidate
            assert all((bz.getinfo(n).external_attr,bz.getinfo(n).create_system,bz.getinfo(n).date_time)==(rz.getinfo(n).external_attr,rz.getinfo(n).create_system,rz.getinfo(n).date_time) for n in names)
    info.update({'coreSHA':CORE,'stage703AdapterSHA':ORIGINAL_ADAPTER,'stage796AdapterSHA':STAGE796_ADAPTER,
                 'stage797AdapterSHA':file_sha(out),'helperSHA':sha(helper),'coreMembers':CORE_MEMBERS,
                 'unchangedArchiveMembers':len(names)-1,'changed':[member],'added':[newmember],
                 'sameStage703And796Target':True,'exactNativeHolderDefaults':True,
                 'authoredOrReplayMethodsChanged':False,'nativeRun':False,'productionAcceptance':False})
    p=pathlib.Path(proof);assert not p.exists();p.write_text(json.dumps(info,indent=2,sort_keys=True)+'\n')
    print(json.dumps(info,sort_keys=True))
if __name__=='__main__':
    assert len(sys.argv)==7;main(*sys.argv[1:])
