package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Actual normal v4 writes compared with bounded, complete, block-only private-copy recovery. */
public final class BlockOnlyRecoveryCopyTest {
    private static final String WORLD="bounded";
    private static final ChunkPos ANCHOR=new ChunkPos(-1,0), OTHER=new ChunkPos(0,-1);
    private static final PlacementKey KEY=new PlacementKey(WORLD,123,ANCHOR,"feature","test",-1,62,2,0,0);
    private static final List<BlockWrite> WRITES=List.of(new BlockWrite(-1,62,2,0,new byte[]{11,12}),new BlockWrite(0,63,-3,1,new byte[]{7}));
    private static final PlacementRecord RECORD=new PlacementRecord(KEY,WRITES);
    private static final int MAGIC=0x50584a31;
    static List<byte[]> parse(byte[] all) throws IOException {
        var list=new ArrayList<byte[]>();
        try(var in=new DataInputStream(new ByteArrayInputStream(all))){
            while(in.available()>0){require(in.readInt()==MAGIC,"test magic");int n=in.readInt();byte[] raw=in.readNBytes(n);
                var crc=new CRC32C();crc.update(raw);require((int)crc.getValue()==in.readInt(),"test crc");list.add(raw);}
        }
        return list;
    }
    static byte[] encode(byte[]... raws) throws IOException {
        var bytes=new ByteArrayOutputStream();var out=new DataOutputStream(bytes);
        for(byte[] b:raws){var crc=new CRC32C();crc.update(b);out.writeInt(MAGIC);out.writeInt(b.length);out.write(b);out.writeInt((int)crc.getValue());}
        out.close();return bytes.toByteArray();
    }
    static byte[] seq(byte[] raw,long seq){var out=raw.clone();ByteBuffer.wrap(out).putLong(2,seq);return out;}
    static void require(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    static void verify(PlacementJournal j,long sequence) throws IOException{
        require(j.stats().lastSequence()==sequence && j.isAnchorCompleted(WORLD,ANCHOR),"sequence/anchor");
        for(var target:List.of(ANCHOR,OTHER)){var rows=j.placementsFor(target);require(rows.equals(List.of(RECORD)),"duplicate or altered row");
            require(PlacementProjection.resolve(rows,target).equals(PlacementProjection.resolve(List.of(RECORD),target)),"projection semantics");}
    }
    static void refuse(Path wal,byte[] input,byte[] original,String reason) throws Exception{
        Files.write(wal,input);long base=JournalHeapBudget.reservedBytesForTest();
        try(var unexpected=PlacementJournal.openBlockOnlyCopyForTest(wal)){throw new AssertionError("accepted "+reason+" at "+unexpected.stats().lastSequence());}
        catch(IOException expected){require(expected.getMessage()!=null,"missing error");}
        require(Arrays.equals(input,Files.readAllBytes(wal)),"mutated "+reason);
        require(JournalHeapBudget.reservedBytesForTest()==base,"retained admission after "+reason);
        Files.write(wal,original);try(var j=new PlacementJournal(wal)){verify(j,3);}
    }
    static int skipString(ByteBuffer b){int n=b.getInt();int start=b.position();b.position(start+n);return start;}
    public static void main(String[] args) throws Exception{
        JournalCommittedDiskUsage.resetForTest();
        Path dir=Files.createTempDirectory("block-only-copy"), wal=dir.resolve("world.wal"), source=dir.resolve("source.wal");
        try(var j=new PlacementJournal(source)){j.appendAnchorStarted(WORLD,ANCHOR);j.appendPlacement(RECORD);j.appendAnchorCompleted(WORLD,ANCHOR);}
        byte[] all=Files.readAllBytes(source);var rows=parse(all);var a=rows.get(0);var p=rows.get(1);var c=rows.get(2);
        Files.write(wal,all);
        try(var j=PlacementJournal.openBlockOnlyCopyForTest(wal)){verify(j,3);require(Arrays.equals(all,Files.readAllBytes(wal)),"mutated clean WAL");}
        var duplicate=encode(a,p,seq(p,3),seq(c,4));Files.write(wal,duplicate);
        byte[] normalCheckpoint;
        try(var j=new PlacementJournal(wal)){verify(j,4);j.writeCheckpoint(dir.resolve("normal.snap"));normalCheckpoint=Files.readAllBytes(dir.resolve("normal.snap"));}
        try(var j=PlacementJournal.openBlockOnlyCopyForTest(wal)){verify(j,4);j.writeCheckpoint(dir.resolve("special.snap"));
            require(Arrays.equals(normalCheckpoint,Files.readAllBytes(dir.resolve("special.snap"))),"checkpoint/spool differs");j.compact();}
        try(var j=new PlacementJournal(wal)){require(j.placementsFor(OTHER).equals(List.of(RECORD))&&j.isAnchorCompleted(WORLD,ANCHOR),"compaction/reopen");}
        var cp=wal.resolveSibling("world.wal.checkpoint");byte[] cpBytes=Files.readAllBytes(cp);
        try(var bad=PlacementJournal.openBlockOnlyCopyForTest(wal)){throw new AssertionError("accepted checkpoint "+bad.stats().lastSequence());}catch(IOException expected){}
        require(Arrays.equals(cpBytes,Files.readAllBytes(cp)),"mutated checkpoint");Files.delete(cp);
        for(String suffix:List.of(".checkpoint",".compact")){
            Path marker=wal.resolveSibling("world.wal"+suffix);Files.createSymbolicLink(marker,Path.of("missing-metadata-marker"));
            try(var bad=PlacementJournal.openBlockOnlyCopyForTest(wal)){throw new AssertionError("accepted dangling "+suffix+" at "+bad.stats().lastSequence());}catch(IOException expected){}
            require(Files.isSymbolicLink(marker),"removed marker");Files.delete(marker);
        }
        var b=ByteBuffer.wrap(p);b.position(10);int worldPos=skipString(b);b.position(b.position()+16);int featurePos=skipString(b);skipString(b);
        int fields=b.position();b.position(fields+24);int countAt=b.position();b.getInt();int writeAt=b.position(),layer=writeAt+12,len=layer+1,state=len+4;
        for(String reason:List.of("ordinal","rotation","separator","utf8","layer","empty_state","huge_state","count0","countlimit","trailing","short","sequence","legacy","id_collision","more_than_256_targets")){
            byte[] bad=p.clone();var x=ByteBuffer.wrap(bad);switch(reason){
                case "ordinal"->x.putLong(fields+16,-1);case "rotation"->x.putInt(fields+12,4);case "separator"->bad[featurePos]=31;
                case "utf8"->bad[worldPos]=(byte)0xff;case "layer"->bad[layer]=2;case "empty_state"->x.putInt(len,0);case "huge_state"->x.putInt(len,65537);
                case "count0"->x.putInt(countAt,0);case "countlimit"->x.putInt(countAt,2000001);case "trailing"->bad=Arrays.copyOf(bad,bad.length+1);
                case "short"->bad=Arrays.copyOf(bad,bad.length-1);case "sequence"->x.putLong(2,18);case "legacy"->bad[0]=3;
                case "id_collision"->{bad[state]^=1;refuse(wal,encode(a,p,seq(bad,3),seq(c,4)),all,reason);continue;}
                case "more_than_256_targets"->{var tmp=new ByteArrayOutputStream();var o=new DataOutputStream(tmp);o.write(p,0,countAt);o.writeInt(257);
                    for(int i=0;i<257;i++){o.writeInt(i*16);o.writeInt(10);o.writeInt(0);o.writeByte(0);o.writeInt(1);o.writeByte(9);}
                    o.writeInt(0);o.writeInt(0);o.writeInt(0);o.close();bad=tmp.toByteArray();}
            }refuse(wal,encode(a,bad,c),all,reason);
        }
        byte[] corrupt=all.clone();corrupt[corrupt.length-1]^=1;refuse(wal,corrupt,all,"CRC");
        refuse(wal,Arrays.copyOf(all,all.length-1),all,"incomplete tail");
        var aux=dir.resolve("physics.wal");var withPhysics=new PlacementRecord(KEY,WRITES,List.of(),List.of(new PhysicsIntent(0,63,-3,true)));
        try(var j=new PlacementJournal(aux)){j.appendAnchorStarted(WORLD,ANCHOR);j.appendPlacement(withPhysics);j.appendAnchorCompleted(WORLD,ANCHOR);}
        refuse(wal,Files.readAllBytes(aux),all,"real physics intent");
        var be=new BlockEntityIntent(0,63,-3,"Chest",new byte[]{7,8});
        var spawn=new EntitySpawnIntent(new UUID(1,2),"minecraft:cat",0,63,-3,0,0,new byte[]{9});
        for(var additional:List.of(new PlacementRecord(KEY,WRITES,List.of(be),List.of(),List.of()),new PlacementRecord(KEY,WRITES,List.of(),List.of(),List.of(spawn)))){
            Path mixed=dir.resolve(additional.blockEntities().isEmpty()?"spawn.wal":"be.wal");
            try(var j=new PlacementJournal(mixed)){j.appendAnchorStarted(WORLD,ANCHOR);j.appendPlacement(additional);j.appendAnchorCompleted(WORLD,ANCHOR);}
            refuse(wal,Files.readAllBytes(mixed),all,"actual auxiliary "+mixed.getFileName());
            try(var j=new PlacementJournal(mixed)){require(j.placementsFor(OTHER).equals(List.of(additional)),"normal auxiliary record lost");}
        }
        try(var j=new PlacementJournal(wal)){j.appendChunkApplied(WORLD,OTHER,PlacementDigest.compute(List.of(RECORD),OTHER));}
        byte[] acked=Files.readAllBytes(wal);
        try(var j=PlacementJournal.openBlockOnlyCopyForTest(wal)){
            verify(j,4);require(j.isChunkApplied(WORLD,OTHER,PlacementDigest.compute(List.of(RECORD),OTHER)),"valid target receipt lost");
        }
        require(Arrays.equals(acked,Files.readAllBytes(wal)),"changed receipt");
        require(Arrays.equals(all,Files.readAllBytes(source)),"changed source");System.out.println("BlockOnlyRecoveryCopyTest: PASS validated v4 blocks, duplicate, ordinary checkpoint parity, compacted reopen and corrupt/unsupported controls");
    }
}
