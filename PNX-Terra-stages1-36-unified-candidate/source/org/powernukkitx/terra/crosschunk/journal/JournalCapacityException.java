package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;

/**
 * A fixed journal format/index/retention quota, or already exhausted durable
 * FileStore quota requiring operator recovery, cannot admit the requested operation.
 * Unlike transient FileStore free-space or heap admission failures, blindly retrying
 * the same operation cannot succeed. No message matching is required by callers.
 */
public final class JournalCapacityException extends IOException {
    private static final long serialVersionUID = 1L;

    /** Describes the unchanged fixed quota that rejected the operation. */
    public JournalCapacityException(String message) {
        super(message);
    }
}
