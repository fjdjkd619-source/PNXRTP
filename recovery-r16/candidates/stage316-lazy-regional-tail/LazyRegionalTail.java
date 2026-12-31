package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.*;

/** Copy-only authenticated lazy routing catalog + bounded tail. Root open touches
 * only one fixed-size metadata file; it never stats/scans historic payloads.
 * No live journal retirement or production authority changes. The root digest
 * must be independently trusted, and a failed scan must discard staged output.
 */
final class LazyRegionalTail {
    static final int ROOT_MAGIC=0x50584c31,PAGE_MAGIC=0x50585031,BUCKETS=256,MAX_PAGE=8*1024*1024,MAX_TAIL=8*1024*1024;
    record Trust(String catalogSha,SealedRegionalWal.Root seal,String world){}
    record Open(Trust trust,List<String> pages){}
    record Route(int index,long first,long last,long bytes,String sha){}
    record ReadStats(int pages,int historicSegments,long tailFrames,long selected){}
    private static void req(boolean ok,String msg)throws IOException{SealedRegionalWal.require(ok,msg);}
    static int bucket(int x,int z){int h=x*0x9e3779b9^Integer.rotateLeft(z*0x85ebca6b,13);h^=h>>>16;return h&(BUCKETS-1);}
    static Path page(Path root,int b){return root.resolve(String.format(Locale.ROOT,"page-%03d.bin",b));}
    private static void publish(Path tmp,Path dest)throws IOException{
        try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){c.force(true);}
        Files.move(tmp,dest,StandardCopyOption.ATOMIC_MOVE);SealedRegionalWal.forceDirectory(dest.getParent());
    }
    private static String checkHash(String hash)throws IOException{req(hash.matches("[0-9a-f]{64}"),"invalid trusted hash");return hash;}
    static Trust build(Path sealDir,SealedRegionalWal.Root trustedSeal,Path output,String world)throws IOException{
        var old=SealedRegionalWal.open(sealDir,trustedSeal);
        req(old.world().equals(world),"wrong sealed world");
        Files.createDirectory(output);
        // This happens during offline sealing, not lazy startup.
        var buckets=new ArrayList<TreeMap<RegionalEventRouting.Region,List<Route>>>(BUCKETS);
        for(int i=0;i<BUCKETS;i++)buckets.add(new TreeMap<>());
        for(int i=0;i<old.segments().size();i++){
            var s=old.segments().get(i);var route=new Route(i,s.first(),s.last(),s.bytes(),s.sha());
            for(var reg:s.regions())buckets.get(bucket(reg.x(),reg.z())).computeIfAbsent(reg,k->new ArrayList<>()).add(route);
        }
        var hashes=new ArrayList<String>(BUCKETS);
        for(int b=0;b<BUCKETS;b++){
            var entries=buckets.get(b);if(entries.isEmpty()){hashes.add("");continue;}
            Path dest=page(output,b),tmp=output.resolve(dest.getFileName()+".tmp");
            try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(tmp,StandardOpenOption.CREATE_NEW)))){
                out.writeInt(PAGE_MAGIC);out.writeInt(1);out.writeInt(b);out.writeUTF(world);out.writeInt(entries.size());
                for(var entry:entries.entrySet()){
                    var region=entry.getKey();out.writeInt(region.x());out.writeInt(region.z());out.writeInt(entry.getValue().size());
                    for(var s:entry.getValue()){
                        out.writeInt(s.index);out.writeLong(s.first);out.writeLong(s.last);out.writeLong(s.bytes);out.writeUTF(s.sha);
                    }
                }
            }
            req(Files.size(tmp)<=MAX_PAGE,"page exceeds prototype bound");
            publish(tmp,dest);hashes.add(SealedRegionalWal.sha(dest));
        }
        Path dest=output.resolve("root.bin"),tmp=output.resolve("root.tmp");
        try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(tmp,StandardOpenOption.CREATE_NEW)))){
            out.writeInt(ROOT_MAGIC);out.writeInt(1);out.writeUTF(world);
            out.writeUTF(trustedSeal.manifestSha());out.writeUTF(trustedSeal.sourceSha());out.writeLong(trustedSeal.frames());out.writeLong(trustedSeal.bytes());
            out.writeInt(BUCKETS);for(String h:hashes)out.writeUTF(h);
        }
        publish(tmp,dest);
        return new Trust(SealedRegionalWal.sha(dest),trustedSeal,world);
    }
    static Open open(Path catalog,Trust trusted)throws IOException{
        Path root=catalog.resolve("root.bin");
        req(Files.isRegularFile(root,LinkOption.NOFOLLOW_LINKS)&&Files.size(root)<=32768,"unpublished or oversized root");
        req(SealedRegionalWal.sha(root).equals(checkHash(trusted.catalogSha)),"untrusted lazy root");
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(root,LinkOption.NOFOLLOW_LINKS)))){
            req(in.readInt()==ROOT_MAGIC&&in.readInt()==1,"root format");
            req(in.readUTF().equals(trusted.world),"root world binding");
            req(in.readUTF().equals(trusted.seal.manifestSha())&&in.readUTF().equals(trusted.seal.sourceSha())&&in.readLong()==trusted.seal.frames()&&in.readLong()==trusted.seal.bytes(),"root seal binding");
            req(in.readInt()==BUCKETS,"root fanout");
            var pages=new ArrayList<String>(BUCKETS);for(int i=0;i<BUCKETS;i++){String h=in.readUTF();if(!h.isEmpty())checkHash(h);pages.add(h);}
            req(in.read()==-1,"root trailing bytes");
            return new Open(trusted,List.copyOf(pages));
        }
    }
    static List<Route> routes(Path catalog,Open root,RegionalEventRouting.Region wanted)throws IOException{
        req(root.trust.world.equals(wanted.worldKey()),"different world");
        int b=bucket(wanted.x(),wanted.z());String expected=root.pages.get(b);
        if(expected.isEmpty())return List.of();
        Path path=page(catalog,b);
        req(Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)&&Files.size(path)<=MAX_PAGE,"missing or oversized bucket");
        req(SealedRegionalWal.sha(path).equals(expected),"bucket digest mismatch");
        var selected=new ArrayList<Route>();RegionalEventRouting.Region previous=null;
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)))){
            req(in.readInt()==PAGE_MAGIC&&in.readInt()==1&&in.readInt()==b&&in.readUTF().equals(root.trust.world),"bucket binding");
            int n=in.readInt();req(n>=1&&n<=262144,"bucket region count");
            for(int i=0;i<n;i++){
                var region=new RegionalEventRouting.Region(root.trust.world,in.readInt(),in.readInt());
                req(bucket(region.x(),region.z())==b&&(previous==null||previous.compareTo(region)<0),"bucket route order or address");previous=region;
                int count=in.readInt();req(count>0&&count<=4096,"bucket segment count");int lastIndex=-1;long lastSeq=0;
                for(int j=0;j<count;j++){
                    var s=new Route(in.readInt(),in.readLong(),in.readLong(),in.readLong(),checkHash(in.readUTF()));
                    req(s.index>lastIndex&&s.index<4096&&s.first>lastSeq&&s.last>=s.first&&s.last<=root.trust.seal.frames()&&s.bytes>0&&s.bytes<=64L*1024*1024+12,"invalid ordered segment route");
                    lastIndex=s.index;lastSeq=s.last;
                    if(region.equals(wanted))selected.add(s);
                }
            }
            req(in.read()==-1,"bucket trailing bytes");
        }
        return List.copyOf(selected);
    }
    static ReadStats scan(Path sealed,Path catalog,Open root,Path stoppedTail,RegionalEventRouting.Region wanted,SealedRegionalWal.FrameVisitor staged)throws IOException{
        List<Route> routes=routes(catalog,root,wanted);long selected=0;
        for(var s:routes){
            Path f=SealedRegionalWal.segmentPath(sealed,s.index);
            req(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)&&Files.size(f)==s.bytes,"selected segment missing/truncated");
            var digest=SealedRegionalWal.digest();long sequence=s.first-1,bytes=0,count=0;
            try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(f,LinkOption.NOFOLLOW_LINKS)))){
                for(SealedRegionalWal.Frame frame;(frame=SealedRegionalWal.next(in,sequence+1,root.trust.world))!=null;){
                    sequence++;bytes+=frame.raw().length;digest.update(frame.raw());
                    if(frame.route().requiredRegions().contains(wanted)){staged.visit(frame);count++;}
                }
            }
            req(sequence==s.last&&bytes==s.bytes&&SealedRegionalWal.hex(digest.digest()).equals(s.sha)&&count>0,"selected segment seal/route mismatch");selected+=count;
        }
        req(Files.isRegularFile(stoppedTail,LinkOption.NOFOLLOW_LINKS)&&Files.size(stoppedTail)<=MAX_TAIL,"tail exceeds bounded history budget");
        long tailFrames=0;
        try(var authority=FileChannel.open(stoppedTail,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);var lock=authority.tryLock()){
            req(lock!=null&&lock.isValid()&&!lock.isShared(),"exclusive stopped tail lock required");
            long size=authority.size();req(size<=MAX_TAIL,"tail grew");
            long tailBytes=0;
            var stream=new FilterInputStream(java.nio.channels.Channels.newInputStream(authority)){@Override public void close(){}};
            try(var in=new DataInputStream(new BufferedInputStream(stream))){
                for(SealedRegionalWal.Frame frame;(frame=SealedRegionalWal.next(in,root.trust.seal.frames()+tailFrames+1,root.trust.world))!=null;){
                    tailFrames++;tailBytes+=frame.raw().length;
                    if(frame.route().requiredRegions().contains(wanted)){staged.visit(frame);selected++;}
                }
            }
            req(authority.size()==size&&tailBytes==size,"tail modified");
        }
        return new ReadStats(root.pages.get(bucket(wanted.x(),wanted.z())).isEmpty()?0:1,routes.size(),tailFrames,selected);
    }
}
