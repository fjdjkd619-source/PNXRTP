package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.physics.NativeEnvelopeDurableRecoveryProof;

/** Independent stopped native held→released proof: only release metadata
 * keys are allowed to change, actor/terrain/ticks all remain byte exact. */
public final class VerifyActualDurableReleaseStorage {
    static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    public static void main(String[] args)throws Exception{
        must(args.length==3,"stopped held DB, stopped released DB, new copy directory");
        var root=Path.of(args[2]);Files.createDirectory(root);var heldPath=root.resolve("held");var releasedPath=root.resolve("released");
        VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[0]),heldPath);
        VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[1]),releasedPath);
        int checks=0,metadata=0,tiles=0;
        try(DB a=new Iq80DBFactory().open(heldPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());
            DB b=new Iq80DBFactory().open(releasedPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());
            var as=a.getSnapshot();var bs=b.getSnapshot()){
            var old=new ReadOptions().verifyChecksums(true).snapshot(as);var now=new ReadOptions().verifyChecksums(true).snapshot(bs);
            var proof=NativeEnvelopeDurableRecoveryProof.read(a,new ChunkPos(0,0));must(proof.members().size()==12,"wrong release group");
            for(var p:proof.members().keySet()){
                int x=p.x(),z=p.z();var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z);
                var held=VerifyNativeEnvelopePhaseStorage.nbt(a.get(meta,old));var released=VerifyNativeEnvelopePhaseStorage.nbt(b.get(meta,now));
                var expected=held.toBuilder();expected.remove(GenerationPublicationHold.EXTRA_DATA_KEY);
                must(held.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(proof.hold().encode())
                        &&!released.containsKey(GenerationPublicationHold.EXTRA_DATA_KEY)&&expected.build().equals(released),"raw release metadata differs "+p);
                metadata++;
                var keys=new ArrayList<byte[]>();
                for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.PNX_EXTRA_DATA&&type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(x,z));
                for(int sy=-4;sy<=19;sy++)keys.add(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy));
                keys.add(LevelDBActorStorage.getDigestKey(x,z,DimensionEnum.OVERWORLD.getDimensionData()));
                for(var key:keys){
                    must(Arrays.equals(a.get(key,old),b.get(key,now)),"unexpected raw write during release at "+p+" "+HexFormat.of().formatHex(key));checks++;
                }
                if(a.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(x,z),old)!=null)tiles++;
            }
        }
        must(checks==588&&metadata==12&&tiles==1,"wrong raw release scope");
        System.out.printf("ACTUAL_DURABLE_RAW_RELEASE_PASS held12 released12 unchangedPhysicalKeys=%d metadataOnly=%d frozenExteriorTiles=%d%n",checks,metadata,tiles);
    }
}
