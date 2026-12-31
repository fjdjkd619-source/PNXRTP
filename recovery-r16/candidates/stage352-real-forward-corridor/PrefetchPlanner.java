package ru.leshaxarisha.pnxrtp;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;

/** Pure bounded geometry; no server or persistence access. */
final class PrefetchPlanner {
    static final int CANDIDATE_LIMIT = 12;
    static final int MIN_CHUNK = -1_875_000;
    static final int MAX_CHUNK = 1_875_000;

    record Coord(int x, int z) {
        long packed() { return ((long) x << 32) | (z & 0xffffffffL); }
    }

    static Coord checked(long x, long z) {
        if (x < MIN_CHUNK || x > MAX_CHUNK || z < MIN_CHUNK || z > MAX_CHUNK) return null;
        return new Coord((int) x, (int) z);
    }

    /** Motion, not gaze, is the source of speculative direction. The caller
     * discards teleports and resets history on level changes. */
    static List<Coord> ahead(double x, double z, double dx, double dz, int view, int lead) {
        double mag = Math.hypot(dx, dz);
        if (!Double.isFinite(mag) || mag < .75 || mag > 96
                || !Double.isFinite(x) || !Double.isFinite(z)) return List.of();
        double ux = dx / mag, uz = dz / mag;
        long cx = (long) Math.floor(x / 16.0), cz = (long) Math.floor(z / 16.0);
        // Use the narrow forward edge outside the enclosing Chebyshev player view,
        // never the rear or a full ring. Clamp pathological client view settings.
        int r = Math.max(2, Math.min(24, view));
        int extra = Math.max(1, Math.min(4, lead));
        double reach = (r + 1.0) / Math.max(Math.abs(ux), Math.abs(uz));
        var candidates = new LinkedHashSet<Coord>();
        int[] offsets = {0, 1, -1, 2, -2};
        for (int step = 0; step < extra && candidates.size() < CANDIDATE_LIMIT; step++) {
            for (int side : offsets) {
                if (candidates.size() == CANDIDATE_LIMIT) break;
                double d = reach + step;
                long tx = cx + Math.round(ux * d - uz * side);
                long tz = cz + Math.round(uz * d + ux * side);
                long ox = tx - cx, oz = tz - cz;
                if (Math.max(Math.abs(ox), Math.abs(oz)) <= r || ox*ux + oz*uz <= 0) continue;
                Coord coord = checked(tx, tz);
                if (coord != null) candidates.add(coord);
            }
        }
        return List.copyOf(candidates);
    }

    /** Actual motion corridor: first fill the next two/one/three front rows,
     * then preserve a limited farther lead. No rear, synthetic center, idle
     * speculation or changed visibility/simulation. */
    static List<Coord> approach(double x,double z,double dx,double dz,int view,int lead) {
        double mag=Math.hypot(dx,dz);
        if(!Double.isFinite(mag)||mag<.75||mag>96||!Double.isFinite(x)||!Double.isFinite(z))return List.of();
        long cx=(long)Math.floor(x/16.0),cz=(long)Math.floor(z/16.0);
        double ux=dx/mag,uz=dz/mag,scale=Math.max(Math.abs(ux),Math.abs(uz));
        var out=new LinkedHashSet<Coord>();
        for(int step:new int[]{2,1,3})for(int side:new int[]{0,1,-1}){
            if(step>Math.max(2,Math.min(24,view)))continue;
            double d=step/scale;long tx=cx+Math.round(ux*d-uz*side),tz=cz+Math.round(uz*d+ux*side);
            long rx=tx-cx,rz=tz-cz;
            if(rx*ux+rz*uz<=0||Math.max(Math.abs(rx),Math.abs(rz))>3)continue;
            var c=checked(tx,tz);if(c!=null)out.add(c);
        }
        for(var c:ahead(x,z,dx,dz,view,lead)){if(out.size()>=CANDIDATE_LIMIT)break;out.add(c);}
        return List.copyOf(out);
    }

    /** Round-robin interleaving. The caller rotates the first owner after each
     * actual request and globally deduplicates overlapping player corridors. */
    static List<Coord> mergeFair(List<List<Coord>> rows, int first, int max) {
        if (rows.isEmpty() || max <= 0) return List.of();
        var result = new LinkedHashSet<Coord>();
        for (int n = 0; n < CANDIDATE_LIMIT && result.size() < max; n++) {
            for (int i = 0; i < rows.size() && result.size() < max; i++) {
                List<Coord> list = rows.get(Math.floorMod(first+i, rows.size()));
                if (n < list.size()) result.add(list.get(n));
            }
        }
        return List.copyOf(result);
    }

    /** Explicit manual spawn mode only. Center included; each ring exactly
     * once, with bounded scanning and coordinate overflow protection. */
    static final class SpawnCursor {
        private final int cx, cz, radius, maxRing;
        private int ring, edge, offset;
        SpawnCursor(int cx, int cz, int radius) {
            this.cx = cx; this.cz = cz; this.radius = radius;
            this.maxRing = (radius + 15) / 16;
        }
        boolean exhausted() { return ring > maxRing; }
        List<Coord> batch(int max, int scanLimit) {
            var out = new ArrayList<Coord>();
            for (int checked = 0; checked < scanLimit && out.size() < max && !exhausted(); checked++) {
                int dx, dz;
                if (ring == 0) { dx = 0; dz = 0; ring = 1; }
                else {
                    switch (edge) {
                        case 0 -> { dx = ring; dz = -ring + offset; }
                        case 1 -> { dx = ring - offset; dz = ring; }
                        case 2 -> { dx = -ring; dz = ring - offset; }
                        default -> { dx = -ring + offset; dz = -ring; }
                    }
                    if (++offset == ring*2) { offset = 0; if (++edge == 4) { edge = 0; ring++; } }
                }
                long bx = (long) dx * 16, bz = (long) dz * 16;
                if (bx*bx+bz*bz > (long) radius*radius) continue;
                Coord coord = checked((long) cx+dx,(long) cz+dz);
                if (coord != null) out.add(coord);
            }
            return List.copyOf(out);
        }
    }
}
