import com.dfsek.terra.addons.biome.query.BiomeQueryAPIAddon;
import com.dfsek.terra.addons.biome.query.impl.BiomeTagFlattener;
import com.dfsek.terra.addons.biome.query.impl.BiomeTagHolder;
import com.dfsek.terra.addons.biome.query.impl.SingleTagQuery;
import com.dfsek.terra.api.properties.Context;
import com.dfsek.terra.api.properties.Properties;
import com.dfsek.terra.api.properties.PropertyKey;
import com.dfsek.terra.api.util.generic.Lazy;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.PlatformBiome;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.Callable;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/** Standalone JDK 21 regression against the patched Terra API and biome-query add-on. */
public final class TerraContextTagTest {
    record Early(int value) implements Properties {}
    record Late(int value) implements Properties {}
    record Tagged(Set<String> tags, Context context) implements Biome {
        public Context getContext() { return context; }
        public String getID() { return "test"; }
        public Set<String> getTags() { return tags; }
        public PlatformBiome getPlatformBiome() { throw new AssertionError("unneeded platform lookup"); }
        public int getColor() { return 0; }
    }

    private static Tagged biome(List<String> flattened, String tag) {
        var biome = new Tagged(Set.of(tag), new Context());
        var flattener = new BiomeTagFlattener(flattened);
        biome.context.put(BiomeQueryAPIAddon.BIOME_TAG_KEY, new BiomeTagHolder(biome, flattener));
        return biome;
    }

    public static void main(String[] args) throws Exception {
        Context existing = new Context();
        var key = Context.create(Early.class);
        check(existing.get(key) == null, "late key in an empty context");
        existing.put(key, new Early(1)).put(new Early(2));
        check(existing.get(key).value == 1 && existing.get(Early.class).value == 2, "key namespaces aliased");
        try {
            existing.put(new Early(3));
            throw new AssertionError("duplicate class accepted");
        } catch (IllegalArgumentException expected) {
            check(existing.get(Early.class).value == 2, "duplicate replaced existing value");
        }
        testTags();
        AtomicInteger calls = new AtomicInteger();
        Lazy<Object> flaky = Lazy.lazy(() -> {
            if (calls.incrementAndGet() == 1) throw new IllegalStateException("first attempt");
            return null;
        });
        try {
            flaky.value();
            throw new AssertionError("factory exception suppressed");
        } catch (IllegalStateException expected) {
            check("first attempt".equals(expected.getMessage()), "wrong exception");
        }
        check(flaky.value() == null && flaky.value() == null && calls.get() == 2, "null or failed initialization cached wrongly");
        AtomicInteger initialized = new AtomicInteger();
        Object singleton = new Object();
        Lazy<Object> shared = Lazy.lazy(() -> { initialized.incrementAndGet(); return singleton; });
        int threads = 6;
        int rounds = 2_000;
        Context[] contexts = new Context[rounds];
        for (int i=0; i<rounds; i++) contexts[i] = new Context();
        var start = new CountDownLatch(1);
        try (var pool = Executors.newFixedThreadPool(threads)) {
            var jobs = new ArrayList<java.util.concurrent.Future<PropertyKey<Late>>>();
            for (int w=0; w<threads; w++) {
                int worker = w;
                jobs.add(pool.submit(() -> {
                    start.await();
                    PropertyKey<Late> late = Context.create(Late.class);
                    for (int i = 0; i < rounds; i++) {
                        check(Context.create(Early.class) == key && shared.value() == singleton, "unsafe publication");
                        if (worker % 2 == 0) contexts[i].put(key, new Early(i));
                        else contexts[i].put(late, new Late(i));
                    }
                    return late;
                }));
            }
            start.countDown();
            for (var job : jobs) check(job.get(10, TimeUnit.SECONDS) == Context.create(Late.class), "multiple keys for one class");
        }
        check(initialized.get() == 1, "racing initializers");
        for (int i = 0; i < rounds; i++) {
            check(contexts[i].get(key).value == i && contexts[i].get(Context.create(Late.class)).value == i,
                    "concurrent growth lost a slot");
        }
        System.out.println("TerraContextTagTest: PASS");
    }

    private static void testTags() throws Exception {
        var input = new ArrayList<>(List.of("a", "b", "a", "c", "b", "c"));
        var flat = new BiomeTagFlattener(input);
        input.clear();
        check(flat.size() == 3 && flat.index("b") == 1 && flat.index("c") == 2, "unstable tag index");
        var near = biome(List.of("forest", "lake", "forest"), "forest");
        var far = biome(List.of("lake", "forest"), "lake");
        var other = biome(List.of("moss"), "moss");
        var query = new SingleTagQuery("forest");
        var missing = new SingleTagQuery("missing");
        var fallback = new Tagged(Set.of("forest"), new Context());
        check(!missing.test(near) && query.test(fallback), "missing tag or uninitialized pack");
        try (var pool = Executors.newFixedThreadPool(4)) {
            Callable<Boolean> task = () -> {
                for (int i=0; i<25_000; i++)
                    if (!query.test(near) || query.test(far) || query.test(other)) return false;
                return true;
            };
            for (var result : pool.invokeAll(List.of(task, task, task, task))) check(result.get(), "cross-pack index leaked");
        }
    }

    static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
