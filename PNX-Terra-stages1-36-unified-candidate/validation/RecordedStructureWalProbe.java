package org.powernukkitx.terra;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPOutputStream;
import java.io.*;

/** Real compiled script on a synthetic plane -> canonical single-layer PNX state writes ->
 * original WAL -> close/reopen -> full record + sample target projections. Deliberately
 * NOT the live feature distributor, native placement guard, per-target LevelDB or Bedrock. */
public final class RecordedStructureWalProbe {
    static String signature(Collection<BlockWrite> writes) throws Exception {
        var digest=java.security.MessageDigest.getInstance("SHA-256");var temp=java.nio.ByteBuffer.allocate(20);
        for(var w:writes.stream().sorted(Comparator.comparingInt(BlockWrite::x).thenComparingInt(BlockWrite::y).thenComparingInt(BlockWrite::z).thenComparingInt(BlockWrite::layer)).toList()){
            byte[] raw=w.canonicalState();temp.clear();temp.putInt(w.x()).putInt(w.y()).putInt(w.z()).putInt(w.layer()).putInt(raw.length);digest.update(temp.array());digest.update(raw);
        }
        return HexFormat.of().formatHex(digest.digest());
    }
    @FunctionalInterface public interface JournalOpener { PlacementJournal open(Path file) throws IOException; }
    static void coldRead(Path out) throws Exception { coldRead(out, PlacementJournal::new); }
    public static void coldRead(Path out, JournalOpener opener) throws Exception {
        Properties p=new Properties();try(var stream=Files.newInputStream(out.resolve("expected.properties"))){p.load(stream);}
        var anchor=new ChunkPos(0,0);String name="private-geometry-diagnostic";long begin=System.nanoTime();int samples=0;boolean full=false;
        try(var j=opener.open(out.resolve("segmented-record.wal"))){
            if(!j.isAnchorCompleted(name,anchor))throw new AssertionError("incomplete anchor");
            for(String key:p.stringPropertyNames().stream().filter(k->k.startsWith("target.")).sorted().toList()){
                String[] xz=key.substring(7).split(",");var t=new ChunkPos(Integer.parseInt(xz[0]),Integer.parseInt(xz[1]));var rows=j.placementsFor(t);
                if(rows.size()!=1)throw new AssertionError("missing indexed placement "+t);var row=rows.getFirst();
                if(!full) {
                    if(!row.key().structureId().equals(p.getProperty("id"))||!row.key().anchor().equals(anchor)||!row.key().worldKey().equals(name)
                        ||row.writes().size()!=Integer.parseInt(p.getProperty("finalCells"))||row.targetChunks().size()!=Integer.parseInt(p.getProperty("targets"))
                        ||!signature(row.writes()).equals(p.getProperty("full")))throw new AssertionError("full record mismatch");
                    full=true;
                }
                var winners=PlacementProjection.resolve(rows,t).values().stream().map(PlacementProjection.Winner::write).toList();
                if(winners.isEmpty()||!signature(winners).equals(p.getProperty(key)))throw new AssertionError("decoded projection differs at "+t);
                samples++;
            }
        }
        if(!full||samples<1)throw new AssertionError("empty verification");
        System.out.printf("COLD RECORDED WAL PASS id=%s fullFinalCellStateHash=%s finalCells=%s nonAir=%s targetChunks=%s sampledProjections=%d elapsedMillis=%d%n",p.getProperty("id"),p.getProperty("full"),p.getProperty("finalCells"),p.getProperty("nonAir"),p.getProperty("targets"),samples,(System.nanoTime()-begin)/1000000);
    }
    public static void main(String[] args) throws Exception {
        if(args.length==2 && args[0].equals("--cold-read")){coldRead(Path.of(args[1]));return;}
        if(args.length!=4 && !(args.length==5 && args[4].equals("--writer-only"))) throw new IllegalArgumentException("structure treeSHA256 seed NEW-output [--writer-only]");
        String id=args[0],tree=args[1];long seed=Long.parseLong(args[2]);Path out=Path.of(args[3]);Files.createDirectory(out);
        if(!id.matches("fantasy_[a-z0-9_]+")||!tree.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("bad identity");
        String label=(String)Class.forName("org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog").getField("PACK_SOURCE").get(null);
        if(!label.equals("archive-sha256:"+tree))throw new IllegalStateException("pack/catalog mismatch");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var registry=platform.getConfigRegistry().entries();
        if(registry.size()!=1)throw new IllegalStateException("wrong pack count");
        var pack=registry.iterator().next();int reach=platform.dependencyReach(pack);
        if(reach!=256)throw new IllegalStateException("uncertified candidate unexpectedly narrowed");
        var handle=platform.getWorldHandle();var rec=new ExactGeometryProbe.Recorder(pack,pack.getGeneratorProvider().newInstance(pack),handle.air(),handle.createBlockState("minecraft:stone"),seed);
        var world=(WritableWorld)Proxy.newProxyInstance(RecordedStructureWalProbe.class.getClassLoader(),new Class<?>[]{WritableWorld.class},rec);
        if(!pack.getRegistry(Structure.class).getByID(id).orElseThrow().generate(Vector3Int.of(0,96,0),world,new Random(seed),Rotation.NONE)||!rec.failure.isEmpty()||rec.writes.isEmpty())throw new AssertionError("script execution failure: "+id+" "+rec.failure);
        var points=new ArrayList<>(rec.writes.entrySet());points.sort(Map.Entry.comparingByKey(Comparator.comparingInt(ExactGeometryProbe.Pos::x).thenComparingInt(ExactGeometryProbe.Pos::y).thenComparingInt(ExactGeometryProbe.Pos::z)));
        var nativeEncodings=new HashMap<org.powernukkitx.block.BlockState,byte[]>();var names=new TreeSet<String>();
        var writes=new ArrayList<BlockWrite>();int materialized=0;
        try(var raw=Files.newOutputStream(out.resolve("private-cells.tsv.gz"),StandardOpenOption.CREATE_NEW);var g=new GZIPOutputStream(raw);var w=new BufferedWriter(new OutputStreamWriter(g,java.nio.charset.StandardCharsets.UTF_8))) {
            w.write("x\ty\tz\tnative_state\n");
            for(var entry:points) {
                var pos=entry.getKey();var state=(org.powernukkitx.block.BlockState)entry.getValue().getHandle();
                byte[] encoded=nativeEncodings.get(state);if(encoded==null){encoded=PnxBlockStateCodec.encode(state);nativeEncodings.put(state,encoded);}
                writes.add(new BlockWrite(pos.x(),pos.y(),pos.z(),0,encoded));names.add(state.getIdentifier());
                if(!entry.getValue().isAir())materialized++;
                w.write(pos.x()+"\t"+pos.y()+"\t"+pos.z()+"\t"+entry.getValue().getAsString(true)+"\n");
            }
        }
        var anchor=new ChunkPos(0,0);String name="private-geometry-diagnostic";var record=new PlacementRecord(new PlacementKey(name,seed,anchor,"private_recording",id,0,96,0,0,0),writes);
        record.verifyDependencyReach(reach);boolean rejects80=false;try{record.verifyDependencyReach(80);}catch(IllegalStateException ex){if(!ex.getMessage().startsWith("Placement exceeds dependency proof reach=80 position="))throw ex;rejects80=true;}
        var targets=new ArrayList<>(record.targetChunks());Collections.sort(targets);var sample=new TreeSet<ChunkPos>();
        for(int p: new int[]{0,targets.size()/4,targets.size()/2,3*targets.size()/4,targets.size()-1})sample.add(targets.get(p));
        var expected=new Properties();expected.setProperty("id",id);expected.setProperty("full",signature(writes));expected.setProperty("finalCells",""+writes.size());expected.setProperty("nonAir",""+materialized);expected.setProperty("targets",""+targets.size());
        for(var t:sample)expected.setProperty("target."+t.x()+","+t.z(),signature(writes.stream().filter(w->w.chunk().equals(t)).toList()));
        try(var stream=Files.newOutputStream(out.resolve("expected.properties"),StandardOpenOption.CREATE_NEW)){expected.store(stream,"Expected in-memory physical recorded states before opening any journal");}
        Path wal=out.resolve("segmented-record.wal");long started=System.nanoTime();
        try(var j=new PlacementJournal(wal)){ j.appendAnchorStarted(name,anchor);j.appendPlacement(record);j.appendAnchorCompleted(name,anchor); }
        long stored=System.nanoTime(), cells=0;
        if(args.length==5){System.out.printf("RECORDED WAL STORED id=%s writes=%d nonAir=%d finalCells=%d states=%d targetChunks=%d rejects80=%s walBytes=%d storeMillis=%d%n",id,rec.attempts,materialized,writes.size(),nativeEncodings.size(),targets.size(),rejects80,Files.size(wal),(stored-started)/1000000);return;}
        try(var j=new PlacementJournal(wal)) {
            if(!j.isAnchorCompleted(name,anchor))throw new AssertionError("completed anchor missing");
            var all=j.placementsFor(targets.getFirst());
            if(!all.equals(List.of(record))||!all.getFirst().targetChunks().equals(record.targetChunks()))throw new AssertionError("full record, including air or boundary, differs");
            for(var t:sample){
                var rows=j.placementsFor(t);
                if(!rows.equals(List.of(record)))throw new AssertionError("target index mismatch "+t);
                var actual=PlacementProjection.resolve(rows,t);var expectedProjection=PlacementProjection.resolve(List.of(record),t);
                if(!actual.equals(expectedProjection)||actual.isEmpty())throw new AssertionError("projection "+t);
                cells+=actual.size();
            }
        }
        System.out.printf(Locale.ROOT,"RECORDED WAL PASS id=%s seed=%d reach=%d rejects80=%s scriptWrites=%d finalCells=%d nonAir=%d materialStates=%d identifiers=%d indexedTargetChunks=%d sampledClosedProjections=%d sampledCells=%d walBytes=%d storeMillis=%d reopenVerifyMillis=%d%n",
                id,seed,reach,rejects80,rec.attempts,writes.size(),materialized,nativeEncodings.size(),names.size(),targets.size(),sample.size(),cells,Files.size(wal),(stored-started)/1000000,(System.nanoTime()-stored)/1000000);
    }
}
