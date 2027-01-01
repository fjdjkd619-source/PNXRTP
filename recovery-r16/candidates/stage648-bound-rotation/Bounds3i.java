package org.powernukkitx.terra.crosschunk.bounds;

import java.util.Objects;

/** Inclusive integer AABB in structure-local coordinates. */
public record Bounds3i(int minX, int minY, int minZ, int maxX, int maxY, int maxZ) {
    public Bounds3i {
        if (minX > maxX || minY > maxY || minZ > maxZ)
            throw new IllegalArgumentException("Inverted 3D bounds");
    }

    public boolean contains(int x, int y, int z) {
        return x >= minX && x <= maxX && y >= minY && y <= maxY && z >= minZ && z <= maxZ;
    }

    public Bounds3i translate(int x, int y, int z) {
        return new Bounds3i(Math.addExact(minX, x), Math.addExact(minY, y), Math.addExact(minZ, z),
                Math.addExact(maxX, x), Math.addExact(maxY, y), Math.addExact(maxZ, z));
    }

    public Bounds3i rotate(QuarterTurn turn) {
        Objects.requireNonNull(turn, "turn");
        Bounds3i result = FAST ? rotateEndpoints(turn) : rotateCorners(turn);
        if (SHADOW) {
            int[] count = COUNTS.get();
            int n = ++count[0];
            if (n == 1 || n == 128 || (n & 4095) == 0) {
                Bounds3i shadow = FAST ? rotateCorners(turn) : rotateEndpoints(turn);
                if (!result.equals(shadow))
                    throw new AssertionError("P121_BOUND_ROTATION_MISMATCH " + this + " " + turn);
                boolean guard = StackWalker.getInstance().walk(frames -> frames.anyMatch(frame ->
                        frame.getClassName().equals("org.powernukkitx.terra.crosschunk.bounds.PlacementRuntimeGuard")));
                System.out.println("P121_BOUND_ROTATION_SHADOW fast="+FAST+" exact=true guard="+guard
                        +" n="+n+" tid="+Thread.currentThread().threadId());
            }
        }
        return result;
    }

    private static final boolean FAST = Boolean.getBoolean("pnxterra.fixture.boundRotation");
    private static final boolean SHADOW = Boolean.getBoolean("pnxterra.fixture.boundRotationShadow");
    private static final ThreadLocal<int[]> COUNTS = ThreadLocal.withInitial(() -> new int[1]);

    private Bounds3i rotateCorners(QuarterTurn turn) {
        int[][] corners = {{minX,minZ},{minX,maxZ},{maxX,minZ},{maxX,maxZ}};
        int loX = Integer.MAX_VALUE, hiX = Integer.MIN_VALUE;
        int loZ = Integer.MAX_VALUE, hiZ = Integer.MIN_VALUE;
        for (int[] p : corners) {
            int x, z;
            switch (turn) {
                case NONE -> { x = p[0]; z = p[1]; }
                case CLOCKWISE_90 -> { x = -p[1]; z = p[0]; }
                case HALF -> { x = -p[0]; z = -p[1]; }
                case COUNTERCLOCKWISE_90 -> { x = p[1]; z = -p[0]; }
                default -> throw new AssertionError(turn);
            }
            loX = Math.min(loX, x); hiX = Math.max(hiX, x);
            loZ = Math.min(loZ, z); hiZ = Math.max(hiZ, z);
        }
        return new Bounds3i(loX, minY, loZ, hiX, maxY, hiZ);
    }

    private Bounds3i rotateEndpoints(QuarterTurn turn) {
        // Quarter turns independently permute/sign the axes. Their extrema
        // are always among the two original endpoints, so four corner arrays
        // do not need to be constructed on every accepted placement.
        // Deliberately use min/max of both negated endpoints: -MIN_VALUE wraps
        // in Java, just as in the former per-corner enumeration.
        return switch (turn) {
            case NONE -> new Bounds3i(minX, minY, minZ, maxX, maxY, maxZ);
            case CLOCKWISE_90 -> new Bounds3i(Math.min(-minZ, -maxZ), minY, minX,
                    Math.max(-minZ, -maxZ), maxY, maxX);
            case HALF -> new Bounds3i(Math.min(-minX, -maxX), minY, Math.min(-minZ, -maxZ),
                    Math.max(-minX, -maxX), maxY, Math.max(-minZ, -maxZ));
            case COUNTERCLOCKWISE_90 -> new Bounds3i(minZ, minY, Math.min(-minX, -maxX),
                    maxZ, maxY, Math.max(-minX, -maxX));
        };
    }

    public enum QuarterTurn { NONE, CLOCKWISE_90, HALF, COUNTERCLOCKWISE_90 }
}
