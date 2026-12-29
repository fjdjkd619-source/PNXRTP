package org.powernukkitx.terra.crosschunk.identity;

import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Set;

/** Offline validation utility only. Publishes a single receipt before first server
 * start for a separately constructed, exact disposable config-only world.
 * Do not use against a production world, migration or live server. */
public final class PrepareBoundImmutableFixture {
    private static void must(boolean condition,String reason)throws IOException{if(!condition)throw new IOException(reason);}
    private static Path directory(Path p)throws IOException{
        must(Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)&&p.toRealPath().equals(p),"canonical directory required: "+p);return p;
    }
    private static void exactChildren(Path dir,Set<String> names)throws IOException{
        directory(dir);try(var stream=Files.list(dir)){
            must(stream.map(p->p.getFileName().toString()).collect(java.util.stream.Collectors.toSet()).equals(names),"unexpected existing fixture data: "+dir);
        }
    }
    private static void absent(Path path)throws IOException{
        try{Files.readAttributes(path,java.nio.file.attribute.BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
        catch(NoSuchFileException ok){return;}
        throw new IOException("existing path refused: "+path);
    }
    private static String hash(String value)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));}
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("fresh-marked-root exact-core-jar known-seed");
        Path root=directory(Path.of(args[0]).toAbsolutePath().normalize()),core=Path.of(args[1]).toAbsolutePath().normalize();long seed=Long.parseLong(args[2]);
        Path marker=root.resolve(".pnxterra-fresh-world-diagnostic");
        must(Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.size(marker)<=8192&&Files.readString(marker).equals("pnxterra-fresh-test-v1\n"+root+"\n"),"exact disposable marker required");
        absent(root.resolve("server.lock"));exactChildren(root.resolve("worlds"),Set.of("world"));
        Path world=root.resolve("worlds/world");exactChildren(world,Set.of("config.json"));Path wc=world.resolve("config.json");
        must(Files.isRegularFile(wc,LinkOption.NOFOLLOW_LINKS)&&Files.size(wc)<=65536,"regular config-only world required");
        var config=JsonParser.parseString(Files.readString(wc)).getAsJsonObject();
        must(config.get("format").getAsString().equals("leveldb")&&config.get("enable").getAsBoolean(),"real leveldb Overworld config required");
        var g=config.getAsJsonObject("generators").getAsJsonObject("0");var dim=g.getAsJsonObject("dimensionData");var preset=g.getAsJsonObject("preset");
        must(g.get("name").getAsString().equals("terra")&&g.get("seed").getAsLong()==seed&&dim.get("dimensionId").getAsInt()==0&&dim.get("minHeight").getAsInt()==-64&&dim.get("maxHeight").getAsInt()==319&&preset.keySet().equals(Set.of("pack","structures"))&&preset.get("pack").getAsString().equals("overworld")&&preset.get("structures").getAsBoolean(),"exact generation fixture configuration required");
        Path plugins=directory(root.resolve("plugins")),adapter=plugins.resolve("PNX-Terra-1.0.0.jar"),data=directory(plugins.resolve("PNX-Terra"));
        Path journal=data.resolve("journal");absent(journal);
        must(!Files.isSameFile(core,adapter),"independent engine JARs required");
        var packs=LoadedGenerationInputs.capturePacks(data.resolve("packs")).orElseThrow(()->new IOException("exact single folder pack required"));
        var addons=LoadedGenerationInputs.captureAddons(data.resolve("addons")).orElseThrow(()->new IOException("exact addon input tree required"));
        must(addons.files()==37,"expected exact staging addon inventory of 37 files");
        var cfg=LoadedGenerationInputs.captureConfig(data.resolve("config.yml")).orElseThrow(()->new IOException("exact Terra config required"));
        var engine=new LoadedGenerationInputs.Engine(GenerationInputFingerprint.captureFile(core),GenerationInputFingerprint.captureFile(adapter));
        var e=new LoadedGenerationInputs.Evidence(packs,addons,cfg,engine);
        String key="world|"+seed+"|dimension=0",worldHash=hash(key);
        var identity=new GenerationPolicyReceipt.Identity(worldHash,e.packSha256(),e.addonsSha256(),e.configSha256(),e.engineSemanticsSha256());
        // Recheck stopped, config-only state immediately before publishing.
        exactChildren(world,Set.of("config.json"));absent(root.resolve("server.lock"));
        Files.createDirectory(journal);Path wal=journal.resolve(worldHash+".pnxterra.wal");
        must(GenerationPolicyReceipt.bind(wal,identity,true)==GenerationPolicyReceipt.Result.CREATED,"receipt not newly created");
        GenerationPolicyReceipt.verifyBound(wal,identity);absent(wal);
        System.out.printf("BOUND_IMMUTABLE_FIXTURE_PREPARED world=%s pack=%s addons=%s config=%s engine=%s; no WAL%n",key,e.packSha256(),e.addonsSha256(),e.configSha256(),e.engineSemanticsSha256());
    }
}
