package org.powernukkitx.level.generator;

import org.powernukkitx.Server;
import com.google.common.base.Preconditions;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;

public abstract class GenerateStage {
    private GenerateStage next;

    public abstract void apply(ChunkGenerateContext context);

    /**
     * Executes this stage through an asynchronous completion boundary. The default keeps
     * existing stages synchronous on the generation worker; stages with asynchronous
     * dependencies may override this method.
     *
     * @param context generation context
     * @return completion signal for this stage
     */
    public CompletableFuture<Void> applyAsync(ChunkGenerateContext context) {
        try {
            apply(context);
            return CompletableFuture.completedFuture(null);
        } catch (Throwable failure) {
            return CompletableFuture.failedFuture(failure);
        }
    }

    public abstract String name();

    public Executor getExecutor() {
        return Server.getInstance().getComputeThreadPool();
    }

    public final GenerateStage getNextStage() {
        return next;
    }

    private void next(GenerateStage stage) {
        if (this.next == null) {
            this.next = stage;//next -> null
        } else {
            this.next.next(stage);//next -> next
        }
    }

    @Override
    public String toString() {
        return name();
    }

    public static class Builder {
        private GenerateStage start;
        private GenerateStage end;

        Builder() {
        }

        public Builder start(GenerateStage start) {
            this.start = start;
            end = start;
            return this;
        }

        public Builder next(GenerateStage next) {
            end.next(next);
            end = next;
            return this;
        }

        public GenerateStage getStart() {
            Preconditions.checkNotNull(start, "you must be set start generate stage!");
            return start;
        }

        public GenerateStage getEnd() {
            return end;
        }
    }
}
