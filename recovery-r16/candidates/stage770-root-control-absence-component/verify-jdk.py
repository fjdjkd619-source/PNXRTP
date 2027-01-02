#!/usr/bin/env python3
"""Build-only gate. Exact current Java25 bytecode/disassembly must still be independently
reviewed before any runtime overlay; this strict surface screen alone cannot select one."""
import hashlib,json,re,sys
from pathlib import Path
p=Path(sys.argv[1])
def need(x,reason):
 if not x: raise AssertionError(reason)
def text(name): return (p/name).read_text()
def method(name,signature):
 s=text(name)
 rows=s.splitlines()
 selected=[i for i,line in enumerate(rows) if line.startswith('  ') and not line.startswith('   ') and signature in line and '(' in line and line.rstrip().endswith(';')]
 need(len(selected)==1,(name,signature,selected))
 start=selected[0]+1
 end=next((i for i in range(start,len(rows)) if rows[i].startswith('  ') and not rows[i].startswith('   ') and rows[i].rstrip().endswith(';')),len(rows))
 return '\n'.join(rows[start:end])
def contains(s,*refs):
 for x in refs:need(x in s,x)
def instruction_at(s,pos,op):
 return bool(re.search(r'^\s*'+str(pos)+r':\s+'+op+r'\b',s,re.M))
nf=method('Files.javap','boolean notExists(')
contains(nf,'Method followLinks:','Method provider:','anewarray','class java/nio/file/AccessMode','FileSystemProvider.checkAccess:','Class java/nio/file/NoSuchFileException','Class java/io/IOException','LinkOption.NOFOLLOW_LINKS')
# Only the explicit NoSuchFileException catch returns true; other IO failures false.
ex=re.findall(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+Class java/(?:nio/file/NoSuchFileException|io/IOException)\s*$',nf,re.M)
need(len(ex)==2 and ex[0][:2]==ex[1][:2],'exact Files.notExists catch ranges')
targets=[]
for e,exc,val in zip(ex,('NoSuchFileException','IOException'),(1,0)):
 target=int(e[2]);need(instruction_at(nf,target,r'astore(?:_\d+)?'),'exception handler store')
 later=re.findall(r'^\s*(\d+):\s+(\S+)',nf,re.M)
 tail=[(int(i),op) for i,op in later if int(i)>=target]
 need(len(tail)>=3 and tail[1][1]=='iconst_'+str(val) and tail[2][1]=='ireturn',(exc,tail[:3]))
 targets.append([exc,target,val])
ca=method('UnixFileSystemProvider.javap','void checkAccess(')
contains(ca,'UnixPath.toUnixPath:','arraylength','iconst_0','UnixNativeDispatcher.access:','UnixException','rethrowAsIOException:')
# Empty options must be examined before native access; full native CFG retained.
need(ca.index('arraylength')<ca.index('UnixNativeDispatcher.access:'),'option check before access')
need(ca.count('UnixNativeDispatcher.access:')==1,'one Unix native access site')
# Actual Temurin25 checkAccess explicitly remaps ENOTDIR(20) to ENOENT(2)
# before throwing. Do not expand the fast native ENOENT-only predicate.
m20=re.search(r'^\s*\d+:\s+iload\s+(\d+)\s*\n\s*\d+:\s+bipush\s+20\s*\n\s*\d+:\s+if_icmpne\s+(\d+)\s*\n\s*\d+:\s+iconst_2\s*\n\s*\d+:\s+istore\s+\1\s*\n\s*\2:\s+new\s+#\d+\s+// class sun/nio/fs/UnixException',ca,re.M)
need(m20,'exact Java25 ENOTDIR-to-ENOENT reference remap')
access=method('UnixNativeDispatcher.javap','int access(sun.nio.fs.UnixPath, int)')
contains(access,'copyToNativeBuffer:','NativeBuffer.address:','access0:','NativeBuffer.close:')
need(access.count('access0:')==1,'one dispatcher native site')
ue=method('UnixException.javap','translateToIOException(')
contains(ue,'Method errno:()I','class java/nio/file/AccessDeniedException','class java/nio/file/NoSuchFileException','class java/nio/file/FileSystemException')
# ENOENT is 2 on actual runtime. Direct conditional must branch around NoSuchFileException when unequal.
m=re.search(r'^\s*\d+:\s+invokevirtual.*errno:\(\)I\s*\n\s*\d+:\s+iconst_2\s*\n\s*\d+:\s+if_icmpne\s+(\d+)\s*\n\s*\d+:\s+new\s+#\d+\s+// class java/nio/file/NoSuchFileException',ue,re.M)
need(m,'exact errno2 branch')
native=text('libnio-access0.objdump')
need('Java_sun_nio_fs_UnixNativeDispatcher_access0' in native,'actual JNI symbol')
need(len(re.findall(r'\bcall\s+[^\n]*<access@plt>',native))==1,'one actual libc access')
need(len(re.findall(r'\bcall\s+[^\n]*<__errno_location@plt>',native))>=1,'actual errno path')
need('faccessat' not in native and 'stat@plt' not in native,'different native primitive')
proof={'scope':'read-only Java25 provider/native surface screen; exact actual CFG and native code archived for independent review, not runtime selection',
 'filesHandlers':targets,'nativePrimitive':'access@plt','errno2BranchTarget':int(m.group(1)),
 'classDisassemblySHA256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in p.glob('*.javap')},
 'libnioDisassemblySHA256':hashlib.sha256((p/'libnio-access0.objdump').read_bytes()).hexdigest(),
 'productionAcceptance':False,'selected':False}
print('P121_STAGE770_JDK_SURFACE_PASS '+json.dumps(proof,sort_keys=True))
