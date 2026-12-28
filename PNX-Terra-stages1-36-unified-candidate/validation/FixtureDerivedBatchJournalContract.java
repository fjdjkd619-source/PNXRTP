package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.CRC32C;

/** Exercises real PlacementJournal APIs through only the fixture overlay. */
public final class FixtureDerivedBatchJournalContract {
    private static void require(boolean ok,String message)throws IOException{if(!ok)throw new IOException(message);}
    private static byte[] prefix(Path p,int limit)throws IOException{var bytes=new ByteArrayOutputStream();try(var in=new DataInputStream(Files.newInputStream(p));var out=new DataOutputStream(bytes)){for(int i=0;i<limit;i++){int magic=in.readInt(),n=in.readInt();require(magic==0x50584A31&&n>=10&&n<=64*1024*1024,"frame");byte[] b=in.readNBytes(n);require(b.length==n,"short frame");int checksum=in.readInt();var crc=new CRC32C();crc.update(b);require((int)crc.getValue()==checksum,"CRC");out.writeInt(magic);out.writeInt(n);out.write(b);out.writeInt(checksum);}}return bytes.toByteArray();}
    private static void comparePrefix(Path wal,byte[] expected)throws IOException{try(var in=Files.newInputStream(wal)){require(Arrays.equals(in.readNBytes(expected.length),expected),"native WAL prefix differs");}}
    private static byte[] digest(Path p)throws Exception{try(var in=Files.newInputStream(p)){return MessageDigest.getInstance("SHA-256").digest(in.readAllBytes());}}
    public static void main(String[] args)throws Exception{
        Path source=Path.of(args[0]).toRealPath(),root=Path.of(args[1]).toAbsolutePath();Files.createDirectory(root);Path wal=root.resolve("plugins/PNX-Terra/journal/test.wal");
        boolean denied=false;try(var journal=new PlacementJournal(wal)){throw new AssertionError("unmarked fixture was admitted: "+journal.lastSequence());}catch(IOException e){denied=e.getMessage().contains("fixture marker");}
        require(denied&&!Files.exists(root.resolve("plugins")),"unmarked backend must fail before touching files");
        Files.writeString(root.resolve(".pnxterra-derived-batch-fixture"),"pnxterra-derived-batch-v1\n"+root.toRealPath()+"\n",StandardOpenOption.CREATE_NEW);
        byte[] sourcePrefix=prefix(source,64);String world="world|20261228|dimension=0";
        var spawnKey=new PlacementKey(world,7,new ChunkPos(625,625),"fixture","origen:bee_nest",10000,64,10000,0,0);
        var spawn=new EntitySpawnIntent(EntitySpawnIntent.deterministicUuid(spawnKey.stableId(),0),"minecraft:bee",10000.5,65,10000.5,90,0,new byte[]{1,2,3});
        var actor=new PlacementRecord(spawnKey,List.of(),List.of(),List.of(),List.of(spawn));
        var other=new EntitySpawnIntent(spawn.stableUuid(),"minecraft:bee",10016.5,65,10000.5,90,0,new byte[]{9});
        var collision=new PlacementRecord(new PlacementKey(world,7,new ChunkPos(626,625),"fixture2","origen:bee_nest",10016,64,10000,0,0),List.of(),List.of(),List.of(),List.of(other));
        String projected;long finalSeq;
        try(var j=new PlacementJournal(wal);var in=new DataInputStream(new ByteArrayInputStream(sourcePrefix))){
            for(int i=1;i<=64;i++){in.readInt();int n=in.readInt();var ev=PlacementJournal.decode(in.readNBytes(n));in.readInt();long actual=switch(ev){
                case JournalEvent.PlacementCommitted c -> j.appendPlacement(c.record());
                case JournalEvent.AnchorStarted c -> j.appendAnchorStarted(c.worldKey(),c.anchor());
                case JournalEvent.AnchorCompleted c -> j.appendAnchorCompleted(c.worldKey(),c.anchor());
                case JournalEvent.ChunkApplied c -> j.appendChunkApplied(c.worldKey(),c.target(),c.digest());
            };require(actual==i,"source prefix sequence");}
            comparePrefix(wal,sourcePrefix);require(j.lastSequence()==64,"prefix count");
            j.appendAnchorStarted(world,spawnKey.anchor());long n=j.appendPlacement(actor);require(j.appendPlacement(actor)==n&&j.lastSequence()==n,"same-key retry not idempotent");
            long sz=Files.size(wal);boolean rejected=false;try{j.appendPlacement(collision);}catch(IOException expected){rejected=true;}require(rejected&&Files.size(wal)==sz&&j.lastSequence()==n,"UUID collision changed authoritative WAL");
            j.appendAnchorCompleted(world,spawnKey.anchor());projected=j.placementDigestFor(spawn.chunk());j.appendChunkApplied(world,spawn.chunk(),projected);finalSeq=j.lastSequence();
            require(j.placementsFor(spawn.chunk()).get(0).entitySpawns().get(0).equals(spawn),"actor projection");
        }
        byte[] hash=digest(wal);try(var j=new PlacementJournal(wal)){
            require(j.lastSequence()==finalSeq&&j.isChunkApplied(world,spawn.chunk(),projected)&&j.isAnchorCompleted(world,spawnKey.anchor()),"recovery metadata");
            require(j.placementsFor(spawn.chunk()).get(0).entitySpawns().get(0).equals(spawn),"recovered actor");
            require(j.placementDigestFor(spawn.chunk()).equals(projected),"recovered projection");
        }
        require(Arrays.equals(hash,digest(wal)),"recovery mutated WAL");comparePrefix(wal,sourcePrefix);
        for(String boundary:List.of("before","after")){
            Path fault=wal.resolveSibling(boundary+".wal");
            try(var j=new PlacementJournal(fault)){
                j.appendAnchorStarted(world,spawnKey.anchor());long sz=Files.size(fault);
                boolean rejected=false;System.setProperty("pnxterra.testOnly.fixtureBatchFailure",boundary);
                try{j.appendPlacement(actor);}catch(IOException expected){rejected=expected.getMessage().contains("injected fixture failure");}
                finally{System.clearProperty("pnxterra.testOnly.fixtureBatchFailure");}
                require(rejected&&j.requiresMaintenance()&&Files.size(fault)>sz,"post-WAL failure was not latched");
                boolean refused=false;try{j.appendPlacement(actor);}catch(IOException|IllegalStateException expected){refused=true;}require(refused,"poisoned journal allowed new work");
            }
            byte[] prior=digest(fault);try(var j=new PlacementJournal(fault)){
                require(j.lastSequence()==2&&j.placementsFor(spawn.chunk()).get(0).entitySpawns().get(0).equals(spawn),"authoritative WAL recovery after injected "+boundary);
            }
            require(Arrays.equals(prior,digest(fault)),"recovery mutated fault WAL");
            System.out.println("FIXTURE_POST_WAL_FAILURE_RECOVERY_PASS boundary="+boundary);
        }
        System.out.println("FIXTURE_BATCH_JOURNAL_CONTRACT_PASS prefix64 byte-identical, ownership/retry/ACK and cold replay exact, unmarked path untouched");
    }
}
