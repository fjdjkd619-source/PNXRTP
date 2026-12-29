package org.powernukkitx.level.format;

import java.util.Objects;

/** Core durable phase fence for a V2 generation hold. Group identity is
 * immutable across phases. RUNNING is never a replay authorization. A
 * SETTLED constructor is reserved for an independently verified future
 * effect-settlement path; no ordinary publication method accepts it. */
public record GenerationEnvelopePhaseReceipt(String groupIdentity,Phase phase,String effectsSha256) {
    public static final String EXTRA_DATA_KEY="pnx:generation-envelope-phase-v1";
    private static final String VERSION="pnx-generation-envelope-phase-v1";
    public enum Phase { PENDING, RUNNING, SETTLED }
    public GenerationEnvelopePhaseReceipt{
        if(groupIdentity==null||!groupIdentity.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("Invalid envelope identity");
        Objects.requireNonNull(phase);
        if(phase==Phase.SETTLED){if(effectsSha256==null||!effectsSha256.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("Invalid settled effects identity");}
        else if(!"-".equals(effectsSha256))throw new IllegalArgumentException("Unexpected premature effects identity");
    }
    public static GenerationEnvelopePhaseReceipt pending(GenerationPublicationHold hold){
        if(!hold.isNativeEnvelope())throw new IllegalArgumentException("Exact V2 hold required");
        return new GenerationEnvelopePhaseReceipt(hold.groupIdentity(),Phase.PENDING,"-");
    }
    public GenerationEnvelopePhaseReceipt begin(){
        if(phase!=Phase.PENDING)throw new IllegalStateException("Envelope dispatch already started");
        return new GenerationEnvelopePhaseReceipt(groupIdentity,Phase.RUNNING,"-");
    }
    public GenerationEnvelopePhaseReceipt settle(String digest){
        if(phase!=Phase.RUNNING)throw new IllegalStateException("Envelope not running");
        return new GenerationEnvelopePhaseReceipt(groupIdentity,Phase.SETTLED,digest);
    }
    public boolean matches(GenerationPublicationHold hold){return hold.isNativeEnvelope()&&hold.groupIdentity().equals(groupIdentity);}
    public String encode(){return String.join("|",VERSION,groupIdentity,phase.name(),effectsSha256);}
    public static GenerationEnvelopePhaseReceipt decode(String encoded){
        if(encoded==null||encoded.length()>200)throw new IllegalArgumentException("Invalid envelope phase receipt size");
        var parts=encoded.split("\\|",-1);
        if(parts.length!=4||!VERSION.equals(parts[0]))throw new IllegalArgumentException("Unknown envelope phase receipt");
        var result=new GenerationEnvelopePhaseReceipt(parts[1],Phase.valueOf(parts[2]),parts[3]);
        if(!result.encode().equals(encoded))throw new IllegalArgumentException("Noncanonical envelope phase receipt");
        return result;
    }
}
