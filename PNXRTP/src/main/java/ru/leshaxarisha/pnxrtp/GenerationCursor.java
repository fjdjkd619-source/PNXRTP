package ru.leshaxarisha.pnxrtp;

/** Immutable spiral checkpoint. A checkpoint identifies the next candidate, not a request count. */
record GenerationCursor(int ring, int side, int offset) implements Comparable<GenerationCursor> {
    record Step(int x, int z, GenerationCursor next) { }

    Step next(int maxRing) {
        if (ring > maxRing) return null;
        if (ring == 0) return new Step(0, 0, new GenerationCursor(1, 0, 0));
        int x;
        int z;
        switch (side) {
            case 0 -> { x = ring; z = -ring + offset; }
            case 1 -> { x = ring - offset; z = ring; }
            case 2 -> { x = -ring; z = ring - offset; }
            default -> { x = -ring + offset; z = -ring; }
        }
        int nextOffset = offset + 1;
        int nextSide = side;
        int nextRing = ring;
        if (nextOffset == ring * 2) {
            nextOffset = 0;
            if (++nextSide == 4) {
                nextSide = 0;
                nextRing++;
            }
        }
        return new Step(x, z, new GenerationCursor(nextRing, nextSide, nextOffset));
    }

    @Override
    public int compareTo(GenerationCursor other) {
        int result = Integer.compare(ring, other.ring);
        if (result == 0) result = Integer.compare(side, other.side);
        if (result == 0) result = Integer.compare(offset, other.offset);
        return result;
    }
}
