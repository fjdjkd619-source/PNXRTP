package org.powernukkitx.terra.validation;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.resourcepacks.*;
import java.util.*;
import java.nio.file.*;
import java.security.*;
/** Server-only fixture: resolves two actual local packs twice and reads advertised-size chunks.
 * Does not simulate an authenticated client, send any packets or prove client stack priority/visuals. */
public final class OriginalOverlayStackProbe extends PluginBase {
    static final UUID BASE=UUID.fromString("3b7e1c92-5f4a-4d18-8b6c-2e9f7a1d4c55"), OVER=UUID.fromString("a5089043-4ad0-4566-aabf-839e1c4fb4f1");
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,this::check,5);}
    void check(){try{
        Path root=Path.of(".").toRealPath();String[] f=Files.readString(root.resolve(".pnxterra-resource-stack-test")).split("\n");
        if(f.length!=3||!f[0].equals("hearthglass-private-stack-v1")||!f[1].equals(root.toString())||!f[2].matches("[0-9a-f]{64}")
            ||!getServer().getIp().equals("127.0.0.1")||!getServer().getOnlinePlayers().isEmpty()||!getServer().hasWhitelist())throw new IllegalStateException("not isolated allow-listed fixture");
        ResourcePackManager m=getServer().getResourcePackManager();List<UUID> first=read(m,f[2],"boot");
        m.reloadPacks();List<UUID> second=read(m,f[2],"reload");
        getLogger().info("ORIGINAL_OVERLAY_SERVER_PASS bootOrder="+first+" reloadOrder="+second+" clientConnections=0 noVisualOrPrecedenceClaim=true");
    }catch(Throwable failure){getLogger().error("ORIGINAL_OVERLAY_SERVER_FAIL",failure);}}
    List<UUID> read(ResourcePackManager m,String overlayHash,String phase)throws Exception{
        var stack=m.getResourceStack();var found=new ArrayList<UUID>();int chunk=m.getMaxChunkSize();if(chunk<1024||chunk>4*1024*1024||stack.length!=2)throw new IllegalStateException("stack size or advertising budget "+stack.length+" / "+chunk);
        for(ResourcePack p:stack){
            UUID id=p.getPackId();if(!Set.of(BASE,OVER).contains(id)||found.contains(id)||m.getPackById(id)!=p)throw new IllegalStateException("unknown/duplicate/unresolvable pack");found.add(id);
            if(!p.getPackVersion().equals(id.equals(BASE)?"1.1.0":"1.0.0"))throw new IllegalStateException("version mismatch");
            var md=MessageDigest.getInstance("SHA-256");int count=0;long read=0;
            for(int offset=0;offset<p.getPackSize();offset+=chunk){
                byte[] b=p.getPackChunk(offset,chunk);if(b==null||b.length!=Math.min(chunk,p.getPackSize()-offset))throw new IllegalStateException("wrong chunk payload length");
                md.update(b);read+=b.length;count++;
            }
            String target=id.equals(BASE)?"8a744ea9fd8c403e52be7fcd4457d2b7e593cf606083b10548d49fb5891910b4":overlayHash;
            byte[] digest=md.digest();if(read!=p.getPackSize()||!Arrays.equals(digest,p.getSha256())||!HexFormat.of().formatHex(digest).equals(target))throw new IllegalStateException("advertisement vs byte stream");
            getLogger().info("ORIGINAL_OVERLAY_RESOURCE phase="+phase+" id="+id+" version="+p.getPackVersion()+" size="+read+" maxChunk="+chunk+" chunks="+count+" sha="+target);
        }return List.copyOf(found);
    }
}
