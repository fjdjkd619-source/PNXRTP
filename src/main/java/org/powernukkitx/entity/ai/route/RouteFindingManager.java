package org.powernukkitx.entity.ai.route;

import org.powernukkitx.Server;
import org.powernukkitx.entity.ai.route.finder.IRouteFinder;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.utils.Utils;
import org.jetbrains.annotations.NotNull;

import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.ForkJoinWorkerThread;
import java.util.concurrent.RecursiveAction;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Pathfinding manager. All pathfinding tasks should be submitted to this manager.
 * The manager is responsible for scheduling pathfinding tasks to maximize resource utilization.
 */

public class RouteFindingManager {
    private static final AtomicInteger threadCount = new AtomicInteger(0);
    protected static RouteFindingManager INSTANCE = new RouteFindingManager();
    protected final ForkJoinPool pool;

    protected RouteFindingManager() {
        pool = new ForkJoinPool(Utils.backgroundPoolThreads(Server.getInstance() != null && Server.getInstance().isLevelThreadMode()), new RouteFindingPoolThreadFactory(), null, true);
    }

    public static RouteFindingManager getInstance() {
        return INSTANCE;
    }

    public void submit(@NotNull RouteFindingTask task) {
        task.setStartTime(Server.getInstance().getNextTick());
        pool.submit(task);
    }

    public static final class RouteFindingThread extends ForkJoinWorkerThread {
        /**
         * Creates a ForkJoinWorkerThread operating in the given pool.
         *
         * @param pool the pool this thread works in
         * @throws NullPointerException if pool is null
         */
        RouteFindingThread(ForkJoinPool pool) {
            super(pool);
            this.setName("RouteFindingThread" + threadCount.getAndIncrement());
            this.setPriority(2); // Ensure the main thread gets sufficient CPU time
        }
    }

    public static final class RouteFindingPoolThreadFactory implements ForkJoinPool.ForkJoinWorkerThreadFactory {
        public ForkJoinWorkerThread newThread(ForkJoinPool pool) {
            return new RouteFindingThread(pool);
        }
    }

    public static class RouteFindingTask extends RecursiveAction {
        private final IRouteFinder routeFinder;
        private final AtomicLong startTime;
        private final AtomicBoolean started;
        private final AtomicBoolean finished;
        private volatile boolean successful;
        private final FinishCallback onFinish;
        private Vector3 start;
        private Vector3 target;

        public RouteFindingTask(IRouteFinder routeFinder, FinishCallback onFinish) {
            this.routeFinder = routeFinder;
            this.onFinish = onFinish;
            this.startTime = new AtomicLong(0);
            this.started = new AtomicBoolean(false);
            this.finished = new AtomicBoolean(false);
        }

        public Vector3 getStart() {
            return start;
        }

        public RouteFindingTask setStart(Vector3 start) {
            this.start = start;
            return this;
        }

        public Vector3 getTarget() {
            return target;
        }

        public RouteFindingTask setTarget(Vector3 target) {
            this.target = target;
            return this;
        }

        /**
         * @return Whether pathfinding has started
         */
        public boolean getStarted() {
            return started.get();
        }

        public void setStarted(boolean started) {
            this.started.set(started);
        }

        /**
         * @return Whether pathfinding has completed (returns true even if pathfinding failed)
         */
        public boolean getFinished() {
            return finished.get();
        }

        protected void setFinished(boolean finished) {
            this.finished.set(finished);
        }

        /**
         * @return whether the route search completed successfully
         */
        public boolean getSuccessful() {
            return successful;
        }

        public long getStartTime() {
            return startTime.get();
        }

        public RouteFindingTask setStartTime(long startTime) {
            this.startTime.set(startTime);
            return this;
        }

        @Override
        protected void compute() {
            setStarted(true);
            try {
                if (isCancelled()) return;
                // A timed-out queued task can race with cancellation. Serialize access to the
                // mutable finder so a late task cannot corrupt a newer search's open/closed sets.
                synchronized (routeFinder) {
                    if (isCancelled()) return;
                    routeFinder.setStart(start);
                    routeFinder.setTarget(target);
                    successful = routeFinder.search();
                }
            } finally {
                // A thrown search must not leave RouteUpdater waiting forever on getFinished().
                setFinished(true);
            }
            if (successful) {
                onFinish.onFinish(this);
            }
        }

        public interface FinishCallback {
            void onFinish(RouteFindingTask task);
        }
    }
}
