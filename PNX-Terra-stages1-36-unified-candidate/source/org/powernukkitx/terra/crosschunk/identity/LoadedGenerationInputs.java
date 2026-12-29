package org.powernukkitx.terra.crosschunk.identity;

import org.powernukkitx.terra.crosschunk.identity.GenerationInputFingerprint.Snapshot;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;

/** Opt-in read-only attestation of the files actually present across a real
 * platform load. It is not a new-world proof and never enables a generation
 * policy. The platform must bind the result to the exact loaded pack object.
 */
public final class LoadedGenerationInputs {
    private LoadedGenerationInputs(){}
    public record Packs(Snapshot parent,Snapshot overworld) {}
    public record Engine(Snapshot coreJar,Snapshot adapterJar) {}
    public record Evidence(Packs packs,Snapshot addons,Snapshot config,Engine engine) {
        public String packSha256(){return packs.overworld.contentSha256();}
        public String addonsSha256(){return addons.contentSha256();}
        public String configSha256(){return config.contentSha256();}
        public String engineSemanticsSha256(){
            try{
                var sha=MessageDigest.getInstance("SHA-256");
                String input="immutable-base-v1\0"+engine.coreJar.contentSha256()+"\0"+engine.adapterJar.contentSha256();
                return HexFormat.of().formatHex(sha.digest(input.getBytes(StandardCharsets.US_ASCII)));
            }catch(NoSuchAlgorithmException missing){throw new AssertionError(missing);}
        }
    }

    private static Path codeSource(Class<?> type)throws IOException{
        try{
            var domain=type.getProtectionDomain();var source=domain==null?null:domain.getCodeSource();
            if(source==null||source.getLocation()==null||!source.getLocation().getProtocol().equals("file"))
                throw new IOException("no concrete local code source");
            Path jar=Path.of(source.getLocation().toURI()).toAbsolutePath().normalize();
            if(!jar.getFileName().toString().endsWith(".jar"))throw new IOException("generation identity requires an actual JAR");
            return jar;
        }catch(java.net.URISyntaxException|IllegalArgumentException ex){throw new IOException("invalid code source",ex);}
    }

    public static Optional<Engine> captureEngine(Class<?> core,Class<?> adapter){
        try{
            Path c=codeSource(core),a=codeSource(adapter);
            if(c.equals(a))return Optional.empty(); // two independent audited components
            return Optional.of(new Engine(GenerationInputFingerprint.captureFile(c),GenerationInputFingerprint.captureFile(a)));
        }catch(IOException|RuntimeException unavailable){return Optional.empty();}
    }

    public static Optional<Snapshot> captureConfig(Path config){
        try{return Optional.of(GenerationInputFingerprint.captureFile(config));}
        catch(IOException|RuntimeException unavailable){return Optional.empty();}
    }

    public static Optional<Snapshot> captureAddons(Path addons){
        try{return Optional.of(GenerationInputFingerprint.capture(addons));}
        catch(IOException|RuntimeException unavailable){return Optional.empty();}
    }

    public static Optional<Packs> capturePacks(Path packs){
        try{
            packs=packs.toAbsolutePath().normalize();Path overworld=packs.resolve("OVERWORLD");
            if(!Files.isDirectory(overworld,LinkOption.NOFOLLOW_LINKS))return Optional.empty();
            var before=GenerationInputFingerprint.capturePackTree(packs);
            try(var children=Files.list(packs)){
                if(children.anyMatch(p->!p.equals(overworld)))return Optional.empty();
            }
            var inside=GenerationInputFingerprint.capturePackTree(overworld);
            var after=GenerationInputFingerprint.capturePackTree(packs);
            if(!before.equals(after))return Optional.empty();
            return Optional.of(new Packs(before,inside));
        }catch(IOException|RuntimeException unavailable){return Optional.empty();}
    }

    public static Optional<Evidence> complete(Optional<Packs> beforePacks,Optional<Snapshot> addonsDuringLoad,
            Optional<Snapshot> beforeConfig,Optional<Engine> beforeEngine,Path root,Class<?> core,Class<?> adapter){
        if(beforePacks.isEmpty()||addonsDuringLoad.isEmpty()||beforeConfig.isEmpty()||beforeEngine.isEmpty())
            return Optional.empty();
        if(!beforePacks.equals(capturePacks(root.resolve("packs")))
                ||!addonsDuringLoad.equals(captureAddons(root.resolve("addons")))
                ||!beforeConfig.equals(captureConfig(root.resolve("config.yml")))
                ||!beforeEngine.equals(captureEngine(core,adapter)))return Optional.empty();
        return Optional.of(new Evidence(beforePacks.orElseThrow(),addonsDuringLoad.orElseThrow(),beforeConfig.orElseThrow(),beforeEngine.orElseThrow()));
    }

    public static boolean revalidate(Evidence e,Path root,Class<?> core,Class<?> adapter){
        return complete(Optional.of(e.packs),Optional.of(e.addons),Optional.of(e.config),
                Optional.of(e.engine),root,core,adapter).isPresent();
    }
}
