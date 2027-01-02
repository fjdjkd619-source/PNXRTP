#!/usr/bin/env python3
"""Actual old/new Stage780b raw semantic inverse and source debug relocation, no debug waiver."""
import pathlib,sys,importlib.util,difflib,struct,json,hashlib
parser=pathlib.Path("recovery-r16/evidence/stage773b-independent-raw-bytecode-proof/rawcomp.py")
assert hashlib.sha256(parser.read_bytes()).hexdigest()=="cfb6acc32dc93ec9f488ae8e414053b6beed3a4aaf161de837a5a2ca9b10cea1"
spec=importlib.util.spec_from_file_location('raw',parser);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
old,new,oldsrc,newsrc=map(pathlib.Path,sys.argv[1:])
a=old.read_bytes();b=new.read_bytes();o=oldsrc.read_bytes();n=newsrc.read_bytes()
assert m.h(a)=="fba0435a2128984c9b4c8452bb5b134074cfdf962fa4b1fe9ba297d66c8c7bd2"
assert m.h(b)=="ff843e4045eadb5c90c98fb487a557325ec420b75210753f5f4ff51dffe94f94"
assert m.h(o)=="f464bf94f12503aecf25c4df98b6f1c62eb9aa176ce5449c5205411a8574a0a6"
assert m.h(n)=="bc931a2bbe711b77963d425db32dad72de57fedd279842d9fba4909a250ef08a"
x=m.CF(a);y=m.CF(b)
assert x.access==y.access and x.canon(x.this)==y.canon(y.this) and x.canon(x.super)==y.canon(y.super)
assert [x.canon(i) for i in x.interfaces]==[y.canon(i) for i in y.interfaces]
assert set(x.attrs)==set(y.attrs)=={"SourceFile","BootstrapMethods","InnerClasses"}
assert x.canon(int.from_bytes(x.attrs["SourceFile"],"big"))==y.canon(int.from_bytes(y.attrs["SourceFile"],"big"))
def inner(cf):
 r=m.R(cf.attrs["InnerClasses"]);out=[]
 for _ in range(r.u2()):
  i,o,n,f=r.u2(),r.u2(),r.u2(),r.u2();out.append((cf.canon(i) if i else None,cf.canon(o) if o else None,cf.canon(n) if n else None,f))
 r.done();return out
assert inner(x)==inner(y)
# Bootstrap images referenced by existing methods are compared symbolically by the raw parser.
oldlines=o.decode().splitlines();newlines=n.decode().splitlines();mapping={}
for q in difflib.SequenceMatcher(a=oldlines,b=newlines,autojunk=False).get_matching_blocks():
 for i in range(q.size):mapping[q.a+i+1]=q.b+i+1
def nested(cf,attrs):
 r=m.R(attrs["Code"]);r.u2();r.u2();code=r.take(r.u4());r.take(8*r.u2());n=cf.attrs_of(r);r.done();return n,code
def entries(blob,rows):
 count=int.from_bytes(blob[:2],"big");assert len(blob)==2+4*count
 pcs=[r[0] for r in rows];return [(pcs.index(pc),line) for pc,line in struct.iter_unpack("!HH",blob[2:])]
same=[];changed=[];added=[];debug=[]
assert set(x.methods)<=set(y.methods)
for key in sorted(set(x.methods)|set(y.methods)):
 label=key[0]+key[1]
 if key not in x.methods:added.append(label);continue
 l,lr,lb=m.method(x,key,x.methods[key]);r,rr,rb=m.method(y,key,y.methods[key])
 if l!=r:changed.append(label);continue
 same.append(label);ln,lc=nested(x,x.methods[key][1]);rn,rc=nested(y,y.methods[key][1])
 assert set(ln)==set(rn) and set(ln)<={"LineNumberTable","StackMapTable"} and "LineNumberTable" in ln,label
 le=entries(ln["LineNumberTable"],lr);re=entries(rn["LineNumberTable"],rr)
 assert len(le)==len(re) and all((i,mapping[l])==(j,r) for (i,l),(j,r) in zip(le,re)),(label,le,re)
 debug.append({"method":label,"sourceLineAndInstructionOrdinalExact":True,"lineEntries":len(le),"oldLineEntries":le,"newLineEntries":re,"oldCodeSHA":m.h(lc),"newCodeSHA":m.h(rc),"semanticSHA":m.digest(l),"handlerCount":len(l["handlers"]),"stackMapFrames":len(l["stackMap"] or [])})
assert len(same)==11 and changed==["exactLayout(Ljava/nio/file/Path;Ljava/lang/Class;)Z","markerText(Ljava/nio/file/Path;)Ljava/lang/String;","permit(Lorg/powernukkitx/level/Level;)Z"]
assert added==["expectedAdapter()Ljava/lang/String;","prepare(Lorg/powernukkitx/Server;Lorg/powernukkitx/plugin/Plugin;)Z"]
assert sum(q["lineEntries"] for q in debug)==25
print("P121_STAGE780B_GUARD_RAW "+json.dumps({"same":same,"changed":changed,"added":added,"debug":debug,"sourceFileAndInnerClassesExact":True,"existingBootstrapReferencesExact":True,"sourceLineRelocationExact":True,"nativeRun":False},sort_keys=True))
