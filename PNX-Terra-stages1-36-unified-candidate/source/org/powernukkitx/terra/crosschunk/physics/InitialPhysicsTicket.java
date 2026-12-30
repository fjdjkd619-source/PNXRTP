package org.powernukkitx.terra.crosschunk.physics;

import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Collection;
import java.util.HexFormat;
import java.util.Objects;
import java.util.TreeSet;
import java.util.regex.Pattern;

/**
 * Durable metadata contract for new, generation-owned physics.
 *
 * <p>A projection ACK is not evidence that the native normal update queue ever
 * executed. This separately versioned ticket binds the immutable input
 * identities and dispatch set to a target. PENDING means that no initial
 * effects have started, RUNNING means that an effect may have crossed a
 * durability boundary, and SETTLED requires a separately verified native
 * effects receipt. An absent ticket is legacy/unknown, NEVER equivalent to
 * PENDING. No code may synthesize a ticket on an already published world.
 *
 * <p>This type is only a metadata/transition contract. It does not write
 * LevelDB, acquire retains, dispatch normal updates, identify native actors,
 * verify a native effect receipt, or activate the production recovery path.
 * Those responsibilities belong to the owning Level transaction.
 */
public record InitialPhysicsTicket(String worldSha256, ChunkPos target, String projectionSha256,
                                   int activeCount, String positionsSha256,
                                   Phase phase, String effectsSha256) {
    public static final String EXTRA_DATA_KEY = "pnxterra:initial-physics-v1";
    private static final String VERSION = "pnxterra-initial-physics-v1";
    private static final Pattern SHA = Pattern.compile("[0-9a-f]{64}");
    private static final int MAX_POSITIONS = 16 * 16 * 384;
    private static final int MIN_Y = -64, MAX_Y = 319;
    public enum Phase { PENDING, RUNNING, SETTLED }
    public enum Recovery { DISPATCH_NOT_STARTED, EFFECT_RECOVERY_REQUIRED, NATIVE_EFFECTS_SETTLED, LEGACY_UNKNOWN }

    public InitialPhysicsTicket {
        requireSha(worldSha256,"world");
        Objects.requireNonNull(target,"target");
        requireSha(projectionSha256,"projection");
        if(activeCount < 1 || activeCount > MAX_POSITIONS) throw new IllegalArgumentException("Invalid physics count");
        requireSha(positionsSha256,"positions");
        Objects.requireNonNull(phase,"phase");
        if(phase == Phase.SETTLED) requireSha(effectsSha256,"native effects");
        else if(!"-".equals(effectsSha256)) throw new IllegalArgumentException("Premature effects receipt");
    }

    /** Caller establishes that this is a never-published fresh generation target. */
    public static InitialPhysicsTicket prepare(String worldKey, ChunkPos target, String projection,
                                              Collection<PhysicsIntent> intents) {
        if(worldKey==null || worldKey.isBlank()) throw new IllegalArgumentException("Missing world key");
        Objects.requireNonNull(target,"target");
        Objects.requireNonNull(intents,"intents");
        TreeSet<Position> active = new TreeSet<>();
        for(PhysicsIntent intent:intents){
            if(!target.equals(intent.chunk())) throw new IllegalArgumentException("Foreign target physics");
            if(intent.y()<MIN_Y || intent.y()>MAX_Y) throw new IllegalArgumentException("Physics outside supported dimension");
            if(intent.applyPhysics()) active.add(new Position(intent.x(),intent.y(),intent.z()));
            if(active.size()>MAX_POSITIONS) throw new IllegalArgumentException("Physics intent limit");
        }
        MessageDigest hash=sha();
        hash.update("pnxterra-active-initial-positions-v1\0".getBytes(StandardCharsets.US_ASCII));
        ByteBuffer bytes=ByteBuffer.allocate(12);
        for(Position p:active){
            bytes.clear();bytes.putInt(p.x()).putInt(p.y()).putInt(p.z());
            hash.update(bytes.array());
        }
        return new InitialPhysicsTicket(hex(sha().digest(worldKey.getBytes(StandardCharsets.UTF_8))),target,
                projection,active.size(),hex(hash.digest()),Phase.PENDING,"-");
    }

    /** Compare against revalidated WAL inputs, independently of dispatch order. */
    public void verifyInputs(String worldKey, ChunkPos position, String projection, Collection<PhysicsIntent> intents){
        InitialPhysicsTicket expected=prepare(worldKey,position,projection,intents);
        if(!worldSha256.equals(expected.worldSha256)||!target.equals(expected.target)
                ||!projectionSha256.equals(expected.projectionSha256)
                ||activeCount!=expected.activeCount||!positionsSha256.equals(expected.positionsSha256))
            throw new IllegalStateException("Initial physics ticket does not match revalidated generation inputs");
    }

    /** Must be durably stored BEFORE the first native update can mutate any state. */
    public InitialPhysicsTicket beginNativeEffects(){
        if(phase!=Phase.PENDING) throw new IllegalStateException("Initial physics is not unstarted");
        return new InitialPhysicsTicket(worldSha256,target,projectionSha256,activeCount,positionsSha256,Phase.RUNNING,"-");
    }

    /** The caller must actually verify and durably persist every native effect.
     * A syntactically valid hash alone cannot establish that fact. */
    public InitialPhysicsTicket settleAfterNativeDurability(String verifiedEffectsSha256){
        if(phase!=Phase.RUNNING) throw new IllegalStateException("No running initial physics to settle");
        return new InitialPhysicsTicket(worldSha256,target,projectionSha256,activeCount,positionsSha256,
                Phase.SETTLED,verifiedEffectsSha256);
    }

    public static Recovery recovery(InitialPhysicsTicket ticket){
        if(ticket==null)return Recovery.LEGACY_UNKNOWN;
        return switch(ticket.phase){
            case PENDING -> Recovery.DISPATCH_NOT_STARTED;
            case RUNNING -> Recovery.EFFECT_RECOVERY_REQUIRED;
            case SETTLED -> Recovery.NATIVE_EFFECTS_SETTLED;
        };
    }

    public String encode(){
        return String.join("|",VERSION,worldSha256,Integer.toString(target.x()),Integer.toString(target.z()),
                projectionSha256,Integer.toString(activeCount),positionsSha256,phase.name(),effectsSha256);
    }

    public static InitialPhysicsTicket decode(String encoded){
        if(encoded==null || encoded.length()>380)throw new IllegalArgumentException("Missing or oversized initial physics ticket");
        String[] parts=encoded.split("\\|",-1);
        if(parts.length!=9 || !VERSION.equals(parts[0]))throw new IllegalArgumentException("Unknown initial physics ticket");
        try {
            var ticket=new InitialPhysicsTicket(parts[1],new ChunkPos(Integer.parseInt(parts[2]),Integer.parseInt(parts[3])),
                    parts[4],Integer.parseInt(parts[5]),parts[6],Phase.valueOf(parts[7]),parts[8]);
            if(!ticket.encode().equals(encoded))throw new IllegalArgumentException("Non-canonical initial physics ticket");
            return ticket;
        }catch(IllegalArgumentException invalid){throw new IllegalArgumentException("Invalid initial physics ticket",invalid);}
    }

    private static void requireSha(String value,String label){
        if(value==null||!SHA.matcher(value).matches())throw new IllegalArgumentException("Invalid "+label+" SHA256");
    }
    private static MessageDigest sha(){
        try{return MessageDigest.getInstance("SHA-256");}
        catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
    }
    private static String hex(byte[] value){return HexFormat.of().formatHex(value);}
    private record Position(int x,int y,int z) implements Comparable<Position>{
        @Override public int compareTo(Position p){
            int c=Integer.compare(x,p.x);
            if(c==0)c=Integer.compare(y,p.y);
            return c==0?Integer.compare(z,p.z):c;
        }
    }
}
