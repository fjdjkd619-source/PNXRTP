package org.powernukkitx.terra.crosschunk.bounds;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Locale;
import java.util.Optional;

/**
 * Secondary XZ write proof for the audited Fantasy 0.9.56 programs. See
 * validation/verify_anchor_reach.py for the lemmas and transitive effect inventory.
 * It does not replace the 3D profiles, read envelopes or runtime operation limits.
 */
public final class PinnedPackReach {
    private static final String INPUTS = "17e1c63f7fc24b1776494d605267b539d8fa5bdacefe5c7333caaf22cffb7036";
    private static final String DYNAMIC_ROOTS = "b9968ff49b4c46d8ba045151b6af8a54897786523fbac6dbaba85edac045b801";
    private static final int WRITE_REACH = 64;
    private static final int MAX_ENTRIES = 4096;
    private static final long MAX_BYTES = 8L << 20;

    private PinnedPackReach() {}

    /**
     * Bind to a single folder across Terra's entire load, including directory changes
     * and replacements with restored contents/mtime. Unsupported providers fail back
     * to general scheduling. No open descriptors, paths or file bodies are retained.
     */
    public static Optional<String> capture(Path packs) {
        if (Boolean.getBoolean("pnx.terra.conservativeDependencies")
                || !StandardCharsets.UTF_8.equals(java.nio.charset.Charset.defaultCharset())) {
            return Optional.empty();
        }
        Path root = packs.resolve("OVERWORLD");
        try {
            MessageDigest inputs = sha256(), stamp = sha256(), file = sha256();
            if (Files.isSymbolicLink(packs) || !Files.isDirectory(root, LinkOption.NOFOLLOW_LINKS))
                return Optional.empty();
            // Capture the parent too, so a second directory/zip cannot transiently win registration.
            identity(stamp, packs);
            try (var children = Files.list(packs)) {
                if (children.anyMatch(p -> !p.equals(root))) return Optional.empty();
            }
            Path[] paths;
            try (var walk = Files.walk(root)) {
                paths = walk.limit(MAX_ENTRIES + 1L).sorted().toArray(Path[]::new);
            }
            if (paths.length > MAX_ENTRIES) return Optional.empty();
            byte[] buffer = new byte[16384];
            long remaining = MAX_BYTES;
            for (Path path : paths) {
                if (Files.isSymbolicLink(path)) return Optional.empty();
                if (Files.isDirectory(path, LinkOption.NOFOLLOW_LINKS)) {
                    identity(stamp, path);
                    continue;
                }
                String name = root.relativize(path).toString();
                String lower = name.toLowerCase(Locale.ROOT);
                if (!lower.endsWith(".yml") && !lower.endsWith(".yaml")
                        && !lower.endsWith(".tesf") && !lower.endsWith(".schem")) continue;
                if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)) return Optional.empty();
                identity(stamp, path);
                field(inputs, name);
                try (InputStream stream = Files.newInputStream(path, LinkOption.NOFOLLOW_LINKS)) {
                    for (int n; (n = stream.read(buffer)) != -1;) {
                        remaining -= n;
                        if (remaining < 0) return Optional.empty();
                        file.update(buffer, 0, n);
                    }
                }
                inputs.update(file.digest());
            }
            if (INPUTS.equals(hex(inputs))) return Optional.of(hex(stamp));
        } catch (IOException | UncheckedIOException | SecurityException | UnsupportedOperationException
                | IllegalArgumentException unavailable) {
            // An unavailable optional proof must never stop or narrow ordinary pack loading.
        }
        return Optional.empty();
    }

    private static void identity(MessageDigest stamp, Path path) throws IOException {
        var attrs = Files.readAttributes(path, "unix:dev,ino,ctime", LinkOption.NOFOLLOW_LINKS);
        field(stamp, path.toString());
        field(stamp, attrs.get("dev") + "/" + attrs.get("ino") + "/" + attrs.get("ctime"));
    }

    public static int forPack(boolean verifiedInputs) {
        int general = OrigenBoundsCatalog.maxHorizontalReach();
        if (!verifiedInputs) return general;
        // Static profiles already have enforceable write boxes. A new fallback ID
        // or a larger static root cannot quietly inherit the old certificate.
        MessageDigest dynamic = sha256();
        for (var id : new java.util.TreeSet<>(OrigenBoundsCatalog.allProfiles().keySet())) {
            var profile = OrigenBoundsCatalog.requireProfile(id);
            if (profile.evidence().contains("RUNTIME_BOUNDED_FALLBACK")) {
                field(dynamic, id);
            } else {
                var box = profile.writeBounds();
                if (box.minX() < -WRITE_REACH || box.maxX() > WRITE_REACH
                        || box.minZ() < -WRITE_REACH || box.maxZ() > WRITE_REACH) return general;
            }
        }
        return DYNAMIC_ROOTS.equals(hex(dynamic)) ? Math.min(WRITE_REACH, general) : general;
    }

    private static void field(MessageDigest digest, String value) {
        digest.update(value.getBytes(StandardCharsets.UTF_8));
        digest.update((byte) 0);
    }

    private static String hex(MessageDigest digest) {
        return HexFormat.of().formatHex(digest.digest());
    }

    private static MessageDigest sha256() {
        try {
            return MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException impossible) {
            throw new AssertionError(impossible);
        }
    }
}
