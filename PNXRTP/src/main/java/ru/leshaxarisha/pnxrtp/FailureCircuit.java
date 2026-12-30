package ru.leshaxarisha.pnxrtp;

/** A permanently broken engine must not receive an unending stream of
 * background requests on new coordinates. Controlled by the producer tick. */
final class FailureCircuit {
    private static final int LIMIT = 3;
    private int streak;
    boolean failed() { if (streak < LIMIT) streak++; return streak >= LIMIT; }
    void reset() { streak = 0; }
}
