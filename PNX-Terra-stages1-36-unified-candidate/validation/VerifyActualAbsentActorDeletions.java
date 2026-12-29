package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.Pattern;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.DimensionEnum;

/** Independent stopped-copy native absence verifier. Never edits the source
 * world. Even a synthetic actor record or a digest-only reference must fail. */
public final class VerifyActualAbsentActorDeletions {
    record Counts(int rows,long references){}
    static void must(boolean pass,String message)throws IOException{if(!pass)throw new IOException(message);}
    static Counts verify(DB db,Set<Long> keys)throws IOException{
        int rows=0;long references=0;
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(long key:keys)must(db.get(LevelDBActorStorage.getActorKey(key),opt)==null,"raw actor exists "+key);
            byte[] prefix="digp".getBytes(StandardCharsets.US_ASCII);
            try(var it=db.iterator(opt)){
                it.seek(prefix);
                while(it.hasNext()){
                    var pair=it.next();
                    byte[] k=pair.getKey();
                    if(k.length<4||!Arrays.equals(prefix,Arrays.copyOf(k,4)))break;
                    rows++;var raw=ByteBuffer.wrap(pair.getValue());
                    must(raw.remaining()%8==0,"malformed actor digest");
                    while(raw.hasRemaining()){
                        references++;must(!keys.contains(raw.getLong()),"raw digest references queued actor");
                    }
                    must(rows<=65536&&references<=1000000,"digest budget");
                }
            }
        }
        return new Counts(rows,references);
    }
    static void rejects(DB db,Set<Long> keys,String message)throws IOException{
        try{verify(db,keys);throw new AssertionError("mutation passed "+message);}
        catch(IOException expected){must(expected.getMessage().contains(message),"unexpected mutation refusal: "+expected);}
    }
    public static void main(String[] args)throws Exception{
        must(args.length==3,"source DB, disposable copy, actual native deletion log");
        var source=Path.of(args[0]);var copy=Path.of(args[1]);
        var keys=new TreeSet<Long>();var pattern=Pattern.compile("ACTUAL_MIXED_ACTOR_DELETION_QUEUED key=(-?\\d+)");
        for(String row:Files.readAllLines(Path.of(args[2]))){
            var matcher=pattern.matcher(row);if(matcher.find())keys.add(Long.parseLong(matcher.group(1)));
        }
        must(!keys.isEmpty()&&keys.size()<=4096,"empty/unbounded actual deletion evidence");
        VerifyNativeEnvelopePhaseStorage.copy(source,copy);
        try(DB db=new Iq80DBFactory().open(copy.toFile(),VerifyNativeEnvelopePhaseStorage.options())){
            var original=verify(db,keys);long key=keys.first();
            byte[] actorKey=LevelDBActorStorage.getActorKey(key);
            db.put(actorKey,new byte[]{1},new WriteOptions().sync(true));
            rejects(db,keys,"raw actor exists");
            db.delete(actorKey,new WriteOptions().sync(true));
            var digest=LevelDBActorStorage.getDigestKey(30000000,30000000,DimensionEnum.OVERWORLD.getDimensionData());
            must(db.get(digest)==null,"negative digest coordinate already occupied");
            db.put(digest,ByteBuffer.allocate(8).putLong(key).array(),new WriteOptions().sync(true));
            rejects(db,keys,"raw digest references");
            db.delete(digest,new WriteOptions().sync(true));
            must(verify(db,keys).equals(original),"restored copy differs");
            System.out.printf("ACTUAL_STOPPED_ABSENT_ACTOR_PROOF_PASS keys=%d digestRows=%d references=%d actorMutationRejected=true digestMutationRejected=true%n",keys.size(),original.rows(),original.references());
        }
    }
}
