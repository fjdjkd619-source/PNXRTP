package org.powernukkitx.terra.crosschunk.identity;

import java.io.IOException;
import java.io.RandomAccessFile;
import java.nio.file.*;
import java.util.*;

public final class LargePackFingerprintContract {
    static final long M=1024L*1024;
    interface Check {void run()throws Exception;}
    static void must(boolean pass,String msg){if(!pass)throw new AssertionError(msg);}
    static void reject(Check check,String message)throws Exception{
        try{check.run();throw new AssertionError("accepted "+message);}catch(IOException expected){}
    }
    static void length(Path p,long size)throws Exception {
        try(var f=new RandomAccessFile(p.toFile(),"rw")){f.setLength(size);}
    }
    public static void main(String[] args)throws Exception {
        var actual=Path.of(args[0]);var expected=args[1];
        must(Files.isDirectory(actual.resolve("OVERWORLD")),"actual single folder pack root required");
        var snapshot=LoadedGenerationInputs.capturePacks(actual).orElseThrow();
        must(snapshot.overworld().contentSha256().equals(expected)&&snapshot.overworld().files()==1781
                &&snapshot.overworld().bytes()==220885035,"real hash differs");
        must(snapshot.equals(LoadedGenerationInputs.capturePacks(actual).orElseThrow()),"actual repeat changed");
        reject(()->GenerationInputFingerprint.capture(actual.resolve("OVERWORLD")),"generic >128 MiB tree");
        Path root=Files.createDirectory(Path.of(args[2]));
        Path packs=Files.createDirectory(root.resolve("packs")),world=Files.createDirectory(packs.resolve("OVERWORLD"));
        // Sparse files are created only in the new disposable test directory.
        Path a=world.resolve("a"),b=world.resolve("b");length(a,70*M);length(b,70*M);
        reject(()->GenerationInputFingerprint.capture(world),"generic aggregate limit");
        var sa=LoadedGenerationInputs.capturePacks(packs).orElseThrow();
        must(sa.overworld().bytes()==140*M,"wrong sparse snapshot");
        must(sa.equals(LoadedGenerationInputs.capturePacks(packs).orElseThrow()),"sparse repeat differs");
        Path replacement=world.resolve("replacement");length(replacement,70*M);
        Files.move(replacement,b,StandardCopyOption.REPLACE_EXISTING);
        var sb=LoadedGenerationInputs.capturePacks(packs).orElseThrow();
        must(sa.overworld().contentSha256().equals(sb.overworld().contentSha256())
               &&!sa.overworld().loadStampSha256().equals(sb.overworld().loadStampSha256()),"same-byte replacement missed");
        try(var f=new RandomAccessFile(b.toFile(),"rw")){f.seek(70*M-1);f.write(1);}
        var sc=LoadedGenerationInputs.capturePacks(packs).orElseThrow();
        must(!sc.overworld().contentSha256().equals(sb.overworld().contentSha256()),"changed content accepted");
        Path link=world.resolve("link");Files.createSymbolicLink(link,a);
        must(LoadedGenerationInputs.capturePacks(packs).isEmpty(),"symlink accepted");
        Files.delete(link);
        Path extra=Files.createDirectory(packs.resolve("EXTRA"));must(LoadedGenerationInputs.capturePacks(packs).isEmpty(),"extra pack allowed");
        Files.delete(extra);
        length(a,128*M+1);
        must(LoadedGenerationInputs.capturePacks(packs).isEmpty(),"single-file cap lost");
        reject(()->GenerationInputFingerprint.captureFile(a),"single-file cap");
        length(a,128*M);length(b,128*M);
        Path c=world.resolve("c"),d=world.resolve("d"),e=world.resolve("e");
        length(c,128*M);length(d,128*M);length(e,1);
        reject(()->GenerationInputFingerprint.capturePackTree(world),"aggregate >512 MiB");
        for(var p:List.of(a,b,c,d,e))Files.delete(p);Files.delete(world);Files.delete(packs);Files.delete(root);
        System.out.printf("LARGE_PACK_FINGERPRINT_PASS exactPack=%s files=%d bytes=%d streamed16KiB default128 file128 pack512 controls=9%n",
                snapshot.overworld().contentSha256(),snapshot.overworld().files(),snapshot.overworld().bytes());
    }
}
