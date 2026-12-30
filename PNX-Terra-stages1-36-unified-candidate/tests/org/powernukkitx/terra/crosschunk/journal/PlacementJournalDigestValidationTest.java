package org.powernukkitx.terra.crosschunk.journal;

public final class PlacementJournalDigestValidationTest {
    public static void main(String[] args) {
        check(PlacementJournal.isLowerHexSha256("0123456789abcdef".repeat(4)), "valid lowercase digest");
        check(!PlacementJournal.isLowerHexSha256("0123456789abcdef".repeat(3)), "short digest rejected");
        check(!PlacementJournal.isLowerHexSha256("0123456789abcdef".repeat(4) + "0"), "long digest rejected");
        check(!PlacementJournal.isLowerHexSha256("0123456789abcdeF".repeat(4)), "uppercase digest rejected");
        check(!PlacementJournal.isLowerHexSha256("g" + "0".repeat(63)), "non-hex digest rejected");
        check(!PlacementJournal.isLowerHexSha256(null), "null digest rejected");
        System.out.println("PlacementJournalDigestValidationTest: PASS");
    }

    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
}
