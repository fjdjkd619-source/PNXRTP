package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.nio.file.*;import java.util.*;import java.io.*;
/** Experimental stopped-world-only derived object sweep. All selected CURRENT
 * objects verified before any removal. No authoritative WAL, receipt, pointer,
 * root/page history, active tail, or user world is ever removed. A prior
 * unselected COW snapshot may no longer be independently materializable;
 * preserved native WAL remains the historical authority. */
public final class SelectedCowRetirement {
 static void must(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
 record Mark(Set<Path> keep,long objects,long bytes){}
 static void markObject(Path root,String digest,long limit,long expected,Set<Path> keep)throws IOException{
  Path plain=CowNativeIndex.object(root,digest).toAbsolutePath().normalize();
  byte[] data=CowNativeIndex.read(root,digest,limit);
  must(expected<0||data.length==expected,"selected object size");
  if(Files.exists(plain,LinkOption.NOFOLLOW_LINKS)){
   must(Files.isRegularFile(plain,LinkOption.NOFOLLOW_LINKS)&&plain.getParent().getParent().equals(root.resolve("objects")),"selected ordinary object path");
   keep.add(plain);
  }else{
   Path pack=PackedCowObjects.selectedPack(root,digest);
   must(pack!=null,"selected pack absent");pack=pack.toAbsolutePath().normalize();
   must(pack.getParent().equals(root.resolve("packed"))&&Files.isRegularFile(pack,LinkOption.NOFOLLOW_LINKS),"selected packed object path");
   keep.add(pack);
  }
 }
 static Mark mark(Path root,CowNativeIndex.Open open)throws IOException{
  root=root.toAbsolutePath().normalize();Set<Path> keep=new HashSet<>();long count=1,bytes=0,shards=0;
  markObject(root,open.trust().sha(),32768,-1,keep);
  for(int i=0;i<open.pages().size();i++){
   String h=open.pages().get(i);if(h.isEmpty())continue;
   markObject(root,h,CowNativeIndex.MAX_PAGE,-1,keep);count++;
   var page=CowNativeIndex.loadPage(root,h,i);
   for(var ref:page.values()){
    markObject(root,ref.sha(),CowNativeIndex.MAX_SHARD,ref.bytes(),keep);
    count++;shards++;bytes=Math.addExact(bytes,ref.bytes());
   }
  }
  must(shards==open.trust().shards()&&bytes==open.trust().bytes(),"selected root exact aggregate");
  return new Mark(Set.copyOf(keep),count,bytes);
 }
 static void checkFile(Path p,String digest,FileStore fs)throws IOException{
  must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.getFileStore(p).equals(fs),"unselected object ordinary path or filesystem");
  must(SealedRegionalWal.sha(p).equals(digest),"unselected object name/content mismatch");
 }
 static List<Path> obsolete(Path root,Mark mark)throws IOException{
  var candidates=new ArrayList<Path>();var fs=Files.getFileStore(root);Path packs=root.resolve("packed"),objects=root.resolve("objects");
  if(Files.exists(packs,LinkOption.NOFOLLOW_LINKS)){
   must(Files.isDirectory(packs,LinkOption.NOFOLLOW_LINKS)&&packs.toRealPath().equals(packs),"packed root exact path");
   try(var list=Files.list(packs)){for(Path f:list.toList()){
    String n=f.getFileName().toString();if(n.matches("pending-[0-9a-f-]{36}\\.tmp"))continue;
    must(n.matches("pack-[0-9a-f]{64}\\.bin"),"unexpected packed entry");
    if(!mark.keep().contains(f)){checkFile(f,n.substring(5,69),fs);candidates.add(f);}
   }}
  }
  must(Files.isDirectory(objects,LinkOption.NOFOLLOW_LINKS)&&objects.toRealPath().equals(objects),"ordinary root exact path");
  try(var dirs=Files.list(objects)){for(Path d:dirs.toList()){
   must(d.getFileName().toString().matches("[0-9a-f]{2}")&&Files.isDirectory(d,LinkOption.NOFOLLOW_LINKS)&&d.toRealPath().equals(d),"ordinary prefix");
   try(var list=Files.list(d)){for(Path f:list.toList()){
    String n=f.getFileName().toString();if(n.matches("object-[0-9]+\\.tmp"))continue;
    must(n.matches("[0-9a-f]{64}\\.bin")&&n.startsWith(d.getFileName().toString()),"unexpected ordinary object");
    if(!mark.keep().contains(f)){checkFile(f,n.substring(0,64),fs);candidates.add(f);}
   }}
  }}
  candidates.sort(Comparator.comparing(Path::toString));return candidates;
 }
 public static void main(String[] args)throws Exception{
  Path root=Path.of(".").toRealPath();Path marker=root.resolve(".pnxterra-local-protocol-fixture");
  must(Boolean.getBoolean("pnxterra.fixture.selectedCowRetirement")&&Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n"),"explicit stopped fixture only");
  var policy=NativeScaleWitness.policy();Path logical=root.resolve("journal").resolve(policy.worldKeySha256()+".pnxterra.wal");
  must(Files.isRegularFile(logical,LinkOption.NOFOLLOW_LINKS)&&Files.size(logical)==0,"logical sentinel");GenerationPolicyReceipt.verifyBound(logical,policy);
  Path receipt=Path.of(logical+".generation-policy"),authority=Path.of(logical+".epochs"),pointer=authority.resolve("CURRENT");
  String receiptSha=SealedRegionalWal.sha(receipt),currentSha;
  try(var session=new IncrementalEpoch.Session(authority,NativeScaleWitness.W,receiptSha,true)){
   must(session.nativeLeaseValid()&&Files.size(session.activePath())==0&&session.current().projection()!=null,"clean exclusive sealed authority only");
   currentSha=SealedRegionalWal.sha(pointer);
   var roots=CompositeEpoch.open(authority,session.current());
   Path metadata=authority.resolve("metadata").toRealPath(),locator=authority.resolve("locator").toRealPath();
   must(metadata.equals(authority.resolve("metadata"))&&locator.equals(authority.resolve("locator")),"exact derived roots");
   long t=System.nanoTime();var m=mark(metadata,roots.metadata());var l=mark(locator,roots.locator());
   var obsolete=new ArrayList<Path>();obsolete.addAll(obsolete(metadata,m));obsolete.addAll(obsolete(locator,l));
   long planned=0;for(Path f:obsolete)planned=Math.addExact(planned,Files.size(f));
   must(SealedRegionalWal.sha(pointer).equals(currentSha)&&SealedRegionalWal.sha(receipt).equals(receiptSha),"unchanged selected pointer and receipt before removal");
   System.out.printf(Locale.ROOT,"SELECTED_COW_RETIRE_PLAN epoch=%d liveObjects=%d liveBytes=%d files=%d obsoleteBytes=%d verifyMs=%.3f%n",session.epoch(),m.objects()+l.objects(),m.bytes()+l.bytes(),obsolete.size(),planned,(System.nanoTime()-t)/1e6);
   long n=0,removed=0;for(Path f:obsolete){
    must(session.nativeLeaseValid()&&!m.keep().contains(f)&&!l.keep().contains(f),"exclusive unreachable path");
    removed+=Files.size(f);Files.delete(f);SealedRegionalWal.forceDirectory(f.getParent());n++;
    if(n==1&&Boolean.getBoolean("pnxterra.fixture.haltAfterOneCowDelete")){System.out.println("SELECTED_COW_RETIRE_FORCED_CRASH after=1");System.out.flush();Runtime.getRuntime().halt(97);}
   }
   must(SealedRegionalWal.sha(pointer).equals(currentSha)&&SealedRegionalWal.sha(receipt).equals(receiptSha),"unchanged selected pointer and receipt after removal");
   System.out.printf(Locale.ROOT,"SELECTED_COW_RETIRE_PASS removed=%d removedBytes=%d%n",n,removed);
  }
 }
}
