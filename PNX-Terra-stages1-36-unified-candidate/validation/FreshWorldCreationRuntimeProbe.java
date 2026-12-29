package org.powernukkitx.terra.validation;

import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.format.LevelConfig;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.utils.JSONUtils;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Actual standalone Core, only a new marked disposable server fixture. */
public final class FreshWorldCreationRuntimeProbe extends PluginBase {
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{verify();}catch(Throwable error){getLogger().error("FRESH_WORLD_RUNTIME_FAILURE",error);}
    },1);}
    void verify()throws Exception{
        require(Files.readString(Path.of(".fresh-world-creation-fixture")).equals("fresh-world-creation-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"not a fresh marked fixture");
        var cfg=new LevelConfig("leveldb",true,Map.of(0,new LevelConfig.GeneratorConfig("flat",20261228L,false,LevelConfig.AntiXrayMode.LOW,true,DimensionEnum.OVERWORLD.getDimensionData(),Map.of())));
        Path worlds=Path.of(getServer().getDataPath()).resolve("worlds");
        byte[] raw=(JSONUtils.toPretty(cfg)+"\n  \n").getBytes(StandardCharsets.UTF_8);
        int negative=0;
        for(String marker:new String[]{"level.dat","level.dat_old","db","unknown-backup"}){
            String name="fresh-guard-refusal-"+negative;
            Path root=Files.createDirectory(worlds.resolve(name));
            Path config=Files.write(root.resolve("config.json"),raw);
            Path old=root.resolve(marker);
            if(marker.equals("db"))Files.createDirectory(old);else Files.writeString(old,"recoverable old fixture data");
            require(!getServer().generateLevel(name,cfg),"accepted uncertain old "+marker);
            require(Arrays.equals(raw,Files.readAllBytes(config)),"rewrote prior config");
            if(marker.equals("db")){try(var children=Files.list(old)){require(children.findAny().isEmpty(),"mutated empty db");}}
            else {require(Files.readString(old).equals("recoverable old fixture data"),"mutated prior data");require(!Files.exists(root.resolve("db")),"created db");}
            negative++;
        }
        Path absentConfig=Files.createDirectory(worlds.resolve("fresh-guard-no-config"));
        Files.writeString(absentConfig.resolve("level.dat_old"),"old backup");
        require(!getServer().generateLevel("fresh-guard-no-config",cfg)&&!Files.exists(absentConfig.resolve("config.json"))&&!Files.exists(absentConfig.resolve("db")),"created config or db over backup");negative++;
        Path link=Files.createDirectory(worlds.resolve("fresh-guard-link"));Files.createSymbolicLink(link.resolve("config.json"),worlds.resolve("does-not-exist"));
        require(!getServer().generateLevel("fresh-guard-link",cfg)&&Files.isSymbolicLink(link.resolve("config.json"))&&!Files.exists(link.resolve("db")),"accepted dangling config");negative++;
        String positive="fresh-guard-positive";Path preconfigured=Files.createDirectory(worlds.resolve(positive));Files.write(preconfigured.resolve("config.json"),raw);
        require(getServer().generateLevel(positive,cfg),"pristine preconfigured storage refused");
        require(Files.isRegularFile(preconfigured.resolve("level.dat"))&&Files.isDirectory(preconfigured.resolve("db")),"real storage not created");
        require(Arrays.equals(raw,Files.readAllBytes(preconfigured.resolve("config.json"))),"pristine config bytes changed");
        // A direct second generate attempt, even before a normal load, must not
        // reinitialize the now existing DB. Ordinary load/restart is distinct.
        require(!getServer().generateLevel(positive,cfg),"regenerated existing positive world");negative++;
        getLogger().info("FRESH_WORLD_RUNTIME_PASS native provider creation=1, refusals="+negative+", prior metadata and config bytes preserved");
    }
}
