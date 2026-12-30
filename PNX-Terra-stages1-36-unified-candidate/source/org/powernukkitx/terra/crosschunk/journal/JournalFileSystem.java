package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.Objects;

/** Fail-closed filesystem probes for authoritative journal and index state. */
final class JournalFileSystem {
    private JournalFileSystem() { }

    /**
     * Returns false only when the provider positively reports that the path is missing.
     * Access, provider, and other I/O uncertainty is propagated to the caller.
     */
    static boolean exists(Path path, LinkOption... options) throws IOException {
        return exists(path, (candidate, linkOptions) ->
                Files.readAttributes(candidate, BasicFileAttributes.class, linkOptions), options);
    }

    static boolean exists(Path path, AttributeReader reader, LinkOption... options) throws IOException {
        Objects.requireNonNull(path, "path");
        Objects.requireNonNull(reader, "reader");
        try {
            reader.read(path, options);
            return true;
        } catch (NoSuchFileException missing) {
            return false;
        }
    }

    @FunctionalInterface
    interface AttributeReader {
        BasicFileAttributes read(Path path, LinkOption... options) throws IOException;
    }
}
