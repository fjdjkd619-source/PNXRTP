#!/usr/bin/env python3
"""Independent bytecode/overlay proof for Stage740, no native world operations."""
import copy, hashlib, io, json, pathlib, struct, sys, zipfile

LEVEL="org/powernukkitx/level/Level"
COLD=LEVEL+"$ColdGenerationReservation"
ENV=LEVEL+"$ColdNativeEnvelopeReservation"
HELPER="org/powernukkitx/level/Stage740PrivateAccessFlag"
MARK="stage740EverEnteredPrivateColdScope"
INIT="stage740PrivateAccessInitialized"
ENTRY="stage740EntryReported"
BYPASS="stage740BypassReported"
TL="Ljava/lang/ThreadLocal;"
LD="L"+LEVEL+";"
CP="L"+COLD+"$SettlementCheckpoint;"
CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"
KIT="2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8"
BEFORE={
 LEVEL:"1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01",
 COLD:"a43191fc8147b5af611e0a76a32552879fa192e057808dff19ccc07547d56e10",
 ENV:"f6fb234f2fadba77ca8026c524f6f614793ca581b57ee6102ff0052ed4870b47"}
AFTER={
 LEVEL:"b2be4048fb7bf2ef39494ce82cfbed426dd12ec8567b3652c6993cc5bb3f9559",
 COLD:"55fc37452725f9bb16af6ccb231f303abcc25a846b68aaa0c0f2b5e45ca3b4fd",
 ENV:"a185fb41f65cf1554b3344e03c060f3d454cdaabeed73b6886d295dc400220b2",
 HELPER:"52830e875c00a1a882069d9998491e8f5b2d017ddc26235f784f61b6c5ed980e"}
CONSTRUCTOR=("<init>","(Lorg/powernukkitx/Server;Ljava/lang/String;Ljava/lang/String;ILorg/powernukkitx/level/format/LevelProviderFactory;Lorg/powernukkitx/level/format/LevelConfig$GeneratorConfig;)V")
GUARD=("hasPrivateColdAccess","()Z")
SITES={
 COLD:{
 ("inPrivateRuntime","(Ljava/util/concurrent/Callable;)Ljava/lang/Object;"):(35,"coldGenerationAccess","92f043d7a3ae9aa9992dfe68ae24217a2e87eb89a249e82b8288003cbf251065"),
 ("commitSettledInternal","(Lorg/powernukkitx/level/OwnedNormalUpdateBatch;"+CP+CP+CP+")V"):(98,"coldGenerationAccess","5cdb33cafdd66f9b8baaa2dd4cb58a501605dd749427506d73c4c77a891797db"),
 ("releaseVerifiedHeldSettlement","("+CP+CP+")V"):(110,"coldGenerationAccess","aafbcbfaf2fa577dd3e3ecf75ac164f092b9e7c599021e9eb9f045e34195f825")},
 ENV:{
 ("inDispatchRuntime","(Ljava/util/concurrent/Callable;)Ljava/lang/Object;"):(56,"nativeEnvelopeAccess","c34d0baa0571848feee4c5c8a88d078e495c5d9d9c9a86612c10a8f027b9454f"),
 ("settleEffectsDurable","(Ljava/lang/String;Lorg/powernukkitx/level/OwnedNormalUpdateBatch$BeforeFirstEffect;)Lorg/powernukkitx/level/format/GenerationEnvelopePhaseReceipt;"):(169,"nativeEnvelopeAccess","366311fee2c080a5f03487a19198d29428a6853c4cf47e734517fcb806a3e5ee")}}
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

def canonical(code,ops,handlers,removed=()):
    removed=set(removed); kept=[o for i,o in enumerate(ops) if i not in removed]
    p2i={o[0]:i for i,o in enumerate(kept)};p2i[len(code)]=len(kept)
    # A branch or exception edge to the first removed instruction maps to
    # the next original instruction; never permit an interior landing.
    for i in sorted(removed):
        if i-1 not in removed:
            end=i
            while end in removed:end+=1
            p2i[ops[i][0]]=p2i[ops[end][0]] if end<len(ops) else len(kept)
    result=[]
    for _,op,operand,t in kept:
        if t:
            if t[0]=="branch":operand=("branch",p2i[t[1]])
            elif t[0]=="table":operand=("table",p2i[t[1]],t[2],t[3],tuple(p2i[x] for x in t[4]))
            elif t[0]=="lookup":operand=("lookup",p2i[t[1]],tuple((k,p2i[x]) for k,x in t[2]))
        if op==0x13:op=0x12  # same constant-pool entry if ASM shortens/promotes ldc
        result.append((op,operand))
    return result,[(p2i[a],p2i[b],p2i[c],d) for a,b,c,d in handlers]

def matches(row,op,operand=None):return row[1]==op and (operand is None or row[2]==operand)
def prefix(ops,expected):
    assert len(ops)>=len(expected)
    for o,(op,operand) in zip(ops,expected):assert matches(o,op,operand),(o,op,operand)

def audit_original(kit,core):
    assert sha(kit)==KIT and sha(core)==CORE
    k=zipfile.ZipFile(io.BytesIO(kit));assert k.testzip() is None
    references=[];jar_count=0;class_count=0
    for name in k.namelist():
        if not name.endswith(".jar"):continue
        jar_count+=1
        z=zipfile.ZipFile(io.BytesIO(k.read(name)));assert len(z.namelist())==len(set(z.namelist()))
        for n in z.namelist():
            if not n.endswith(".class"):continue
            class_count+=1;b=z.read(n)
            if b"coldGenerationAccess" in b or b"nativeEnvelopeAccess" in b:references.append((name,n,sha(b)))
    expected=[("powernukkitx.jar",n+".class",h) for n,h in BEFORE.items()]
    assert sorted(references)==sorted(expected),(references,expected)
    z=zipfile.ZipFile(io.BytesIO(core));assert z.testzip() is None
    inventory=[];classes={}
    for owner,h in BEFORE.items():
        raw=z.read(owner+".class");assert sha(raw)==h;c=Klass(raw);classes[owner]=c
        assert c.name==owner and c.major==69
        if owner==LEVEL:
            for f in ("coldGenerationAccess","nativeEnvelopeAccess"):
                assert c.fields[(f,TL)][0]==0x12 # private final
            nc=Cursor(c.attrs["NestMembers"]);members=[c.cls(nc.u2()) for _ in range(nc.u2())];assert nc.p==len(nc.b)
            assert COLD in members and ENV in members
        else:
            assert c.cls(int.from_bytes(c.attrs["NestHost"],"big"))==LEVEL
            assert c.fields[("level",LD)][0]==0x12
        for key,(acc,attrs) in c.methods.items():
            if "Code" not in attrs:continue
            rawcode,ops,_,_,_,_=c.code(key)
            for i,o in enumerate(ops):
                if o[1] not in (0xb4,0xb5) or not isinstance(o[2],tuple):continue
                if o[2][0]!=LEVEL or o[2][1] not in ("coldGenerationAccess","nativeEnvelopeAccess"):continue
                field=o[2][1];assert o[2][2]==TL
                if o[1]==0xb5:
                    assert owner==LEVEL and key==CONSTRUCTOR
                    assert matches(ops[i-1],0xb7,("java/lang/ThreadLocal","<init>","()V"))
                    assert matches(ops[i-2],0x59) and matches(ops[i-3],0xbb)
                    assert c.cls(int(ops[i-3][2],16))=="java/lang/ThreadLocal" and matches(ops[i-4],0x2a)
                    use="init";at=o[0]
                elif matches(ops[i+1],0x2a) and matches(ops[i+2],0xb6,("java/lang/ThreadLocal","set","(Ljava/lang/Object;)V")):
                    use="set";at=ops[i+2][0]
                    want=SITES[owner][key];assert (at,field,sha(rawcode))==want
                else:
                    n=ops[i+1];assert n[1]==0xb6 and n[2][0]=="java/lang/ThreadLocal"
                    use=n[2][1];assert (use,n[2][2]) in (("get","()Ljava/lang/Object;"),("remove","()V")),n;at=n[0]
                inventory.append((owner,key,field,use,at))
    assert len([r for r in inventory if r[3]=="set"])==5
    assert len([r for r in inventory if r[3]=="init"])==2
    assert len([r for r in inventory if r[3]=="remove"])==10
    assert sha(classes[LEVEL].code(GUARD)[0])=="4f5aaa6cd43a6778b6724e45562fbb17011739290c1dab07c0f9b8f204238070"
    assert sha(classes[LEVEL].code(CONSTRUCTOR)[0])=="2fe49d45d82d9370b73c7127ac83145b435feabc98dae6c57dd6eba07a7bb2fa"
    return z,classes,{"jarCount":jar_count,"classCount":class_count,"fieldNameHits":references,"uses":inventory}

def audit_patch(classes,replacements):
    counts={};changed=[]
    for owner,old in classes.items():
        b=replacements[owner];assert sha(b)==AFTER[owner];new=Klass(b);assert new.name==owner and new.major==old.major
        assert new.access==old.access and new.super==old.super and new.interfaces==old.interfaces
        assert new.cp[:len(old.cp)]==old.cp,"original CP changed"
        for key,val in old.fields.items():assert new.fields[key]==val
        for key in old.attrs:assert new.attrs[key]==old.attrs[key],(owner,key)
        assert old.attrs.keys()==new.attrs.keys()
        if owner==LEVEL:
            assert new.fields.keys()-old.fields.keys()=={(f,"Z") for f in [MARK,INIT,ENTRY,BYPASS]}
            for f in (MARK,INIT,ENTRY,BYPASS):assert new.fields[(f,"Z")]==(0x42,{})
            assert new.methods.keys()-old.methods.keys()=={
                ("stage740TraceEntry","("+LD+")V"),("stage740TraceOnce","(Z)V")}
            assert new.methods[("stage740TraceEntry","("+LD+")V")][0]==0x0a
            assert new.methods[("stage740TraceOnce","(Z)V")][0]==0x22
        else:assert new.fields.keys()==old.fields.keys() and new.methods.keys()==old.methods.keys()
        edits=({GUARD,CONSTRUCTOR} if owner==LEVEL else set(SITES[owner]))
        count=0
        for key,val in old.methods.items():
            if key not in edits:
                assert new.methods[key]==val,(owner,key,"unrelated method changed")
                count+=1;continue
            assert new.methods[key][0]==val[0]
            assert {k:v for k,v in new.methods[key][1].items() if k!="Code"}=={k:v for k,v in val[1].items() if k!="Code"}
            oc,oo,oh,_,_,_=old.code(key);nc,no,nh,_,_,_=new.code(key)
            if key==GUARD:
                # The exact new prefix, then unmodified original guard.
                rows=[
                    (0xb2,(HELPER,"ENABLED","Z")),(0x99,None),
                    (0x2a,None),(0xb4,(LEVEL,INIT,"Z")),(0x99,None),
                    (0x2a,None),(0xb4,(LEVEL,MARK,"Z")),(0x9a,None),
                    (0xb2,(HELPER,"TRACE","Z")),(0x99,None),
                    (0x2a,None),(0xb4,(LEVEL,BYPASS,"Z")),(0x9a,None),
                    (0x2a,None),(0x03,None),(0xb7,(LEVEL,"stage740TraceOnce","(Z)V")),
                    (0x03,None),(0xac,None)]
                prefix(no,rows)
                assert [no[i][3] for i in (1,4,7)]==[("branch",no[len(rows)][0])]*3
                assert [no[i][3] for i in (9,12)]==[("branch",no[16][0])]*2
                cut=set(range(len(rows)))
            elif key==CONSTRUCTOR:
                indexes=[i for i,o in enumerate(no) if matches(o,0xb5,(LEVEL,INIT,"Z"))];assert len(indexes)==1
                i=indexes[0];assert matches(no[i-3],0xb5,(LEVEL,"nativeEnvelopeAccess",TL))
                assert matches(no[i-2],0x2a) and matches(no[i-1],0x04)
                cut=set(range(i-2,i+1))
            else:
                indexes=[i for i,o in enumerate(no) if matches(o,0xb5,(LEVEL,MARK,"Z"))];assert len(indexes)==1
                i=indexes[0];assert matches(no[i-2],0x59) and matches(no[i-1],0x04)
                assert matches(no[i+1],0x59) and matches(no[i+2],0xb8,(LEVEL,"stage740TraceEntry","("+LD+")V"))
                assert matches(no[i+3],0xb4,(LEVEL,SITES[owner][key][1],TL))
                assert matches(no[i+4],0x2a) and matches(no[i+5],0xb6,("java/lang/ThreadLocal","set","(Ljava/lang/Object;)V"))
                cut=set(range(i-2,i+3))
            assert canonical(oc,oo,oh)==canonical(nc,no,nh,cut),(owner,key,"inverse semantic instructions or handlers mismatch")
            changed.append({"owner":owner,"method":key,"originalCodeSHA":sha(oc),"newCodeSHA":sha(nc),"removedInstructions":len(cut)})
        counts[owner]=count
    h=Klass(replacements[HELPER]);assert sha(h.b)==AFTER[HELPER] and h.name==HELPER and h.major==65
    assert h.fields=={("ENABLED","Z"):(0x18,{}),("TRACE","Z"):(0x18,{})}
    assert set(h.methods)=={("<clinit>","()V"),("report","(Ljava/lang/Object;Z)V")}
    # Verify the only writes to the actual monotonic fields in resulting classes.
    writes=[]
    for owner in classes:
        c=Klass(replacements[owner])
        for key,val in c.methods.items():
            if "Code" not in val[1]:continue
            for i,o in enumerate(c.code(key)[1]):
                if o[1]==0xb5 and o[2] in ((LEVEL,MARK,"Z"),(LEVEL,INIT,"Z")):
                    writes.append((owner,key,o[2][1]))
    assert len(writes)==6 and set(writes)=={(LEVEL,CONSTRUCTOR,INIT),*((owner,key,MARK) for owner,sites in SITES.items() for key in sites)}
    return {"unchangedMethodBodiesAndAttrs":counts,"changedInverseExact":changed,"writes":writes}

def main():
    assert len(sys.argv)==5,"Usage: audit.py kit.zip frozen-core.jar classes-dir output-core.jar"
    kit,core=map(lambda x:pathlib.Path(x).read_bytes(),sys.argv[1:3])
    root=pathlib.Path(sys.argv[3]);output=pathlib.Path(sys.argv[4])
    assert not output.exists()
    z,classes,inventory=audit_original(kit,core)
    replacements={owner:(root/(owner+".class")).read_bytes() for owner in AFTER}
    assert {str(p.relative_to(root)) for p in root.rglob("*.class")}=={owner+".class" for owner in AFTER}
    proof=audit_patch(classes,replacements)
    with zipfile.ZipFile(output,"x") as out:
        for i in z.infolist():
            owner=i.filename.removesuffix(".class")
            out.writestr(copy.copy(i),replacements[owner] if i.filename.endswith(".class") and owner in BEFORE else z.read(i.filename))
        info=zipfile.ZipInfo(HELPER+".class",(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        out.writestr(info,replacements[HELPER])
    with zipfile.ZipFile(output) as out:
        assert out.testzip() is None
        assert set(out.namelist())-set(z.namelist())=={HELPER+".class"}
        assert set(z.namelist())-set(out.namelist())==set()
        changed=[n for n in z.namelist() if sha(z.read(n))!=sha(out.read(n))]
        assert set(changed)=={o+".class" for o in BEFORE}
        for owner in AFTER:assert sha(out.read(owner+".class"))==AFTER[owner]
    report={"scope":"Cloud-only build/bytecode contract, not native motion or release", "originalCore":CORE,"kit":KIT,
            "candidateCore":sha(output.read_bytes()),"originalClassHashes":BEFORE,"candidateClassHashes":AFTER,
            "inventory":inventory,"proof":proof,"unchangedJarEntries":len(z.namelist())-len(changed),"changedEntries":changed,"addedEntry":HELPER+".class"}
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
