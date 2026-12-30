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
 * Secondary XZ write proofs for two immutable packs (legacy and exact Fantasy v2). See
 * validation/verify_anchor_reach.py for the lemmas and transitive effect inventory.
 * It does not replace the 3D profiles, read envelopes or runtime operation limits.
 */
public final class PinnedPackReach {
    private static final String INPUTS = "17e1c63f7fc24b1776494d605267b539d8fa5bdacefe5c7333caaf22cffb7036";
    private static final String DYNAMIC_ROOTS = "b9968ff49b4c46d8ba045151b6af8a54897786523fbac6dbaba85edac045b801";
    private static final int WRITE_REACH = 64;
    private static final String V2_INPUTS = "8c5ba0a2dc72a7b1e5078095abf6d5372678b4a78e56437c37e231ed48501e06";
    private static final String V2_ROOTS = "61853235e8f39a14763227e305a34b6ae42671ee9fe78e9ffe0119330939cd7a";
    private static final int V2_WRITE_REACH = 80;
    private static final String LEGACY_ROWS = "eeea210b8be6b045e4c5053ed521382cc6967ffabe1b9d515e939320b9cfc4cb";
    private static final String V2_ROWS = "c343856ca40034413e1508cd65b65dff17a5667a82f198a63a7c49ac80448a13";
    private static final String LEGACY_SOURCE = "PolyhedralDev/TerraOverworldConfig@445848bc9f9f28fab1d760f01f9a552d93944681";
    // Only capture() can construct this witness. Records bind the matching catalog at use.
    public static final class Snapshot {
        private final String content, identity;
        private Snapshot(String content, String identity) { this.content = content; this.identity = identity; }
        @Override public boolean equals(Object other) {
            return other instanceof Snapshot s && content.equals(s.content) && identity.equals(s.identity);
        }
        @Override public int hashCode() { return java.util.Objects.hash(content, identity); }
    }

    private static final int MAX_ENTRIES = 4096;
    private static final long MAX_BYTES = 8L << 20;

    private PinnedPackReach() {}

    /**
     * Bind to a single folder across Terra's entire load, including directory changes
     * and replacements with restored contents/mtime. Unsupported providers fail back
     * to general scheduling. No open descriptors, paths or file bodies are retained.
     */
    public static Optional<Snapshot> capture(Path packs) {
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
            String content = hex(inputs);
            if (INPUTS.equals(content) || V2_INPUTS.equals(content))
                return Optional.of(new Snapshot(content, hex(stamp)));
        } catch (IOException | UncheckedIOException | SecurityException | UnsupportedOperationException
                | IllegalArgumentException unavailable) {
            // An unavailable optional proof must never stop or narrow ordinary pack loading.
        }
        return Optional.empty();
    }

    // Disk addon files are authoritative: Terra intentionally preserves existing same-name JARs.
    // Immutable audited artifact corpus (37 paths incl. the two bootstrap files). Any difference
    // disables optional optimization; it neither rejects the user's pack nor rewrites their files.
    private static final String ADDON_BYTES = "1a4de0b1dd0789cd9fd33adf3eeeaffe2322ba28580dac4894fe969e71254033";
    public static Optional<String> captureAddons(Path root) {
        try {
            if (Files.isSymbolicLink(root.getParent()) || !Files.isDirectory(root, LinkOption.NOFOLLOW_LINKS))
                return Optional.empty();
            var stamp=sha256(); var all=sha256(); var file=sha256(); long budget=16L<<20;
            int jarCount=0; Path[] paths;
            try (var stream=Files.walk(root)) {paths=stream.limit(97).sorted().toArray(Path[]::new);}
            if (paths.length>96) return Optional.empty();
            byte[] buf = new byte[16384];
            for (var p:paths) {
                if (Files.isSymbolicLink(p)) return Optional.empty();
                identity(stamp,p);
                if (Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)) continue;
                if (!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)) return Optional.empty();
                String key="addons/"+root.relativize(p);
                if (!key.endsWith(".jar")) return Optional.empty();
                try (var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)) {
                    for (int n;(n=in.read(buf))!=-1;) {
                        budget-=n;if(budget<0)return Optional.empty();file.update(buf,0,n);
                    }
                }
                field(all,key); all.update(file.digest()); jarCount++;
            }
            if (jarCount==37 && ADDON_BYTES.equals(hex(all))) return Optional.of(hex(stamp));
        } catch (IOException|UncheckedIOException|UnsupportedOperationException|SecurityException|IllegalArgumentException ex) {
            // Unsupported providers or a concurrent change must use the general scheduling envelope.
        }
        return Optional.empty();
    }
    private static void identity(MessageDigest stamp, Path path) throws IOException {
        var attrs = Files.readAttributes(path, "unix:dev,ino,ctime", LinkOption.NOFOLLOW_LINKS);
        field(stamp, path.toString());
        field(stamp, attrs.get("dev") + "/" + attrs.get("ino") + "/" + attrs.get("ctime"));
    }

    public static int forPack(Snapshot snapshot) {
        int general = OrigenBoundsCatalog.maxHorizontalReach();
        if (snapshot == null) return general;
        final boolean legacy = INPUTS.equals(snapshot.content);
        // A certified physical write radius does not stabilize cross-anchor terrain reads.
        // On this exact pack the same seed produced different physical writes in 75/221
        // common anchors. Keep production on its conservative contract; testing only.
        if (!legacy && !Boolean.getBoolean("pnxterra.testOnly.exactR16WriteReach")) return general;
        final String expectedSource = legacy ? LEGACY_SOURCE : "archive-sha256:" + V2_INPUTS;
        if (!expectedSource.equals(OrigenBoundsCatalog.PACK_SOURCE)
                || !(legacy ? LEGACY_ROWS : V2_ROWS).equals(CatalogIdentity.ROWS)) return general;
        int limit = legacy ? WRITE_REACH : V2_WRITE_REACH;
        // Static profiles already have enforceable write boxes. A new fallback ID
        // or a larger static root cannot quietly inherit the old certificate.
        MessageDigest dynamic = sha256();
        for (var id : new java.util.TreeSet<>(OrigenBoundsCatalog.allProfiles().keySet())) {
            var profile = OrigenBoundsCatalog.requireProfile(id);
            if (profile.evidence().contains("RUNTIME_BOUNDED_FALLBACK")) {
                field(dynamic, id);
            } else {
                var box = profile.writeBounds();
                if (box.minX() < -limit || box.maxX() > limit
                        || box.minZ() < -limit || box.maxZ() > limit) return general;
            }
        }
        return (legacy ? DYNAMIC_ROOTS : V2_ROOTS).equals(hex(dynamic)) ? Math.min(limit, general) : general;
    }

    // Computed once, only when a pack witness exists. Bind all live profile rows, including
    // dependency lists, labels, 3D boxes and operation limits, not merely the dynamic ID set.
    private static final class CatalogIdentity { private static final String ROWS = rowsDigest(); }
    private static String rowsDigest() {
        var md = sha256();
        for (var entry : new java.util.TreeMap<>(OrigenBoundsCatalog.allProfiles()).entrySet()) {
            var p = entry.getValue(); field(md, entry.getKey()); field(md, p.packId()); field(md, p.structureId());
            for (var b : java.util.List.of(p.writeBounds(), p.readBounds())) {
                for (int n : new int[]{b.minX(), b.minY(), b.minZ(), b.maxX(), b.maxY(), b.maxZ()})
                    field(md, Integer.toString(n));
            }
            for (int n : new int[]{p.maxBlockWrites(), p.maxBlockReads(), p.maxEntitySpawns(), p.transitiveDependencies().size()})
                field(md, Integer.toString(n));
            for (var dep : p.transitiveDependencies()) field(md, dep);
            field(md, p.evidence());
        }
        return hex(md);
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
