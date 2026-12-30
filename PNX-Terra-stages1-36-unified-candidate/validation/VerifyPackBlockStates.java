import static org.powernukkitx.block.property.CommonBlockProperties.*;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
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
    /** Native growth schema is eight-valued, but flower/leaf placement amount is only 1..4. */
    private static void verifyFlowerGrowth(PNXWorldHandle world) {
        int count = 0;
        for (String kind : List.of("wildflowers", "leaf_litter", "pink_petals")) {
            String id = "minecraft:" + kind;
            String key = kind.equals("leaf_litter") ? "segment_amount" : "flower_amount";
            for (String facing : List.of("north", "east", "south", "west")) {
                for (int amount = 1; amount <= 4; amount++) {
                    String in = id + "[facing=" + facing + "," + key + "=" + amount + "]";
                    var state = world.createBlockState(in);
                    String reverse = state.getAsString(true);
                    require(reverse.contains(key + "=" + amount) && reverse.contains("facing=" + facing)
                                    && !reverse.contains("age="), "incorrect flower reverse alias: " + reverse);
                    require(raw(state).equals(raw(world.createBlockState(reverse))), "flower round trip: " + in);
                    require(raw(state).equals(raw(world.createBlockState(id + "[minecraft:cardinal_direction="
                            + facing + ",growth=" + (amount - 1) + "]"))), "wrong native growth: " + in);
                    count++;
                }
            }
            // Preserve uncommon native states with no defined Java amount rather than guessing.
            for (int growth = 4; growth <= 7; growth++) {
                var state = world.createBlockState(id + "[growth=" + growth + "]");
                String reverse = state.getAsString(true);
                require(reverse.contains("growth=" + growth)
                        && raw(state).equals(raw(world.createBlockState(reverse))), "wrong native growth: " + reverse);
                count++;
            }
            for (String invalid : List.of(key + "=0", key + "=5", "age=3")) {
                rejects(world, id + "[" + invalid + "]");
            }
        }
        for (int age = 0; age < 8; age++) {
            var state = world.createBlockState("minecraft:wheat[age=" + age + "]");
            require(state.getAsString(true).contains("age=" + age), "crop age alias regression");
        }
        System.out.printf("FLOWER_GROWTH_PASS state_roundtrips=%d crop=8 rejected=9%n", count);
    }

    private static void verifyVineMasks(PNXWorldHandle world) {
        var faces = List.of("south", "west", "north", "east");
        for (int mask = 0; mask < 16; mask++) {
            var props = new StringJoiner(",", "minecraft:vine[", "]");
            for (int bit = 0; bit < 4; bit++) props.add(faces.get(bit) + "=" + ((mask & (1 << bit)) != 0));
            var state = world.createBlockState(props.toString());
            require(raw(state).getPropertyValue(VINE_DIRECTION_BITS) == mask, "vine mask order: " + props);
            String reverse = state.getAsString(true);
            require(!reverse.contains("vine_direction_bits") && raw(state).equals(raw(world.createBlockState(reverse))), "vine reverse: " + reverse);
            require(raw(state).equals(raw(world.createBlockState("minecraft:vine[vine_direction_bits=" + mask + "]"))), "native vine mask: " + mask);
        }
        rejects(world, "minecraft:vine[vine_direction_bits=16]");
        rejects(world, "minecraft:vine[north=maybe]");
        rejects(world, "minecraft:vine[vine_direction_bits=0,north=true]");
        System.out.println("VINE_MASK_PASS masks=16 native_and_canonical=32 rejected=3");
    }

    private static void verifyNonlinearCropGrowth(PNXWorldHandle world) {
        Map<String, int[]> mappings = Map.of(
                "beetroots", new int[]{0, 3, 4, 7}, "pitcher_crop", new int[]{0, 1, 3, 5, 7},
                "torchflower_crop", new int[]{0, 4}, "sweet_berry_bush", new int[]{0, 1, 2, 3},
                "shelf_mushroom", new int[]{0, 1});
        int count = 0;
        for (var entry : mappings.entrySet()) {
            String id = "minecraft:" + entry.getKey();
            int[] growth = entry.getValue();
            for (int age = 0; age < growth.length; age++) {
                var state = world.createBlockState(id + "[age=" + age + "]");
                int value = ((Number)raw(state).getBlockPropertyValues().stream()
                        .filter(v -> v.getPropertyType().getName().equals("growth")).findFirst().orElseThrow().getValue()).intValue();
                String reverse = state.getAsString(true);
                require(value == growth[age] && reverse.contains("age=" + age), "wrong crop mapping " + id + " age=" + age);
                require(raw(state).equals(raw(world.createBlockState(reverse))), "crop reverse changed native state " + id);
                require(raw(state).equals(raw(world.createBlockState(id + "[growth=" + value + "]"))), "crop native state changed " + id);
                count++;
            }
            rejects(world, id + "[age=" + growth.length + "]");
        }
        System.out.printf("CROP_AGE_PASS exact=%d rejected=5%n", count);
    }

    public static void main(String[] args) throws Exception {
        Registries.BLOCK.init();
        var world = new PNXWorldHandle();
        verifyFlowerGrowth(world);
        verifyVineMasks(world);
        verifyNonlinearCropGrowth(world);
        boolean reverseAudit = args.length == 2 && args[1].equals("--verify-reverse");
        int count = 0, rejected = 0;
        for (String id : Files.readAllLines(Path.of(args[0]))) {
            try {
                var state = world.createBlockState(id);
                if (reverseAudit) {
                    String reverse = state.getAsString(true);
                    if (!raw(state).equals(raw(world.createBlockState(reverse)))) {
                        throw new IllegalStateException("native state changed: " + reverse);
                    }
                }
                count++;
            } catch (RuntimeException error) { System.err.println(id + ": " + error); rejected++; }
        }
        if (reverseAudit) System.out.printf("REVERSE_AUDIT states=%d pass=%d fail=%d%n", count+rejected,count,rejected);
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
