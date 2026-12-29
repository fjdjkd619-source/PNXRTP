import java.nio.file.*;import java.io.*;import java.util.*;import org.cloudburstmc.nbt.*;import org.powernukkitx.nbt.tag.CompoundTag;import org.powernukkitx.level.format.leveldb.LevelDBChunkSerializer;
public final class InspectActualNativeMetadataRoundtrip{
 public static void main(String[] args)throws Exception{
  int n=0,mapEqual=0,bytesEqual=0,deepEqual=0;
  for(var line:Files.readAllLines(Path.of(args[0]))){
   var f=line.split("\\t",-1);if(!f[2].endsWith("7c"))continue;
   byte[] raw=Base64.getDecoder().decode(f[3]);NbtMap map;
   try(var in=new ByteArrayInputStream(raw);var reader=NbtUtils.createReader(in)){map=(NbtMap)reader.readTag();if(in.available()!=0)throw new IOException("trailing");}
   var nativeTag=CompoundTag.fromNetwork(map);var round=nativeTag.toNetwork();boolean m=map.equals(round),b=Arrays.equals(raw,LevelDBChunkSerializer.INSTANCE.writeBigEndian(nativeTag));var differences=new ArrayList<String>();var deep=new ArrayList<String>();
   for(var k:map.keySet()){if(!Objects.equals(map.get(k),round.get(k)))differences.add(k+":"+map.get(k).getClass().getName());if(!Objects.deepEquals(map.get(k),round.get(k)))deep.add(k);}
   n++;if(m)mapEqual++;if(b)bytesEqual++;if(deep.isEmpty())deepEqual++;
   int[] surface=map.getIntArray("terra:seasonal_surface_v1");long zero=java.util.Arrays.stream(surface).filter(v->v==0).count(),protectedCount=java.util.Arrays.stream(surface).filter(v->v==-1).count();
   System.out.printf("META %s,%s mapEqual=%s bytesEqual=%s ordinaryKeyDiff=%s deepDiff=%s surfaceLength=%d zero=%d protected=%d%n",f[0],f[1],m,b,differences,deep,surface.length,zero,protectedCount);
  }System.out.printf("ROUNDTRIP members=%d mapEqual=%d bytesEqual=%d deepEqual=%d%n",n,mapEqual,bytesEqual,deepEqual);
 }
}
