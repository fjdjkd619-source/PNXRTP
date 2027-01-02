package org.powernukkitx.terra.probe;

import java.io.PrintStream;
import java.util.Locale;
import java.util.Objects;

/** Fixture capture only: preserve original formatter, charset and receiver. */
public final class AtomicMetricLine {
    private AtomicMetricLine() {}
    public static PrintStream printf(PrintStream out, String format, Object... args) {
        Objects.requireNonNull(out);
        return write(out, String.format(format, args));
    }
    public static PrintStream printf(PrintStream out, Locale locale, String format, Object... args) {
        Objects.requireNonNull(out);
        return write(out, String.format(locale, format, args));
    }
    private static PrintStream write(PrintStream out, String row) {
        byte[] bytes = row.getBytes(out.charset());
        out.write(bytes, 0, bytes.length);
        return out;
    }
}
