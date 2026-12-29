package org.powernukkitx.level.format.leveldb;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.powernukkitx.Server;
import org.powernukkitx.level.format.LevelConfig;
import org.powernukkitx.utils.JSONUtils;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

/** Actual Server.generateLevel admission path, no real provider or user world. */
public final class FreshLevelDBCreationTest {
    @TempDir Path root;

    @Test void refusesUncertainOldStorageBeforeConfigRewriteOrProviderCall() throws Exception {
        final Server server = mock(Server.class);
        doCallRealMethod().when(server).generateLevel(anyString(), any());
        var cfg = new LevelConfig("leveldb", true, Map.of());
        byte[] raw = (JSONUtils.toPretty(cfg) + "\n  \n").getBytes(java.nio.charset.StandardCharsets.UTF_8);
        for (String marker : new String[]{"level.dat", "level.dat_old", "db", "unknown-backup"}) {
            Path world = Files.createDirectory(root.resolve(marker.replace('.', '_')));
            Path config = Files.write(world.resolve("config.json"), raw);
            Path old = world.resolve(marker);
            if (marker.equals("db")) Files.createDirectory(old);
            else Files.writeString(old, "existing data, do not overwrite");
            // Old generateLevel() classified level.dat-only as fresh and also
            // rewrote the configuration before ever inspecting the provider.
            assertFalse(server.generateLevel(world.toString(), cfg), marker);
            assertArrayEquals(raw, Files.readAllBytes(config));
            assertTrue(Files.exists(old, LinkOption.NOFOLLOW_LINKS));
            if (!marker.equals("db")) assertFalse(Files.exists(world.resolve("db")));
            if (!marker.equals("db")) assertEquals("existing data, do not overwrite", Files.readString(old));
        }
        verify(server, never()).getLanguage(); // admission returned before provider error path
    }

    @Test void acceptsOnlyAbsentEmptyOrPreconfiguredCanonicalWorld() throws Exception {
        Path fresh=root.resolve("fresh");
        assertDoesNotThrow(()->FreshLevelDBCreation.requirePristine(fresh));
        assertFalse(Files.exists(fresh));
        Files.createDirectory(fresh);
        assertDoesNotThrow(()->FreshLevelDBCreation.requirePristine(fresh));
        Files.writeString(fresh.resolve("config.json"),"{}");
        assertDoesNotThrow(()->FreshLevelDBCreation.requirePristine(fresh));
        Files.writeString(fresh.resolve("level.dat_old"),"old metadata");
        assertThrows(IOException.class,()->FreshLevelDBCreation.requirePristine(fresh));
        Path linked=Files.createDirectory(root.resolve("linked"));
        Files.createSymbolicLink(linked.resolve("config.json"),root.resolve("missing"));
        assertThrows(IOException.class,()->FreshLevelDBCreation.requirePristine(linked));
        Path alias=root.resolve("alias");Files.createSymbolicLink(alias, fresh);
        assertThrows(IOException.class,()->FreshLevelDBCreation.requirePristine(alias));
        assertThrows(IOException.class,()->FreshLevelDBCreation.requirePristine(alias.resolve("new")));
        Path data=Files.createDirectory(root.resolve("empty-db"));Files.createDirectory(data.resolve("db"));
        assertThrows(IOException.class,()->FreshLevelDBCreation.requirePristine(data));
    }
}
