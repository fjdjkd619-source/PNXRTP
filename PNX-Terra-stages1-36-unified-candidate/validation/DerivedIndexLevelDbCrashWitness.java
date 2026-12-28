package org.powernukkitx.terra.crosschunk.journal;

import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Test-only real child-process crash on opposite sides of sync batch publication.
 * Fixture comes from exact journal mutation prefix, not any actual world DB. */
public final class DerivedIndexLevelDbCrashWitness {
    private static final long FILE_LIMIT=32L*1024*1024;
    private record Row(byte[] key,byte[] value){}
    private record Fixture(List<Row> before,List<Row> mutations){}
    private static void require(boolean ok,String message)throws IOException{if(!ok)throw new IOException(message);}
    private static List<Row> rows(DataInputStream in)throws IOException{
        int n=in.readInt();require(n>=0&&n<=8192,"row count");var out=new ArrayList<Row>(n);var seen=new HashSet<String>();
        for(int i=0;i<n;i++){
            int k=in.readInt();require(k>0&&k<=4096,"key length");byte[] key=in.readNBytes(k);require(key.length==k,"short key");
            int v=in.readInt();require(v>0&&v<=FILE_LIMIT,"value length");byte[] value=in.readNBytes(v);require(value.length==v,"short value");
            require(seen.add(HexFormat.of().formatHex(key)),"duplicate key in one set");out.add(new Row(key,value));
        }return List.copyOf(out);
    }
    private static Fixture read(Path p)throws IOException{
        require(Files.size(p)>0&&Files.size(p)<=FILE_LIMIT,"fixture size");try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(p)))){
            require(in.readInt()==0x44494231,"fixture magic");var initial=rows(in);var update=rows(in);require(!initial.isEmpty()&&update.size()>=5&&in.read()==-1,"incorrect fixture bounds");return new Fixture(initial,update);
        }
    }
    private static Options options(boolean create){return new Options().createIfMissing(create).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW).cacheSize(8L*1024*1024).writeBufferSize(4*1024*1024);}
    private static void write(DB db,List<Row> rows)throws IOException{try(WriteBatch b=db.createWriteBatch()){for(var r:rows)b.put(r.key,r.value);db.write(b,new WriteOptions().sync(true));}}
    private static void child(Path fixture,Path dbPath)throws Exception{
        Fixture f=read(fixture);try(DB db=new Iq80DBFactory().open(dbPath.toFile(),options(true))){
            write(db,f.before);System.out.println("BEFORE_SYNC");System.out.flush();require(System.in.read()==1,"missing mutation signal");
            write(db,f.mutations);System.out.println("AFTER_SYNC");System.out.flush();System.in.read();
        }
    }
    private static void await(BufferedReader r,Process p,String marker)throws Exception{
        long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(30);while(System.nanoTime()<until){if(r.ready()){String line=r.readLine();if(marker.equals(line))return;}else if(!p.isAlive())break;else Thread.sleep(10);}
        throw new IOException("child did not reach "+marker);
    }
    private static void check(Path path,Fixture fixture,boolean after)throws Exception{
        var expected=new TreeMap<String,byte[]>();for(var r:fixture.before)expected.put(HexFormat.of().formatHex(r.key),r.value);if(after)for(var r:fixture.mutations)expected.put(HexFormat.of().formatHex(r.key),r.value);
        var actual=new TreeMap<String,byte[]>();try(DB db=new Iq80DBFactory().open(path.toFile(),options(false));DBIterator it=db.iterator(new ReadOptions().verifyChecksums(true))){it.seekToFirst();while(it.hasNext()){var e=it.next();require(actual.put(HexFormat.of().formatHex(e.getKey()),e.getValue())==null,"duplicate recovered key");}}
        require(actual.keySet().equals(expected.keySet()),"crash keyset differs");for(var e:expected.entrySet())require(Arrays.equals(e.getValue(),actual.get(e.getKey())),"crash value differs "+e.getKey());
        System.out.printf("NATIVE_BATCH_CRASH_%s_PASS keys=%d mutations=%d%n",after?"AFTER":"BEFORE",expected.size(),fixture.mutations.size());
    }
    public static void main(String[] args)throws Exception{
        if(args.length==3&&args[0].equals("child")){child(Path.of(args[1]),Path.of(args[2]));return;}
        if(args.length!=2)throw new IllegalArgumentException("actual atomic fixture freshOutput");Path f=Path.of(args[0]).toRealPath(),out=Path.of(args[1]).toAbsolutePath();Fixture fixture=read(f);Files.createDirectory(out);
        for(boolean after:List.of(false,true)){
            Path db=out.resolve(after?"after":"before");String java=Path.of(System.getProperty("java.home"),"bin","java").toString();
            Process p=new ProcessBuilder(java,"-Xmx512m","-XX:ActiveProcessorCount=1","-cp",System.getProperty("java.class.path"),DerivedIndexLevelDbCrashWitness.class.getName(),"child",f.toString(),db.toString()).redirectError(out.resolve((after?"after":"before")+"-child.log").toFile()).start();
            try(var r=new BufferedReader(new InputStreamReader(p.getInputStream(),StandardCharsets.UTF_8))){
                await(r,p,"BEFORE_SYNC");if(after){p.getOutputStream().write(1);p.getOutputStream().flush();await(r,p,"AFTER_SYNC");}
                p.destroyForcibly();require(p.waitFor(15,TimeUnit.SECONDS)&&p.exitValue()!=0,"child did not crash");
            }finally{if(p.isAlive()){p.destroyForcibly();p.waitFor(15,TimeUnit.SECONDS);}}
            check(db,fixture,after);
        }
        System.out.println("NATIVE_BATCH_ATOMIC_CRASH_WITNESS_PASS; exact two boundaries only; no live journal integration or quota proof");
    }
}
