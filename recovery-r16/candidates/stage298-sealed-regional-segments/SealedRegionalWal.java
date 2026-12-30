package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/**
 * Isolated copy-only prototype. Split a STOPPED, WAL-only v4 authority into
 * immutable byte-exact segments, with a forced atomic routing manifest.
 * The caller must independently retain the manifest digest as its trust root.
 * This is not yet a live WAL, retirement policy, or crash-tail integration.
 */
final class SealedRegionalWal {
    private static final int MAGIC=0x50584A31, MANIFEST_MAGIC=0x50585231;
    private static final int MAX_FRAME=64*1024*1024, SOFT_SEGMENT=8*1024*1024;
    private static final int MAX_SEGMENTS=4096, MAX_REGIONS=4096, MAX_MANIFEST_REGIONS=262144;
    record Root(String manifestSha,String sourceSha,long bytes,long frames){}
    record Segment(long first,long last,long bytes,String sha,SortedSet<RegionalEventRouting.Region> regions){
        Segment{regions=Collections.unmodifiableSortedSet(new TreeSet<>(regions));}
    }
    record Manifest(String world, long sourceBytes,long frames,String sourceSha,List<Segment> segments){
        Manifest{segments=List.copyOf(segments);}
    }
    record Frame(long seq,byte[] raw,RegionalEventRouting.Route route){}
    @FunctionalInterface interface FrameVisitor{void visit(Frame f)throws IOException;}
    static MessageDigest digest(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    static String hex(byte[] b){return HexFormat.of().formatHex(b);}
    static String sha(Path p)throws IOException{
        var d=digest();
        try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)d.update(b,0,n);}
        return hex(d.digest());
    }
    static void require(boolean b,String message)throws IOException{if(!b)throw new IOException(message);}
    static Path segmentPath(Path root,int n){return root.resolve(String.format(Locale.ROOT,"segment-%04d.wal",n));}
    static void forceDirectory(Path root)throws IOException{
        try(var c=FileChannel.open(root,StandardOpenOption.READ)){c.force(true);}
    }
    static Frame next(DataInputStream in,long expected,String world)throws IOException{
        int first=in.read();
        if(first==-1)return null;
        int magic=(first<<24)|(in.readUnsignedByte()<<16)|(in.readUnsignedByte()<<8)|in.readUnsignedByte();
        require(magic==MAGIC,"Invalid frame magic");
        int len=in.readInt();
        require(len>=10&&len<=MAX_FRAME,"Invalid bounded frame length");
        byte[] raw=new byte[len+12];ByteBuffer.wrap(raw).putInt(magic).putInt(len);
        in.readFully(raw,8,len+4);
        var crc=new CRC32C();crc.update(raw,8,len);
        require((int)crc.getValue()==ByteBuffer.wrap(raw,len+8,4).getInt(),"Frame CRC mismatch");
        require(raw[8]==4,"Only current v4 frames accepted");
        var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,len+8));
        var route=RegionalEventRouting.route(event);
        require(route.sequence()==expected,"Noncontiguous authoritative sequence");
        require(route.owner().worldKey().equals(world),"Unexpected world/dimension");
        return new Frame(route.sequence(),raw,route);
    }
    private static final class Builder implements Closeable {
        final Path tmp, target;
        final FileChannel channel;
        final MessageDigest hash=digest();
        final TreeSet<RegionalEventRouting.Region> regions=new TreeSet<>();
        long first,last,bytes;
        Builder(Path dir,int n)throws IOException{
            target=segmentPath(dir,n);tmp=dir.resolve(target.getFileName()+".tmp");
            channel=FileChannel.open(tmp,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE);
        }
        boolean fits(Frame f){
            var total=new TreeSet<>(regions);total.addAll(f.route().requiredRegions());
            return bytes==0||(bytes+f.raw.length<=SOFT_SEGMENT&&total.size()<=MAX_REGIONS);
        }
        void add(Frame f)throws IOException{
            require(bytes==0||f.seq==last+1,"Segment sequence gap");
            if(bytes==0)first=f.seq;
            last=f.seq;var b=ByteBuffer.wrap(f.raw);while(b.hasRemaining())channel.write(b);
            bytes+=f.raw.length;hash.update(f.raw);regions.addAll(f.route.requiredRegions());
            require(regions.size()<=MAX_REGIONS,"Segment region count");
        }
        Segment seal()throws IOException{
            require(bytes>0,"Empty segment");channel.force(true);channel.close();
            Files.move(tmp,target,StandardCopyOption.ATOMIC_MOVE);
            forceDirectory(target.getParent());
            return new Segment(first,last,bytes,hex(hash.digest()),regions);
        }
        @Override public void close()throws IOException{channel.close();}
    }
    static Root copyStoppedWal(Path source,Path output,String world)throws IOException{
        require(Files.isRegularFile(source,LinkOption.NOFOLLOW_LINKS),"Not a regular WAL");
        require(!Files.exists(Path.of(source+".checkpoint"),LinkOption.NOFOLLOW_LINKS)
            &&!Files.exists(Path.of(source+".compact"),LinkOption.NOFOLLOW_LINKS),"Checkpoint/rotation unsupported");
        Files.createDirectory(output);
        var desc=new ArrayList<Segment>();var sourceHash=digest();long seq=0,bytes=0;
        try(var authority=FileChannel.open(source,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);
            var lock=authority.tryLock()){
            require(lock!=null&&lock.isValid()&&!lock.isShared(),"Exclusive stopped authority lock required");
            long declared=authority.size();
            try(var in=new DataInputStream(new BufferedInputStream(new FilterInputStream(Channels.newInputStream(authority)){@Override public void close(){}}))){
                Builder current=null;
                try{
                    for(Frame f;(f=next(in,seq+1,world))!=null;){
                        if(current!=null&&!current.fits(f)){desc.add(current.seal());current=null;}
                        if(current==null){require(desc.size()<MAX_SEGMENTS,"Too many segments");current=new Builder(output,desc.size());}
                        current.add(f);sourceHash.update(f.raw);seq++;bytes+=f.raw.length;
                    }
                    if(current!=null){desc.add(current.seal());current=null;}
                }finally{if(current!=null)current.close();}
                require(declared==bytes,"Input changed during copy");
                // Do not close Channels.newInputStream until after the last authority access.
                require(authority.size()==bytes,"Input length changed");
            }
        }
        require(desc.stream().mapToLong(s->s.regions.size()).sum()<=MAX_MANIFEST_REGIONS,"Manifest region references exceed bounded prototype");
        var m=new Manifest(world,bytes,seq,hex(sourceHash.digest()),desc);
        Path tmp=output.resolve("manifest.tmp"),dest=output.resolve("manifest.bin");
        try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(tmp,StandardOpenOption.CREATE_NEW)))){
            out.writeInt(MANIFEST_MAGIC);out.writeInt(1);out.writeUTF(world);out.writeLong(bytes);out.writeLong(seq);
            out.writeUTF(m.sourceSha);out.writeInt(desc.size());
            for(var s:desc){
                out.writeLong(s.first);out.writeLong(s.last);out.writeLong(s.bytes);out.writeUTF(s.sha);
                out.writeInt(s.regions.size());for(var r:s.regions){out.writeInt(r.x());out.writeInt(r.z());}
            }
        }
        try(var f=FileChannel.open(tmp,StandardOpenOption.WRITE)){f.force(true);}
        Files.move(tmp,dest,StandardCopyOption.ATOMIC_MOVE);forceDirectory(output);
        return new Root(sha(dest),m.sourceSha,bytes,seq);
    }
    static Manifest open(Path dir,Root trusted)throws IOException{
        Path p=dir.resolve("manifest.bin");
        require(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"Unpublished segment set");
        require(Files.size(p)<=8L*1024*1024,"Manifest too large");
        require(sha(p).equals(trusted.manifestSha),"Untrusted manifest");
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)))){
            require(in.readInt()==MANIFEST_MAGIC&&in.readInt()==1,"Manifest format");
            String world=in.readUTF();long bytes=in.readLong(),frames=in.readLong();String hash=in.readUTF();
            require(bytes==trusted.bytes&&frames==trusted.frames&&hash.equals(trusted.sourceSha),"Source binding mismatch");
            int count=in.readInt();require(count>=0&&count<=MAX_SEGMENTS,"Segment count");
            var list=new ArrayList<Segment>();long last=0,sum=0,regionRefs=0;
            for(int i=0;i<count;i++){
                long first=in.readLong(),end=in.readLong(),len=in.readLong();String h=in.readUTF();
                require(first==last+1&&end>=first&&len>0&&len<=MAX_FRAME+12L,"Invalid segment sequence/bytes");
                require(h.matches("[0-9a-f]{64}"),"Segment hash");
                int n=in.readInt();require(n>0&&n<=MAX_REGIONS,"Invalid region count");
                regionRefs+=n;require(regionRefs<=MAX_MANIFEST_REGIONS,"Manifest region references exceed bound");
                var regions=new TreeSet<RegionalEventRouting.Region>();
                for(int j=0;j<n;j++)require(regions.add(new RegionalEventRouting.Region(world,in.readInt(),in.readInt())),"Duplicate region");
                Path f=segmentPath(dir,i);
                require(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)&&Files.size(f)==len,"Missing, linked or truncated segment");
                list.add(new Segment(first,end,len,h,regions));last=end;sum=Math.addExact(sum,len);
            }
            require(last==frames&&sum==bytes&&in.read()==-1,"Manifest coverage or trailing bytes");
            return new Manifest(world,bytes,frames,hash,list);
        }
    }
    // Scan selected bounded segments, never unrelated payloads. Validate observed
    // routes and exact segment SHA before reporting success. Visitor must stage,
    // never publish mutable state before this entire method returns successfully.
    static void scanSegment(Path dir,Manifest m,int i,FrameVisitor visitor)throws IOException{
        var s=m.segments.get(i);var file=segmentPath(dir,i);var h=digest();long seq=s.first-1,bytes=0;
        var regions=new TreeSet<RegionalEventRouting.Region>();
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(file,LinkOption.NOFOLLOW_LINKS)))){
            for(Frame f;(f=next(in,seq+1,m.world))!=null;){
                seq++;bytes+=f.raw.length;h.update(f.raw);regions.addAll(f.route.requiredRegions());visitor.visit(f);
            }
        }
        require(seq==s.last&&bytes==s.bytes&&hex(h.digest()).equals(s.sha)&&regions.equals(s.regions),"Segment seal/route mismatch");
    }
    static int scanRegion(Path dir,Manifest m,RegionalEventRouting.Region region,FrameVisitor staged)throws IOException{
        require(region.worldKey().equals(m.world),"Different world");
        int opened=0;
        for(int i=0;i<m.segments.size();i++)if(m.segments.get(i).regions.contains(region)){
            scanSegment(dir,m,i,f->{if(f.route.requiredRegions().contains(region))staged.visit(f);});opened++;
        }
        return opened;
    }
    private SealedRegionalWal(){}
}
