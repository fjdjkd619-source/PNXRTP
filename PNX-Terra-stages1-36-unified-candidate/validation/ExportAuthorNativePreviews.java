package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import org.powernukkitx.terra.delegate.PNXBlockStateDelegate;
import java.io.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;

/** Explicit visual-test templates only. Never opens a Level, never mutates a
 * server world. Actual registered native TerraScript on independently proven
 * suitable synthetic substrate; serializes via the actual PNX Structure NBT API,
 * then independently reads and verifies every state/actor through PNX loader.
 * Loot is a single deterministic SAMPLE, not the live generator loot system. */
public final class ExportAuthorNativePreviews {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static long key(int x,int y,int z){return ((long)x&0x1fffffL)<<42|((long)y&0x1fffffL)<<21|((long)z&0x1fffffL);}
    static final long SEED=20261228L;
    static final Set<String> INTRINSIC=Set.of("minecraft:kelp","minecraft:seagrass","minecraft:tall_seagrass");
    record Extent(int minX,int minY,int minZ,int maxX,int maxY,int maxZ){}
    static String id(org.powernukkitx.block.BlockState s){return s.getIdentifier();}
    static String authoredId(String s){return s.equals("minecraft:red_nether_bricks")?"minecraft:red_nether_brick":s;}
    static byte[] serialize(org.powernukkitx.level.structure.Structure structure)throws IOException{
        var b=new ByteArrayOutputStream();try(var writer=NbtUtils.createWriterLE(b)){writer.writeTag(structure.toNBT().toNetwork());}return b.toByteArray();
    }
    public static void main(String[] args)throws Exception{
        must(args.length==5,"proof directory, geometry inputs, exact tree, fresh ZIP, fresh TSV");Path proof=Path.of(args[0]),inputs=Path.of(args[1]),archive=Path.of(args[3]),report=Path.of(args[4]);
        must(!Files.exists(archive)&&!Files.exists(report)&&OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:"+args[2]),"exact catalog/fresh output required");
        Registries.EFFECT.init();Registries.POTION.init();Registries.BLOCK.init();Registries.ITEM.init();org.powernukkitx.item.enchantment.Enchantment.init();Registries.BLOCKENTITY.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"one pack");var pack=packs.iterator().next();must(platform.dependencyReach(pack)==256&&pack.getStages().size()==13,"full pack");var registry=pack.getRegistry(Structure.class);var bh=platform.getWorldHandle();var air=bh.air();var stone=bh.createBlockState("minecraft:stone");var water=bh.createBlockState("minecraft:water");var nativeWater=(org.powernukkitx.block.BlockState)water.getHandle();
        Map<String,Extent> bounds=new HashMap<>();var br=Files.readAllLines(proof.resolve("bounds.tsv"));for(var row:br.subList(1,br.size())){var s=row.split("\\t");must(bounds.put(s[0],new Extent(Integer.parseInt(s[2]),Integer.parseInt(s[3]),Integer.parseInt(s[4]),Integer.parseInt(s[5]),Integer.parseInt(s[6]),Integer.parseInt(s[7])))==null,"duplicate bounds");}
        Map<String,String> nativeMaterials=new HashMap<>();long totalWrites=0,totalActors=0,totalWater=0,totalBytes=0;int roots=0;
        try(var zip=new ZipOutputStream(Files.newOutputStream(archive,StandardOpenOption.CREATE_NEW));var out=Files.newBufferedWriter(report,StandardOpenOption.CREATE_NEW)){
            zip.setLevel(5);out.write("id\tsizeX\tsizeY\tsizeZ\tminX\tminY\tminZ\tblocks\tactors\twaterLayer\tbytes\tsha256\n");
            for(var row:Files.readAllLines(inputs.resolve("profiles.tsv"))){var t=row.split("\\t");String root=t[0];must(root.matches("fantasy_r16_author_[a-z0-9_]+"),"unsafe root");int origin=Integer.parseInt(t[1]),count=Integer.parseInt(t[2]),guardReads=Integer.parseInt(t[3]),actorCount=Integer.parseInt(t[4]),wetCount=Integer.parseInt(t[5]);var b=Objects.requireNonNull(bounds.get(root),root);int sx=b.maxX-b.minX+1,sy=b.maxY-b.minY+1,sz=b.maxZ-b.minZ+1;long volume=(long)sx*sy*sz;must(sx>0&&sy>0&&sz>0&&volume<=8_000_000,root+" oversized preview "+volume);
                var states=new org.powernukkitx.block.BlockState[2][sx][sy][sz];Map<Vector3,CompoundTag> actors=new HashMap<>();LongOpenHashSet wet=new LongOpenHashSet();for(var s:Files.readAllLines(inputs.resolve(root+".water.tsv"))){var f=s.split("\\t");wet.add(key(Integer.parseInt(f[0]),Integer.parseInt(f[1])+origin,Integer.parseInt(f[2])));}must(wet.size()==wetCount,root+" wet count");
                var guard=new PlacementRuntimeGuard(OrigenBoundsCatalog.requireVerified(root),0,origin,0,Bounds3i.QuarterTurn.NONE);int[] totals={0,0,0,0};var placement=new PlacementKey("r16-preview-sample",SEED,new ChunkPos(0,0),"visual-preview",root,0,origin,0,0,1);
                var world=(WritableWorld)Proxy.newProxyInstance(ExportAuthorNativePreviews.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
                    if(m.isDefault())return InvocationHandler.invokeDefault(o,m,a);
                    return switch(m.getName()){
                        case "getSeed"->SEED;case "getPack"->pack;case "getBiomeProvider"->pack.getBiomeProvider();
                        case "getBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeRead(x,y,z,true);totals[0]++;yield wet.contains(key(x,y,z))?water:y-origin<5?stone:air;}
                        case "setBlockState"->{int x=(int)a[0],y=(int)a[1],z=(int)a[2];guard.beforeWrite(x,y,z);guard.beforeImplicitWriteRead(x,y,z,true);must(!(boolean)a[4],"unexpected physics");int lx=x-b.minX,ly=y-origin-b.minY,lz=z-b.minZ;must(lx>=0&&lx<sx&&ly>=0&&ly<sy&&lz>=0&&lz<sz&&states[0][lx][ly][lz]==null,root+" unexpected/duplicate write");var terra=(BlockState)a[3];var be=terra instanceof PNXBlockEntityState e?e:null;var base=be==null?terra:be.base();var nativeState=(org.powernukkitx.block.BlockState)base.getHandle();states[0][lx][ly][lz]=nativeState;totals[1]++;
                            // Same synthetic guard base as geometry witness: source-water
                            // routes are disjoint from authored writes; explicit waterlogged
                            // decisions and intrinsically water-containing plants remain.
                            must(!wet.contains(key(x,y,z)),root+" write overlaps synthetic swim route");boolean logged=false;for(var prop:nativeState.getBlockPropertyValues())if("waterlogged".equals(prop.getPropertyType().getName())){logged=Boolean.parseBoolean(String.valueOf(prop.getValue()));break;}org.powernukkitx.block.BlockState exactWater=nativeWater;if(base instanceof PNXBlockStateDelegate.Waterlogged w){logged=w.waterlogged();if(w.waterState()!=null)exactWater=w.waterState();}if((logged||INTRINSIC.contains(id(nativeState)))&&!Set.of("minecraft:water","minecraft:flowing_water").contains(id(nativeState))){states[1][lx][ly][lz]=exactWater;totals[3]++;}
                            if(be!=null){guard.beforeBlockEntityIntent(x,y,z);must(nativeState.toBlock() instanceof BlockEntityHolder<?>,root+" actor without native holder");var holder=(BlockEntityHolder<?>)nativeState.toBlock();var authored=SpongeSnbtParser.parseCompound(be.snbt());var selected=PnxStructureLoot.resolve(placement,x,y,z,holder.getBlockEntityType(),authored);var data=PnxBlockEntityNbtCodec.fromIntent(PnxBlockEntityNbtCodec.toIntent(x,y,z,holder.getBlockEntityType(),selected));data.remove(PnxBlockEntityNbtCodec.INTENT_HASH_TAG);must(!data.contains(PnxStructureLoot.MARKER),root+" unresolved marker");must(actors.put(new Vector3(lx,ly,lz),new CompoundTag().putCompound("block_entity_data",data))==null,"duplicate actor");totals[2]++;}
                            yield null;}
                        default->throw new AssertionError("unexpected "+m.getName());};});
                must(registry.getByID(root).orElseThrow().generate(Vector3Int.of(0,origin,0),world,new Random(SEED),Rotation.NONE),root+" refused known synthetic suitable site");guard.complete();must(totals[0]==guardReads+count&&totals[1]==count&&totals[2]==actorCount,root+" geometry count "+Arrays.toString(totals));
                int matched=0;try(var stream=new GZIPInputStream(Files.newInputStream(proof.resolve(root+".tsv.gz")));var reader=new BufferedReader(new InputStreamReader(stream,java.nio.charset.StandardCharsets.UTF_8))){for(String line;(line=reader.readLine())!=null;){var f=line.split("\\t");var s=states[0][Integer.parseInt(f[0])-b.minX][Integer.parseInt(f[1])-b.minY][Integer.parseInt(f[2])-b.minZ];String expected=nativeMaterials.computeIfAbsent(f[3],k->id((org.powernukkitx.block.BlockState)bh.createBlockState(authoredId(k)).getHandle()));must(s!=null&&id(s).equals(expected),root+" author voxel differs "+line+" expected="+expected+" actual="+(s==null?"null":id(s)));matched++;}}must(matched==count,root+" author count");
                var nativeStructure=new org.powernukkitx.level.structure.Structure(states,actors,List.of(),sx,sy,sz,b.minX,origin+b.minY,b.minZ);byte[] bytes=serialize(nativeStructure);org.powernukkitx.level.structure.Structure reopened;try(var r=NbtUtils.createReaderLE(new ByteArrayInputStream(bytes))){reopened=org.powernukkitx.level.structure.Structure.fromNbt(CompoundTag.fromNetwork((NbtMap)r.readTag()));}
                must(reopened.getSizeX()==sx&&reopened.getSizeY()==sy&&reopened.getSizeZ()==sz&&reopened.getBlockEntities().size()==actors.size()&&reopened.getEntities().isEmpty(),root+" native readback dimensions/actors");var restored=reopened.getBlockStates();
                for(int l=0;l<2;l++)for(int x=0;x<sx;x++)for(int y=0;y<sy;y++)for(int z=0;z<sz;z++){var old=states[l][x][y][z];var s=restored[l][x][y][z];must(old==null?id(s).equals("minecraft:structure_void"):old.equals(s),root+" native NBT state mismatch at "+l+","+x+","+y+","+z);}
                for(var entry:actors.entrySet())must(entry.getValue().toNetwork().equals(reopened.getBlockEntities().get(entry.getKey()).toNetwork()),root+" NBT actor roundtrip drift");
                String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));String name="structures/r16_preview/"+root+".mcstructure";var ze=new ZipEntry(name);ze.setTime(0L);zip.putNextEntry(ze);zip.write(bytes);zip.closeEntry();out.write(String.join("\t",root,""+sx,""+sy,""+sz,""+b.minX,""+b.minY,""+b.minZ,""+count,""+actorCount,""+totals[3],""+bytes.length,sha)+"\n");out.flush();roots++;totalWrites+=count;totalActors+=actorCount;totalWater+=totals[3];totalBytes+=bytes.length;System.out.println("NATIVE_PREVIEW_ROUNDTRIP "+root+" writes="+count+" actors="+actorCount+" bytes="+bytes.length);
            }
            must(roots==bounds.size()&&roots>0,"incomplete preview export");
            String readme="PNXRTP Fantasy R16 – visual preview ONLY, PNX current native .mcstructure format.\nExtract structures/ into a separate disposable PNX creative server, then use /structure load r16_preview:<exact full id> X Y Z (minimum bounding corner). Do not use on an existing player world. These are exact authored blocks in a synthetic suitable fixture, not natural placement, terrain integration, or artistic acceptance. Void cells preserve underlying terrain; wet/floating/underground models require suitable surroundings. Loot is one deterministic sample per template; live TerraScript resolves independent per-instance probabilities and is not changed. Real Bedrock client import/visuals are not verified. See accompanying manifest TSV for dimensions and placement offsets.\n";var e=new ZipEntry("README-preview.txt");e.setTime(0L);zip.putNextEntry(e);zip.write(readme.getBytes(java.nio.charset.StandardCharsets.UTF_8));zip.closeEntry();
        }
        System.out.printf("NATIVE_AUTHOR_PREVIEW_PASS roots=%d exactWrites=%d actors=%d secondaryWater=%d rawBytes=%d no world/client mutation%n",roots,totalWrites,totalActors,totalWater,totalBytes);
    }
}
