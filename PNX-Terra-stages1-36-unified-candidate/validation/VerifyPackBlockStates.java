import static org.powernukkitx.block.property.CommonBlockProperties.*;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.StringJoiner;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.handles.PNXWorldHandle;

/** Run with the assembled Core and adapter JARs, not mock state schemas or test doubles. */
public final class VerifyPackBlockStates {
    private static org.powernukkitx.block.BlockState raw(com.dfsek.terra.api.block.state.BlockState state) {
        return (org.powernukkitx.block.BlockState) state.getHandle();
    }
    private static void require(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
    private static void rejects(PNXWorldHandle world, String state) {
        try { world.createBlockState(state); }
        catch (IllegalArgumentException expected) { return; }
        throw new AssertionError("Invalid property accepted: " + state);
    }
    public static void main(String[] args) throws Exception {
        Registries.BLOCK.init();
        var world = new PNXWorldHandle();
        int count = 0, rejected = 0;
        for (String id : Files.readAllLines(Path.of(args[0]))) {
            try { world.createBlockState(id); count++; }
            catch (RuntimeException error) { System.err.println(id + ": " + error); rejected++; }
        }
        require(rejected == 0, "registered states: " + count + " valid; " + rejected + " rejected");
        for (String kind : List.of("suspicious_sand", "suspicious_gravel")) {
            for (int i = 0; i < 4; i++) {
                String id = "minecraft:" + kind + "[dusted=" + i + "]";
                var state = world.createBlockState(id);
                require(raw(state).getPropertyValue(BRUSHED_PROGRESS) == i, id + " wrong progress");
                require(!raw(state).getPropertyValue(HANGING), id + " altered omitted hanging");
                require(state.getAsString(true).contains("dusted=" + i), id + " reverse alias missing");
                require(raw(state).equals(raw(world.createBlockState(state.getAsString(true)))), id + " not reversible");
            }
            rejects(world, "minecraft:" + kind + "[dusted=4]");
        }
        var faces = List.of("down", "up", "south", "west", "north", "east");
        for (String kind : List.of("resin_clump", "sculk_vein", "glow_lichen")) {
            for (int mask = 0; mask < 64; mask++) {
                var props = new StringJoiner(",", "minecraft:" + kind + "[", "]");
                for (int bit = 0; bit < 6; bit++) props.add(faces.get(bit) + "=" + ((mask & (1 << bit)) != 0));
                var state = world.createBlockState(props.toString());
                require(raw(state).getPropertyValue(MULTI_FACE_DIRECTION_BITS) == mask, props + " wrong bit order");
                String reverse = state.getAsString(true);
                require(!reverse.contains("multi_face_direction_bits") && raw(state).equals(raw(world.createBlockState(reverse))),
                        props + " lost mask in Terra serialization: " + reverse);
                require(raw(state).equals(raw(world.createBlockState("minecraft:" + kind + "[multi_face_direction_bits=" + mask + "]"))),
                        props + " broke preexisting native mask");
            }
            rejects(world, "minecraft:" + kind + "[north=maybe]");
            rejects(world, "minecraft:" + kind + "[multi_face_direction_bits=64]");
            rejects(world, "minecraft:" + kind + "[north=true,multi_face_direction_bits=0]");
        }
        require(raw(world.createBlockState("minecraft:oak_log")).equals(Registries.BLOCK.getBlockProperties("minecraft:oak_log").getDefaultState()),
                "bare log must retain the registered default");
        require(world.createBlockState("minecraft:oak_stairs[facing=north]").getAsString(true).contains("shape=straight"),
                "partial stairs must retain their default corner");
        System.out.printf("%d inventory states, 8 brush-progress round trips, 192 multiface round trips, registered defaults and rejection controls: PASS%n", count);
    }
}
