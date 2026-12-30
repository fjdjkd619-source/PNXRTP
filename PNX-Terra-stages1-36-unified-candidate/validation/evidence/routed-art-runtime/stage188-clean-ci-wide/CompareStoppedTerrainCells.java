package org.powernukkitx.terra.crosschunk.journal;

import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** Read all 384 heights, both layers, and actual section/biome bytes on two
 * isolated stopped DB copies. No WAL waiver; decoded state comparison separates
 * real changes from palette/serialisation-only differences. */
public final class CompareStoppedTerrainCells {
    private static final ReadOptions READS=new ReadOptions().verifyChecksums(true);
    private static final Options OPTIONS=new Options().createIfMissing(false)
            .compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true);
    private static final Map<BlockState,byte[]> STATES=new IdentityHashMap<>();
    private static Path copy(Path source,Path dest)throws IOException {
        Files.createDirectory(dest);
        try(var list=Files.list(source)){
            for(Path file:list.toList()){
                if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS))
                    throw new IOException("unexpected DB entry "+file);
                Files.copy(file,dest.resolve(file.getFileName()));
            }
        }
        return dest;
    }
    private static BlockState state(ChunkSection s,int x,int y,int z,int layer){
        return s==null?BlockAir.STATE:s.getBlockState(x,y,z,layer);
    }
    private static byte[] canonical(BlockState value)throws IOException {
        byte[] bytes=STATES.get(value);
        if(bytes==null){bytes=PnxBlockStateCodec.encode(value);STATES.put(value,bytes);}
        return bytes;
    }
    private static boolean equal(BlockState a,BlockState b)throws IOException {
        return a==b||Arrays.equals(canonical(a),canonical(b));
    }
    private static int check(DB left,DB right,int cx,int cz)throws IOException {
        int changed=0,rawSections=0;
        for(var type:List.of(LevelDBKeyUtil.VERSION,LevelDBKeyUtil.DATA_3D,
                LevelDBKeyUtil.CHUNK_FINALIZED_STATE,LevelDBKeyUtil.PNX_EXTRA_DATA)){
            byte[] a=left.get(type.getKey(cx,cz),READS),b=right.get(type.getKey(cx,cz),READS);
            if(a==null||b==null)throw new IOException("missing metadata "+type+" "+cx+","+cz);
            System.out.printf("META %d %d %s equal=%s%n",cx,cz,type,Arrays.equals(a,b));
        }
        for(int sy=-4;sy<=19;sy++){
            byte[] a=left.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,sy),READS);
            byte[] b=right.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,sy),READS);
            if(!Arrays.equals(a,b))rawSections++;
            ChunkSection sa=a==null?null:VerifySmokePersistence.decodePhysicalSection(a,sy);
            ChunkSection sb=b==null?null:VerifySmokePersistence.decodePhysicalSection(b,sy);
            for(int x=0;x<16;x++)for(int y=0;y<16;y++)for(int z=0;z<16;z++)for(int layer=0;layer<=1;layer++){
                BlockState ba=state(sa,x,y,z,layer),bb=state(sb,x,y,z,layer);
                if(!equal(ba,bb)){
                    changed++;
                    System.out.printf("CELL %d %d %d %d %s %s%n",cx*16+x,sy*16+y,cz*16+z,layer,
                            ba.getIdentifier(),bb.getIdentifier());
                }
            }
        }
        System.out.printf("CHUNK %d %d checked=196608 changed=%d rawSectionsDiffer=%d%n",cx,cz,changed,rawSections);
        return changed;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=3||!Set.of("five","east","ordinary30","warmup25").contains(args[2]))
            throw new IllegalArgumentException("stoppedDB-before stoppedDB-after five|east|ordinary30");
        Path a=Path.of(args[0]).toRealPath(),b=Path.of(args[1]).toRealPath();
        if(a.equals(b))throw new IOException("distinct stopped databases required");
        Path tmp=Files.createTempDirectory("pnx-compare-stopped-");
        Registries.BLOCK.init();
        try{
            try(DB left=new Iq80DBFactory().open(copy(a,tmp.resolve("a")).toFile(),OPTIONS);
                DB right=new Iq80DBFactory().open(copy(b,tmp.resolve("b")).toFile(),OPTIONS)){
                int[][] targets=args[2].equals("east")?new int[][]{{1,0}}:new int[][]{{-1,0},{0,-1},{0,0},{0,1},{1,0}};
                if(args[2].equals("warmup25")){targets=new int[25][2];int j=0;for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++)targets[j++]=new int[]{x,z};}
                if(args[2].equals("ordinary30")){targets=new int[30][2];int i=0;for(int x=-2;x<=3;x++)for(int z=-2;z<=2;z++)targets[i++]=new int[]{x,z};}
                int diff=0;for(int[] target:targets)diff+=check(left,right,target[0],target[1]);
                System.out.printf("TOTAL chunks=%d checked=%d changed=%d%n",targets.length,targets.length*196608,diff);
            }
        }finally{
            try(var files=Files.walk(tmp)){for(Path p:files.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
    }
}
