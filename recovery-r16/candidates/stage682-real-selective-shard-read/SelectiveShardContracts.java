package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.util.*;
import java.util.zip.CRC32C;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;

/** Uses the actual JournalShardedIndex.get entrypoint, not a duplicate scanner. */
public final class SelectiveShardContracts {
    static final String FAMILY="placements", TARGET="wanted-proof";
    record Row(byte[] key,byte[] value) {}
    static byte[] utf(String s){return s.getBytes(StandardCharsets.UTF_8);}
    static Row row(String key, byte[] value){return new Row(utf(key),value);}
    static int shardId(String key)throws Exception {
        var d=MessageDigest.getInstance("SHA-256");
        d.update(utf(FAMILY));d.update((byte)0);byte[] h=d.digest(utf(key));
        return ((h[0]&255)<<4)|((h[1]&240)>>>4);
    }
    static String joinShard(String prefix,int shard,int ordinal)throws Exception {
        for(int i=ordinal;i<2000000;i++) {
            String s=prefix+"-"+i;
            if(shardId(s)==shard)return s;
        }
        throw new AssertionError("colliding key not found for "+prefix);
    }
    static Path location(Path root,String key)throws Exception {
        int id=shardId(key);
        return root.resolve(FAMILY).resolve(String.format("%02x",id>>>8)).resolve(String.format("%02x.idx",id&255));
    }
    static byte[] frame(List<Row> rows)throws Exception {
        var p=new ByteArrayOutputStream();
        try(var out=new DataOutputStream(p)){
            for(Row r:rows){out.writeInt(r.key.length);out.writeInt(r.value.length);out.write(r.key);out.write(r.value);}
        }
        var result=new ByteArrayOutputStream();
        try(var out=new DataOutputStream(result)){
            out.writeInt(0x50584A49);out.writeInt(1);out.writeInt(rows.size());out.writeInt(p.size());p.writeTo(out);
            CRC32C crc=new CRC32C();byte[] before=result.toByteArray();crc.update(before,0,before.length);
            out.writeInt((int)crc.getValue());
        }
        return result.toByteArray();
    }
    static void reCRC(byte[] frame){
        CRC32C crc=new CRC32C();crc.update(frame,0,frame.length-4);
        ByteBuffer.wrap(frame).putInt(frame.length-4,(int)crc.getValue());
    }
    static void write(Path path,byte[] frame)throws Exception{
        Files.createDirectories(path.getParent());Files.write(path,frame);
    }
    static void req(boolean value,String name){if(!value)throw new AssertionError(name);}
    static void check(byte[] actual,byte[] expected,String name){
        req(Arrays.equals(actual,expected),name);
        System.out.println("CONTRACT "+name+" "+(actual==null?"null":HexFormat.of().formatHex(actual)));
    }
    static void rejects(JournalShardedIndex index,Path path,String key,byte[] bytes,String what,String expected)throws Exception {
        write(path,bytes);
        try{
            index.get(FAMILY,key);throw new AssertionError("accepted corrupt "+what);
        }catch(IOException failure){
            req(failure.getMessage().contains(expected),what+" wrong failure "+failure);
            System.out.println("CONTRACT rejects-"+what+" "+expected);
        }
    }
    static void run(Path root)throws Exception {
        try(var index=new JournalShardedIndex(root)){
            int shard=shardId(TARGET);
            String a=joinShard("aa",shard,0),b=joinShard("bb",shard,0),z=joinShard("zz",shard,0),zz=joinShard("zzz",shard,0),absent=joinShard("missing",shard,0);
            req(shardId(absent)==shard,"absent same shard");
            byte[] winner={5,6,7}, small={1,2}, end={9,8,7,6};
            List<Row> rows=List.of(row(a,small),row(b,new byte[]{3}),row(TARGET,winner),row(z,new byte[0]),row(zz,end));
            Path p=location(root,TARGET);
            byte[] good=frame(rows);
            write(p,good);check(index.get(FAMILY,TARGET),winner,"small-hit");
            check(index.get(FAMILY,absent),null,"same-shard-miss");
            check(index.get(FAMILY,z),new byte[0],"zero-is-not-miss");
            byte[] large=new byte[200000];new Random(682).nextBytes(large);
            write(p,frame(List.of(row(a,small),row(b,new byte[]{3}),row(TARGET,winner),row(z,new byte[0]),row(zz,large))));
            check(index.get(FAMILY,TARGET),winner,"large-streaming-hit");
            // Caller cannot alter index data by mutating the returned value.
            byte[] v=index.get(FAMILY,TARGET);v[0]=0;
            check(index.get(FAMILY,TARGET),winner,"value-copy");
            write(p,good);
            byte[] crc=good.clone();crc[crc.length-5]^=1; // corrupt the skipped value AFTER the hit
            rejects(index,p,TARGET,crc,"skipped-after-hit-crc","CRC32C integrity check failed");
            rejects(index,p,TARGET,frame(List.of(row(TARGET,winner),new Row(new byte[]{(byte)0xff},end))),
                    "skipped-malformed-utf8","Invalid UTF-8 key");
            rejects(index,p,TARGET,frame(List.of(row(TARGET,winner),row(a,small))),
                    "unordered-after-hit","duplicated or unordered");
            rejects(index,p,TARGET,frame(List.of(row(TARGET,winner),row(TARGET,end))),
                    "duplicate-after-hit","duplicated or unordered");
            rejects(index,p,TARGET,Arrays.copyOf(good,good.length+1),"trailing-byte","Invalid journal shard header");
            byte[] badLength=good.clone();ByteBuffer.wrap(badLength).putInt(20,-1);reCRC(badLength);
            rejects(index,p,TARGET,badLength,"invalid-length","Invalid journal shard entry length");
            byte[] wrongCount=good.clone();ByteBuffer.wrap(wrongCount).putInt(8,4);reCRC(wrongCount);
            rejects(index,p,TARGET,wrongCount,"unconsumed-payload","payload length does not match");
            byte[] wrongVersion=good.clone();ByteBuffer.wrap(wrongVersion).putInt(4,99);reCRC(wrongVersion);
            rejects(index,p,TARGET,wrongVersion,"wrong-version","Invalid journal shard header");
            rejects(index,p,TARGET,Arrays.copyOf(good,10),"too-short","file size outside accepted range");
            write(p,good);check(index.get(FAMILY,TARGET),winner,"no-cache-after-corruption");
            // Java's malformed query String can encode as the same byte sequence as a
            // real ASCII key; retain only if the strictly decoded String is identical.
            String question="query-?", loneSurrogate="query-"+(char)0xd800;
            req(shardId(question)==shardId(loneSurrogate),"replacement-byte collision");
            write(location(root,question),frame(List.of(row(question,small))));
            check(index.get(FAMILY,loneSurrogate),null,"unpaired-surrogate-query-miss");
            check(index.get(FAMILY,question),small,"literal-replacement-character-hit");
            String unicode="key-"+new String(Character.toChars(0x1f331))+"-тест";
            write(location(root,unicode),frame(List.of(row(unicode,end))));
            check(index.get(FAMILY,unicode),end,"unicode-key");
            String missingFile="wholly-absent-completely-different-shard";
            while(Files.exists(location(root,missingFile)))missingFile+="x";
            check(index.get(FAMILY,missingFile),null,"missing-file");
        }
    }
    public static void main(String[] args)throws Exception {
        Path tmp=Files.createTempDirectory("stage682-contract-");try{run(tmp.resolve("index"));}
        finally{
            try(var walk=Files.walk(tmp)){for(Path p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println("CONTRACT PASS");
    }
}
