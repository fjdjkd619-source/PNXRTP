import com.dfsek.terra.api.world.PlacementGuardHost;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.terra.TerraGenerator;
import org.powernukkitx.terra.delegate.PNXServerWorld;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import org.powernukkitx.terra.crosschunk.journal.PlacementJournal;
import org.powernukkitx.terra.crosschunk.journal.PlacementKey;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import java.lang.reflect.*;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicReference;
import static org.mockito.Mockito.*;

/** Evidence-only real adapter test; does not launch or write a server/world. */
public final class PNXServerWorldScopeProof {
    public static void main(String[] args) throws Exception {
        Level level = mock(Level.class);
        TerraGenerator generator = mock(TerraGenerator.class);
        when(generator.dependencyReach()).thenReturn(256);
        PNXServerWorld world = new PNXServerWorld(generator, level);
        var parent = root(world, level, null, null);
        var child = world.beginNestedPlacement("child");
        try { parent.abort(); throw new AssertionError("active out-of-order parent was accepted"); }
        catch (IllegalStateException expected) {
            check(expected.getMessage().contains("LIFO"), "wrong out-of-order rejection");
        }
        check(child.commit(), "nested commit failed");
        child.abort();
        child.close();
        check(!child.commit() && parent.accepted(), "finished child disturbed active parent");
        AtomicReference<Throwable> crossThread = new AtomicReference<>();
        Thread thread = new Thread(() -> { try { child.abort(); } catch (Throwable failure) { crossThread.set(failure); } });
        thread.start(); thread.join(2000);
        check(crossThread.get() instanceof IllegalStateException
                && crossThread.get().getMessage().contains("thread-confined"), "completed scope lost thread confinement");
        parent.close();
        var fresh = root(world, level, null, null);
        child.abort(); parent.abort();
        check(fresh.accepted(), "old completed scope disturbed fresh root");
        fresh.close();
        check(PlacementGuardContext.current().isEmpty(), "guard leaked after ordinary cleanup");

        var directory = Files.createTempDirectory("actual-world-scope");
        try (PlacementJournal journal = new PlacementJournal(directory.resolve("proof.wal"));
             CrossChunkDependencyScheduler scheduler = new CrossChunkDependencyScheduler("proof", journal)) {
            var session = scheduler.openAnchor(new ChunkPos(0, 0));
            var ticket = session.beginPlacement();
            var scope = root(world, level, ticket, new PlacementKey("proof", 1L, new ChunkPos(0, 0),
                    "feature", "structure", 0, 64, 0, 0, ticket.ordinal()));
            Object history = field(PlacementJournal.class, "history").get(journal);
            Field count = field(history.getClass(), "eventCount");
            int previous = count.getInt(history);
            RuntimeException first = null;
            try {
                count.setInt(history, field(history.getClass(), "MAX_EVENTS").getInt(null));
                try { scope.commit(); }
                catch (RuntimeException failure) { first = failure; }
            } finally { count.setInt(history, previous); }
            check(first != null && CrossChunkDependencyScheduler.isJournalFailure(first), "real root did not expose quota marker");
            scope.abort();
            scope.close();
            check(!scope.commit(), "failed root was recommitted");
            check(first.getSuppressed().length == 0, "quota error acquired secondary LIFO suppression");
            check(!scope.accepted() && PlacementGuardContext.current().isEmpty(), "quota cleanup leaked placement/root guard");
            session.close();
            check(!journal.isAnchorCompleted("proof", new ChunkPos(0, 0)), "quota fabricated durable completion");
            check(journal.placementsFor(new ChunkPos(0, 0)).isEmpty(), "quota published rejected placement");
        }
        System.out.println("PNXServerWorldScopeProof: PASS");
    }
    private static PlacementGuardHost.PlacementScope root(PNXServerWorld world, Level level,
            CrossChunkDependencyScheduler.PlacementTicket ticket, PlacementKey key) throws Exception {
        Bounds3i bounds = new Bounds3i(-16, -16, -16, 16, 16, 16);
        var profile = new ScriptBoundsProfile("proof", "structure", bounds, bounds, 256, 256, 0, List.of("*"), "test");
        var guard = new PlacementRuntimeGuard(profile, 0, 64, 0, Bounds3i.QuarterTurn.NONE);
        var guardScope = PlacementGuardContext.installRoot(guard);
        Class<?> txClass = Class.forName("org.powernukkitx.terra.delegate.PNXServerWorld$PlacementTransaction");
        Class<?> tilesClass = Class.forName("org.powernukkitx.terra.delegate.PNXServerWorld$StagedTiles");
        Constructor<?> tilesConstructor = tilesClass.getDeclaredConstructor(tilesClass); tilesConstructor.setAccessible(true);
        Constructor<?> txConstructor = txClass.getDeclaredConstructors()[0]; txConstructor.setAccessible(true);
        List<PhysicsIntent> physics = new ArrayList<>();
        if (ticket != null) physics.add(new PhysicsIntent(0, 64, 0, true));
        Object tx = txConstructor.newInstance("feature", "structure", 0, 64, 0, guard, new BlockManager(level), null,
                tilesConstructor.newInstance((Object) null), physics, new ArrayList<>(), guardScope,
                Thread.currentThread(), ticket, key);
        field(PNXServerWorld.class, "activePlacement").set(world, tx);
        Method scopeFor = PNXServerWorld.class.getDeclaredMethod("scopeFor", txClass, boolean.class);
        scopeFor.setAccessible(true);
        return (PlacementGuardHost.PlacementScope) scopeFor.invoke(world, tx, true);
    }
    private static Field field(Class<?> type, String name) throws Exception {
        Field result = type.getDeclaredField(name); result.setAccessible(true); return result;
    }
    private static void check(boolean condition, String text) { if (!condition) throw new AssertionError(text); }
}
