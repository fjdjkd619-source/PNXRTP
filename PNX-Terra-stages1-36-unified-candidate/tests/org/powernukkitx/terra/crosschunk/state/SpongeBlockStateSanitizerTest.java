package org.powernukkitx.terra.crosschunk.state;

public final class SpongeBlockStateSanitizerTest {
    public static void main(String[] args) {
        check("minecraft:chest{LootTable:'chests/simple_dungeon'}",
                "minecraft:chest");
        check("minecraft:suspicious_sand{LootTable:'archaeology/desert_pyramid'}[axis=y]",
                "minecraft:suspicious_sand[axis=y]");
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
        System.out.println("SpongeBlockStateSanitizerTest: PASS");
    }

    private static void check(String input, String expected) {
        String actual = SpongeBlockStateSanitizer.stripBlockEntityNbt(input);
        if (!expected.equals(actual)) {
            throw new AssertionError("expected <" + expected + "> but got <" + actual + ">");
        }
    }
}
