package org.powernukkitx.terra.crosschunk.bounds;

import java.util.Objects;
import java.util.Random;

/** Compare the allocation-free endpoint rotation to the frozen original corner algorithm. */
public final class BoundsRotationContracts {
    private static long cases;
    private static java.lang.reflect.Constructor<?> nativeConstructor;
    private static java.lang.reflect.Method nativeRotate;
    private static java.lang.reflect.Method[] nativeCoordinates;
    private static Object[] nativeTurns;
    private static Bounds3i oldRotate(Bounds3i b, Bounds3i.QuarterTurn turn) {
        Objects.requireNonNull(turn, "turn");
        int[][] corners = {{b.minX(),b.minZ()},{b.minX(),b.maxZ()},
                           {b.maxX(),b.minZ()},{b.maxX(),b.maxZ()}};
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
        return new Bounds3i(loX, b.minY(), loZ, hiX, b.maxY(), hiZ);
    }
    private static void compare(Bounds3i b) {
        for (var turn : Bounds3i.QuarterTurn.values()) {
            var expected = oldRotate(b, turn);
            var actual = b.rotate(turn);
            if (!expected.equals(actual))
                throw new AssertionError(b + " " + turn + " expected=" + expected + " actual=" + actual);
            if (nativeConstructor != null) {
                try {
                    Object original = nativeConstructor.newInstance(b.minX(),b.minY(),b.minZ(),b.maxX(),b.maxY(),b.maxZ());
                    Object rotated = nativeRotate.invoke(original,nativeTurns[turn.ordinal()]);
                    int[] want = {actual.minX(),actual.minY(),actual.minZ(),actual.maxX(),actual.maxY(),actual.maxZ()};
                    for (int i=0;i<6;i++) if (!nativeCoordinates[i].invoke(rotated).equals(want[i]))
                        throw new AssertionError("Native frozen jar differs for " + b + " " + turn + " field=" + i);
                } catch (ReflectiveOperationException ex) { throw new AssertionError(ex); }
            }
            cases++;
        }
    }
    private static Bounds3i ordered(int x1,int y1,int z1,int x2,int y2,int z2) {
        return new Bounds3i(Math.min(x1,x2),Math.min(y1,y2),Math.min(z1,z2),
                Math.max(x1,x2),Math.max(y1,y2),Math.max(z1,z2));
    }
    public static void main(String[] args) throws Exception {
        if(args.length!=1) throw new IllegalArgumentException("Expected frozen original adapter jar");
        try (var loader = new java.net.URLClassLoader(new java.net.URL[]{java.nio.file.Path.of(args[0]).toUri().toURL()}, null)) {
            String name=Bounds3i.class.getName();
            Class<?> nativeBounds=loader.loadClass(name), nativeTurn=loader.loadClass(name+"$QuarterTurn");
            if(nativeBounds==Bounds3i.class)throw new AssertionError("Native jar not isolated");
            nativeConstructor=nativeBounds.getConstructor(int.class,int.class,int.class,int.class,int.class,int.class);
            nativeRotate=nativeBounds.getMethod("rotate",nativeTurn);
            nativeTurns=nativeTurn.getEnumConstants();
            if(nativeTurns.length!=Bounds3i.QuarterTurn.values().length)throw new AssertionError("Native turn count");
            for(var turn:Bounds3i.QuarterTurn.values())if(!((Enum<?>)nativeTurns[turn.ordinal()]).name().equals(turn.name()))throw new AssertionError("Native turn ordinal mismatch");
            String[] fields={"minX","minY","minZ","maxX","maxY","maxZ"};
            nativeCoordinates=new java.lang.reflect.Method[fields.length];
            for(int i=0;i<fields.length;i++)nativeCoordinates[i]=nativeBounds.getMethod(fields[i]);

        int[] values = {Integer.MIN_VALUE,Integer.MIN_VALUE+1,-65536,-15,-1,0,1,16,65536,
                Integer.MAX_VALUE-1,Integer.MAX_VALUE};
        // Every endpoint pairing, including degenerate and integer wrap intervals,
        // along X/Z; Y is never rotated, including its full extreme domain.
        for(int x1:values)for(int x2:values)for(int z1:values)for(int z2:values)
            compare(ordered(x1,Integer.MIN_VALUE,z1,x2,Integer.MAX_VALUE,z2));
        Random rng = new Random(0x648L);
        for(int i=0;i<100_000;i++)
            compare(ordered(rng.nextInt(),rng.nextInt(),rng.nextInt(),rng.nextInt(),rng.nextInt(),rng.nextInt()));
        try { new Bounds3i(0,0,0,0,0,0).rotate(null); throw new AssertionError("null accepted"); }
        catch(NullPointerException expected) { if(!"turn".equals(expected.getMessage())) throw expected; }
        if(cases != 458_564)throw new AssertionError("unexpected cases " + cases);
        System.out.println("P121_BOUND_ROTATION_CONTRACT exact=true overflow=true frozenJar=true cases="+cases+" fast="+Boolean.getBoolean("pnxterra.fixture.boundRotation"));
        }
    }
}
