package org.powernukkitx.level.format.leveldb;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.nio.file.attribute.BasicFileAttributes;

/** Read-only new-world admission. Failed existing-world loads must not turn
 * into new storage initialization. This is not a world identity, migration,
 * or lifecycle lock; a live operator must not mutate the folder concurrently. */
public final class FreshLevelDBCreation {
    private FreshLevelDBCreation() {}

    public static void requirePristine(Path requested) throws IOException {
        final Path world = requested.toAbsolutePath().normalize();
        final Path parent = world.getParent();
        if (parent == null || !parent.toRealPath().equals(parent)
                || !Files.isDirectory(parent, LinkOption.NOFOLLOW_LINKS)) {
            throw new IOException("Noncanonical or missing world parent: " + world);
        }
        final BasicFileAttributes attributes;
        try {
            attributes = Files.readAttributes(world, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
        } catch (NoSuchFileException trulyAbsent) {
            return;
        }
        if (!attributes.isDirectory() || !world.toRealPath().equals(world)) {
            throw new IOException("Noncanonical world folder: " + world);
        }
        // A preconfigured but never generated folder may contain ONLY its
        // regular config.json. Even empty db/, level.dat_old or unknown entries
        // may represent a damaged/restorable world. Do not initialize over them.
        try (var entries = Files.newDirectoryStream(world)) {
            for (Path entry : entries) {
                if (!entry.getFileName().toString().equals("config.json")
                        || !Files.readAttributes(entry, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS).isRegularFile()) {
                    throw new IOException("Existing or ambiguous world data; refusing new generation: " + entry);
                }
            }
        }
    }
}
