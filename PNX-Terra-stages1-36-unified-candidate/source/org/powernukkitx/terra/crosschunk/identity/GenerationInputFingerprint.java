package org.powernukkitx.terra.crosschunk.identity;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;

/**
 * Strict bounded content identity for a future generation-policy certificate.
 * Not used to change a world or open a journal. Content digest matches the
 * repository pack manifest formula (every file, relative POSIX name, NUL,
 * SHA256(file)); per-load stamp separately observes directory/file identities.
 * Caller must compare before/after actual load and bind to the loaded pack.
 */
public final class GenerationInputFingerprint {
    private static final long MAX_CONTENT=128L*1024*1024;
    // Pack source trees can contain hundreds of megabytes of generated
    // TerraScript. The exact author95 pack is >128 MiB. Keep the existing
    // default and single-file bounds; hash only a pack tree with this larger
    // total using the same fixed 16 KiB streaming buffer and entry cap.
    private static final long MAX_PACK_CONTENT=512L*1024*1024;
    private static final int MAX_ENTRIES=8192;
    private GenerationInputFingerprint(){}
    public record Snapshot(String contentSha256,String loadStampSha256,int files,long bytes){}
    private record Entry(Path path,String name,boolean directory,Map<String,Object> identity,long size){}
    private static MessageDigest hash(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException missing){throw new AssertionError(missing);}}
    private static void field(MessageDigest digest,String value){
        digest.update(value.getBytes(StandardCharsets.UTF_8));digest.update((byte)0);
    }
    private static Entry entry(Path root,Path path)throws IOException{
        var a=Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(a.isSymbolicLink()||!(a.isDirectory()||a.isRegularFile()))throw new IOException("nonregular generation input: "+path);
        String name=root.relativize(path).toString().replace(path.getFileSystem().getSeparator(),"/");
        if(name.indexOf('\0')>=0||name.indexOf('\n')>=0||name.indexOf('\r')>=0)throw new IOException("bad generation input name");
        // Fail closed on platforms lacking filesystem identity/ctime; no trusted
        // attestation from a provider which cannot distinguish replaced bytes.
        Map<String,Object> identity;
        try{identity=Files.readAttributes(path,"unix:dev,ino,ctime",LinkOption.NOFOLLOW_LINKS);}
        catch(UnsupportedOperationException|IllegalArgumentException ex){throw new IOException("unavailable generation identity",ex);}
        if(!identity.keySet().containsAll(List.of("dev","ino","ctime")))throw new IOException("incomplete generation identity");
        return new Entry(path,name,a.isDirectory(),Map.copyOf(identity),a.size());
    }
    private static List<Entry> inventory(Path root)throws IOException{
        var paths=new ArrayList<Entry>();
        try(var stream=Files.walk(root)){
            for(Path p:stream.limit(MAX_ENTRIES+1L).toList()){
                if(paths.size()>=MAX_ENTRIES)throw new IOException("generation input entry limit");
                paths.add(entry(root,p));
            }
        }
        paths.sort(Comparator.comparing(Entry::name,GenerationInputFingerprint::compareUtf8));
        if(paths.isEmpty()||!paths.getFirst().name().isEmpty()||!paths.getFirst().directory())throw new IOException("generation input must be a directory");
        return List.copyOf(paths);
    }
    // Python path ordering is Unicode code-point order. Unsigned UTF-8 byte
    // order is equivalent for well-formed names, including supplementary code points.
    private static int compareUtf8(String a,String b){return java.util.Arrays.compareUnsigned(a.getBytes(StandardCharsets.UTF_8),b.getBytes(StandardCharsets.UTF_8));}
    /** Raw file SHA for a loaded configuration or executable JAR, with the
     * surrounding directory and inode/ctime checked across the complete read.
     * This deliberately rejects directories, aliases and symlink ancestry. */
    public static Snapshot captureFile(Path file)throws IOException{
        file=file.toAbsolutePath().normalize();
        Path parent=file.getParent();
        if(parent==null||Files.isSymbolicLink(file)||!file.toRealPath().equals(file))
            throw new IOException("generation file ancestry is not canonical");
        var beforeParent=entry(parent,parent);var before=entry(parent,file);
        if(!beforeParent.directory||before.directory||before.size<0||before.size>MAX_CONTENT)
            throw new IOException("invalid generation file or byte limit");
        var content=hash();var stamp=hash();long actual=0;byte[] buffer=new byte[16384];
        for(var e:List.of(beforeParent,before)){
            field(stamp,e.name);field(stamp,e.directory?"D":"F");
            for(String key:List.of("dev","ino","ctime"))field(stamp,e.identity.get(key).toString());
        }
        try(InputStream in=Files.newInputStream(file,LinkOption.NOFOLLOW_LINKS)){
            for(int n;(n=in.read(buffer))!=-1;){
                actual+=n;if(actual>before.size||actual>MAX_CONTENT)throw new IOException("generation file grew while hashing");
                content.update(buffer,0,n);
            }
        }
        if(actual!=before.size||!entry(parent,file).equals(before)||!entry(parent,parent).equals(beforeParent))
            throw new IOException("generation file changed during hashing");
        return new Snapshot(HexFormat.of().formatHex(content.digest()),HexFormat.of().formatHex(stamp.digest()),1,actual);
    }

    public static Snapshot capture(Path root)throws IOException{
        return captureTree(root,MAX_CONTENT);
    }

    /** Package-private, exclusively for single-folder pack source identity. */
    static Snapshot capturePackTree(Path root)throws IOException{
        return captureTree(root,MAX_PACK_CONTENT);
    }

    private static Snapshot captureTree(Path root,long totalLimit)throws IOException{
        root=root.toAbsolutePath().normalize();
        if(Files.isSymbolicLink(root)||!root.toRealPath().equals(root))throw new IOException("generation input ancestry is not a canonical directory");
        List<Entry> before=inventory(root);MessageDigest content=hash(),stamp=hash();
        int files=0;long total=0;byte[] buffer=new byte[16384];
        for(Entry e:before){
            field(stamp,e.name);field(stamp,e.directory?"D":"F");
            for(String key:List.of("dev","ino","ctime"))field(stamp,e.identity.get(key).toString());
            if(e.directory)continue;
            if(e.size<0||e.size>MAX_CONTENT||e.size>totalLimit-total)throw new IOException("generation input byte limit");
            MessageDigest file=hash();long actual=0;
            try(InputStream in=Files.newInputStream(e.path,LinkOption.NOFOLLOW_LINKS)){
                for(int n;(n=in.read(buffer))!=-1;){actual+=n;if(actual>e.size||actual>MAX_CONTENT||actual>totalLimit-total)throw new IOException("generation input grew while hashing");file.update(buffer,0,n);}
            }
            if(actual!=e.size||!entry(root,e.path).equals(e))throw new IOException("generation input changed while hashing");
            field(content,e.name);content.update(file.digest());files++;total+=actual;
        }
        if(!inventory(root).equals(before))throw new IOException("generation input tree changed during hashing");
        if(files==0)throw new IOException("empty generation input");
        return new Snapshot(HexFormat.of().formatHex(content.digest()),HexFormat.of().formatHex(stamp.digest()),files,total);
    }
}
