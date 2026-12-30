package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.security.*;import java.util.*;import java.io.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class ReplayWideIndexBenchmark{
 static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return HexFormat.of().formatHex(md.digest());}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  Path raw=Path.of(args[0]),receipt=Path.of(args[1]),dir=Files.createDirectory(Path.of(args[2]));var lines=Files.readAllLines(receipt);var binding=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));
  Path wal=dir.resolve(binding.worldKeySha256()+".pnxterra.wal"),r=wal.resolveSibling(wal.getFileName()+".generation-policy");Files.copy(raw,wal);Files.copy(receipt,r);
  String origin=sha(raw);must(origin.equals("9448c0ee6d87f3bd4a83fb98a5a01c14d0013287d3410e1dbe1a8a5e0d424ef1"),"WAL source");long start=System.nanoTime();
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,binding)){
   double time=(System.nanoTime()-start)/1e9;must(j.lastSequence()==376222,"sequence");
   for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++){var p=new ChunkPos(x,z);String d=j.placementDigestFor(p);must(j.isChunkApplied("world|20261228|dimension=0",p,d),"ACK "+p);System.out.println("TARGET "+x+" "+z+" "+d);}
   System.out.println("ACTUAL_WIDE_INDEX_OPEN seconds="+time+" all25=true");
  }
  must(origin.equals(sha(wal))&&sha(receipt).equals(sha(r)),"authoritative bytes changed");
  Path index=wal.resolveSibling(wal.getFileName()+".indexes");var md=MessageDigest.getInstance("SHA-256");int n=0;try(var stream=Files.walk(index)){for(Path p:stream.filter(Files::isRegularFile).sorted().toList()){md.update(index.relativize(p).toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));md.update((byte)0);md.update(HexFormat.of().parseHex(sha(p)));n++;}}
  System.out.println("ACTUAL_WIDE_INDEX_TREE files="+n+" SHA="+HexFormat.of().formatHex(md.digest()));
 }
}
