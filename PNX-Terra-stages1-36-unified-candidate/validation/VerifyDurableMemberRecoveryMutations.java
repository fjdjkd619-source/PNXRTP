package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.format.leveldb.LevelDBChunkSerializer;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.crosschunk.physics.NativeEnvelopeDurableMemberProof;
import org.powernukkitx.terra.crosschunk.physics.NativeEnvelopeDurableRecoveryProof;

/** Read-only source, isolated raw-copy sensitivity tests. Each mutation
 * leaves the other common phase/hold/source metadata unchanged. */
public final class VerifyDurableMemberRecoveryMutations {
    static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    static void rejects(DB db,ChunkPos seed,String reason)throws Exception{
        try{NativeEnvelopeDurableRecoveryProof.read(db,seed);throw new AssertionError("Corrupt durable member proof accepted: "+reason);}
        catch(IOException expected){must(expected.getMessage().contains(reason),"Unexpected negative reason: "+expected);}
    }
    static void rewrite(DB db,byte[] key,CompoundTag tag)throws IOException{
        db.put(key,LevelDBChunkSerializer.INSTANCE.writeBigEndian(tag),new WriteOptions().sync(true));
    }
    public static void main(String[] args)throws Exception{
        must(args.length==2,"stopped actual SETTLED database, new isolated mutation copy");
        var copy=Path.of(args[1]);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[0]),copy);
        var seed=new ChunkPos(0,0);
        try(DB db=new Iq80DBFactory().open(copy.toFile(),VerifyNativeEnvelopePhaseStorage.options())){
            var original=NativeEnvelopeDurableRecoveryProof.read(db,seed);
            must(original.members().size()==12,"unexpected actual member count");
            var p=new ChunkPos(1,1);var key=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z());
            byte[] baseline=db.get(key);var tag=CompoundTag.fromNetwork(VerifyNativeEnvelopePhaseStorage.nbt(baseline));
            var proof=original.members().get(p);
            var seasonal=tag.getIntArray("terra:seasonal_surface_v1");must(seasonal.length==256&&seasonal[1]==-1,"expected actual protected column");
            var changed=seasonal.clone();changed[1]=0;
            rewrite(db,key,tag.copy().putIntArray("terra:seasonal_surface_v1",changed));
            rejects(db,seed,"Native durable recovery member metadata differs");
            db.put(key,baseline,new WriteOptions().sync(true));
            var initial=proof.initial();String different=initial.metadata().equals("0".repeat(64))?"1".repeat(64):"0".repeat(64);
            var changedProof=new NativeEnvelopeDurableMemberProof(proof.groupIdentity(),p,new NativeEnvelopeDurableMemberProof.Snapshot(initial.terrain(),initial.ticks(),initial.frozenActor(),different),proof.settled());
            rewrite(db,key,tag.copy().putString(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY,changedProof.encode()));
            rejects(db,seed,"Native durable recovery phase commitment differs");
            db.put(key,baseline,new WriteOptions().sync(true));
            rewrite(db,key,tag.copy().remove(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY));
            rejects(db,seed,"Invalid native durable recovery receipt");
            db.put(key,baseline,new WriteOptions().sync(true));
            must(original.equals(NativeEnvelopeDurableRecoveryProof.read(db,seed)),"Restored durable member copy differs");
            System.out.printf("ACTUAL_DURABLE_MEMBER_METADATA_MUTATIONS_PASS members=%d seasonalRejected=true initialProofRejected=true missingProofRejected=true originalRestored=true%n",original.members().size());
        }
    }
}
