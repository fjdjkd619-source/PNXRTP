import com.dfsek.terra.addons.biome.pipeline.v2.api.*;
import com.dfsek.terra.addons.biome.pipeline.v2.api.biome.PipelineBiome;
import com.dfsek.terra.addons.biome.pipeline.v2.pipeline.PipelineImpl;
import com.dfsek.terra.addons.biome.pipeline.v2.pipeline.BiomeChunkImpl.ViewPoint;
import com.dfsek.terra.api.util.cache.SeededVector2Key;
import java.util.List;
import java.util.ArrayList;

/** Compare the output hash with the same probe against the pinned unpatched pipeline. */
public class BiomeGridProbe {
    static final PipelineBiome a = PipelineBiome.placeholder("a"), b = PipelineBiome.placeholder("b");
    static final Source source = new Source() {
        public PipelineBiome get(long seed, int x, int z) {
            return Math.floorMod(seed + 13L*x - 3L*z, 17) < 8 ? a : b;
        }
        public Iterable<PipelineBiome> getBiomes() { return List.of(a, b); }
    };

    public static void main(String[] args) {
        long hash = 1;
        var bean = java.lang.management.ManagementFactory.getPlatformMXBean(com.sun.management.ThreadMXBean.class);
        long before = bean.getCurrentThreadAllocatedBytes();
        for (int n = 0; n <= 7; n++) {
            var stages = new ArrayList<Stage>();
            stages.add(new Stage() {
                public int maxRelativeReadDistance() { return 3; }
                public PipelineBiome apply(ViewPoint v) {
                    return v.getRelativeBiome(-3, 1) == a ? v.getBiome() : v.getRelativeBiome(1, 3);
                }
            });
            for (int i = 0; i < n; i++) {
                stages.add((Expander) v -> v.getRelativeBiome(-(v.gridX() & 1), v.gridZ() & 1));
            }
            var p = new PipelineImpl(source, stages, 4, 128);
            for (int k = -8; k <= 8; k++) {
                var chunk = p.generateChunk(new SeededVector2Key(k*128, -k*128, k*101L));
                for (int x = 0; x < p.getChunkSize(); x++) {
                    for (int z = 0; z < p.getChunkSize(); z++) {
                        var biome = chunk.get(x, z);
                        if (biome == null) throw new AssertionError();
                        hash = hash*31 + (biome == a ? 1 : 2);
                    }
                }
            }
        }
        System.out.println(hash + " allocated=" + (bean.getCurrentThreadAllocatedBytes()-before));
    }
}
