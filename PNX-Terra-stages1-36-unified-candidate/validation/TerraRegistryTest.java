import com.dfsek.terra.api.registry.exception.DuplicateEntryException;
import com.dfsek.terra.api.registry.key.RegistryKey;
import com.dfsek.terra.api.util.reflection.TypeKey;
import com.dfsek.terra.registry.CheckedRegistryImpl;
import com.dfsek.terra.registry.LockedRegistryImpl;
import com.dfsek.terra.registry.OpenRegistryImpl;

import java.util.Map;
import java.util.Objects;
import java.util.Optional;

/** Exercise Terra's bundled registry implementation and both wrappers on the same key space. */
public final class TerraRegistryTest {
    public static void main(String[] args) throws Exception {
        var registry = new OpenRegistryImpl<>(TypeKey.of(String.class));
        var checked = new CheckedRegistryImpl<>(registry);
        var locked = new LockedRegistryImpl<>(checked);
        var keys = locked.keys();
        var first = RegistryKey.of("sea", "ruin");
        var other = RegistryKey.of("land", "ruin");
        check(!registry.register(first, "old"), "fresh key reported as replacement");
        check(keys.contains(first), "stale view");
        for (int i = 0; i < 1_000; i++) {
            check(registry.register(RegistryKey.parse("sea:ruin"), "v" + i), "replacement lost");
        }
        check(locked.getByID("unknown").isEmpty() && locked.get(other).isEmpty(), "unexpected match");
        check(registry.getDeadEntries().equals(Map.of(first, "v999")), "miss or replacement marked accessed");
        check("v999".equals(locked.getByID("ruin").orElseThrow()), "stale short id");
        check(registry.getDeadEntries().isEmpty(), "successful lookup not recorded");
        check(locked.getMatches("ruin").equals(Map.of(first, "v999")), "secondary index lost replacement");
        try {
            keys.remove(first);
            throw new AssertionError("locked key set allowed mutation");
        } catch (UnsupportedOperationException expected) {
            check(registry.contains(first), "removed key through locked view");
        }
        // getMatches alone would hide stale entries when multiple values share an equal key.
        var field = OpenRegistryImpl.class.getDeclaredField("objectIDs");
        field.setAccessible(true);
        var index = (Map<?, ?>) field.get(registry);
        check(java.util.List.of(first).equals(index.get("ruin")), "retained obsolete registrations");
        try {
            checked.register(first, "wrong");
            throw new AssertionError("checked duplicate accepted");
        } catch (DuplicateEntryException expected) {
            check(locked.get(first).orElseThrow().equals("v999"), "checked duplicate replaced existing value");
        }
        checked.register(other, "tower");
        check(locked.getByID("land:ruin").orElseThrow().equals("tower"), "qualified lookup failed");
        try {
            locked.getByID("ruin");
            throw new AssertionError("ambiguous key accepted");
        } catch (IllegalArgumentException expected) {
            String message = expected.getMessage();
            check(message.startsWith("ID \"ruin\" is ambiguous; matches:")
                && message.contains("\n - sea:ruin") && message.contains("\n - land:ruin")
                && message.lines().count() == 3, "lost ambiguity diagnostic");
        }
        check(locked.getByID("ruin", matches -> Optional.ofNullable(matches.get(first)))
                .equals(Optional.of("v999")), "custom reducer bypassed");
        registry.clear();
        check(keys.isEmpty() && index.isEmpty() && locked.getByID("ruin").isEmpty(), "stale after clear");
        for (int i = 0; i < 4096; i++) {
            String namespace = "pack_" + i;
            String id = "entry_" + (i * 67);
            RegistryKey key = RegistryKey.of(namespace, id);
            check(key.hashCode() == Objects.hash(namespace, id), "hash changed");
            check(key.equals(RegistryKey.parse(key.toString())), "key round trip failed");
        }
        System.out.println("TerraRegistryTest: PASS");
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
