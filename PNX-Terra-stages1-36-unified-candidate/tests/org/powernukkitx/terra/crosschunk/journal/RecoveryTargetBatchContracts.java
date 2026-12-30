package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;

public final class RecoveryTargetBatchContracts {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static String id(int i)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(("placement-"+i).getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
    static Map<String,String> tree(Path root)throws Exception{
        var result=new TreeMap<String,String>();
        try(var stream=Files.walk(root)){for(Path p:stream.filter(Files::isRegularFile).toList()){
            try(var in=Files.newInputStream(p)){var digest=MessageDigest.getInstance("SHA-256");in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),digest));result.put(root.relativize(p).toString(),HexFormat.of().formatHex(digest.digest()));}
        }}return result;
    }
    public static void main(String[] args)throws Exception{
        Path root=Files.createDirectory(Path.of(args[0])).toAbsolutePath();
        JournalCommittedDiskUsage.resetForTest();
        JournalCommittedDiskUsage.registerRoot(root);
        Path a=Files.createDirectory(root.resolve("baseline")), b=Files.createDirectory(root.resolve("candidate"));
        long planned=0,written=0;int baselineLinks=0,candidateLinks=0;
        try(var baseline=JournalShardedIndex.createUnpublished(a);
            var candidate=JournalShardedIndex.createUnpublished(b);
            var batch=new RecoveryTargetBatch(candidate)){
            var bp=new JournalTargetIndex(baseline);
            for(int i=0;i<750;i++){
                String key=id(i%700);
                Set<ChunkPos> target=Set.of(new ChunkPos((i%700)%31-15,0),new ChunkPos(-3,-8));
                for(var m:bp.plan(key,target)){baseline.put(m.family(),m.key(),m.value());if(JournalTargetIndex.isLinkMutation(m))baselineLinks++;}
                candidateLinks+=batch.index(key,target);
            }
            batch.flush();planned=batch.planned();written=batch.written();
            must(baselineLinks==candidateLinks&&baselineLinks==1400,"duplicate or link count");
            must(written<planned,"no writes coalesced");
            var cp=new JournalTargetIndex(candidate);
            for(int x=-15;x<=15;x++){
                var p=new ChunkPos(x,0);
                var left=new ArrayList<String>();var right=new ArrayList<String>();bp.forEach(p,left::add);cp.forEach(p,right::add);
                must(left.equals(right),"target exact order mismatch "+p);
            }
            must(tree(a).equals(tree(b)),"exact unpublished files differ");
            try(var ri=baseline.publishRecoveredTree(JournalShardedIndex.RecoveryBarrierObserver.NONE);
                var ci=candidate.publishRecoveredTree(JournalShardedIndex.RecoveryBarrierObserver.NONE)){
                must(tree(a).equals(tree(b)),"exact published files differ");
                must(new JournalTargetIndex(ci).count(new ChunkPos(-3,-8))==700,"shared target count");
            }
        }
        // Unflushed pending rows must never reach the disk on abort.
        Path c=Files.createDirectory(root.resolve("abort"));
        try(var index=JournalShardedIndex.createUnpublished(c)){
            try(var batch=new RecoveryTargetBatch(index)){batch.index(id(999),Set.of(new ChunkPos(5,5)));}
            must(tree(c).isEmpty(),"aborted pending rows leaked");
        }
        Path live=Files.createDirectory(root.resolve("live"));
        try(var index=new JournalShardedIndex(live)){
            try{new RecoveryTargetBatch(index).close(); throw new AssertionError("live index admitted");}
            catch(IOException expected){must(expected.getMessage().contains("unpublished recovery"),"unexpected refusal");}
        }
        System.out.println("RECOVERY_TARGET_BATCH_CONTRACT_PASS links="+candidateLinks+" planned="+planned+" writes="+written+" exactFiles=1 abort=1");
    }
}
