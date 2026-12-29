package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.util.LevelDBKeyUtil;

/** Test-only one-cell-equivalent scheduled tick corruption on a new stopped DB copy. */
public final class MutateNativeLiquidSealedTick {
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("stopped synthetic DB, new copy");
        var dst=Path.of(args[1]);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[0]),dst);
        try(DB db=new Iq80DBFactory().open(dst.toFile(),VerifyNativeEnvelopePhaseStorage.options())){
            var key=LevelDBKeyUtil.PENDING_TICKS.getKey(18,18);var metaKey=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(18,18);var metadata=db.get(metaKey);var m=VerifyNativeEnvelopePhaseStorage.nbt(metadata);
            must(m.containsKey(GenerationPublicationHold.EXTRA_DATA_KEY)&&GenerationEnvelopePhaseReceipt.decode(m.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)).phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED,"not held synthetic liquid SETTLED");
            NbtMap n;try(var in=new ByteArrayInputStream(db.get(key));var reader=NbtUtils.createReaderLE(in)){var value=reader.readTag();must(value instanceof NbtMap&&in.available()==0,"invalid queue");n=(NbtMap)value;}
            var old=n.getList("tickList",NbtType.COMPOUND);var rows=new ArrayList<>(old);int changed=-1;long previous=0;
            for(int i=0;i<rows.size();i++){var row=rows.get(i);if(row.getInt("x")==303&&row.getInt("y")==195&&row.getInt("z")==303&&row.getInt("pnxLayer")==0){previous=row.getLong("time");rows.set(i,row.toBuilder().putLong("time",Math.addExact(previous,1)).build());changed=i;break;}}
            must(changed>=0&&rows.size()==old.size(),"missing actual authored water queue row");for(int i=0;i<rows.size();i++)must((i==changed)!=rows.get(i).equals(old.get(i)),"changed more than one scheduled row");
            var updated=n.toBuilder().putList("tickList",NbtType.COMPOUND,rows).build();var bytes=new ByteArrayOutputStream();try(var writer=NbtUtils.createWriterLE(bytes)){writer.writeTag(updated);}
            db.put(key,bytes.toByteArray(),new WriteOptions().sync(true));must(Arrays.equals(metadata,db.get(metaKey)),"unexpected metadata mutation");
            System.out.printf("MUTATED_NATIVE_LIQUID_TICK x=303 y=195 z=303 old=%d new=%d rows=%d unchangedReceipt=true%n",previous,previous+1,rows.size());
        }
    }
}
