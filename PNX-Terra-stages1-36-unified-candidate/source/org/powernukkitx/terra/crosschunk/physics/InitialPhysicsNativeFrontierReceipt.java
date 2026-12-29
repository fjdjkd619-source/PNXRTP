package org.powernukkitx.terra.crosschunk.physics;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import org.powernukkitx.terra.crosschunk.journal.*;

/** New, separate native-envelope receipt. V4 alone is deliberately not enough:
 * an existing WAL projection can describe exterior chunks never written to disk.
 * Binding and verification require complete source evidence and independently
 * observed native frontier identities, not merely hashes copied from a receipt.
 * No acquisition, mutation, lease, ACK or publication authority. */
public record InitialPhysicsNativeFrontierReceipt(
        InitialPhysicsGroupReceipt owners, String policySha256, int reach,
        String sourceAnchorsSha256, String nativeFrontierSha256) {
    public static final String EXTRA_DATA_KEY="pnxterra:initial-physics-native-envelope-v1";
    private static final String VERSION="pnxterra-initial-physics-native-envelope-v1";
    private static final int MAX_BYTES=3000;
    public record NativeIdentity(String terrainSha256,String frozenTicksSha256,String frozenExteriorActorSha256) {
        public NativeIdentity(String terrainSha256,String frozenTicksSha256){this(terrainSha256,frozenTicksSha256,null);}
        public NativeIdentity { requireSha(terrainSha256);requireSha(frozenTicksSha256);if(frozenExteriorActorSha256!=null)requireSha(frozenExteriorActorSha256); }
    }
    public InitialPhysicsNativeFrontierReceipt{
        Objects.requireNonNull(owners);
        if(!owners.hasBoundaryProjections()||owners.phase()!=InitialPhysicsGroupReceipt.Phase.PENDING||reach<0||reach>256)
            throw new IllegalArgumentException("exact V4 PENDING and bounded loaded reach required");
        requireSha(policySha256);requireSha(sourceAnchorsSha256);requireSha(nativeFrontierSha256);
    }
    public static InitialPhysicsNativeFrontierReceipt bind(PlacementJournal journal,InitialPhysicsGroupReceipt owners,
            String world,Collection<ChunkPos> requested,int loadedReach,GenerationPolicyReceipt.Identity independentlyLoadedPolicy,
            Map<ChunkPos,NativeIdentity> independentlyCapturedFrontier)throws IOException {
        var proof=ColdBoundaryWalEvidence.readPending(journal,owners,world,requested,loadedReach);
        var result=bindObserved(proof,independentlyLoadedPolicy,independentlyCapturedFrontier);
        ColdBoundaryWalEvidence.verifyAgain(journal,proof);
        return result;
    }
    private static InitialPhysicsNativeFrontierReceipt bindObserved(ColdBoundaryWalEvidence.Proof proof,
            GenerationPolicyReceipt.Identity policy,Map<ChunkPos,NativeIdentity> frontier){
        Objects.requireNonNull(policy);var owners=proof.receipt();
        if(!policy.worldKeySha256().equals(owners.worldSha256()))throw new IllegalArgumentException("loaded policy belongs to different world");
        var exterior=new TreeSet<>(proof.projections().keySet());exterior.removeAll(owners.owners());
        var ordered=new TreeMap<>(Map.copyOf(frontier));
        if(exterior.isEmpty()||!ordered.keySet().equals(exterior))throw new IllegalArgumentException("exact native frontier missing or extra");
        // Preserve the original actor-free receipt bytes exactly. A separate
        // hash domain binds presence and raw frozen actor identity for EVERY
        // exterior, so actor-bearing receipts can never verify as actor-free.
        boolean actors=ordered.values().stream().anyMatch(v->v.frozenExteriorActorSha256()!=null);
        var h=domain(actors?"pnxterra-native-frontier-physical-actor-v1":"pnxterra-native-frontier-physical-v1");
        for(var e:ordered.entrySet()){
            coordinate(h,e.getKey());h.update(unhex(e.getValue().terrainSha256));h.update(unhex(e.getValue().frozenTicksSha256));
            if(actors){String a=e.getValue().frozenExteriorActorSha256();h.update((byte)(a==null?0:1));if(a!=null)h.update(unhex(a));}
        }
        var anchorHash=domain("pnxterra-native-frontier-complete-sources-v1");
        for(var a:new TreeSet<>(proof.sourceAnchors()))coordinate(anchorHash,a);
        var policyHash=domain("pnxterra-native-frontier-loaded-policy-v1");
        for(var value:List.of(policy.worldKeySha256(),policy.packSha256(),policy.addonsSha256(),policy.configSha256(),policy.engineSemanticsSha256()))policyHash.update(unhex(value));
        return new InitialPhysicsNativeFrontierReceipt(owners,hex(policyHash.digest()),proof.reach(),hex(anchorHash.digest()),hex(h.digest()));
    }
    /** Re-derive using the actual current WAL and independently captured
     * physical frontier. Unrelated later append is not a durable identity
     * change; a changed WAL sequence during any single observation refuses. */
    public void verify(PlacementJournal journal,String world,Collection<ChunkPos> requested,int actualLoadedReach,
            GenerationPolicyReceipt.Identity actualLoadedPolicy,Map<ChunkPos,NativeIdentity> independentlyObservedFrontier)throws IOException{
        if(actualLoadedReach!=reach||!equals(bind(journal,owners,world,requested,actualLoadedReach,actualLoadedPolicy,independentlyObservedFrontier)))
            throw new IOException("native frontier/policy/source receipt differs from independent proof");
    }
    /** Immutable receipt remains V4 PENDING-shaped: SETTLED phase is
     * independently native. Rebind the exact WAL inputs in the appropriate
     * ACK mode without treating ACK or the stored receipt as effect proof. */
    public ColdBoundaryWalEvidence.SettledProof verifySettled(PlacementJournal journal,String world,Collection<ChunkPos> requested,int actualLoadedReach,
            GenerationPolicyReceipt.Identity actualLoadedPolicy,Map<ChunkPos,NativeIdentity> independentlyObservedFrontier,
            ColdBoundaryWalEvidence.AckMode mode)throws IOException{
        if(actualLoadedReach!=reach)throw new IOException("native frontier loaded reach differs");
        var proof=ColdBoundaryWalEvidence.readSettled(journal,owners,world,requested,actualLoadedReach,mode);
        if(!equals(bindObserved(proof.inputs(),actualLoadedPolicy,independentlyObservedFrontier)))
            throw new IOException("settled native frontier/policy/source receipt differs from independent proof");
        ColdBoundaryWalEvidence.verifySettledAgain(journal,proof,mode);
        return proof;
    }
    public String encode(){
        String body=Base64.getUrlEncoder().withoutPadding().encodeToString(owners.encode().getBytes(StandardCharsets.US_ASCII));
        return String.join("|",VERSION,body,policySha256,Integer.toString(reach),sourceAnchorsSha256,nativeFrontierSha256);
    }
    public static InitialPhysicsNativeFrontierReceipt decode(String encoded){
        if(encoded==null||encoded.length()>MAX_BYTES)throw new IllegalArgumentException("missing or oversized native frontier receipt");
        String[] parts=encoded.split("\\|",-1);
        if(parts.length!=6||!parts[0].equals(VERSION))throw new IllegalArgumentException("unknown native frontier receipt");
        try{
            var value=new InitialPhysicsNativeFrontierReceipt(InitialPhysicsGroupReceipt.decode(new String(Base64.getUrlDecoder().decode(parts[1]),StandardCharsets.US_ASCII)),
                    parts[2],Integer.parseInt(parts[3]),parts[4],parts[5]);
            if(!value.encode().equals(encoded))throw new IllegalArgumentException("noncanonical envelope receipt");
            return value;
        }catch(IllegalArgumentException bad){throw new IllegalArgumentException("invalid native frontier receipt",bad);}
    }
    public String identity(){return hex(domain("pnxterra-native-frontier-envelope-hold-v1").digest(encode().getBytes(StandardCharsets.US_ASCII)));}
    private static void requireSha(String s){if(s==null||!s.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("expected exact sha256");}
    private static byte[] unhex(String s){return HexFormat.of().parseHex(s);}
    private static String hex(byte[] b){return HexFormat.of().formatHex(b);}
    private static MessageDigest domain(String name){
        try{var h=MessageDigest.getInstance("SHA-256");h.update((name+"\0").getBytes(StandardCharsets.US_ASCII));return h;}
        catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
    }
    private static void coordinate(MessageDigest h,ChunkPos p){h.update(ByteBuffer.allocate(8).putInt(p.x()).putInt(p.z()).array());}
}
