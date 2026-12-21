package fantasy.commands;

import java.util.*;
import org.powernukkitx.Player;
import org.powernukkitx.command.Command;
import org.powernukkitx.command.CommandSender;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.TerraGenerator;
import org.powernukkitx.terra.delegate.PNXServerWorld;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.block.state.BlockState;

public final class FantasyCommands extends PluginBase {
    private static final int PAGE = 15;
    private static final int LIMIT = 100000;
    private long lastGeneration;

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        if (!(sender instanceof Player p)) {
            sender.sendMessage("Run this command in a Terra world.");
            return true;
        }
        if (!(p.getLevel().getGenerator() instanceof TerraGenerator generator)) {
            p.sendMessage("This world does not use Terra.");
            return true;
        }
        var registry = generator.getConfigPack().getRegistry(Structure.class);
        var ids = registry.keys().stream().map(k -> k.getID())
                .filter(id -> id.startsWith("fantasy_")).distinct().sorted().toList();
        if (command.getName().equalsIgnoreCase("fantasylist")) {
            int page;
            try { page = args.length == 0 ? 1 : Integer.parseInt(args[0]); }
            catch (NumberFormatException e) { return false; }
            int pages = Math.max(1, (ids.size() + PAGE - 1) / PAGE);
            if (page < 1 || page > pages) { p.sendMessage("Page: 1-" + pages); return true; }
            p.sendMessage("Fantasy structures: " + ids.size() + " | " + page + "/" + pages);
            ids.subList(Math.min(ids.size(), (page - 1) * PAGE), Math.min(ids.size(), page * PAGE))
                .forEach(p::sendMessage);
            return true;
        }
        if (args.length < 1 || args.length > 2) return false;
        String id = args[0].toLowerCase(Locale.ROOT);
        if (!id.startsWith("fantasy_")) id = "fantasy_" + id;
        if (!ids.contains(id)) { p.sendMessage("Unknown structure. Use /fantasylist"); return true; }
        if (System.nanoTime() - lastGeneration < 10_000_000_000L && lastGeneration != 0) {
            p.sendMessage("Wait 10 seconds between generations."); return true;
        }
        try {
            long seed = args.length == 2 ? Long.parseLong(args[1]) : new Random().nextLong();
            var structure = registry.getByID(id).orElseThrow();
            int x = p.getFloorX(), y = p.getFloorY(), z = p.getFloorZ();
            var level = p.getLevel();
            var origin = level.getChunkIfLoaded(x >> 4, z >> 4);
            if (origin == null || !origin.isGenerated()) {
                p.sendMessage("Origin chunk must be generated."); return true;
            }
            var world = new PNXServerWorld(generator, level) {
                int writes;
                @Override public void setBlockState(int bx, int by, int bz, BlockState state, boolean physics) {
                    if (++writes > LIMIT || Math.abs((long) bx-x)>128 || Math.abs((long) bz-z)>128
                        || by < getMinHeight() || by >= getMaxHeight())
                        throw new IllegalStateException("Structure exceeds generation limits");
                    var chunk = level.getChunkIfLoaded(bx >> 4, bz >> 4);
                    if (chunk == null || !chunk.isGenerated())
                        throw new IllegalStateException("Explore surrounding chunks first");
                    super.setBlockState(bx, by, bz, state, physics);
                }
            };
            lastGeneration = System.nanoTime();
            if (!structure.generate(Vector3Int.of(x,y,z), world, new Random(seed), Rotation.NONE)) {
                p.sendMessage("Structure rejected placement."); return true;
            }
            world.apply(origin);
            p.sendMessage("Generated " + id + " at " + x + " " + y + " " + z);
        } catch (Exception e) {
            p.sendMessage("Generation failed: " + e.getMessage());
            getLogger().warning("Fantasy generation failed: " + e);
        }
        return true;
    }
}
