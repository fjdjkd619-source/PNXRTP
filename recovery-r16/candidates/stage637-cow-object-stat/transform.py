from pathlib import Path
from hashlib import sha256
P=Path("recovery-r16/candidates")
def edit(path,old,new):
 p=P/path;s=p.read_text()
 assert s.count(old)==1,(str(p),"exact source anchor",s.count(old))
 before=sha256(s.encode()).hexdigest()
 p.write_text(s.replace(old,new))
 print("P121_COW_OBJECT_STAT_SOURCE",str(p),before,sha256(p.read_bytes()).hexdigest())
edit("stage364-packed-cow/CowNativeIndex.java",'''  req(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)<=limit,"object missing or bound");
  byte[] raw=Files.readAllBytes(p);req(raw.length<=limit&&sha(raw).equals(h),"object SHA");return raw;''','''  long metaStart=CowObjectStatTrace.start();
  long admitted=CowObjectStatTrace.size(p,limit,false,"object missing or bound");
  long metaNs=metaStart==0?0:System.nanoTime()-metaStart;
  byte[] raw=CowObjectStatTrace.ENABLED?CowObjectStatTrace.directBytes(p,admitted):Files.readAllBytes(p);
  req(raw.length<=limit&&sha(raw).equals(h),"object SHA");
  CowObjectStatTrace.verified(false,metaNs);return raw;''')
edit("stage386-selected-cow-retire/PackedCowObjects.java",'''  req(ref.length()>=0&&ref.length()<=limit&&Files.isRegularFile(ref.path(),LinkOption.NOFOLLOW_LINKS)&&Files.size(ref.path())==ref.fileBytes(),"packed object path/size");
  byte[] raw=new byte[ref.length()];try(var channel=FileChannel.open(ref.path(),StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
   readExact(channel,ByteBuffer.wrap(raw),ref.offset());
  }
  req(sha(raw).equals(digest),"selected packed object SHA");return raw;''','''  req(ref.length()>=0&&ref.length()<=limit,"packed object path/size");
  long metaStart=CowObjectStatTrace.start();
  CowObjectStatTrace.size(ref.path(),ref.fileBytes(),true,"packed object path/size");
  long metaNs=metaStart==0?0:System.nanoTime()-metaStart;
  byte[] raw=new byte[ref.length()];try(var channel=FileChannel.open(ref.path(),StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
   readExact(channel,ByteBuffer.wrap(raw),ref.offset());
  }
  req(sha(raw).equals(digest),"selected packed object SHA");
  CowObjectStatTrace.verified(true,metaNs);return raw;''')
