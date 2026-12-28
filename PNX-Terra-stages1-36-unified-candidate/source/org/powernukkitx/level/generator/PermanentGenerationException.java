package org.powernukkitx.level.generator;

import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Set;

/**
 * Explicit opt-in failure of a generator's durable state. A manager receiving this marker
 * stops generation for its Level lifetime; ordinary generation exceptions remain retryable.
 * A recovered/reopened Level creates a new manager. Never use this for transient admission.
 */
public class PermanentGenerationException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public PermanentGenerationException(String message, Throwable cause) { super(message, cause); }

    /** Finds only this explicit marker in a cause chain, safely handling cyclic causes. */
    public static PermanentGenerationException find(Throwable failure) {
        Set<Throwable> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        for (Throwable current = failure; current != null && seen.add(current); current = current.getCause()) {
            if (current instanceof PermanentGenerationException permanent) return permanent;
        }
        return null;
    }
}
