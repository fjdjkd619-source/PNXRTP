package org.powernukkitx.terra;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
/** Fixture-only: actual compiled private shape -> portable canonical stream -> separate normal
 * PlacementJournal writer/reopen. No optimistic heap check, no altered guard, no production world.
 * Caller must first verify the input tree independently; the capture does not use a private catalog
 * and is never a proof that a live root/whole seed range is admitted. */
public final class LargeNaturalWalWitness {
    static final String WORLD="private-geometry-diagnostic", FEATURE="private_recording";
    record Dig(MessageDigest md,ByteBuffer buf) {
        Dig() throws Exception{this(MessageDigest.getInstance("SHA-256"),ByteBuffer.allocate(20));}
        void add(int x,int y,int z,byte[] state){buf.clear();buf.putInt(x).putInt(y).putInt(z).putInt(0).putInt(state.length);md.update(buf.array());md.update(state);}
        String hex(){return HexFormat.of().formatHex(md.digest());}
    }
    static void capture(String id,long seed,Path dir)throws Exception {
        Files.createDirectory(dir);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();
        if(packs.size()!=1)throw new IllegalArgumentException("single fixture pack required");var pack=packs.iterator().next();
        if(platform.dependencyReach(pack)!=256)throw new AssertionError("this source must not narrow reach");
        var bh=platform.getWorldHandle();var rec=new ExactGeometryProbe.Recorder(pack,pack.getGeneratorProvider().newInstance(pack),bh.air(),bh.createBlockState("minecraft:stone"),seed);
        var world=(WritableWorld)Proxy.newProxyInstance(LargeNaturalWalWitness.class.getClassLoader(),new Class[]{WritableWorld.class},rec);
        boolean ok=pack.getRegistry(Structure.class).getByID(id).orElseThrow().generate(Vector3Int.of(0,96,0),world,new Random(seed),Rotation.NONE);
        if(!ok||!rec.failure.isEmpty()||rec.writes.isEmpty())throw new AssertionError("source did not produce bounded recorded geometry: "+rec.failure);
        var keys=new ArrayList<>(rec.writes.keySet());keys.sort(Comparator.comparingInt(ExactGeometryProbe.Pos::x).thenComparingInt(ExactGeometryProbe.Pos::y).thenComparingInt(ExactGeometryProbe.Pos::z));
        var dig=new Dig();var byChunk=new TreeMap<ChunkPos,Dig>();var encoded=new HashMap<org.powernukkitx.block.BlockState,byte[]>();int nonair=0;
        var stateCounts=new TreeMap<String,Integer>();int leafXmin=10000,leafXmax=-10000,leafZmin=10000,leafZmax=-10000;
        Path stream=dir.resolve("canonical-writes.bin");
        try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(stream,StandardOpenOption.CREATE_NEW),65536))){
            for(var k:keys){var b=rec.writes.get(k);var n=(org.powernukkitx.block.BlockState)b.getHandle();var state=encoded.get(n);
                if(state==null){state=PnxBlockStateCodec.encode(n);encoded.put(n,state);} if(!b.isAir())nonair++;
                out.writeInt(k.x());out.writeInt(k.y());out.writeInt(k.z());out.writeByte(0);out.writeInt(state.length);out.write(state);
                dig.add(k.x(),k.y(),k.z(),state);var t=ChunkPos.fromBlock(k.x(),k.z());var a=byChunk.get(t);if(a==null){a=new Dig();byChunk.put(t,a);}a.add(k.x(),k.y(),k.z(),state);
                stateCounts.merge(n.getIdentifier(),1,Integer::sum);
                if(n.getIdentifier().equals("minecraft:spruce_leaves")){leafXmin=Math.min(leafXmin,k.x());leafXmax=Math.max(leafXmax,k.x());leafZmin=Math.min(leafZmin,k.z());leafZmax=Math.max(leafZmax,k.z());}
            }
        }
        var p=new Properties();p.setProperty("id",id);p.setProperty("seed",""+seed);p.setProperty("full",dig.hex());
        p.setProperty("finalCells",""+keys.size());p.setProperty("targets",""+byChunk.size());p.setProperty("nonAir",""+nonair);
        var targets=new ArrayList<>(byChunk.keySet());for(int j:new int[]{0,targets.size()/4,targets.size()/2,3*targets.size()/4,targets.size()-1}){var t=targets.get(j);p.setProperty("target."+t.x()+","+t.z(),byChunk.get(t).hex());}
        try(var out=Files.newOutputStream(dir.resolve("expected.properties"),StandardOpenOption.CREATE_NEW)){p.store(out,"independent capture; actual state hashes before any journal");}
        long cellBytes=Files.size(stream);
        // v4 payload: fixed version/type/seq, three strings incl lengths, seed, anchor, origin,
        // rotation, ordinal and 4 array counts. No physics/BE/entity intents in this fixture.
        long payload=10L+12+WORLD.length()+FEATURE.length()+id.length()+8+8+12+4+8+16+cellBytes;
        System.out.printf("CAPTURE id=%s seed=%d actualWrites=%d distinct=%d fullNonair=%d materials=%d chunks=%d canonicalCellBytes=%d v4PayloadBytes=%d maxFrame=%d sha=%s types=%s spruceBox=%d,%d to %d,%d%n",id,seed,rec.attempts,keys.size(),nonair,encoded.size(),byChunk.size(),cellBytes,payload,64*1024*1024,p.getProperty("full"),stateCounts,leafXmin,leafZmin,leafXmax,leafZmax);
    }
    static void append(Path dir)throws Exception{
        var p=new Properties();try(var in=Files.newInputStream(dir.resolve("expected.properties"))){p.load(in);}
        int n=Integer.parseInt(p.getProperty("finalCells"));if(n<=0||n>2_000_000)throw new AssertionError("record size");
        var writes=new ArrayList<BlockWrite>(n);var dig=new Dig();
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(dir.resolve("canonical-writes.bin")),65536))){
            for(int i=0;i<n;i++){int x=in.readInt(),y=in.readInt(),z=in.readInt(),l=in.readUnsignedByte(),len=in.readInt();if(l!=0||len<=0||len>65536)throw new IOException("invalid capture state header");
                byte[] state=new byte[len];in.readFully(state);dig.add(x,y,z,state);writes.add(new BlockWrite(x,y,z,l,state));}
            if(in.read()!=-1)throw new IOException("unexpected extra capture cells");
        }
        if(!dig.hex().equals(p.getProperty("full")))throw new IOException("capture digest mismatch");
        var key=new PlacementKey(WORLD,Long.parseLong(p.getProperty("seed")),new ChunkPos(0,0),FEATURE,p.getProperty("id"),0,96,0,0,0);var rec=new PlacementRecord(key,writes);
        rec.verifyDependencyReach(256);Path wal=dir.resolve("segmented-record.wal");if(Files.exists(wal))throw new IOException("new test WAL required");
        long start=System.nanoTime();try(var journal=new PlacementJournal(wal)){journal.appendAnchorStarted(WORLD,key.anchor());journal.appendPlacement(rec);journal.appendAnchorCompleted(WORLD,key.anchor());}
        System.out.printf("ACTUAL CLOSED WAL id=%s cells=%d chunks=%d walBytes=%d elapsedMillis=%d%n",key.structureId(),n,rec.targetChunks().size(),Files.size(wal),(System.nanoTime()-start)/1000000);
    }
    public static void main(String[] args)throws Exception {
        if(args.length==4&&args[0].equals("capture"))capture(args[1],Long.parseLong(args[2]),Path.of(args[3]));
        else if(args.length==2&&args[0].equals("append"))append(Path.of(args[1]));
        else throw new IllegalArgumentException("capture ID SEED NEW-DIR | append CAPTURE-DIR");
    }
}
