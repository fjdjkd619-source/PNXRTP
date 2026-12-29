package org.powernukkitx.terra.crosschunk.physics;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.leveldb.LevelDBChunkSerializer;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;

/** Bounded, canonical per-member proof for a future durable native-envelope
 * recovery path. No recovery or mutation authority. Initial/final snapshots
 * bind exact physical terrain, both queue certificates, frozen exterior
 * actor and all non-protocol native metadata. A final manifest digest must
 * be included in the atomic native SETTLED phase, not inferred as trusted
 * state just because cold bytes can be decoded. */
public record NativeEnvelopeDurableMemberProof(String groupIdentity,ChunkPos member,Snapshot initial,Snapshot settled) {
    public static final String EXTRA_DATA_KEY="pnxterra:native-envelope-member-proof-v1";
    private static final String VERSION="pnxterra-native-envelope-member-proof-v1";
    private static final int MAX_BYTES=2048;
    public record Snapshot(String terrain,NativeFrozenTickCheckpoint.Proof ticks,String frozenActor,String metadata) {
        public Snapshot{requireSha(terrain);Objects.requireNonNull(ticks);if(frozenActor!=null)requireSha(frozenActor);requireSha(metadata);}
        public InitialPhysicsNativeFrontierReceipt.NativeIdentity frontierIdentity(){
            return new InitialPhysicsNativeFrontierReceipt.NativeIdentity(terrain,NativeFrozenTickCheckpoint.memberIdentity(ticks),frozenActor);
        }
    }
    public NativeEnvelopeDurableMemberProof{
        requireSha(groupIdentity);Objects.requireNonNull(member);Objects.requireNonNull(initial);
        if(settled!=null&&!Objects.equals(initial.frozenActor(),settled.frozenActor()))
            throw new IllegalArgumentException("Frozen actor identity cannot change within this envelope capability");
    }
    private static void requireSha(String s){if(s==null||!s.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("Invalid bounded member proof SHA");}
    private static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    private static MessageDigest hash(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String hex(byte[] b){return HexFormat.of().formatHex(b);}
    private static byte[] unhex(String s){return HexFormat.of().parseHex(s);}
    private static void field(StringBuilder b,String s){b.append('|').append(s);}
    private static void queue(StringBuilder b,NativeFrozenTickCheckpoint.QueueProof q){field(b,Integer.toString(q.count()));field(b,Long.toString(q.clock()));field(b,q.nativeIdentity());field(b,q.delayIdentity());}
    private static void snapshot(StringBuilder b,Snapshot s){field(b,s.terrain());queue(b,s.ticks().scheduled());queue(b,s.ticks().random());field(b,s.frozenActor()==null?"-":s.frozenActor());field(b,s.metadata());}
    public String encode(){
        var b=new StringBuilder(VERSION);field(b,groupIdentity);field(b,Integer.toString(member.x()));field(b,Integer.toString(member.z()));
        snapshot(b,initial);field(b,settled==null?"PENDING":"SETTLED");if(settled!=null)snapshot(b,settled);
        var s=b.toString();if(s.getBytes(StandardCharsets.US_ASCII).length>MAX_BYTES)throw new IllegalStateException("Member proof encoding budget");
        return s;
    }
    private static Snapshot parse(String[] f,int at){
        var scheduled=new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[at+1]),Long.parseLong(f[at+2]),f[at+3],f[at+4]);
        var random=new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(f[at+5]),Long.parseLong(f[at+6]),f[at+7],f[at+8]);
        return new Snapshot(f[at],new NativeFrozenTickCheckpoint.Proof(scheduled,random),f[at+9].equals("-")?null:f[at+9],f[at+10]);
    }
    public static NativeEnvelopeDurableMemberProof decode(String encoded){
        if(encoded==null||encoded.length()>MAX_BYTES)throw new IllegalArgumentException("Member proof decoding budget");
        var f=encoded.split("\\|",-1);if((f.length!=16&&f.length!=27)||!f[0].equals(VERSION))throw new IllegalArgumentException("Wrong member proof encoding");
        boolean finalPhase=f.length==27;
        if(!f[15].equals(finalPhase?"SETTLED":"PENDING"))throw new IllegalArgumentException("Wrong member proof phase");
        var p=new NativeEnvelopeDurableMemberProof(f[1],new ChunkPos(Integer.parseInt(f[2]),Integer.parseInt(f[3])),parse(f,4),finalPhase?parse(f,16):null);
        if(!p.encode().equals(encoded))throw new IllegalArgumentException("Noncanonical member proof encoding");
        return p;
    }
    public NativeEnvelopeDurableMemberProof pendingOnly(){return new NativeEnvelopeDurableMemberProof(groupIdentity,member,initial,null);}
    public NativeEnvelopeDurableMemberProof settle(Snapshot finalSnapshot){
        if(settled!=null)throw new IllegalStateException("Member proof already settled");
        return new NativeEnvelopeDurableMemberProof(groupIdentity,member,initial,Objects.requireNonNull(finalSnapshot));
    }
    /** Remove only protocol-owned keys; preserve the exact native serialized
     * metadata semantics and type, including regional seasonal int arrays.
     * Raw/native byte equality must separately be verified at observation. */
    public static String metadataIdentity(CompoundTag nativeTag){
        var copy=Objects.requireNonNull(nativeTag).copy();
        copy.remove(GenerationPublicationHold.EXTRA_DATA_KEY).remove(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).remove(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).remove(EXTRA_DATA_KEY);
        var digest=hash();digest.update("pnxterra-member-native-metadata-v1\0".getBytes(StandardCharsets.US_ASCII));
        digest.update(LevelDBChunkSerializer.INSTANCE.writeBigEndian(copy));return hex(digest.digest());
    }
    /** Derive the exact modeled final metadata from independent stopped/raw
     * initial bytes and the certified gravity column set. Does not read
     * untrusted final metadata as an expectation and does not mutate input. */
    public NativeEnvelopeDurableMemberProof settlePredicted(String finalTerrain,NativeFrozenTickCheckpoint.Proof finalTicks,
            CompoundTag independentlyObservedInitial,Set<Integer> protectedColumns)throws IOException{
        must(settled==null&&metadataIdentity(independentlyObservedInitial).equals(initial.metadata()),"Initial native metadata differs from bounded member receipt");
        var expected=independentlyObservedInitial.copy();
        var indices=Set.copyOf(protectedColumns);
        must(indices.stream().allMatch(i->i>=0&&i<256),"Invalid protected column proof");
        if(!indices.isEmpty()){
            must(expected.contains("terra:seasonal_surface_v1"),"Missing native seasonal metadata");
            var values=expected.getIntArray("terra:seasonal_surface_v1");
            must(values.length==256,"Wrong native seasonal column count");
            var changed=values.clone();
            for(int index:indices)changed[index]=-1;
            expected.putIntArray("terra:seasonal_surface_v1",changed);
        }
        return settle(new Snapshot(finalTerrain,finalTicks,initial.frozenActor(),metadataIdentity(expected)));
    }
    public record InitialGroup(Map<ChunkPos,InitialPhysicsNativeFrontierReceipt.NativeIdentity> frontier,String manifestSha256){
        public InitialGroup{frontier=Map.copyOf(frontier);requireSha(manifestSha256);}
    }
    public static InitialGroup verifyInitialShape(InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,NativeEnvelopeDurableMemberProof> members)throws IOException{
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var exact=new TreeSet<ChunkPos>();for(var p:hold.owners())exact.add(new ChunkPos(p.x(),p.z()));
        var ordered=new TreeMap<>(members);must(ordered.keySet().equals(exact),"Incomplete durable member proof group");
        var owners=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();var frontier=new TreeMap<ChunkPos,InitialPhysicsNativeFrontierReceipt.NativeIdentity>();
        var digest=hash();digest.update("pnxterra-initial-native-member-manifest-v1\0".getBytes(StandardCharsets.US_ASCII));digest.update(unhex(receipt.identity()));
        for(var e:ordered.entrySet()){
            var p=e.getKey();var m=e.getValue();must(m.member.equals(p)&&m.groupIdentity.equals(receipt.identity()),"Foreign durable member proof "+p);
            if(receipt.owners().owners().contains(p)){
                var groupMember=receipt.owners().members().stream().filter(v->v.target().equals(p)).findFirst().orElseThrow();
                must(groupMember.projectionSha256().equals(m.initial.terrain())&&m.initial.frozenActor()==null,"Initial effect-owner native identity differs "+p);
                owners.put(p,m.initial.ticks());
            }else frontier.put(p,m.initial.frontierIdentity());
            digest.update(ByteBuffer.allocate(8).putInt(p.x()).putInt(p.z()).array());
            digest.update(hash().digest(m.pendingOnly().encode().getBytes(StandardCharsets.US_ASCII)));
        }
        must(NativeFrozenTickCheckpoint.groupIdentity(owners).equals(receipt.owners().frozenTicksSha256()),"Durable initial owner queue identity differs");
        return new InitialGroup(frontier,hex(digest.digest()));
    }
    /** Final commitment of independently proved initial and final member
     * snapshots. Warm storage must bind this digest before SETTLED; a cold
     * observer can then independently rederive it from raw and WAL evidence. */
    public static String settlementIdentity(InitialPhysicsNativeFrontierReceipt receipt,Map<ChunkPos,NativeEnvelopeDurableMemberProof> members)throws IOException{
        var initial=verifyInitialShape(receipt,members);
        var digest=hash();digest.update("pnxterra-durable-native-member-settlement-v1\0".getBytes(StandardCharsets.US_ASCII));digest.update(unhex(initial.manifestSha256()));
        for(var e:new TreeMap<>(members).entrySet()){
            var p=e.getKey();var m=e.getValue();must(m.settled!=null,"Missing final native member proof "+p);
            must(m.initial.ticks().random().equals(m.settled.ticks().random()),"Random queue altered "+p);
            must(receipt.owners().owners().contains(p)||m.initial.equals(m.settled),"Exterior final member differs "+p);
            digest.update(ByteBuffer.allocate(8).putInt(p.x()).putInt(p.z()).array());
            digest.update(hash().digest(m.encode().getBytes(StandardCharsets.US_ASCII)));
        }
        return hex(digest.digest());
    }
}
