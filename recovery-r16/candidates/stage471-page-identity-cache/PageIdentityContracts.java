package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.nio.file.attribute.FileTime;
import java.util.*;
public final class PageIdentityContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void reject(IncrementalEpoch.Session s,long seq,String label)throws Exception{
  try{s.segmentFor(seq);throw new AssertionError("accepted "+label);}catch(IOException good){}
 }
 public static void main(String[] args)throws Exception{
  Path dir=Files.createTempDirectory("page-identity");
  String world="test-world",receipt="a".repeat(64);var refs=new ArrayList<IncrementalEpoch.PageRef>();var all=new ArrayList<IncrementalEpoch.Segment>();
  long bytes=0;
  for(int i=0;i<6;i++){
   var row=new ArrayList<IncrementalEpoch.Segment>();
   for(int j=0;j<32;j++){
    long seq=all.size()+1L;var seg=new IncrementalEpoch.Segment(IncrementalEpoch.fresh("tail"),seq,seq,64,"b".repeat(64));
    row.add(seg);all.add(seg);bytes+=64;
   }
   String f=IncrementalEpoch.fresh("page");Path path=dir.resolve(f);Files.write(path,IncrementalEpoch.pageBytes(row));
   refs.add(new IncrementalEpoch.PageRef(f,row.getFirst().first(),row.getLast().last(),row.size(),SealedRegionalWal.sha(path)));
  }
  String root=IncrementalEpoch.fresh("root"),active=IncrementalEpoch.fresh("tail");Path rootPath=dir.resolve(root);
  Files.write(rootPath,IncrementalEpoch.rootBytes(new IncrementalEpoch.Root(world,receipt,all.size(),bytes,refs)));
  Files.write(dir.resolve(active),new byte[0]);
  Files.write(dir.resolve("CURRENT"),IncrementalEpoch.pointer(new IncrementalEpoch.Current(world,receipt,1,root,SealedRegionalWal.sha(rootPath),active,all.size(),bytes)));
  try(var session=new IncrementalEpoch.Session(dir,world,receipt,true)){
   for(int i=0;i<4096;i++)must(session.segmentFor(i%32+1).equals(all.get(i%32)),"first page parity");
   must(session.pageCacheHits()>=4095&&session.pageCacheMisses()==1,"cache not actually selected");
   Random r=new Random(999);
   for(int i=0;i<16384;i++){int j=r.nextInt(all.size());must(session.segmentFor(j+1L).equals(all.get(j)),"random exact route");must(session.pageCacheEntries()<=4,"cache cap");}
   Path f=dir.resolve(refs.getFirst().file());byte[] original=Files.readAllBytes(f),bad=original.clone();bad[16]^=1;FileTime m=Files.getLastModifiedTime(f);
   session.segmentFor(1);Thread.sleep(5);Files.write(f,bad);Files.setLastModifiedTime(f,m);reject(session,1,"same length/mtime tamper");
   Files.write(f,original);must(session.segmentFor(1).equals(all.getFirst()),"exact restoration");
   session.segmentFor(1);Files.delete(f);reject(session,1,"missing leaf");
   Path alias=dir.resolve("alias.bin");Files.write(alias,original);Files.createSymbolicLink(f,alias);reject(session,1,"symlink");
   Files.delete(f);Files.write(f,original);must(session.segmentFor(1).equals(all.getFirst()),"new inode exact SHA");
   System.out.printf("P121_PAGE_IDENTITY_CONTRACT_PASS exact=20480 tamper=3 entries=%d hits=%d misses=%d%n",session.pageCacheEntries(),session.pageCacheHits(),session.pageCacheMisses());
  }
 }
}
