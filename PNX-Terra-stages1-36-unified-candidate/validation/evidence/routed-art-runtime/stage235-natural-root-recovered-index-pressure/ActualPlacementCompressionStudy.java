import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
/** Read-only, full exact current derived placement shard CRC and hypothetical size analysis. */
public class ActualPlacementCompressionStudy {
    record Bin(long min,long max) {}
    static final Bin[] B={new Bin(0,127),new Bin(128,255),new Bin(256,511),new Bin(512,1023),new Bin(1024,4095),new Bin(4096,65536),new Bin(65537,8*1024*1024),new Bin(8*1024*1024+1,64L*1024*1024)};
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    public static void main(String[] args)throws Exception{
        var rows=new long[B.length][3];long family=0,files=0;
        var def=new Deflater(Deflater.BEST_SPEED);byte[] scratch=new byte[8*1024*1024];
        try(var walk=Files.walk(Path.of(args[0]))){for(var f:walk.filter(Files::isRegularFile).sorted().toList()){
            byte[] data=Files.readAllBytes(f);files++;family+=data.length;var buf=ByteBuffer.wrap(data);
            must(buf.getInt()==0x50584A49&&buf.getInt()==1,"shard header");int count=buf.getInt(),payload=buf.getInt();
            must(count>=0&&count<=4096&&payload>=0&&data.length==20+payload,"bounds");
            var crc=new CRC32C();crc.update(data,0,data.length-4);must((int)crc.getValue()==ByteBuffer.wrap(data,data.length-4,4).getInt(),"CRC");
            for(int j=0;j<count;j++){
                int k=buf.getInt(),n=buf.getInt();must(k>0&&k<=4096&&n>=10&&n<=64*1024*1024&&k+(long)n<=buf.remaining()-4,"entry length");buf.position(buf.position()+k);byte[] raw=new byte[n];buf.get(raw);must(raw[0]>=1&&raw[0]<=4&&raw[1]==1,"raw placement event");
                int bin=0;while(n>B[bin].max)bin++;rows[bin][0]++;rows[bin][1]+=n;
                if(n>=128&&n<=8*1024*1024){def.reset();def.setInput(raw);def.finish();int z=def.deflate(scratch);if(def.finished()&&z+9<n)rows[bin][2]+=n-z-9;}
            }
            must(buf.position()==data.length-4,"payload length");
        }}finally{def.end();}
        System.out.println("min\tmax\trecords\trawValueBytes\thypotheticalSavingsZlib1Header9");
        for(int i=0;i<B.length;i++)System.out.printf("%d\t%d\t%d\t%d\t%d%n",B[i].min,B[i].max,rows[i][0],rows[i][1],rows[i][2]);
        System.out.printf("PLACEMENT_SHARDS_CRC_EXACT count=%d fileBytes=%d records=%d readOnly=true%n",files,family,Arrays.stream(rows).mapToLong(r->r[0]).sum());
    }
}
