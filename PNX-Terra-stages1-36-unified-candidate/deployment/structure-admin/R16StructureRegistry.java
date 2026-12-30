package org.powernukkitx.terra.admin;

import com.dfsek.terra.api.structure.Structure;
import java.util.List;
import org.powernukkitx.command.Command;
import org.powernukkitx.command.CommandSender;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.PNXPlatform;

/** Separate optional op-only reader. No chunk access, generation, world writes, or acquisition. */
public final class R16StructureRegistry extends PluginBase {
    @Override public boolean onCommand(CommandSender sender,Command command,String label,String[] args){
        if(!"r16structures".equalsIgnoreCase(command.getName()))return false;
        try {
            for(String line:RegistryPage.render(sender.hasPermission(RegistryPage.PERMISSION),args,R16StructureRegistry::keys))
                sender.sendMessage(line);
        } catch(IllegalStateException unavailable) {
            getLogger().warning("R16 structure list unavailable: "+unavailable.getMessage());
            sender.sendMessage("R16 structure list unavailable; see server log.");
        }
        return true;
    }
    private static List<String> keys(){
        var packs=PNXPlatform.getInstance().getConfigRegistry().entries();
        if(packs.size()!=1)throw new IllegalStateException("Exactly one initialized Terra pack is required");
        var keys=packs.iterator().next().getRegistry(Structure.class).keys();
        if(keys.size()>RegistryPage.MAX_ENTRIES)throw new IllegalStateException("Registry too large");
        return keys.stream().map(Object::toString).toList();
    }
}
