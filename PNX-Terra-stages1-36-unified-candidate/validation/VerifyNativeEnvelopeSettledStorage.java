package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.block.*;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.physics.*;

/** Independent saved DB witness for the marked dry fixture. Checks the
 * precise physical transitions in the 4 expected columns, every known
 * exterior key, and immutable owner non-terrain data. Neither native
 * adapter readback nor the serialized phase supplies the expected result. */
public final class VerifyNativeEnvelopeSettledStorage {
    private record Column(int x,int z,int start,int count){}
    private static final List<Column> COLUMNS=List.of(new Column(303,303,195,2),
        new Column(304,303,196,1),new Column(303,304,194,3),new Column(304,304,195,2));
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    private static BlockState at(ChunkSection s,int x,int y,int z,int layer){return s==null?BlockAir.STATE:s.getBlockState(x,y,z,layer);}
    public static void main(String[] args)throws Exception{
        if(args.length!=5)throw new IllegalArgumentException("stopped PENDING db, stopped SETTLED db, new copy directory, initial receipt TSV, predicted final TSV");
        var out=Path.of(args[2]);Files.createDirectory(out);var aPath=out.resolve("pending");var bPath=out.resolve("settled");
        VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[0]),aPath);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[1]),bPath);
        var rows=Files.readAllLines(Path.of(args[3]));var receipt=InitialPhysicsNativeFrontierReceipt.decode(rows.getFirst());
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var pending=GenerationEnvelopePhaseReceipt.pending(hold);
        var ticks=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();var initial=new TreeMap<ChunkPos,String>();var expected=new TreeMap<ChunkPos,String>();
        for(var row:rows.subList(1,rows.size())){
            var f=row.split("\\t");must(f.length==11,"initial row");var p=new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1]));
            must(initial.put(p,f[2])==null,"duplicate initial row");
            ticks.put(p,new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[3]),Long.parseLong(f[4]),f[5],f[6]),new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[7]),Long.parseLong(f[8]),f[9],f[10])));
        }
        for(var row:Files.readAllLines(Path.of(args[4]))){
            var f=row.split("\\t");must(f.length==3&&expected.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2])==null,"bad final row");
        }
        var effectOwners=Set.copyOf(receipt.owners().owners());
        must(initial.keySet().equals(expected.keySet())&&expected.size()==12&&effectOwners.size()==4,"exact envelope manifest");
        var digest=MessageDigest.getInstance("SHA-256");digest.update("pnxterra-native-envelope-effect-settlement-v1\0".getBytes(StandardCharsets.US_ASCII));
        digest.update(HexFormat.of().parseHex(hold.groupIdentity()));
        for(var e:expected.entrySet()){
            var p=e.getKey();boolean effect=effectOwners.contains(p);
            must(effect||e.getValue().equals(initial.get(p)),"exterior final expectation changed");
            digest.update(ByteBuffer.allocate(9).putInt(p.x()).putInt(p.z()).put((byte)(effect?1:0)).array());
            digest.update(HexFormat.of().parseHex(e.getValue()));digest.update(HexFormat.of().parseHex(NativeFrozenTickCheckpoint.memberIdentity(ticks.get(p))));
        }
        var settled=pending.begin().settle(HexFormat.of().formatHex(digest.digest()));
        Registries.BLOCK.init();
        int exteriorKeys=0,ownerOtherKeys=0,changes=0,heightColumns=0,changedSections=0;
        try(DB a=new Iq80DBFactory().open(aPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());
            DB b=new Iq80DBFactory().open(bPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());
            var as=a.getSnapshot();var bs=b.getSnapshot()){
            var ar=new ReadOptions().verifyChecksums(true).snapshot(as);var br=new ReadOptions().verifyChecksums(true).snapshot(bs);
            for(var p:hold.owners()){
                int cx=p.x(),cz=p.z();boolean owner=effectOwners.contains(new ChunkPos(cx,cz));
                var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(cx,cz);
                var old=VerifyNativeEnvelopePhaseStorage.nbt(a.get(meta,ar));var now=VerifyNativeEnvelopePhaseStorage.nbt(b.get(meta,br));
                must(old.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())&&now.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())
                    &&old.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())&&now.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                    &&old.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(pending.encode())&&now.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(settled.encode())
                    &&VerifyNativeEnvelopePhaseStorage.withoutPhase(old).equals(VerifyNativeEnvelopePhaseStorage.withoutPhase(now)),"raw common SETTLED metadata differs "+p);
                for(var type:LevelDBKeyUtil.values()){
                    if(type==LevelDBKeyUtil.PNX_EXTRA_DATA||type==LevelDBKeyUtil.CHUNK_SECTION_PREFIX)continue;
                    byte[] key=type.getKey(cx,cz),before=a.get(key,ar),after=b.get(key,br);
                    if(owner&&type==LevelDBKeyUtil.DATA_3D){
                        must(before!=null&&after!=null&&before.length>=512&&after.length>=512
                            &&Arrays.equals(Arrays.copyOfRange(before,512,before.length),Arrays.copyOfRange(after,512,after.length)),"owner biome payload changed "+p);
                        for(int i=0;i<256;i++)if(before[i*2]!=after[i*2]||before[i*2+1]!=after[i*2+1]){
                            int x=cx*16+(i&15),z=cz*16+(i>>4);
                            var col=COLUMNS.stream().filter(c->c.x()==x&&c.z()==z).findFirst().orElseThrow(()->new IOException("height change outside effect column "+x+","+z));
                            int oldHeight=ByteBuffer.wrap(before,i*2,2).order(ByteOrder.LITTLE_ENDIAN).getShort()-64;
                            int newHeight=ByteBuffer.wrap(after,i*2,2).order(ByteOrder.LITTLE_ENDIAN).getShort()-64;
                            must(oldHeight==col.start()+col.count()&&newHeight==191+col.count(),"wrong saved heightmap at "+x+","+z+" "+oldHeight+"->"+newHeight);
                            heightColumns++;
                        }
                    }else{
                        must(Arrays.equals(before,after),"unexpected native key "+p+" "+type);
                        if(owner)ownerOtherKeys++;else exteriorKeys++;
                    }
                }
                byte[] actorKey=LevelDBActorStorage.getDigestKey(cx,cz,DimensionEnum.OVERWORLD.getDimensionData());
                must(Arrays.equals(a.get(actorKey,ar),b.get(actorKey,br)),"actor digest changed "+p);
                if(owner)ownerOtherKeys++;else exteriorKeys++;
                for(int sy=-4;sy<=19;sy++){
                    var key=LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,sy);byte[] before=a.get(key,ar),after=b.get(key,br);
                    if(!owner){must(Arrays.equals(before,after),"exterior section changed "+p+","+sy);exteriorKeys++;continue;}
                    var oldSection=before==null?null:VerifySmokePersistence.decodePhysicalSection(before,sy);
                    var newSection=after==null?null:VerifySmokePersistence.decodePhysicalSection(after,sy);
                    boolean changed=false;
                    for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int l=0;l<2;l++){
                        int wx=cx*16+x,wz=cz*16+z,y=sy*16+ly;
                        var prior=at(oldSection,x,ly,z,l);var later=at(newSection,x,ly,z,l);
                        boolean removed=false,landed=false;
                        if(l==0)for(var col:COLUMNS)if(col.x()==wx&&col.z()==wz){removed=y>=col.start()&&y<col.start()+col.count();landed=y>=191&&y<191+col.count();}
                        if(removed){must(prior.getIdentifier().equals(BlockID.GRAVEL)&&later.equals(BlockAir.STATE),"expected removed gravel missing "+wx+","+y+","+wz);changed=true;changes++;}
                        else if(landed){must(prior.equals(BlockAir.STATE)&&later.getIdentifier().equals(BlockID.GRAVEL),"expected landed gravel missing "+wx+","+y+","+wz);changed=true;changes++;}
                        else must(prior.equals(later),"unexpected raw block change "+wx+","+y+","+wz+" layer="+l);
                    }
                    if(changed)changedSections++;
                }
            }
        }
        must(changes==16&&changedSections==8&&heightColumns==4,"not exact eight removed and eight landed gravel cells/heightmaps");
        System.out.printf("RAW_NATIVE_ENVELOPE_SETTLED_PASS effects=%s exteriorKnownKeys=%d ownerOtherKeys=%d ownerChangedCells=%d changedSections=%d changedHeightColumns=%d allHolds=12%n",
            settled.effectsSha256(),exteriorKeys,ownerOtherKeys,changes,changedSections,heightColumns);
    }
}
