package org.powernukkitx.terra.crosschunk.journal;
import java.io.IOException;
import java.nio.file.*;
import java.util.*;
/** Small proof cache, not a data cache. Exact selected shard SHA and complete
 * filter reconstruction are verified under a stable regular-file unix identity.
 * Any stamp change forces a full revalidation; unsupported attributes use native
 * full read, never an unverified negative. Per lookup only metadata retained. */
final class LocatorBloomProof {
 record Stamp(Object ino,Object dev,Object ctime,Object mtime,long bytes){}
 record Key(Path root,String sha){}
 record Proof(Path path,Stamp stamp,long objectBytes,byte[] filter){}
 private static final Map<Key,Proof> proofs=new LinkedHashMap<>(128,.75f,true);
 static Stamp stamp(Path p)throws IOException{
  var a=Files.readAttributes(p,"unix:ino,dev,ctime,lastModifiedTime,size,isRegularFile",LinkOption.NOFOLLOW_LINKS);
  if(!Boolean.TRUE.equals(a.get("isRegularFile"))||a.get("ino")==null||a.get("dev")==null||a.get("ctime")==null||a.get("lastModifiedTime")==null)throw new IOException("verified locator regular file identity required");
  return new Stamp(a.get("ino"),a.get("dev"),a.get("ctime"),a.get("lastModifiedTime"),((Number)a.get("size")).longValue());
 }
 static boolean verify(Path root,CowNativeIndex.Ref ref,byte[] filter)throws IOException{
  root=root.toAbsolutePath().normalize();Path path=CowNativeIndex.object(root,ref.sha());
  if(!Files.exists(path,LinkOption.NOFOLLOW_LINKS)){path=PackedCowObjects.selectedPack(root,ref.sha());if(path==null)return false;}
  Stamp before;
  try{before=stamp(path);}catch(UnsupportedOperationException|IllegalArgumentException unsupported){return false;}
  var key=new Key(root,ref.sha());Proof old;synchronized(proofs){old=proofs.get(key);}
  if(old!=null&&old.path().equals(path)&&old.stamp().equals(before)&&old.objectBytes()==ref.bytes()&&Arrays.equals(old.filter(),filter))return true;
  synchronized(proofs){proofs.remove(key);}
  byte[] raw=CowNativeIndex.read(root,ref.sha(),CowNativeIndex.MAX_SHARD);
  if(raw.length!=ref.bytes())throw new IOException("locator bloom shard bytes mismatch");
  var rows=CowNativeIndex.rows(raw,ref.key());byte[] exact=LocatorBloom.build(rows.keySet());
  if(exact==null||!Arrays.equals(exact,filter))throw new IOException("locator bloom complete native key proof mismatch");
  if(!before.equals(stamp(path)))throw new IOException("locator bloom selected object changed during proof");
  synchronized(proofs){proofs.put(key,new Proof(path,before,ref.bytes(),filter.clone()));while(proofs.size()>4096)proofs.remove(proofs.keySet().iterator().next());}
  return true;
 }
}
