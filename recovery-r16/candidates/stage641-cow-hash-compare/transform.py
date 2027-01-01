from pathlib import Path
from hashlib import sha256
P=Path("recovery-r16/candidates")
def edit(path,old,new):
 p=P/path;s=p.read_text()
 assert s.count(old)==1,(str(p),"exact source anchor",s.count(old))
 before=sha256(s.encode()).hexdigest()
 p.write_text(s.replace(old,new))
 print("P121_COW_HASH_COMPARE_SOURCE",str(p),before,sha256(p.read_bytes()).hexdigest())
edit("stage364-packed-cow/CowNativeIndex.java",'''  byte[] raw=Files.readAllBytes(p);req(raw.length<=limit&&sha(raw).equals(h),"object SHA");return raw;''','''  byte[] raw=Files.readAllBytes(p);req(raw.length<=limit&&CowHashCompare.matches(raw,h,false),"object SHA");return raw;''')
edit("stage386-selected-cow-retire/PackedCowObjects.java",'''  req(sha(raw).equals(digest),"selected packed object SHA");return raw;''','''  req(CowHashCompare.matches(raw,digest,true),"selected packed object SHA");return raw;''')
