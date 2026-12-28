package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Read-only inventory of all primary roots that touch the protected envelope. */
public final class ScanSpawnContributors {
    private static final Map<String,long[]> totals = new TreeMap<>();
    private static void inspect(JournalEvent event) {
        if (!(event instanceof JournalEvent.PlacementCommitted committed)) return;
        var record = committed.record();
        if (record.key().structureId().equals("fantasy_spawn_village")) return;
        long count = 0;
        int reach = 0;
        for (var write : record.writes()) {
            reach = Math.max(reach, Math.max(Math.abs(write.x()-record.key().originX()),
                    Math.abs(write.z()-record.key().originZ())));
            if (write.x() >= -47 && write.x() <= 47 && write.z() >= -47 && write.z() <= 47
                    && write.y() >= 58 && write.y() <= 319) count++;
        }
        if (count == 0) return;
        String key = record.key().featureId() + "\t" + record.key().structureId();
        long[] total = totals.computeIfAbsent(key, unused -> new long[5]);
        total[0]++;
        total[1] += count;
        total[2] = Math.max(total[2], reach);
        total[3] = Math.max(total[3], Math.abs(record.key().originX()));
        total[4] = Math.max(total[4], Math.abs(record.key().originZ()));
    }
    public static void main(String[] args) throws Exception {
        Path wal=Path.of(args[0]), cp=Path.of(args[0]+".checkpoint");
        long watermark=Files.exists(cp)?JournalCheckpoint.readEach(cp,ScanSpawnContributors::inspect):0;
        Method decode=PlacementJournal.class.getDeclaredMethod("decode",byte[].class);
        decode.setAccessible(true);
        long frames=0, previous=0, next=watermark+1;
        try(var input=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))) {
            long consumed=0,size=Files.size(wal);
            while(consumed<size) {
                if(input.readInt()!=0x50584a31)throw new IOException("WAL magic");
                int length=input.readInt();
                if(length<10||length>64*1024*1024)throw new IOException("Frame length");
                byte[] payload=input.readNBytes(length);
                if(payload.length!=length)throw new EOFException("Payload");
                CRC32C crc=new CRC32C();crc.update(payload);
                if((int)crc.getValue()!=input.readInt())throw new IOException("CRC32C");
                long sequence=ByteBuffer.wrap(payload,2,8).getLong();
                if(sequence<=previous)throw new IOException("Unordered sequence");
                if(sequence>watermark) {
                    if(sequence!=next++)throw new IOException("Noncontiguous sequence");
                    inspect((JournalEvent)decode.invoke(null,(Object)payload));
                }
                previous=sequence;consumed+=length+12L;frames++;
            }
            if(consumed!=size)throw new IOException("Trailing bytes");
        }
        System.out.println("feature\tstructure\troots\twritesInside\tobservedChebyshevReach_NOT_PROOF\tmaxAbsOriginX\tmaxAbsOriginZ");
        for(var entry:totals.entrySet()) {
            System.out.print(entry.getKey());
            for(long value:entry.getValue())System.out.print("\t"+value);
            System.out.println();
        }
        System.out.println("VALIDATED\tcheckpoint="+watermark+"\twalFrames="+frames);
    }
}
