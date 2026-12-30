package org.powernukkitx.terra.crosschunk.identity;

import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Set;

/** Offline opt-in preparation for one NEW version-bound Overworld. No automatic
 * migration, no existing world database, no live server, no test-only marker
 * or heap bypass. The ordinary runtime independently revalidates exact loaded
 * inputs and will refuse on drift. */
public final class PrepareNewImmutableWorld {
    private static void must(boolean condition,String reason)throws IOException{if(!condition)throw new IOException(reason);}
    private static Path directory(Path p)throws IOException{must(Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)&&p.toRealPath().equals(p),"canonical directory required: "+p);return p;}
    private static Path regular(Path p)throws IOException{must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&p.toRealPath().equals(p),"canonical regular file required: "+p);return p;}
    private static void exactChildren(Path dir,Set<String> names)throws IOException{directory(dir);try(var stream=Files.list(dir)){must(stream.map(p->p.getFileName().toString()).collect(java.util.stream.Collectors.toSet()).equals(names),"existing world data refused: "+dir);}}
    private static void absent(Path path)throws IOException{try{Files.readAttributes(path,java.nio.file.attribute.BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}catch(NoSuchFileException ok){return;}throw new IOException("existing path refused: "+path);}
    private static String hash(String value)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));}
    public static void main(String[] args)throws Exception{
        if(args.length!=3||!args[0].equals("new-world-immutable-base-v1"))throw new IllegalArgumentException("new-world-immutable-base-v1 canonical-server-root expected-seed");
        Path root=directory(Path.of(args[1]).toAbsolutePath().normalize());long seed=Long.parseLong(args[2]);
        absent(root.resolve("server.lock"));exactChildren(root.resolve("worlds"),Set.of("world"));Path world=root.resolve("worlds/world");exactChildren(world,Set.of("config.json"));Path wc=regular(world.resolve("config.json"));must(Files.size(wc)<=65536,"bounded config-only new world required");
        var config=JsonParser.parseString(Files.readString(wc)).getAsJsonObject();must(config.get("format").getAsString().equals("leveldb")&&config.get("enable").getAsBoolean(),"real leveldb Overworld required");var g=config.getAsJsonObject("generators").getAsJsonObject("0");var dim=g.getAsJsonObject("dimensionData");var preset=g.getAsJsonObject("preset");
        must(g.get("name").getAsString().equals("terra")&&g.get("seed").getAsLong()==seed&&dim.get("dimensionId").getAsInt()==0&&dim.get("minHeight").getAsInt()==-64&&dim.get("maxHeight").getAsInt()==319&&preset.keySet().equals(Set.of("pack","structures","generation-policy"))&&preset.get("pack").getAsString().equals("overworld")&&preset.get("structures").getAsBoolean()&&preset.get("generation-policy").getAsString().equals("immutable-base-v1"),"exact explicit versioned new-world config required");
        Path core=regular(directory(root.resolve("engine")).resolve("powernukkitx.jar")),plugins=directory(root.resolve("plugins")),adapter=regular(plugins.resolve("PNX-Terra-1.0.0.jar")),data=directory(plugins.resolve("PNX-Terra"));Path journal=data.resolve("journal");absent(journal);must(!Files.isSameFile(core,adapter),"independent exact engine JARs required");
        var packs=LoadedGenerationInputs.capturePacks(data.resolve("packs")).orElseThrow(()->new IOException("exact single folder pack required"));var addons=LoadedGenerationInputs.captureAddons(data.resolve("addons")).orElseThrow(()->new IOException("exact addon input tree required"));must(addons.files()==37,"expected exact staging addon inventory of 37 files");var cfg=LoadedGenerationInputs.captureConfig(data.resolve("config.yml")).orElseThrow(()->new IOException("exact Terra config required"));var engine=new LoadedGenerationInputs.Engine(GenerationInputFingerprint.captureFile(core),GenerationInputFingerprint.captureFile(adapter));var e=new LoadedGenerationInputs.Evidence(packs,addons,cfg,engine);
        String key="world|"+seed+"|dimension=0",worldHash=hash(key);var identity=new GenerationPolicyReceipt.Identity(worldHash,e.packSha256(),e.addonsSha256(),e.configSha256(),e.engineSemanticsSha256());
        // Recheck stopped config-only state immediately before publishing. The
        // receipt is a one-time operator action, never created by normal startup.
        exactChildren(world,Set.of("config.json"));absent(root.resolve("server.lock"));absent(journal);Files.createDirectory(journal);Path wal=journal.resolve(worldHash+".pnxterra.wal");must(GenerationPolicyReceipt.bind(wal,identity,true)==GenerationPolicyReceipt.Result.CREATED,"receipt not newly created");GenerationPolicyReceipt.verifyBound(wal,identity);absent(wal);
        System.out.printf("IMMUTABLE_BASE_V1_NEW_WORLD_PREPARED world=%s pack=%s addons=%s config=%s engine=%s; no WAL%n",key,e.packSha256(),e.addonsSha256(),e.configSha256(),e.engineSemanticsSha256());
    }
}
