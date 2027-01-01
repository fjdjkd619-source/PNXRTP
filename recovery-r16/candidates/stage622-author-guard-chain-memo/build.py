"""Build the exact frozen native guard memo; verify only the one call changed."""
from pathlib import Path
import hashlib,json,subprocess,zipfile,struct,sys

here=Path(__file__).parent
out=Path("build-candidate")
native=Path("ready/plugins/PNX-Terra/addons/Terra-structure-terrascript-loader-1.2.0-BETA+016961c19-all.jar")
core=Path("ready/powernukkitx.jar")
adapter=Path("ready/plugins/PNX-Terra-1.0.0.jar")
pack=Path("ready/plugins/PNX-Terra/packs/OVERWORLD")
stem="com/dfsek/terra/addons/terrascript/script/"
clazz=stem+"AuthorGuardCompactor.class"
helper=stem+"AuthorGuardChainMemo"
C=stem+"AuthorGuardCompactor"
H=stem+"AuthorGuardChainMemo"
D="(Ljava/lang/String;)Ljava/util/Set;"
CD="(Ljava/lang/String;Ljava/lang/String;)L"+C+"$Result;"

def sha(b):return hashlib.sha256(b).hexdigest()
def run(*a):subprocess.run([str(x) for x in a],check=True)
assert sha(native.read_bytes())=="42db739d500a4282805300e307f70e9efd6d6efcfe34bf39b967af27dd34686e"
assert subprocess.check_output(["git","hash-object",str(native)],text=True).strip()=="dd6b27c6f389d76f7ff9f896fa0bf9eeefcd5df3"
classes=out/"guard-classes"
inject=out/"guard-transform"
tests=out/"guard-contracts"
for p in (classes,inject,tests):p.mkdir()
run("javac","--release","25","-proc:none","-cp",core,"-d",inject,here/"InjectAuthorGuardChainMemo.java")
run("java","-cp",f"{inject}:{core}","InjectAuthorGuardChainMemo",native,classes)

# Parse class files independently of ASM. Validate the entire Code attribute of
# every untouched native method and the identical compact bytecode except for
# the single original INVOKESTATIC target. Positive exact ABI bridge only.
def inspect(data):
    pos=8
    def read(n):
        nonlocal pos
        v=int.from_bytes(data[pos:pos+n],"big");pos+=n;return v
    def take(n):
        nonlocal pos
        v=data[pos:pos+n];pos+=n;return v
    assert data[:4]==b"\xca\xfe\xba\xbe"
    pool=[None]*read(2);i=1
    while i<len(pool):
        t=read(1)
        if t==1: pool[i]=(t,take(read(2)).decode("utf-8","replace"))
        elif t in (3,4):pool[i]=(t,read(4))
        elif t in (5,6):pool[i]=(t,read(8));i+=1
        elif t in (7,8,16,19,20):pool[i]=(t,read(2))
        elif t in (9,10,11,12,17,18):pool[i]=(t,read(2),read(2))
        elif t==15:pool[i]=(t,read(1),read(2))
        else:raise AssertionError(t)
        i+=1
    pool_end=pos
    def resolve(i):
        v=pool[i]
        if v[0]==1:return v[1]
        if v[0] in(7,8,16,19,20):return resolve(v[1])
        if v[0] in(9,10,11,12):return (resolve(v[1]),resolve(v[2]))
        return v
    refs={resolve(i):i for i,v in enumerate(pool) if v and v[0]==10}
    read(2);read(2);read(2)
    for _ in range(read(2)):read(2)
    spans={}
    code_offsets={}
    def member():
        start=pos
        access=read(2);name=resolve(read(2));desc=resolve(read(2))
        attrs={}
        for _ in range(read(2)):
            n=resolve(read(2));length=read(4)
            assert n not in attrs
            if n=="Code":code_offsets[name,desc]=pos
            attrs[n]=take(length)
        spans[name,desc]=(start,pos)
        return (name,desc),(access,attrs)
    for _ in range(read(2)):member()
    spans.clear();code_offsets.clear()
    method_count_offset=pos
    methods=dict(member() for _ in range(read(2)))
    layout=(pool_end,method_count_offset,pos,spans,code_offsets)
    return refs,methods,layout

with zipfile.ZipFile(native) as old:
    original=old.read(clazz)
asm_candidate=(classes/clazz).read_bytes()
assert sha(original)=="16645d1add47e8f3b470b7b3a24a9aac5d0dd2fa20ea55623b275130e3aad88b"
o_refs,o_methods,ol=inspect(original);a_refs,a_methods,al=inspect(asm_candidate)
bridge=("pnxStage622GuardNative",D)
assert set(a_methods)==set(o_methods)|{bridge}
c=("compact",CD)
assert c in o_methods and ("parseGroup",D) in o_methods
assert o_methods["parseGroup",D][0]==10

# ASM 9 re-emits the visited compact method and may alter Code metadata
# representation. Do not waive the original raw equality gate. Use ASM only
# as independently validated donor of appended constant pool and new bridge.
# Start with the pinned exact native class and graft a same-width call operand.
op,om,oe,os,oc=ol
ap,am,ae,asp,ac=al
assert original[:8]==asm_candidate[:8] and ap>=op
assert original[10:op]==asm_candidate[10:op],"ASM changed old constant pool bytes"
assert all(a_refs.get(key)==index for key,index in o_refs.items()),"old method reference changed"
assert asm_candidate[op:ap] and int.from_bytes(asm_candidate[8:10],"big")>int.from_bytes(original[8:10],"big")
o_call=b"\xb8"+o_refs[(C,("parseGroup",D))].to_bytes(2,"big")
n_call=b"\xb8"+a_refs[(H,("parseGroup",D))].to_bytes(2,"big")
assert o_call!=n_call
def instructions(code):
    n=int.from_bytes(code[4:8],"big")
    return code[:8],code[8:8+n],code[8+n:]
a,body,z=instructions(o_methods[c][1]["Code"])
assert body.count(o_call)==1,"old native call not uniquely located"
assert n_call not in body
offset=oc[c]+8+body.index(o_call)
assert os[c][0]<=offset and offset+3<=os[c][1] and original[offset:offset+3]==o_call
# Validate donor bridge including zero exception table / nested attributes.
bridge_call=b"\xb8"+a_refs[(C,("parseGroup",D))].to_bytes(2,"big")
access,attrs=a_methods[bridge]
prefix,bridge_body,tail=instructions(attrs["Code"])
assert access==8 and prefix==b"\x00\x01\x00\x01\x00\x00\x00\x05" and bridge_body==b"\x2a"+bridge_call+b"\xb0" and tail==b"\x00"*4,"native donor bridge not exact"
bridge_start,bridge_end=asp[bridge]
donor_bridge=asm_candidate[bridge_start:bridge_end]
count=int.from_bytes(original[om:om+2],"big")
# Neither the donor compact nor any donor original method bytes are reused.
original_methods=original[om+2:offset]+n_call+original[offset+3:oe]
transformed=(original[:8]+asm_candidate[8:ap]+original[op:om]+
             (count+1).to_bytes(2,"big")+original_methods+donor_bridge+original[oe:])
(classes/clazz).write_bytes(transformed)
n_refs,n_methods,nl=inspect(transformed)
np,nm,ne,ns,nc=nl
assert set(n_methods)==set(o_methods)|{bridge}
assert transformed[10:10+op-10]==original[10:op]
assert original[op:om]==transformed[np:nm]
assert original[oe:]==transformed[ne:]
for method in o_methods:
    old_start,old_end=os[method];new_start,new_end=ns[method]
    old_bytes=original[old_start:old_end];new_bytes=transformed[new_start:new_end]
    if method!=c:
        assert old_bytes==new_bytes,method
    else:
        at=offset-old_start
        assert old_bytes[:at]+n_call+old_bytes[at+3:]==new_bytes,"compact raw method diff beyond exact call"
old_code=o_methods[c][1]["Code"];new_code=n_methods[c][1]["Code"]
a,body,z=instructions(old_code);na,nb,nz=instructions(new_code)
assert a==na and z==nz and body.count(o_call)==1 and body.replace(o_call,n_call)==nb,"compact code diff beyond exact call"
bridge_call=b"\xb8"+n_refs[(C,("parseGroup",D))].to_bytes(2,"big")
access,attrs=n_methods[bridge]
prefix,body,tail=instructions(attrs["Code"])
assert access==8 and prefix==b"\x00\x01\x00\x01\x00\x00\x00\x05" and body==b"\x2a"+bridge_call+b"\xb0" and tail==b"\x00"*4,"native bridge not exact"
print("P121_GUARD_CHAIN_EXACT_GRAFT donor="+sha(asm_candidate)+" final="+sha(transformed)+" old_class_bytes_preserved=true")
print("P121_GUARD_CHAIN_BYTECODE_EQUIVALENCE untouched_method_code=true compact_single_call=true bridge_exact=true")

cp=f"{classes}:{native}:{adapter}:{core}"
run("javac","--release","21","-proc:none","-implicit:none","-sourcepath","","-cp",cp,"-d",classes,here/"AuthorGuardChainMemo.java")
changes={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob("*.class")}
assert set(changes)=={clazz,helper+".class",helper+"$Entry.class"},set(changes)
candidate=out/"guard-addon.jar"
with zipfile.ZipFile(native) as old,zipfile.ZipFile(candidate,"w") as new:
    all_names=old.namelist()
    assert len(set(all_names))==len(all_names) and clazz in all_names and helper+".class" not in all_names
    for e in old.infolist():new.writestr(e,changes.get(e.filename,old.read(e)))
    for n,b in sorted(changes.items()):
        if n not in all_names:
            info=zipfile.ZipInfo(n);info.compress_type=zipfile.ZIP_DEFLATED;new.writestr(info,b)
with zipfile.ZipFile(native) as old,zipfile.ZipFile(candidate) as new:
    assert set(new.namelist())==set(old.namelist())|{helper+".class",helper+"$Entry.class"}
    assert all(old.read(n)==new.read(n) for n in old.namelist() if n!=clazz)
    assert new.read(clazz)==transformed
proof={"nativeAddonSha256":sha(native.read_bytes()),"candidateAddonSha256":sha(candidate.read_bytes()),"nativeClassSha256":sha(original),"candidateClassSha256":sha(transformed),"nativeUnchangedEntries":len(all_names)-1,"compactNativeCodeOnlyOneCallChanged":True,"nativeParserCodeIdentical":True}
(out/"guard-addon-proof.json").write_text(json.dumps(proof,indent=2))
run("javac","--release","21","-proc:none","-cp",f"{candidate}:{adapter}:{core}","-d",tests,here/"GuardChainMemoContracts.java",here/"GuardChainPackContracts.java")
prefix="com.dfsek.terra.addons.terrascript.script."
run("java","-XX:ActiveProcessorCount=3","-Xmx512m","-Dpnxterra.fixture.authorGuardChainMemo=true","-cp",f"{tests}:{candidate}:{adapter}:{core}",prefix+"GuardChainMemoContracts")
for mode,jar,flag in (("native",native,"false"),("off",candidate,"false"),("on",candidate,"true")):
    run("java","-XX:ActiveProcessorCount=3","-Xmx768m",f"-Dpnxterra.fixture.authorGuardChainMemo={flag}","-cp",f"{tests}:{jar}:{adapter}:{core}",prefix+"GuardChainPackContracts",pack,out/f"guard-{mode}.tsv")
a=(out/"guard-native.tsv").read_bytes()
assert a==(out/"guard-off.tsv").read_bytes()==(out/"guard-on.tsv").read_bytes(),"frozen whole-pack exact guard result mismatch"
assert len(a.splitlines())==151
print("P121_GUARD_CHAIN_FROZEN_PACK_EQUIVALENCE scripts=151 digest="+sha(a))
