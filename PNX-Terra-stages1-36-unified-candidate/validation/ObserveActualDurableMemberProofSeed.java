package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.crosschunk.physics.*;
/** Offline seed of future per-member receipt against the actual stopped raw
 * pre-seal baseline. Never writes live chunk metadata or grants authority. */
public final class ObserveActualDurableMemberProofSeed {
    static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
    public static void main(String[] args)throws Exception{
        must(args.length==3,"actual pending table, same-run raw RUNNING key table, new output TSV");
        var lines=Files.readAllLines(Path.of(args[0]));var receipt=InitialPhysicsNativeFrontierReceipt.decode(lines.getFirst());
        var meta=new TreeMap<ChunkPos,CompoundTag>();
        for(var l:Files.readAllLines(Path.of(args[1]))){
            var f=l.split("\\t",-1);if(!f[2].endsWith("7c"))continue;
            var p=new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1]));
            must(meta.put(p,CompoundTag.fromNetwork(VerifyNativeEnvelopePhaseStorage.nbt(Base64.getDecoder().decode(f[3]))))==null,"duplicate metadata");
        }
        var proofs=new TreeMap<ChunkPos,NativeEnvelopeDurableMemberProof>();
        for(var l:lines.subList(1,lines.size())){
            var f=l.split("\\t",-1);must(f.length==12,"bad pending proof");
            var p=new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1]));
            var ticks=new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[3]),Long.parseLong(f[4]),f[5],f[6]),new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[7]),Long.parseLong(f[8]),f[9],f[10]));
            var snapshot=new NativeEnvelopeDurableMemberProof.Snapshot(f[2],ticks,f[11].equals("-")?null:f[11],NativeEnvelopeDurableMemberProof.metadataIdentity(meta.get(p)));
            var proof=new NativeEnvelopeDurableMemberProof(receipt.identity(),p,snapshot,null);
            must(proofs.put(p,proof)==null&&NativeEnvelopeDurableMemberProof.decode(proof.encode()).equals(proof),"noncanonical member");
        }
        var group=NativeEnvelopeDurableMemberProof.verifyInitialShape(receipt,proofs);
        var out=new ArrayList<String>();out.add(group.manifestSha256());for(var e:proofs.entrySet())out.add(e.getKey().x()+"\t"+e.getKey().z()+"\t"+e.getValue().encode());
        Files.write(Path.of(args[2]),out,StandardOpenOption.CREATE_NEW);
        System.out.printf("ACTUAL_DURABLE_MEMBER_PROOF_SEED_PASS members=%d frontier=%d initialManifest=%s noStorageAuthority%n",proofs.size(),group.frontier().size(),group.manifestSha256());
    }
}
