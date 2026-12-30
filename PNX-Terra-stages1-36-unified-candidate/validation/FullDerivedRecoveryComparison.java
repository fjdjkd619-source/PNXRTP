package org.powernukkitx.terra.crosschunk.journal;

import java.nio.file.*;
import java.util.*;
import java.security.*;
import java.io.*;

/** Measured isolated replay against independently parsed, stopped, WAL-only input. */
public final class FullDerivedRecoveryComparison {
    static String sha(Path p)throws Exception{
        var m=MessageDigest.getInstance("SHA-256");
        try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];int n;while((n=in.read(b))>=0)m.update(b,0,n);}
        return HexFormat.of().formatHex(m.digest());
    }
    static void check(boolean yes,String message){if(!yes)throw new AssertionError(message);}
    public static void main(String[] args)throws Exception{
        if(args.length!=10)throw new IllegalArgumentException("stopped WAL NEW directory sha bytes frames placements started completed applied mode=default/grouped/public");
        Path source=Path.of(args[0]).toRealPath();
        String expected=args[2],mode=args[9];
        long bytes=Long.parseLong(args[3]),frames=Long.parseLong(args[4]),placements=Long.parseLong(args[5]),
            started=Long.parseLong(args[6]),completed=Long.parseLong(args[7]),applied=Long.parseLong(args[8]);
        check(Set.of("default","grouped","public").contains(mode),"unknown mode");
        check(Files.isRegularFile(source,LinkOption.NOFOLLOW_LINKS)&&Files.size(source)==bytes&&sha(source).equals(expected),"input mismatch");
        check(!Files.exists(source.resolveSibling(source.getFileName()+".checkpoint"))&&!Files.exists(source.resolveSibling(source.getFileName()+".compact")),"WAL-only experiment forbids sidecars");
        Path dir=Files.createDirectory(Path.of(args[1])).toRealPath(),wal=dir.resolve("fixture.pnxterra.wal");
        Files.copy(source,wal);
        long begin=System.nanoTime();
        try(var j=mode.equals("public")?new PlacementJournal(wal):new PlacementJournal(wal,mode.equals("grouped"))){
            long openMs=(System.nanoTime()-begin)/1000000;var stats=j.stats();
            check(stats.walBytes()==bytes&&stats.eventCount()==frames&&stats.lastSequence()==frames&&stats.placementCount()==placements
                &&stats.startedAnchorCount()==started&&stats.completedAnchorCount()==completed&&stats.appliedChunkCount()==applied&&stats.recoveredTailBytes()==0,
                "unexpected independent counters: "+stats);
            Path ready=dir.resolve("fixture.pnxterra.wal.indexes/.ready");
            boolean grouped=Files.isDirectory(ready,LinkOption.NOFOLLOW_LINKS);
            if(!mode.equals("public"))check(grouped==mode.equals("grouped"),"wrong publication mode");
            System.out.printf("FULL_REPLAY_PASS mode=%s grouped=%s frames=%d placements=%d started=%d completed=%d applied=%d open_ms=%d raw_replay_ms=%d%n",
                mode,grouped,frames,placements,started,completed,applied,openMs,stats.recoveryDurationNanos()/1000000);
        }
        check(Files.size(source)==bytes&&sha(source).equals(expected)&&Files.size(wal)==bytes&&sha(wal).equals(expected),"authoritative WAL changed");
        System.out.println("FULL_REPLAY_WAL_UNCHANGED "+expected);
    }
}
