package org.powernukkitx.scheduler;

import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ThreadPoolExecutor.CallerRunsPolicy;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

import lombok.extern.slf4j.Slf4j;

/**
 * @author Nukkit Project Team
 */
@Slf4j
public class AsyncPool extends ThreadPoolExecutor {

    private static final AtomicInteger THREAD_COUNTER = new AtomicInteger();

    public AsyncPool(int size) {
        super(Math.max(1, size), Math.max(1, size), 30, TimeUnit.SECONDS,
                new LinkedBlockingQueue<>(Math.max(256, Math.max(1, size) * 256)), new CallerRunsPolicy());
        this.setThreadFactory(runnable -> {
            Thread thread = new Thread(runnable);
            thread.setDaemon(true);
            thread.setName(String.format("Nukkit Asynchronous Task Handler #%s", THREAD_COUNTER.incrementAndGet()));
            return thread;
        });
        this.allowCoreThreadTimeOut(true);
    }

    @Override
    protected void afterExecute(Runnable runnable, Throwable throwable) {
        if (throwable != null) {
            log.error("Exception in asynchronous task", throwable);
        }
    }
}