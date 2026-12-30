package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.file.*;import java.util.*;import java.security.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
public final class ReplayV2Tail {
 static String sha(Path p)throws Exception{try(var input=Files.newInputStream(p)){var d=MessageDigest.getInstance("SHA-256");input.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),d));return HexFormat.of().formatHex(d.digest());}}
 static Map<String,String> tree(Path p)throws Exception{var result=new TreeMap<String,String>();try(var s=Files.walk(p)){for(Path f:s.filter(Files::isRegularFile).toList())result.put(p.relativize(f).toString(),sha(f));}return result;}
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
    Path input=Path.of(args[0]),out=Files.createDirectory(Path.of(args[1])).toAbsolutePath();
    Path raw;try(var stream=Files.list(input)){raw=stream.filter(x->x.toString().endsWith(".wal")).findFirst().orElseThrow();}
    Path wal=out.resolve(raw.getFileName()),receipt=wal.resolveSibling(wal.getFileName()+".generation-policy");
    Map<String,String> digests=new TreeMap<>();
    for(String suffix:List.of("",".checkpoint",".generation-policy")){
     Path src=raw.resolveSibling(raw.getFileName()+suffix), dst=wal.resolveSibling(wal.getFileName()+suffix);Files.copy(src,dst);digests.put(suffix,sha(src));must(digests.get(suffix).equals(sha(dst)),"copy hash");
    }
    var lines=Files.readAllLines(receipt);var id=new GenerationPolicyReceipt.Identity(lines.get(2),lines.get(3),lines.get(4),lines.get(5),lines.get(6));
    long begin=System.nanoTime();try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
     must(j.lastSequence()==376223&&j.isAnchorStarted("world|20261228|dimension=0",new ChunkPos(10000,-10000)),"tail");
     for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++){var p=new ChunkPos(x,z);String dg=j.placementDigestFor(p);must(j.isChunkApplied("world|20261228|dimension=0",p,dg),"missing receipt "+p);System.out.println("TARGET "+x+" "+z+" "+dg);}
     System.out.println("V2_TAIL_RECOVERY_SECONDS="+((System.nanoTime()-begin)/1e9));
     var reference=tree(raw.resolveSibling(raw.getFileName()+".indexes")); var actual=tree(wal.resolveSibling(wal.getFileName()+".indexes"));
     must(reference.equals(actual),"derived tree differs");
     System.out.println("EXACT_DERIVED_FILES="+actual.size());
    }
    for(var e:digests.entrySet())must(e.getValue().equals(sha(wal.resolveSibling(wal.getFileName()+e.getKey()))),"authority changed");
    System.out.println("EXACT_V2_PLUS_TAIL_PASS all25 and tail; unchanged checkpoint WAL receipt");
 }
}
