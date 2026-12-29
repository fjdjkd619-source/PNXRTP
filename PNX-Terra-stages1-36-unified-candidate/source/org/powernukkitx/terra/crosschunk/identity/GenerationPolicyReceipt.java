package org.powernukkitx.terra.crosschunk.identity;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.FileAlreadyExistsException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.Arrays;
import java.util.Objects;

/**
 * Durable new-world policy identity sidecar. Intentionally not wired into the
 * production world lifecycle: the caller must independently prove a genuinely
 * new world, exact loaded pack/addons/config, and compatible engine semantics.
 * Never overwrites an existing receipt or accepts an unbound existing WAL.
 * The future caller must hold the exclusive world/journal lifecycle lock across
 * the new-world proof, receipt publication and first WAL creation; this helper
 * is not a substitute for that lock.
 */
public final class GenerationPolicyReceipt {
    private GenerationPolicyReceipt(){}
    private static final String POLICY="immutable-base-v1";
    private static final int MAX_BYTES=2048;
    public record Identity(String worldKeySha256,String packSha256,String addonsSha256,String configSha256,String engineSemanticsSha256){
        public Identity{for(String value:Arrays.asList(worldKeySha256,packSha256,addonsSha256,configSha256,engineSemanticsSha256))
            if(value==null||!value.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("generation receipt requires exact SHA256");}
        byte[] bytes(){
            return ("pnxterra-generation-policy-v1\n"+POLICY+"\n"+worldKeySha256+"\n"+packSha256+"\n"+addonsSha256+"\n"+configSha256+"\n"+engineSemanticsSha256+"\n").getBytes(StandardCharsets.US_ASCII);
        }
    }
    public enum Result{CREATED,REOPENED}
    private static void syncDirectory(Path directory)throws IOException{
        try(FileChannel channel=FileChannel.open(directory,StandardOpenOption.READ)){channel.force(true);}
    }
    private static void verify(Path receipt,Identity expected)throws IOException{
        if(!Files.isRegularFile(receipt,LinkOption.NOFOLLOW_LINKS)||Files.isSymbolicLink(receipt))throw new IOException("invalid generation policy receipt type");
        byte[] actual;
        try(var stream=Files.newInputStream(receipt,LinkOption.NOFOLLOW_LINKS)){actual=stream.readNBytes(MAX_BYTES+1);}
        if(actual.length>MAX_BYTES||!Arrays.equals(actual,expected.bytes()))throw new IOException("incompatible generation policy receipt; refusing world/journal mutation");
    }
    /** A legacy/default journal must never silently open a world bound to another
     * generation policy. Check existence without following even a dangling symlink;
     * ambiguous access failure is not absence. The actual journal calls this again
     * under its exclusive WAL lock before scratch cleanup or replay. */
    public static void requireLegacyUnbound(Path wal)throws IOException {
        Objects.requireNonNull(wal,"wal");
        Path receipt=wal.toAbsolutePath().normalize().resolveSibling(wal.getFileName()+".generation-policy");
        try {
            Files.readAttributes(receipt,java.nio.file.attribute.BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        }catch(java.nio.file.NoSuchFileException absent){return;}
        throw new IOException("Bound or malformed generation policy receipt; legacy journal open refused: "+receipt);
    }
    /** Verify an already published policy without creating or replacing it.
     * The journal calls this before opening and again under its exclusive WAL
     * lock. A bound open cannot silently choose legacy semantics or a receipt
     * belonging to a different world filename. No new-world proof is inferred.
     */
    public static void verifyBound(Path wal,Identity expected)throws IOException{
        Objects.requireNonNull(expected,"expected");wal=wal.toAbsolutePath().normalize();
        Path directory=wal.getParent();
        if(directory==null||Files.isSymbolicLink(directory)||!Files.isDirectory(directory,LinkOption.NOFOLLOW_LINKS)
                ||!directory.toRealPath().equals(directory))throw new IOException("trusted canonical journal directory required");
        String name=wal.getFileName().toString();
        if(!name.equals(expected.worldKeySha256()+".pnxterra.wal"))
            throw new IOException("generation policy world identity disagrees with WAL filename");
        try{
            var attrs=Files.readAttributes(wal,java.nio.file.attribute.BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
            if(!attrs.isRegularFile()||attrs.isSymbolicLink())throw new IOException("invalid bound WAL type");
        }catch(java.nio.file.NoSuchFileException absent){/* a prebound new WAL may not exist yet */}
        verify(directory.resolve(name+".generation-policy"),expected);
    }

    public static Result bind(Path wal,Identity expected,boolean independentlyProvenNewWorld)throws IOException{
        Objects.requireNonNull(expected,"expected");wal=wal.toAbsolutePath().normalize();
        Path directory=wal.getParent();if(directory==null||Files.isSymbolicLink(directory)||!Files.isDirectory(directory,LinkOption.NOFOLLOW_LINKS)||!directory.toRealPath().equals(directory))throw new IOException("trusted canonical journal directory required");
        String name=wal.getFileName().toString();
        if(!name.equals(expected.worldKeySha256()+".pnxterra.wal"))throw new IOException("generation policy world identity disagrees with WAL filename");
        if(Files.isSymbolicLink(wal)||Files.exists(wal,LinkOption.NOFOLLOW_LINKS)&&!Files.isRegularFile(wal,LinkOption.NOFOLLOW_LINKS))throw new IOException("invalid WAL type");
        Path receipt=directory.resolve(name+".generation-policy");
        if(Files.exists(receipt,LinkOption.NOFOLLOW_LINKS)){
            verify(receipt,expected);return Result.REOPENED;
        }
        if(!independentlyProvenNewWorld||Files.exists(wal,LinkOption.NOFOLLOW_LINKS))throw new IOException("unbound journal/world requires explicit audited migration; refusing new policy");
        // Hard link is an atomic no-clobber publication of a fully forced temp
        // inode. Unsupported filesystems refuse rather than fall back to overwrite.
        Path pending=Files.createTempFile(directory,".pnxterra-generation-policy-",".pending");
        try{
            try(FileChannel channel=FileChannel.open(pending,StandardOpenOption.WRITE,StandardOpenOption.TRUNCATE_EXISTING,LinkOption.NOFOLLOW_LINKS)){
                ByteBuffer buffer=ByteBuffer.wrap(expected.bytes());while(buffer.hasRemaining())channel.write(buffer);channel.force(true);
            }
            if(Files.exists(wal,LinkOption.NOFOLLOW_LINKS))throw new IOException("WAL appeared before policy publication");
            try{Files.createLink(receipt,pending);}
            catch(FileAlreadyExistsException raced){
                verify(receipt,expected);syncDirectory(directory);return Result.REOPENED;
            }
            syncDirectory(directory);verify(receipt,expected);
            return Result.CREATED;
        }finally{
            Files.deleteIfExists(pending);
            syncDirectory(directory);
        }
    }
}
