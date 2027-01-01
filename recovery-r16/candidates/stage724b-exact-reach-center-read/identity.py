from pathlib import Path
import hashlib,io,json,struct,zipfile,sys
def sha(b):return hashlib.sha256(b).hexdigest()
OLD='2c776e2ab8c34f9e705e8647a50122aec8bd31da0b991e726b1deda62480a57e'
NEW='d891f7cfab51febc3d45531dd4f5884f5d6293c94d30663a3378c747a01be04b'
ADDON='099d78028c03b593c031c281812f397336ecd68f5653d6bcdbdd2fa02ac21a06'
BASE_ADAPTER='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
CERT='org/powernukkitx/terra/crosschunk/bounds/P121ReachCertificate'
HELPER='org/powernukkitx/terra/crosschunk/bounds/Stage724bAddonIdentity'
C=Path('stage685-template/plugins/PNX-Terra-1.0.0.jar')
N=Path('build724b/Terra-Stage724B-CENTER-CLOUD-ONLY.jar')
OUT=Path('build724b')
assert sha(C.read_bytes())==BASE_ADAPTER
assert sha(N.read_bytes())==ADDON and len(N.read_bytes())==109987
root=Path('stage685-template/plugins/PNX-Terra/addons')
files={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file()}
assert len(files)==37 and all(n.endswith('.jar') for n in files)
assert {n:sha(b) for n,b in files.items()}==json.loads(Path(__file__).with_name('frozen-addon-files.json').read_text())
name='Terra-chunk-generator-noise-3d-1.2.1-BETA+016961c19-all.jar'
assert sha(files[name])=='da2e27d591c0bbfd7edd27aee42a15e1ef244f6034c36c600041bc61974faadd'
def aggregate(data):
    h=hashlib.sha256()
    for n,b in sorted(data.items(),key=lambda x:x[0].encode()):
        h.update(n.encode()+b'\0');h.update(hashlib.sha256(b).digest())
    return h.hexdigest()
assert aggregate(files)==OLD
candidate=files|{name:N.read_bytes()}
assert aggregate(candidate)==NEW
repack=N.read_bytes()+b'\0'
with zipfile.ZipFile(io.BytesIO(N.read_bytes())) as a,zipfile.ZipFile(io.BytesIO(repack)) as b:
    assert a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist())
repacked=aggregate(files|{name:repack})
assert repacked=='15915e38a4987207cd44290c9c87e2cede4b34b2830753ae32cc955c9a1bfb87' and repacked not in (OLD,NEW)
# Exact class preimage and full instruction sequence of the only method to change.
with zipfile.ZipFile(C) as a: original=a.read(CERT+'.class')
assert sha(original)=='1d9394a6e269b7df9380aaa1143a03eb4e34fc7869dd5a9a20f6252c6a53adfa'
u=lambda b,o:struct.unpack_from('>H',b,o)[0]
i4=lambda b,o:struct.unpack_from('>I',b,o)[0]
def cp_parse(b):
    count=u(b,8);p=10;k=1;cp={}
    while k<count:
        t=b[p];p+=1
        if t==1:
            n=u(b,p);p+=2;cp[k]=(t,b[p:p+n].decode('utf-8'));p+=n
        elif t in (3,4,9,10,11,12,17,18):cp[k]=(t,u(b,p),u(b,p+2));p+=4
        elif t in (5,6):p+=8;k+=1
        elif t in (7,8,16,19,20):cp[k]=(t,u(b,p));p+=2
        elif t==15:p+=3
        else:raise ValueError(t)
        k+=1
    return count,p,cp
count,end,cp=cp_parse(original)
assert count==285 and cp[28]==(1,OLD) and cp[27]==(8,28)
assert cp[21][0]==10 and cp[29][0]==10
def member_code(b,cp,end):
    p=end+6;p+=2+2*u(b,p)
    for kind in ('field','method'):
        n=u(b,p);p+=2
        for _ in range(n):
            flags,name,desc,attrs=struct.unpack_from('>HHHH',b,p);p+=8
            for _ in range(attrs):
                attr=u(b,p);l=i4(b,p+2);p+=6
                if kind=='method' and cp[name]==(1,'certifiedP121') and cp[attr]==(1,'Code'):
                    assert cp[desc]==(1,'(Lorg/powernukkitx/terra/crosschunk/identity/LoadedGenerationInputs$Evidence;Ljava/util/Collection;)Z')
                    return p+8,i4(b,p+4)
                p+=l
    raise AssertionError('missing certificate')
offset,length=member_code(original,cp,end)
assert length==292 and original[offset:offset+length].hex()=='2ac600472bb900070100100da0003c120d2ab6000fb60015990030121b2ab6001db6001599002412202ab60022b6001599001812251225b6001599000e1229b8002bb600159a000503ac014d014e2bb9003001003a041904b9003401009900c21904b9003a01003a051905c7000503ac1905b6003e3a062cc7008512421906b60044b600159a000503ac19061249b6004b3a071907c6001c124fb80051b800571907b6005bb60061b60067b600159a00130336081907c600081907b6006b1508ac1907c600261907b6006ba7001e3a081907c600141907b6006ba7000c3a0919081909b600701908bf19061274b600764e2db6007a9a000503ac19064d19062ca5000503ac2d1905b6007f360715079e000b101015077099000503aca7ff3a04ac4d03ac'
# Only replace invokevirtual String.equals(Object) for digest comparison with
# invokestatic helper(String,Object)Z, exact operand stack and same code length.
pattern=bytes.fromhex('121b2ab6001db60015990024')
method=original[offset:offset+length];assert method.count(pattern)==1
pos=offset+method.index(pattern)+6
assert original[pos:pos+3]==bytes.fromhex('b60015')
h=lambda n:struct.pack('>H',n)
utf=lambda s:b'\x01'+h(len(s.encode()))+s.encode()
extra=utf(HELPER)+b'\x07'+h(count)+utf('accept')+utf('(Ljava/lang/String;Ljava/lang/Object;)Z')+b'\x0c'+h(count+2)+h(count+3)+b'\x0a'+h(count+1)+h(count+4)
replacement=b'\xb8'+h(count+5)
patched=original[:8]+h(count+6)+original[10:end]+extra+original[end:pos]+replacement+original[pos+3:]
assert sha(patched)=='0701570af6523702f03fc464a7b662e1fa6fa3e022e6c954af1ed1bc9d422518'
nc,ne,np=cp_parse(patched);no,nl=member_code(patched,np,ne)
assert nc==count+6 and all(np[k]==v for k,v in cp.items()) and nl==length and no==offset+len(extra)
# Inverse byte-for-byte, includes all original code, metadata and branch offsets.
assert patched[:8]+h(count)+patched[10:end]+patched[ne:pos+len(extra)]+original[pos:pos+3]+patched[pos+len(extra)+3:]==original
helper=Path('build724b/certificate',HELPER+'.class').read_bytes()
out=OUT/'PNX-Terra-Stage724B-CLOUD-TEST-ONLY.jar'
with zipfile.ZipFile(C) as a,zipfile.ZipFile(out,'w') as b:
    assert len(set(a.namelist()))==len(a.namelist()) and HELPER+'.class' not in a.namelist()
    for e in a.infolist():b.writestr(e,patched if e.filename==CERT+'.class' else a.read(e))
    e=zipfile.ZipInfo(HELPER+'.class',(1980,1,1,0,0,0));e.compress_type=zipfile.ZIP_STORED;b.writestr(e,helper)
with zipfile.ZipFile(C) as a,zipfile.ZipFile(out) as b:
    assert b.testzip() is None and set(b.namelist())==set(a.namelist())|{HELPER+'.class'}
    assert {n for n in a.namelist() if a.read(n)!=b.read(n)}=={CERT+'.class'}
report={'productionAcceptance':False,'oldAddonTree':OLD,'newAddonTree':NEW,'repackedTree':repacked,'candidateAddonSha':ADDON,'oldAdapter':BASE_ADAPTER,'newAdapter':sha(out.read_bytes()),'oldCert':sha(original),'newCert':sha(patched),'oldFiles':{n:sha(b) for n,b in files.items()},'newFiles':{n:sha(b) for n,b in candidate.items()},'certificateInverseExact':True,'changedInstructionOffset':pos-offset}
(OUT/'stage724b-identity-proof.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
(OUT/'adapter.sha').write_text(report['newAdapter']+'\n')
print('P121_STAGE724B_CERTIFICATE_BYTE_EXACT',json.dumps({k:v for k,v in report.items() if not k.endswith('Files')}))
