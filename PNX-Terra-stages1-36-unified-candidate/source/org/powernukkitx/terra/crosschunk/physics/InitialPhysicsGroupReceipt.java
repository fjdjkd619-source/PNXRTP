package org.powernukkitx.terra.crosschunk.physics;

import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import java.util.regex.Pattern;

/**
 * Versioned common receipt for a bounded, never-published native generation
 * group. Every exact retained participant stores the SAME canonical receipt
 * in its extra data, in one native LevelDB batch. It binds the direct owner
 * fixed point, complete projection identities, and active normal roots.
 *
 * The caller still owns native lifetime, atomic group persistence, true
 * effect settlement, actor ownership and independent raw readback. A RUNNING
 * receipt never authorizes replay; direct closure is not cascade closure.
 */
public record InitialPhysicsGroupReceipt(String worldSha256, List<Member> members,
                                         int activeRootCount, String rootsSha256,
                                         Phase phase, String effectsSha256, String frozenTicksSha256, String walProjectionsSha256, String boundaryProjectionsSha256) {
    public static final String EXTRA_DATA_KEY="pnxterra:initial-physics-group-v1";
    private static final String VERSION="pnxterra-initial-physics-group-v1";
    private static final String FROZEN_VERSION="pnxterra-initial-physics-group-v2";
    private static final String WAL_VERSION="pnxterra-initial-physics-group-v3";
    private static final String BOUNDARY_VERSION="pnxterra-initial-physics-group-v4";
    private static final Pattern SHA=Pattern.compile("[0-9a-f]{64}");
    private static final int MAX_BYTES=1800;
    public enum Phase { PENDING, RUNNING, SETTLED }
    public enum Recovery { DISPATCH_NOT_STARTED, EFFECT_RECOVERY_REQUIRED, NATIVE_EFFECTS_SETTLED, LEGACY_UNKNOWN, INCOMPLETE_OR_DIVERGENT }
    public record Member(ChunkPos target,String projectionSha256,int activeRoots) {
        public Member {
            Objects.requireNonNull(target,"target");requireSha(projectionSha256,"projection");
            if(activeRoots<0||activeRoots>InitialPhysicsOwnerClosure.MAX_ACTIVE_ROOTS)throw new IllegalArgumentException("Invalid member root count");
        }
    }

    /** Historical empty-only receipt encoding remains byte-for-byte unchanged. */
    public InitialPhysicsGroupReceipt(String worldSha256,List<Member> members,int activeRootCount,
            String rootsSha256,Phase phase,String effectsSha256){
        this(worldSha256,members,activeRootCount,rootsSha256,phase,effectsSha256,"-","-","-");
    }
    public InitialPhysicsGroupReceipt(String worldSha256,List<Member> members,int activeRootCount,
            String rootsSha256,Phase phase,String effectsSha256,String frozenTicksSha256){
        this(worldSha256,members,activeRootCount,rootsSha256,phase,effectsSha256,frozenTicksSha256,"-","-");
    }
    public InitialPhysicsGroupReceipt(String worldSha256,List<Member> members,int activeRootCount,
            String rootsSha256,Phase phase,String effectsSha256,String frozenTicksSha256,String walProjectionsSha256){
        this(worldSha256,members,activeRootCount,rootsSha256,phase,effectsSha256,frozenTicksSha256,walProjectionsSha256,"-");
    }
    public InitialPhysicsGroupReceipt {
        requireSha(worldSha256,"world");
        members=List.copyOf(members);
        if(members.size()<2||members.size()>InitialPhysicsOwnerClosure.MAX_OWNERS)
            throw new IllegalArgumentException("Invalid group owner count");
        int count=0;ChunkPos previous=null;
        for(var member:members){
            if(previous!=null&&previous.compareTo(member.target())>=0)
                throw new IllegalArgumentException("Members must be exact, unique and sorted");
            previous=member.target();count=Math.addExact(count,member.activeRoots());
        }
        if(activeRootCount<1||activeRootCount>InitialPhysicsOwnerClosure.MAX_ACTIVE_ROOTS||count!=activeRootCount)
            throw new IllegalArgumentException("Invalid total root count");
        requireSha(rootsSha256,"active roots");Objects.requireNonNull(phase,"phase");
        if(!"-".equals(frozenTicksSha256))requireSha(frozenTicksSha256,"frozen native ticks");
        if(!"-".equals(walProjectionsSha256)){
            requireSha(walProjectionsSha256,"WAL projection set");
            if("-".equals(frozenTicksSha256))throw new IllegalArgumentException("WAL-bound group requires native frozen tick identity");
        }
        if(!"-".equals(boundaryProjectionsSha256)){
            requireSha(boundaryProjectionsSha256,"read-only WAL boundary set");
            if("-".equals(walProjectionsSha256))throw new IllegalArgumentException("Boundary requires owner WAL projection identity");
        }
        if(phase==Phase.SETTLED)requireSha(effectsSha256,"settled effects");
        else if(!"-".equals(effectsSha256))throw new IllegalArgumentException("Premature effects receipt");
    }

    public static InitialPhysicsGroupReceipt prepare(String worldKey,Collection<ChunkPos> requested,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> available){
        if(worldKey==null||worldKey.isBlank())throw new IllegalArgumentException("Missing world key");
        var plan=InitialPhysicsOwnerClosure.plan(requested,available);
        if(!plan.hasCompleteDirectClosure())throw new IllegalStateException("Incomplete direct physics owner closure: "+plan.status());
        Map<ChunkPos,Integer> counts=new TreeMap<>();
        for(PhysicsIntent root:plan.activeRoots())counts.merge(root.chunk(),1,Integer::sum);
        List<Member> members=plan.owners().stream().map(p->new Member(p,
                plan.examinedProjectionSha256().get(p),counts.getOrDefault(p,0))).toList();
        return new InitialPhysicsGroupReceipt(hex(sha().digest(worldKey.getBytes(StandardCharsets.UTF_8))),members,
                plan.activeRoots().size(),rootIdentity(plan.activeRoots()),Phase.PENDING,"-");
    }

    private static String rootIdentity(List<PhysicsIntent> roots){
        MessageDigest hash=sha();hash.update("pnxterra-native-group-roots-v1\0".getBytes(StandardCharsets.US_ASCII));
        ByteBuffer bytes=ByteBuffer.allocate(12);
        for(var root:roots){bytes.clear();bytes.putInt(root.x()).putInt(root.y()).putInt(root.z());hash.update(bytes.array());}
        return hex(hash.digest());
    }
    public List<ChunkPos> owners(){return members.stream().map(Member::target).toList();}
    public boolean hasFrozenTicks(){return !"-".equals(frozenTicksSha256);}
    /** Bind independently captured, pre-write native queue identity exactly once. */
    public InitialPhysicsGroupReceipt bindFrozenTicks(String digest){
        if(phase!=Phase.PENDING||hasFrozenTicks())throw new IllegalStateException("Cannot rebind native tick receipt");
        requireSha(digest,"frozen native ticks");
        return new InitialPhysicsGroupReceipt(worldSha256,members,activeRootCount,rootsSha256,phase,effectsSha256,digest);
    }
    public boolean hasWalProjections(){return !"-".equals(walProjectionsSha256);}
    /** Distinct WAL placement identity: never substitute full native terrain
     * hashes or manufacture missing projections from the cold owner state. */
    public InitialPhysicsGroupReceipt bindWalProjections(Map<ChunkPos,String> independentlyExpected){
        if(phase!=Phase.PENDING||!hasFrozenTicks()||hasWalProjections())throw new IllegalStateException("Cannot bind WAL projection set");
        return withWalIdentity(walIdentity(independentlyExpected));
    }
    public void verifyWalProjections(Map<ChunkPos,String> independentlyExpected){
        if(!hasWalProjections()||!walProjectionsSha256.equals(walIdentity(independentlyExpected)))
            throw new IllegalStateException("WAL projection set differs from receipt");
    }
    private String walIdentity(Map<ChunkPos,String> expected){
        var ordered=new TreeMap<>(Map.copyOf(expected));
        if(!ordered.keySet().equals(Set.copyOf(owners())))throw new IllegalArgumentException("WAL projection owner set mismatch");
        MessageDigest hash=sha();hash.update("pnxterra-native-group-wal-projections-v1\0".getBytes(StandardCharsets.US_ASCII));
        for(var e:ordered.entrySet()){
            requireSha(e.getValue(),"WAL projection");
            hash.update(ByteBuffer.allocate(8).putInt(e.getKey().x()).putInt(e.getKey().z()).array());
            hash.update(HexFormat.of().parseHex(e.getValue()));
        }
        return hex(hash.digest());
    }
    private InitialPhysicsGroupReceipt withWalIdentity(String digest){
        return new InitialPhysicsGroupReceipt(worldSha256,members,activeRootCount,rootsSha256,phase,effectsSha256,frozenTicksSha256,digest);
    }
    /** V4 commits the exact external face-neighbor WAL identity set. This
     * is a distinct durable identity, not a proof of native physical state,
     * successful re-acquisition, or permission to replay RUNNING effects. */
    public boolean hasBoundaryProjections(){return !"-".equals(boundaryProjectionsSha256);}
    public InitialPhysicsGroupReceipt bindBoundaryProjections(Collection<ChunkPos> requested,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> independentlyExpected){
        if(phase!=Phase.PENDING||!hasWalProjections()||hasBoundaryProjections())throw new IllegalStateException("Cannot bind boundary projection set");
        return withBoundaryIdentity(boundaryIdentity(requested,independentlyExpected));
    }
    public void verifyBoundaryProjections(Collection<ChunkPos> requested,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> independentlyExpected){
        if(!hasBoundaryProjections()||!boundaryProjectionsSha256.equals(boundaryIdentity(requested,independentlyExpected)))
            throw new IllegalStateException("Read-only WAL boundary differs from receipt");
    }
    private String boundaryIdentity(Collection<ChunkPos> requested,Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> available){
        var plan=InitialPhysicsOwnerClosure.planWithInboundBoundary(requested,available);
        if(!plan.complete()||!plan.direct().owners().equals(owners())||plan.direct().activeRoots().size()!=activeRootCount
                ||!rootIdentity(plan.direct().activeRoots()).equals(rootsSha256))throw new IllegalStateException("Incomplete or changed bidirectional owner closure");
        // Owner WAL identities and active roots are part of the existing v3
        // receipt; boundary MUST be computed from the same exact WAL proof.
        verifyWalProjections(plan.direct().examinedProjectionSha256());
        var ordered=new TreeMap<>(plan.examinedBoundarySha256());
        if(ordered.isEmpty())throw new IllegalArgumentException("Missing exact exterior projection set");
        MessageDigest hash=sha();hash.update("pnxterra-native-group-boundary-v1\0".getBytes(StandardCharsets.US_ASCII));
        hash.update(HexFormat.of().parseHex(worldSha256));hash.update(HexFormat.of().parseHex(walProjectionsSha256));hash.update(HexFormat.of().parseHex(rootsSha256));
        for(var e:ordered.entrySet()){
            requireSha(e.getValue(),"boundary WAL projection");
            hash.update(ByteBuffer.allocate(8).putInt(e.getKey().x()).putInt(e.getKey().z()).array());hash.update(HexFormat.of().parseHex(e.getValue()));
        }
        return hex(hash.digest());
    }
    private InitialPhysicsGroupReceipt withBoundaryIdentity(String digest){
        return new InitialPhysicsGroupReceipt(worldSha256,members,activeRootCount,rootsSha256,phase,effectsSha256,frozenTicksSha256,walProjectionsSha256,digest);
    }
    public InitialPhysicsGroupReceipt beginNativeEffects(){
        if(phase!=Phase.PENDING)throw new IllegalStateException("Group effects already started");
        return new InitialPhysicsGroupReceipt(worldSha256,members,activeRootCount,rootsSha256,Phase.RUNNING,"-",frozenTicksSha256,walProjectionsSha256,boundaryProjectionsSha256);
    }
    /** The caller independently certifies every settled native effect AND
     * includes the receipt and effect data in the same native sync batch. */
    public InitialPhysicsGroupReceipt settleWithNativeEffects(String digest){
        if(phase!=Phase.RUNNING)throw new IllegalStateException("No running group to settle");
        return new InitialPhysicsGroupReceipt(worldSha256,members,activeRootCount,rootsSha256,Phase.SETTLED,digest,frozenTicksSha256,walProjectionsSha256,boundaryProjectionsSha256);
    }
    public void verifyInputs(String worldKey,Collection<ChunkPos> requested,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> available){
        if(hasBoundaryProjections())throw new IllegalStateException("V4 requires an independent boundary proof");
        var expected=prepare(worldKey,requested,available);
        if(hasFrozenTicks())expected=expected.bindFrozenTicks(frozenTicksSha256);
        if(hasWalProjections())expected=expected.withWalIdentity(walProjectionsSha256);
        if(!sameInputs(expected))throw new IllegalStateException("Group receipt does not match revalidated projections");
    }
    public void verifyInputsWithBoundary(String worldKey,Collection<ChunkPos> requested,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> nativeAvailable,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> independentlyExpectedWal){
        if(!hasBoundaryProjections())throw new IllegalStateException("V4 boundary identity required");
        // Original requested roots may only reach reverse owners via WAL
        // boundary expansion, so native owner comparison starts from the
        // exact receipt owner set; the separate WAL proof uses the request.
        var expected=prepare(worldKey,owners(),nativeAvailable).bindFrozenTicks(frozenTicksSha256)
                .withWalIdentity(walProjectionsSha256).bindBoundaryProjections(requested,independentlyExpectedWal);
        if(!sameInputs(expected))throw new IllegalStateException("Group receipt does not match independently revalidated owner/boundary projections");
    }
    private boolean sameInputs(InitialPhysicsGroupReceipt other){
        return worldSha256.equals(other.worldSha256)&&members.equals(other.members)
                &&activeRootCount==other.activeRootCount&&rootsSha256.equals(other.rootsSha256)
                &&frozenTicksSha256.equals(other.frozenTicksSha256)&&walProjectionsSha256.equals(other.walProjectionsSha256)
                &&boundaryProjectionsSha256.equals(other.boundaryProjectionsSha256);
    }

    /** The expected identities must be established independently from closed
     * projections. Metadata absent everywhere is legacy/unknown. A missing
     * or divergent owner is never treated as a fresh generation group. */
    public static Recovery recover(InitialPhysicsGroupReceipt expected,Map<ChunkPos,String> stored){
        Objects.requireNonNull(expected,"expected");Objects.requireNonNull(stored,"stored");
        if(expected.hasBoundaryProjections())return Recovery.INCOMPLETE_OR_DIVERGENT;
        return recoverExact(expected,stored);
    }
    /** V4 phase classification requires independently obtained current native
     * owner and full WAL frontier proof. No fallback to a decoded hash. */
    public static Recovery recoverWithBoundary(InitialPhysicsGroupReceipt expected,Map<ChunkPos,String> stored,
            String worldKey,Collection<ChunkPos> requested,Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> nativeAvailable,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> independentlyExpectedWal){
        try{expected.verifyInputsWithBoundary(worldKey,requested,nativeAvailable,independentlyExpectedWal);}
        catch(IllegalArgumentException|IllegalStateException|ArithmeticException bad){return Recovery.INCOMPLETE_OR_DIVERGENT;}
        return recoverExact(expected,stored);
    }
    private static Recovery recoverExact(InitialPhysicsGroupReceipt expected,Map<ChunkPos,String> stored){
        if(!stored.keySet().equals(Set.copyOf(expected.owners())))return Recovery.INCOMPLETE_OR_DIVERGENT;
        if(stored.values().stream().allMatch(v->v==null||v.isEmpty()))return Recovery.LEGACY_UNKNOWN;
        InitialPhysicsGroupReceipt identical=null;
        for(String encoded:stored.values()){
            if(encoded==null||encoded.isEmpty())return Recovery.INCOMPLETE_OR_DIVERGENT;
            InitialPhysicsGroupReceipt current;
            try{current=decode(encoded);}catch(IllegalArgumentException invalid){return Recovery.INCOMPLETE_OR_DIVERGENT;}
            if(!expected.sameInputs(current)||identical!=null&&!identical.equals(current))
                return Recovery.INCOMPLETE_OR_DIVERGENT;
            identical=current;
        }
        return switch(Objects.requireNonNull(identical).phase()){
            case PENDING->Recovery.DISPATCH_NOT_STARTED;
            case RUNNING->Recovery.EFFECT_RECOVERY_REQUIRED;
            case SETTLED->Recovery.NATIVE_EFFECTS_SETTLED;
        };
    }

    public String encode(){
        StringJoiner body=new StringJoiner(";");
        for(var m:members)body.add(m.target().x()+","+m.target().z()+","+m.projectionSha256()+","+m.activeRoots());
        if(hasBoundaryProjections())return String.join("|",BOUNDARY_VERSION,worldSha256,Integer.toString(activeRootCount),rootsSha256,phase.name(),effectsSha256,body.toString(),frozenTicksSha256,walProjectionsSha256,boundaryProjectionsSha256);
        if(hasWalProjections())return String.join("|",WAL_VERSION,worldSha256,Integer.toString(activeRootCount),rootsSha256,phase.name(),effectsSha256,body.toString(),frozenTicksSha256,walProjectionsSha256);
        if(hasFrozenTicks())return String.join("|",FROZEN_VERSION,worldSha256,Integer.toString(activeRootCount),rootsSha256,phase.name(),effectsSha256,body.toString(),frozenTicksSha256);
        return String.join("|",VERSION,worldSha256,Integer.toString(activeRootCount),rootsSha256,phase.name(),effectsSha256,body.toString());
    }
    public static InitialPhysicsGroupReceipt decode(String encoded){
        if(encoded==null||encoded.length()>MAX_BYTES)throw new IllegalArgumentException("Missing or oversized group receipt");
        String[] parts=encoded.split("\\|",-1);
        boolean boundary=parts.length==10&&BOUNDARY_VERSION.equals(parts[0]);
        boolean wal=boundary||parts.length==9&&WAL_VERSION.equals(parts[0]);
        boolean frozen=wal||parts.length==8&&FROZEN_VERSION.equals(parts[0]);
        if(!frozen&&(parts.length!=7||!VERSION.equals(parts[0])))throw new IllegalArgumentException("Unknown group receipt");
        try{
            String[] rows=parts[6].split(";",-1);
            if(rows.length<2||rows.length>InitialPhysicsOwnerClosure.MAX_OWNERS)throw new IllegalArgumentException("Owner count");
            List<Member> owners=new ArrayList<>(rows.length);
            for(String row:rows){
                String[] c=row.split(",",-1);if(c.length!=4)throw new IllegalArgumentException("Invalid owner row");
                owners.add(new Member(new ChunkPos(Integer.parseInt(c[0]),Integer.parseInt(c[1])),c[2],Integer.parseInt(c[3])));
            }
            var value=new InitialPhysicsGroupReceipt(parts[1],owners,Integer.parseInt(parts[2]),parts[3],Phase.valueOf(parts[4]),parts[5],frozen?parts[7]:"-",wal?parts[8]:"-",boundary?parts[9]:"-");
            if(!encoded.equals(value.encode()))throw new IllegalArgumentException("Noncanonical group receipt");
            return value;
        }catch(IllegalArgumentException bad){throw new IllegalArgumentException("Invalid group receipt",bad);}
    }

    private static void requireSha(String value,String label){
        if(value==null||!SHA.matcher(value).matches())throw new IllegalArgumentException("Invalid "+label+" SHA256");
    }
    private static MessageDigest sha(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String hex(byte[] b){return HexFormat.of().formatHex(b);}
}
