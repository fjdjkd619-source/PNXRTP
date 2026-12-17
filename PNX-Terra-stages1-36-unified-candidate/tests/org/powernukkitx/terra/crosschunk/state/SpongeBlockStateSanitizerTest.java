package org.powernukkitx.terra.crosschunk.state;

public final class SpongeBlockStateSanitizerTest {
    public static void main(String[] args) {
        check("minecraft:chest{LootTable:'chests/simple_dungeon'}",
                "minecraft:chest");
        check("minecraft:suspicious_sand{LootTable:'archaeology/desert_pyramid'}[axis=y]",
                "minecraft:suspicious_sand[axis=y]");
        split("minecraft:suspicious_sand{LootTable:'archaeology/desert_pyramid'}[axis=y]",
                "minecraft:suspicious_sand[axis=y]", "{LootTable:'archaeology/desert_pyramid'}");
        split("minecraft:chest[facing=north]{Items:[{id:'minecraft:diamond',Count:1b}]}",
                "minecraft:chest[facing=north]", "{Items:[{id:'minecraft:diamond',Count:1b}]}");
        split("minecraft:chest{Items:[]}[facing=east]", "minecraft:chest[facing=east]", "{Items:[]}");
        check("minecraft:chest[facing=north]{Items:[{id:'minecraft:diamond',Count:1b}]}",
                "minecraft:chest[facing=north]");
        check("minecraft:stone[axis=y]", "minecraft:stone[axis=y]");
        boolean rejected = false;
        try {
            SpongeBlockStateSanitizer.stripBlockEntityNbt("minecraft:chest{LootTable:'unfinished'");
        } catch (IllegalArgumentException expected) {
            rejected = true;
        }
        if (!rejected) throw new AssertionError("unterminated SNBT payload was accepted");
        rejected = false;
        try {
            SpongeBlockStateSanitizer.splitBlockEntityNbt("minecraft:chest{Items:[]}{LootTable:'chests/simple_dungeon'}");
        } catch (IllegalArgumentException expected) {
            rejected = true;
        }
        if (!rejected) throw new AssertionError("multiple inline payloads were accepted");
        System.out.println("SpongeBlockStateSanitizerTest: PASS");
    }

    private static void check(String input, String expected) {
        String actual = SpongeBlockStateSanitizer.stripBlockEntityNbt(input);
        if (!expected.equals(actual)) {
            throw new AssertionError("expected <" + expected + "> but got <" + actual + ">");
        }
    }

    private static void split(String input, String expectedState, String expectedNbt) {
        String[] parts = SpongeBlockStateSanitizer.splitBlockEntityNbt(input);
        if (!expectedState.equals(parts[0]) || !expectedNbt.equals(parts[1])) {
            throw new AssertionError("expected state/payload <" + expectedState + "> / <" + expectedNbt
                    + "> but got <" + parts[0] + "> / <" + parts[1] + ">");
        }
    }
}
