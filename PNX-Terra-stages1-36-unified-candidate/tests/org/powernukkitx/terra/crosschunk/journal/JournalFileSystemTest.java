package org.powernukkitx.terra.crosschunk.journal;

import java.nio.file.AccessDeniedException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.ArrayList;
import java.util.List;

public final class JournalFileSystemTest {
    private JournalFileSystemTest() { }

    public static void main(String[] args) throws Exception {
        reportsOnlyPositivelyMissingPathsAsAbsent();
        propagatesUnverifiablePathInsteadOfTreatingItAsAbsent();
        preservesNoFollowOption();
        System.out.println("JournalFileSystemTest: PASS");
    }

    private static void reportsOnlyPositivelyMissingPathsAsAbsent() throws Exception {
        Path directory = Files.createTempDirectory("journal-filesystem-missing");
        Path missing = directory.resolve("missing");
        List<Path> lookups = new ArrayList<>();
        boolean exists = JournalFileSystem.exists(missing, (candidate, options) -> {
            lookups.add(candidate);
            throw new NoSuchFileException(candidate.toString());
        });
        require(!exists, "NoSuchFileException was not treated as an absent path");
        require(lookups.equals(List.of(missing)),
                "existence probe unexpectedly queried another path: " + lookups);
    }

    private static void propagatesUnverifiablePathInsteadOfTreatingItAsAbsent() throws Exception {
        Path directory = Files.createTempDirectory("journal-filesystem-unverifiable");
        Path requested = directory.resolve("restricted").resolve("journal.idx");
        List<Path> lookups = new ArrayList<>();
        try {
            JournalFileSystem.exists(requested, (candidate, options) -> {
                lookups.add(candidate);
                throw new AccessDeniedException(candidate.toString());
            });
            throw new AssertionError("access-denied path was reported as absent");
        } catch (AccessDeniedException expected) {
            require(lookups.equals(List.of(requested)),
                    "unverifiable path was silently skipped or another path was queried: " + lookups);
        }
    }

    private static void preservesNoFollowOption() throws Exception {
        Path directory = Files.createTempDirectory("journal-filesystem-nofollow");
        Path requested = directory.resolve("root");
        List<LinkOption> observed = new ArrayList<>();
        JournalFileSystem.exists(requested, (candidate, options) -> {
            observed.addAll(List.of(options));
            return null;
        }, LinkOption.NOFOLLOW_LINKS);
        require(observed.equals(List.of(LinkOption.NOFOLLOW_LINKS)),
                "NOFOLLOW_LINKS option was not forwarded to the attribute reader");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
