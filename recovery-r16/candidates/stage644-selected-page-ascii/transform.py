from pathlib import Path
from hashlib import sha256
p=Path("recovery-r16/candidates/stage364-packed-cow/CowNativeIndex.java")
s=p.read_text()
old=''' static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{
  if(h.isEmpty())return null;Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(read(root,h,MAX_PAGE)))){
   req(in.readInt()==PAGE&&in.readInt()==1&&in.readInt()==bucket,"COW page format");int n=in.readInt();req(n>0&&n<=65536,"COW page count");Key prior=null;
   for(int i=0;i<n;i++){Key k=new Key(family(in.readUTF()),in.readInt());long bytes=in.readLong();String sha=hash(in.readUTF());req(k.shard()>=0&&k.shard()<4096&&(k.shard()&255)==bucket&&bytes>=20&&bytes<=MAX_SHARD&&(prior==null||prior.compareTo(k)<0),"COW page index route");if(k.equals(wanted))selected=new Ref(k,bytes,sha);prior=k;}
   req(in.read()==-1,"page trailing");
  }return selected;
 }'''
new=''' static Ref selectedPageRef(Path root,String h,int bucket,Key wanted)throws IOException{
  if(h.isEmpty())return null;
  // Same fresh physical read, exact original object SHA and bound. Never
  // retain page data across calls or reuse validation from another read.
  return SelectedPageAscii.select(read(root,h,MAX_PAGE),bucket,wanted);
 }
 static Ref selectedPageDecoded(byte[] raw,int bucket,Key wanted)throws IOException{
  Ref selected=null;
  try(var in=new DataInputStream(new ByteArrayInputStream(raw))){
   req(in.readInt()==PAGE&&in.readInt()==1&&in.readInt()==bucket,"COW page format");int n=in.readInt();req(n>0&&n<=65536,"COW page count");Key prior=null;
   for(int i=0;i<n;i++){Key k=new Key(family(in.readUTF()),in.readInt());long bytes=in.readLong();String sha=hash(in.readUTF());req(k.shard()>=0&&k.shard()<4096&&(k.shard()&255)==bucket&&bytes>=20&&bytes<=MAX_SHARD&&(prior==null||prior.compareTo(k)<0),"COW page index route");if(k.equals(wanted))selected=new Ref(k,bytes,sha);prior=k;}
   req(in.read()==-1,"page trailing");
  }return selected;
 }'''
assert s.count(old)==1,("exact Stage412 selectedPageRef anchor",s.count(old))
before=sha256(s.encode()).hexdigest()
p.write_text(s.replace(old,new))
print("P121_SELECTED_PAGE_ASCII_SOURCE",str(p),before,sha256(p.read_bytes()).hexdigest())
