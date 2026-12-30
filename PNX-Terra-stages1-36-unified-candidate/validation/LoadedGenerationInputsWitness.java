package org.powernukkitx.terra;

import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.identity.GenerationInputFingerprint;
import java.nio.file.*;

/** Actual platform load and reload, using only a disposable prepared Terra
 * fixture. No world creation, journal binding or stable policy activation. */
public final class LoadedGenerationInputsWitness {
    static void require(boolean good,String message){if(!good)throw new AssertionError(message);}
    static void replaceSameBytes(Path file)throws Exception{
        Path temp=Files.createTempFile(file.getParent(),"same-input-",".tmp");
        Files.copy(file,temp,StandardCopyOption.REPLACE_EXISTING);
        Files.move(temp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
    }
    public static void main(String[] args)throws Exception{
        require((args.length==1||args.length==2&&args[1].equals("--engine-control"))&&Boolean.getBoolean("pnx.terra.captureGenerationIdentity"),"opt-in exact pack SHA required");
        Registries.BLOCK.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var entries=platform.getConfigRegistry().entries();
        require(entries.size()==1,"one pack required");
        var first=entries.iterator().next();
        var original=platform.verifiedGenerationInputs(first).orElseThrow(()->new AssertionError("actual loaded pack has no verified identity"));
        require(original.packSha256().equals(args[0]),"exact pack must match expected");
        var root=platform.getDataFolder().toPath();
        require(original.configSha256().equals(GenerationInputFingerprint.captureFile(root.resolve("config.yml")).contentSha256()),"config hash");
        require(original.addonsSha256().equals(GenerationInputFingerprint.capture(root.resolve("addons")).contentSha256()),"addon hash");
        require(original.equals(platform.verifiedGenerationInputs(first).orElseThrow()),"revalidation differs");
        System.out.printf("LOADED_GENERATION_IDENTITY_PACK_PASS pack=%s addons=%s config=%s core=%s adapter=%s semantics=%s%n",
                original.packSha256(),original.addonsSha256(),original.configSha256(),original.engine().coreJar().contentSha256(),
                original.engine().adapterJar().contentSha256(),original.engineSemanticsSha256());
        if(args.length==2){
            // The caller must pass a private disposable copy of the adapter
            // under the fixture parent, not the clean build artifact.
            Path adapterJar=Path.of(PNXPlatform.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
            Path allowed=Path.of("").toRealPath().getParent().resolve("jars");
            require(adapterJar.startsWith(allowed)&&Files.isRegularFile(adapterJar,LinkOption.NOFOLLOW_LINKS),"engine control requires disposable JAR copy");
            replaceSameBytes(adapterJar);
            require(platform.verifiedGenerationInputs(first).isEmpty(),"replaced loaded engine accepted");
            require(platform.reload(),"ordinary reload after same-byte engine replacement");
            var newer=platform.getConfigRegistry().entries().iterator().next();
            require(platform.verifiedGenerationInputs(newer).isEmpty(),"reload re-attested replaced engine without loading classes");
            System.out.println("LOADED_GENERATION_ENGINE_REPLACEMENT_REFUSED beforeAndAfterReload=1");
            return;
        }
        // A byte-identical pack replacement invalidates the actual loaded
        // object, even though its content digest remains exactly the same.
        replaceSameBytes(root.resolve("packs/OVERWORLD/pack.yml"));
        require(platform.verifiedGenerationInputs(first).isEmpty(),"same-byte pack replacement accepted");
        require(platform.reload(),"actual pack reload");
        var packReloaded=platform.getConfigRegistry().entries().iterator().next();
        require(packReloaded!=first&&platform.verifiedGenerationInputs(first).isEmpty(),"stale pack object accepted");
        var packEvidence=platform.verifiedGenerationInputs(packReloaded).orElseThrow(()->new AssertionError("reloaded pack not attested"));
        require(original.packSha256().equals(packEvidence.packSha256())
                &&!original.packs().overworld().loadStampSha256().equals(packEvidence.packs().overworld().loadStampSha256()),"same-byte pack identity changed incorrectly");
        // A byte-identical config replacement must invalidate the old loaded
        // attestation even though its content digest is still the same.
        replaceSameBytes(root.resolve("config.yml"));
        require(platform.verifiedGenerationInputs(packReloaded).isEmpty(),"same-byte config replacement accepted");
        require(platform.reload(),"actual config reload");
        var second=platform.getConfigRegistry().entries().iterator().next();
        require(second!=packReloaded&&platform.verifiedGenerationInputs(packReloaded).isEmpty(),"stale pack object accepted");
        var reloaded=platform.verifiedGenerationInputs(second).orElseThrow(()->new AssertionError("new real reload not attested"));
        require(original.packSha256().equals(reloaded.packSha256())&&original.configSha256().equals(reloaded.configSha256()),"same bytes should keep content identity");
        require(!original.config().loadStampSha256().equals(reloaded.config().loadStampSha256()),"same-byte replacement stamp unchanged");
        // A reload does not reload addons. An identical-byte replacement of
        // a native addon invalidates the previously loaded code provenance.
        Path addon;
        try(var files=Files.list(root.resolve("addons"))){
            addon=files.filter(Files::isRegularFile).filter(p->p.toString().endsWith(".jar")).sorted().findFirst().orElseThrow();
        }
        replaceSameBytes(addon);
        require(platform.verifiedGenerationInputs(second).isEmpty(),"replaced loaded addon accepted");
        require(platform.reload(),"ordinary reload should remain possible");
        var third=platform.getConfigRegistry().entries().iterator().next();
        require(platform.verifiedGenerationInputs(third).isEmpty(),"reload incorrectly attested replaced addon without reloading");
        System.out.println("LOADED_GENERATION_IDENTITY_CONTROLS_PASS packSameBytes=1 configSameBytes=1 reloadNewObject=1 staleObjectRefused=1 addonReplacementRefused=1 noPolicySelection");
    }
}
