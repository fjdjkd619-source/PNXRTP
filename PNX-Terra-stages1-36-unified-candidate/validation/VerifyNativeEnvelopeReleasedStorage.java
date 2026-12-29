package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;

/** Independent stopped native DB proof of metadata-only whole-envelope
 * release. Every known physical key byte-identical, only exact hold removed;
 * SETTLED identity and all other metadata must persist. */
public final class VerifyNativeEnvelopeReleasedStorage {
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    public static void main(String[] args)throws Exception{
        if(args.length!=4&&(args.length!=5||!args[4].equals("--already-released")))throw new IllegalArgumentException("held SETTLED db, released db, new copy directory, receipt TSV [--already-released]");
        boolean alreadyReleased=args.length==5;
        var out=Path.of(args[2]);Files.createDirectory(out);var aPath=out.resolve("held");var bPath=out.resolve("released");
        VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[0]),aPath);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[1]),bPath);
        var receipt=InitialPhysicsNativeFrontierReceipt.decode(Files.readAllLines(Path.of(args[3])).getFirst());
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        must(hold.owners().size()==12&&hold.effectOwners().size()==4,"wrong fixture envelope");
        int checked=0,present=0;String phaseValue=null;
        try(DB a=new Iq80DBFactory().open(aPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());
            DB b=new Iq80DBFactory().open(bPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());
            var as=a.getSnapshot();var bs=b.getSnapshot()){
            var ar=new ReadOptions().verifyChecksums(true).snapshot(as);var br=new ReadOptions().verifyChecksums(true).snapshot(bs);
            for(var p:hold.owners()){
                int x=p.x(),z=p.z();var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z);
                var old=VerifyNativeEnvelopePhaseStorage.nbt(a.get(meta,ar));var now=VerifyNativeEnvelopePhaseStorage.nbt(b.get(meta,br));
                var phase=old.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY);
                var settled=GenerationEnvelopePhaseReceipt.decode(phase);
                if(phaseValue==null)phaseValue=phase;
                must(phase.equals(phaseValue)&&settled.matches(hold)&&settled.phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED
                    &&now.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(phase)
                    &&(alreadyReleased?!old.containsKey(GenerationPublicationHold.EXTRA_DATA_KEY):old.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode()))
                    &&!now.containsKey(GenerationPublicationHold.EXTRA_DATA_KEY)
                    &&old.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                    &&now.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode()),"wrong raw release metadata "+p);
                var remove=old.toBuilder();remove.remove(GenerationPublicationHold.EXTRA_DATA_KEY);
                must(remove.build().equals(now),"unrelated release metadata changed "+p);
                var keys=new ArrayList<byte[]>();
                for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.PNX_EXTRA_DATA&&type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(x,z));
                for(int sy=-4;sy<=19;sy++)keys.add(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy));
                keys.add(LevelDBActorStorage.getDigestKey(x,z,DimensionEnum.OVERWORLD.getDimensionData()));
                for(var key:keys){
                    byte[] before=a.get(key,ar),after=b.get(key,br);must(Arrays.equals(before,after),"nonmetadata native release key changed "+p+" "+HexFormat.of().formatHex(key));
                    checked++;if(before!=null)present++;
                }
            }
        }
        must(checked==588,"wrong full known-key count");
        System.out.printf("RAW_NATIVE_ENVELOPE_RELEASE_PASS %s released12 unchangedKnownKeys=%d present=%d %s effects=%s%n",alreadyReleased?"released12":"held12",checked,present,alreadyReleased?"metadataUnchanged":"onlyHoldRemoved",GenerationEnvelopePhaseReceipt.decode(phaseValue).effectsSha256());
    }
}
