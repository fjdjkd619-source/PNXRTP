#!/usr/bin/env python3
"""Stage750 frozen native class/method scan; offline local artifact only."""
import hashlib, io, json, pathlib, struct, sys, zipfile
CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"
KIT="2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8"
def sha(b):return hashlib.sha256(b).hexdigest()
class Cursor:
    def __init__(self,b):self.b=b;self.p=0
    def take(self,n):
        out=self.b[self.p:self.p+n];self.p+=n;assert len(out)==n;return out
    def n(self,n):return int.from_bytes(self.take(n),"big")
    def u1(self):return self.n(1)
    def u2(self):return self.n(2)
    def u4(self):return self.n(4)
class Klass:
    def __init__(self,b):
        self.b=b;c=Cursor(b);assert c.u4()==0xcafebabe
        self.minor=c.u2();self.major=c.u2();cp=[None]*c.u2();i=1
        while i<len(cp):
            tag=c.u1()
            if tag==1:cp[i]=(tag,c.take(c.u2()).decode("utf-8","replace"))
            elif tag in (3,4):cp[i]=(tag,c.take(4))
            elif tag in (5,6):cp[i]=(tag,c.take(8));i+=1
            elif tag in (7,8,16,19,20):cp[i]=(tag,c.u2())
            elif tag in (9,10,11,12,17,18):cp[i]=(tag,c.u2(),c.u2())
            elif tag==15:cp[i]=(tag,c.u1(),c.u2())
            else:raise AssertionError(tag)
            i+=1
        self.cp=cp
        self.access=c.u2();self.name=self.cls(c.u2());self.super=c.u2();self.interfaces=[c.u2() for _ in range(c.u2())]
        self.fields=self.members(c);self.methods=self.members(c);self.attrs=self.attrsread(c)
        assert c.p==len(b)
    def utf(self,i):assert self.cp[i][0]==1;return self.cp[i][1]
    def cls(self,i):assert self.cp[i][0]==7;return self.utf(self.cp[i][1])
    def ref(self,i):
        tag,o,nt=self.cp[i];assert tag in (9,10,11)
        _,n,d=self.cp[nt];return (self.cls(o),self.utf(n),self.utf(d))
    def attrsread(self,c):
        rows={}
        for _ in range(c.u2()):
            n=self.utf(c.u2());assert n not in rows;rows[n]=c.take(c.u4())
        return rows
    def members(self,c):
        r={}
        for _ in range(c.u2()):
            a=c.u2();k=(self.utf(c.u2()),self.utf(c.u2()))
            assert k not in r;r[k]=(a,self.attrsread(c))
        return r
    def code(self,key):
        c=Cursor(self.methods[key][1]["Code"]);stack=c.u2();loc=c.u2();code=c.take(c.u4())
        handlers=[tuple(c.u2() for _ in range(4)) for i in range(c.u2())]
        attrs=self.attrsread(c);assert c.p==len(c.b)
        ops=[];i=0
        while i<len(code):
            op=code[i];j=i+1;t=None
            if op in (0x10,0x12,0x15,0x16,0x17,0x18,0x19,0x36,0x37,0x38,0x39,0x3a,0xa9,0xbc):j+=1
            elif op in (0x11,0x13,0x14,0x84,*range(0x99,0xa9),*range(0xb2,0xb9),0xbb,0xbd,0xc0,0xc1,0xc6,0xc7):j+=2
            elif op in (0xb9,0xba,0xc8,0xc9):j+=4
            elif op==0xc5:j+=3
            elif op==0xc4:j+=5 if code[j]==0x84 else 3
            elif op in (0xaa,0xab):
                p=(j+3)&~3;default=struct.unpack_from(">i",code,p)[0]+i
                if op==0xaa:
                    lo,hi=struct.unpack_from(">ii",code,p+4);j=p+12+(hi-lo+1)*4
                    t=("table",default,lo,hi,tuple(i+x for x in struct.unpack_from(">"+str(hi-lo+1)+"i",code,p+12)))
                else:
                    n=struct.unpack_from(">i",code,p+4)[0];j=p+8+n*8
                    t=("lookup",default,tuple((k,i+x) for k,x in struct.iter_unpack(">ii",code[p+8:j])))
            if op in (*range(0x99,0xa9),0xc6,0xc7,0xc8,0xc9):t=("branch",i+int.from_bytes(code[i+1:j],"big",signed=True))
            if op in range(0xb2,0xba):operand=self.ref(int.from_bytes(code[i+1:i+3],"big"))
            elif op==0x12:operand=("constant",self.cp[code[i+1]])
            elif op in (0x13,0x14):operand=("constant",self.cp[int.from_bytes(code[i+1:j],"big")])
            else:operand=code[i+1:j].hex()
            ops.append((i,op,operand,t))
            i=j
        assert i==len(code)
        return code,ops,handlers,stack,loc,attrs


raw=pathlib.Path(sys.argv[1]).read()
assert sha(raw)=="5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722"
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None
 inner=z.read(next(n for n in z.namelist() if n.endswith('PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')))
assert sha(inner)==KIT
with zipfile.ZipFile(io.BytesIO(inner)) as i:
 core=i.read('powernukkitx.jar');adapter=i.read('plugins/PNX-Terra-1.0.0.jar')
assert sha(core)==CORE and sha(adapter)=="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"
groups={ 'core':[
('org/powernukkitx/level/generator/ChunkGenerationManager', ['requestToState','driveDemand','generateTerrainSynchronously','launch','runTask','finishTaskExecution','submitCompletion','completeChunk','finishTask','failDemand','completeDemand','enqueueLocked','enqueueStableStateChecked','retainDriven','releaseDriven','isGenerating','schedule','runScheduler']),
('org/powernukkitx/level/Level',['close','remove','acquireGenerationChunk','requestChunkGenerationToState','retainGenerationTask','releaseGenerationTask','isChunkGenerating','getChunk','unload']),
('org/powernukkitx/Server',['unloadLevel','shutdown'])
], 'adapter':[
('org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime',['requestAnchor','close','beginShutdown']),
('org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime$1',['isInFlight','request']),
('org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler',['close','beginClose','observeFailure','retryMissing']),
]}
want=set('isClosing isRunning compute computeIfPresent compareAndSetGenerationState getPhysicalChunkIfLoaded retainGenerationTask releaseGenerationTask execute executeTask executeTaskAsync whenComplete finishTaskExecution finishTask submitCompletion completeChunk acquireGenerationChunk driveDemand scheduleTask schedule failDemand completeDemand completeExceptionally isGenerating isChunkGenerating requestAnchor requestChunkGenerationToState enqueueStableStateChecked enqueueLocked permanentFailure closing getChunkGenerationDiagnostic isActive generationTaskReferences generationQueueLock lock unlock stopAccepting fire beginClose beginShutdown drainClosingBatch isInFlight requestedAnchors sessions close set closed cancelAllTasks awaitDrained getInFlightCount incrementAndGet decrementAndGet isPublicationPending isGenerationPublicationPending beginGenerationPublication afterChunkStorageComplete confirmGenerationPublication releaseDriven retainDriven observeFailure isAnchorStarted readAnchorStarted getChunkIfLoaded setChunkState setChanged attach retainTask demands drivenChunks drivenReleased addTo put remove'.split())
out={}
for group, pairs in groups.items():
 with zipfile.ZipFile(io.BytesIO(core if group=='core' else adapter)) as j:
  for name,names in pairs:
   c=Klass(j.read(name+'.class'))
   results={}
   for k,(flags,attrs) in c.methods.items():
    if 'Code' not in attrs or not (k[0] in names or any(k[0].startswith('lambda$'+n+'$') for n in names)):continue
    code,ops,handlers,stack,loc,_=c.code(k)
    refs=[(h,op,operand[0]+'.'+operand[1]) for h,op,operand,t in ops if op in range(0xb2,0xba) and operand[1] in want]
    results[k[0]+k[1]]={'codeLen':len(code),'codeSHA':sha(code),'handlers':handlers,'refs':refs,'monitors':[h for h,op,_,_ in ops if op in (0xc2,0xc3)]}
   out[name]={'classSHA':sha(c.b),'methods':results}
print(json.dumps(out))
