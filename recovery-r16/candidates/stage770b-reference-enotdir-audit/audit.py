#!/usr/bin/env python3
"""Independent archived Stage770 actual Java25 reference/ELF audit; not a new native run."""
import hashlib,io,json,re,sys,zipfile
from pathlib import Path
b=Path(sys.argv[1]).read_bytes()
H=lambda x: hashlib.sha256(x).hexdigest()
assert len(b)==43324 and H(b)=='1d247b2cdc6599e7c984982f8aa29deb01dcc6f2539e76bc2bd81c8800fbb1c1'
z=zipfile.ZipFile(io.BytesIO(b))
assert z.testzip() is None and len(z.namelist())==17==len(set(z.namelist()))
def txt(n):return z.read(n).decode()
manifest=json.loads(txt('jdk-surface.log').removeprefix('P121_STAGE770_JDK_SURFACE_PASS '))
assert manifest['selected'] is False and manifest['productionAcceptance'] is False
assert all(H(z.read(n))==d for n,d in manifest['classDisassemblySHA256'].items())
assert H(z.read('libnio-access0.objdump'))==manifest['libnioDisassemblySHA256']
assert txt('java-version.txt').startswith('openjdk version "25.0.5.1"')
def method(name,sig):
 rows=txt(name).splitlines()
 matches=[i for i,l in enumerate(rows) if l.startswith('  ') and not l.startswith('   ') and sig in l and l.rstrip().endswith(';')]
 assert len(matches)==1,(name,sig,matches)
 i=matches[0]
 end=next((k for k in range(i+1,len(rows)) if rows[k].startswith('  ') and not rows[k].startswith('   ') and rows[k].rstrip().endswith(';')),len(rows))
 return '\n'.join(rows[i:end])
def check(body,expected):
 ins={int(pc):line.strip() for pc,line in re.findall(r'^\s*(\d+):\s+([a-z][^\n]*)',body,re.M)}
 actual={}
 for pc,s in expected.items():
  assert pc in ins and (ins[pc]==s or ins[pc].startswith(s) or s in ins[pc]),(pc,s,ins.get(pc))
  actual[str(pc)]=ins[pc]
 return actual
paths={}
paths['followLinksEmpty']=check(method('Files.javap','boolean followLinks('),{
 0:'iconst_1',1:'istore_1',5:'arraylength',6:'istore_3',7:'iconst_0',8:'istore        4',10:'iload         4',12:'iload_3',13:'if_icmpge     65',65:'iload_1',66:'ireturn'})
ne=method('Files.javap','boolean notExists(')
paths['notExistsDefault']=check(ne,{0:'aload_1',1:'Method followLinks:',4:'ifeq          22',7:'aload_0',8:'Method provider:',11:'aload_0',12:'iconst_0',13:'class java/nio/file/AccessMode',16:'FileSystemProvider.checkAccess:',19:'goto          40',40:'iconst_0',41:'ireturn',42:'astore_2',43:'iconst_1',44:'ireturn',45:'astore_2',46:'iconst_0',47:'ireturn'})
assert '0    41    42   Class java/nio/file/NoSuchFileException' in ne and '0    41    45   Class java/io/IOException' in ne
ca=method('UnixFileSystemProvider.javap','void checkAccess(')
paths['providerEmptyAccessAndErrno20Remap']=check(ca,{
 0:'aload_1',1:'UnixPath.toUnixPath:',4:'astore_3',
 5:'iconst_0',6:'istore        4',8:'iconst_0',9:'istore        5',11:'iconst_0',12:'istore        6',14:'iconst_0',15:'istore        7',17:'aload_2',18:'arraylength',19:'ifne          28',22:'iconst_1',23:'istore        4',25:'goto          109',109:'iconst_0',110:'istore        8',112:'iload         4',114:'ifne          122',122:'iload         8',124:'iload         5',126:'ifeq          133',133:'iconst_0',134:'ior',135:'istore        8',137:'iload         6',139:'ifeq          148',148:'iload         7',150:'ifeq          159',159:'aload_3',160:'iload         8',162:'UnixNativeDispatcher.access:',165:'istore        9',167:'iload         9',169:'ifeq          195',172:'iload         9',174:'bipush        20',176:'if_icmpne     182',179:'iconst_2',180:'istore        9',182:'class sun/nio/fs/UnixException',186:'iload         9',188:'UnixException."<init>":(I)V',191:'aload_3',192:'UnixException.rethrowAsIOException:',195:'return'})
paths['pathBytes']=check(method('UnixPath.javap','getByteArrayForSysCalls('),{4:'needToResolveAgainstDefaultDirectory:',7:'ifeq          25',14:'defaultDirectory:',18:'Field path:[B',21:'Method resolve:',24:'areturn',26:'Method isEmpty:',29:'ifne          37',33:'Field path:[B',36:'areturn'})
paths['cstring']=check(method('UnixNativeDispatcher.javap','copyToNativeBuffer('),{1:'UnixPath.getByteArrayForSysCalls:',6:'arraylength',7:'iconst_1',8:'iadd',28:'NativeBuffer.owner:',32:'if_acmpne     37',36:'areturn',39:'NativeBuffers.copyCStringToNativeBuffer:',44:'NativeBuffer.setOwner:',48:'areturn'})
paths['dispatcher']=check(method('UnixNativeDispatcher.javap','int access(sun.nio.fs.UnixPath, int)'),{1:'copyToNativeBuffer:',6:'NativeBuffer.address:',9:'iload_1',10:'access0:(JI)I',13:'istore_3',19:'NativeBuffer.close:',22:'iload_3',23:'ireturn'})
paths['translate']=check(method('UnixException.javap','translateToIOException('),{4:'ifnull        19',20:'Method errno:',23:'bipush        13',25:'if_icmpne     39',28:'class java/nio/file/AccessDeniedException',38:'areturn',40:'Method errno:',43:'iconst_2',44:'if_icmpne     58',47:'class java/nio/file/NoSuchFileException',54:'NoSuchFileException."<init>":',57:'areturn'})
paths['rethrowOne']=check(method('UnixException.javap','rethrowAsIOException(sun.nio.fs.UnixPath)'),{2:'aconst_null',3:'rethrowAsIOException:(Lsun/nio/fs/UnixPath;Lsun/nio/fs/UnixPath;)V',6:'return'})
paths['rethrowTwo']=check(method('UnixException.javap','rethrowAsIOException(sun.nio.fs.UnixPath,'),{31:'translateToIOException:',34:'astore        5',36:'aload         5',38:'athrow'})
elf=txt('libnio-access0.objdump')
for p in ['fe10:', '<__errno_location@plt>', 'fe15:', 'mov    (%rax),%eax', 'fe17:', 'cmp    $0x4,%eax', 'fe1a:', 'jne    fe2d', 'fe1c:', 'mov    %ebx,%esi','fe1e:', 'mov    %r12,%rdi','fe21:', '<access@plt>','fe26:', 'cmp    $0xffffffff,%eax','fe29:', 'je     fe10','fe2b:', 'xor    %eax,%eax','fe31:', 'ret']:
 assert p in elf,p
log=txt('native-component.log')
assert 'P121_STAGE770_PROVIDER_PASS feature=25 defaultUnix=true exactRootAscii=true realConstants=true frozenJna=true' in log
assert 'P121_STAGE770_CGROUP_PASS actualJavaMembership=true cpu=3 memory=6442450944 swap=0' in log
assert 'P121_STAGE770_NATIVE_BIND library=<process> file=null function=access' in log
assert 'P121_STAGE770_NATIVE_CONTRACT_PASS' not in log and 'P121_STAGE770_ROOT_SCREEN' not in log
assert 'oom 0\n' in txt('memory.events') and 'oom_kill 0\n' in txt('memory.events')
print(json.dumps({'scope':'exact archived Java25 provider and libnio access0 disassembly; original component failed on ENOTDIR expectation; no native root screen or native server; actual loaded libnio process mapping not captured', 'artifact':18455626610,'run':53273053841,'job':164977981755,'bytes':len(b),'sha256':H(b),'zipCRCEntries':len(z.namelist()),'memberSHA256':{n:H(z.read(n)) for n in z.namelist()},'instructions':paths,'nativeLibnioSHA256':txt('libnio.sha256').split()[0],'nativePrimitive':'access@plt F_OK=0; loops EINTR4; returns errno on failure or 0 on success','errno20ProviderRemap':2,'referenceENOENT':True,'referenceENOTDIR':True,'referenceEACCES':False,'candidateFastENOENT':True,'candidateFastENOTDIR':False,'candidateNonENOENTFallback':True,'originalNativeFunctionalPass':False,'actualRootScreenReached':False,'productionAcceptance':False,'selected':False},indent=2,sort_keys=True))
