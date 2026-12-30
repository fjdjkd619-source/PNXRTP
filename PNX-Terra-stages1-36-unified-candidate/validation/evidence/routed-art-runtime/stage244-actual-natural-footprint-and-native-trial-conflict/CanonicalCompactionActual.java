package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;import java.nio.file.*;import java.security.*;import java.util.*;import java.util.zip.GZIPInputStream;
public final class CanonicalCompactionActual {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return HexFormat.of().formatHex(md.digest());}
 public static void main(String[] args)throws Exception{
  Path src=Path.of(args[0]),dir=Files.createDirectory(Path.of(args[1])).toAbsolutePath();
  Path reference=src.resolve("external-reference.checkpoint");must(sha(reference).equals("791480f94dd7d4abe947752c2d8cbe203bdb29940f2f4b864298e345f83425bf"),"reference SHA");
  var lines=Files.readAllLines(src.resolve("receipt"));var binding=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));
  Path wal=dir.resolve(binding.worldKeySha256()+".pnxterra.wal"),receipt=Path.of(wal+".generation-policy"),checkpoint=Path.of(wal+".checkpoint");
  try(var inp=new GZIPInputStream(Files.newInputStream(src.resolve("failed.wal.gz")))){Files.copy(inp,wal);}
  Files.copy(src.resolve("receipt"),receipt);must(sha(wal).equals("c03e3b53a4f904285254897c406683adba8d291aa62d268897836fcea9c39d5a")&&sha(receipt).equals("20afc401ed26a7f3001ce358a39e0b216277a142400fb9dc2fbd40ff986683d5"),"exact authority inputs");
  long start=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(wal,binding)){
   double recovery=(System.nanoTime()-start)/1e9;must(j.lastSequence()==450000&&!CanonicalCompactionContracts.dirty(j),"canonical exact ordered recovered history");
   var spool=CanonicalCompactionContracts.spool(j);long begin=System.nanoTime();j.compact();double compact=(System.nanoTime()-begin)/1e9;
   must(spool==CanonicalCompactionContracts.spool(j),"candidate sorted or replaced existing spool");
   must(Files.size(wal)==0&&sha(checkpoint).equals(sha(reference)),"checkpoint bytes not exactly reference");
   System.out.printf("ACTUAL_CANONICAL_COMPACTION_BYTE_EXACT watermark=%d checkpoint=%s bytes=%d recoverSeconds=%.2f compactSeconds=%.2f%n",j.lastSequence(),sha(checkpoint),Files.size(checkpoint),recovery,compact);
  }
  must(sha(receipt).equals("20afc401ed26a7f3001ce358a39e0b216277a142400fb9dc2fbd40ff986683d5"),"receipt changed");
  long start2=System.nanoTime();
  try(var j=PlacementJournal.openNewWorldImmutableBound(wal,binding)){
   must(j.lastSequence()==450000&&!CanonicalCompactionContracts.dirty(j),"exact checkpoint replay");
   System.out.printf("ACTUAL_CANONICAL_COLD_PASS watermark=%d seconds=%.2f%n",j.lastSequence(),(System.nanoTime()-start2)/1e9);
  }
  must(Files.size(wal)==0&&sha(checkpoint).equals(sha(reference)),"cold authoritative mutation");
 }
}
