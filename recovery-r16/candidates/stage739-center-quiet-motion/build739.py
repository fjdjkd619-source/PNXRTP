"""Stage739 cloud-only fixed binary overlay; no dynamic trust.
Input is independently verified Stage724c artifact from exact run.
Only one tested helper class in noise addon and one exact identity string in adapter change."""
import hashlib,json,pathlib,zipfile,sys
sha=lambda b:hashlib.sha256(b).hexdigest()
r=pathlib.Path(sys.argv[1]);classes=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3])
oldAddon=r/'build724b/Terra-Stage724B-CENTER-CLOUD-ONLY.jar'
oldAdapter=r/'build724b/PNX-Terra-Stage724B-CLOUD-TEST-ONLY.jar'
assert sha(oldAddon.read_bytes())=='099d78028c03b593c031c281812f397336ecd68f5653d6bcdbdd2fa02ac21a06'
assert sha(oldAdapter.read_bytes())=='b0e6825f951df989e13286a9774e68c350f729fea2d29a6a6d98f94de9e61dfc'
J='com/dfsek/terra/addons/chunkgenerator/generation/math/interpolation/CenterRead724.class'
I='org/powernukkitx/terra/crosschunk/bounds/Stage724bAddonIdentity.class'
CERT='org/powernukkitx/terra/crosschunk/bounds/P121ReachCertificate.class'
oldTree='d891f7cfab51febc3d45531dd4f5884f5d6293c94d30663a3378c747a01be04b'
newTree='a0637ed789ece842d6cd847f56051ec8be3c4585f22c91c09832578a33e66e05'
repacked='595aa80039d20c328888be8884be6a061d7178d829b64b43240613e8913bee48'
def overlay(src,dst,name,replacement,oldSha,newSha):
    with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w') as b:
        assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
        assert sha(z.read(name))==oldSha and sha(replacement)==newSha
        for info in z.infolist():b.writestr(info,replacement if info.filename==name else z.read(info))
    with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst) as b:
        assert z.namelist()==b.namelist() and b.testzip() is None
        assert [n for n in z.namelist() if z.read(n)!=b.read(n)]==[name]
addon=out/'center739.jar';adapter=out/'adapter739.jar'
overlay(oldAddon,addon,J,(classes/J).read_bytes(),'5e9a6ed6ec7ee4a39fc978d267e0d88a699e6f2a9b0f4306d1400aa93e202fb8','32b6813aaa4e4d6215484a70702dfaabbdf94c3793e00aa53e5c03145fa16986')
assert sha(addon.read_bytes())=='ef9955daf92dcbf903a53fb89cbbec13c0d113727c687b65d5b208366f672856' and len(addon.read_bytes())==110204
with zipfile.ZipFile(oldAdapter) as z:
    original=z.read(I);assert original.count(oldTree.encode())==1 and newTree.encode() not in original
    candidate=original.replace(oldTree.encode(),newTree.encode())
    assert candidate.replace(newTree.encode(),oldTree.encode())==original
# The actual identity helper is ZIP_STORED and same length; patch only
# its physical payload and the two CRC fields. Avoid recompressing any entry.
import struct,zlib
assert sha(original)=='38711c23575812cfa8a3bfa54a7a576d8616533e0b0a54cdd9916bda2fba44ba'
assert sha(candidate)=='1126e23c5b3e4a9777b6dd1440183d206fc9835025fa79445ada89e5e5e279b3'
buf=bytearray(oldAdapter.read_bytes())
with zipfile.ZipFile(oldAdapter) as z:
    info=z.getinfo(I);assert info.compress_type==zipfile.ZIP_STORED and info.flag_bits==0 and info.file_size==info.compress_size==len(original)==len(candidate)
    p=info.header_offset;assert buf[p:p+4]==b'PK\x03\x04'
    fn,extra=struct.unpack_from('<HH',buf,p+26)
    local=p+30+fn+extra
    assert buf[local:local+len(original)]==original and struct.unpack_from('<I',buf,p+14)[0]==info.CRC
    central=z.start_dir;found=[]
    for entry in z.infolist():
        assert buf[central:central+4]==b'PK\x01\x02'
        fn,extra,comment=struct.unpack_from('<HHH',buf,central+28)
        if buf[central+46:central+46+fn].decode()==I:
            assert struct.unpack_from('<I',buf,central+16)[0]==info.CRC
            found.append(central)
        central+=46+fn+extra+comment
    assert len(found)==1
    crc=zlib.crc32(candidate)
    buf[local:local+len(original)]=candidate
    struct.pack_into('<I',buf,p+14,crc)
    struct.pack_into('<I',buf,found[0]+16,crc)
adapter.write_bytes(buf)
with zipfile.ZipFile(oldAdapter) as z,zipfile.ZipFile(adapter) as outzip:
    assert z.namelist()==outzip.namelist() and outzip.testzip() is None
    assert [n for n in z.namelist() if z.read(n)!=outzip.read(n)]==[I]
assert sha(adapter.read_bytes())=='5998618454b003730a2b151a1860a303ec3f963af0f76c50c4f353a40b304155'
with zipfile.ZipFile(adapter) as z:assert sha(z.read(CERT))=='0701570af6523702f03fc464a7b662e1fa6fa3e022e6c954af1ed1bc9d422518'
identity=json.loads((r/'pair-evidence/stage724b-identity-proof.json').read_text())
assert len(identity['oldFiles'])==len(identity['newFiles'])==37
name='Terra-chunk-generator-noise-3d-1.2.1-BETA+016961c19-all.jar'
agg=lambda d:sha(b''.join(k.encode()+b'\0'+bytes.fromhex(v) for k,v in sorted(d.items())))
assert agg(identity['oldFiles'])=='2c776e2ab8c34f9e705e8647a50122aec8bd31da0b991e726b1deda62480a57e'
assert agg(identity['newFiles'])==oldTree
assert agg(identity['oldFiles']|{name:sha(addon.read_bytes())})==newTree
assert agg(identity['oldFiles']|{name:sha(addon.read_bytes()+b'\0')})==repacked
print('P121_STAGE739_EXACT_HELPER_OVERLAY',json.dumps({'addon':sha(addon.read_bytes()),'adapter':sha(adapter.read_bytes()),'tree':newTree,'repackedTree':repacked,'changedOnly':[J,I],'certificateUnchanged':True,'productionAcceptance':False}))
