package org.powernukkitx.level.format;

import java.util.*;

/** Opaque durable generation publication quarantine for an exact native
 * checkpoint group. Core only owns the fence, not its adapter-specific
 * recovery semantics. Presence on disk closes the fence even when malformed.
 * V2 additionally quarantines the exact read-only exterior; legacy effect
 * and release APIs must refuse it rather than treating exterior as owners. */
public record GenerationPublicationHold(String groupIdentity,List<Owner> owners,List<Owner> effectOwners) {
    public static final String EXTRA_DATA_KEY="pnx:generation-publication-hold-v1";
    private static final String VERSION="pnx-generation-publication-hold-v1";
    private static final String ENVELOPE_VERSION="pnx-generation-publication-hold-v2";
    public static final int MAX_OWNERS=8, MAX_ENVELOPE=40;
    public record Owner(int x,int z) implements Comparable<Owner>{
        @Override public int compareTo(Owner o){int c=Integer.compare(x,o.x);return c==0?Integer.compare(z,o.z):c;}
    }
    public GenerationPublicationHold(String groupIdentity,List<Owner> owners){this(groupIdentity,owners,owners);}
    public GenerationPublicationHold {
        if(groupIdentity==null||!groupIdentity.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("Invalid hold identity");
        owners=List.copyOf(owners);effectOwners=List.copyOf(effectOwners);
        sorted(effectOwners,MAX_OWNERS);sorted(owners,owners.equals(effectOwners)?MAX_OWNERS:MAX_ENVELOPE);
        if(!owners.equals(effectOwners)&&!owners.equals(envelope(effectOwners)))throw new IllegalArgumentException("Incomplete native hold exterior");
    }
    private static void sorted(List<Owner> members,int limit){
        if(members.size()<2||members.size()>limit)throw new IllegalArgumentException("Invalid generation hold group size");
        Owner previous=null;for(Owner owner:members){if(previous!=null&&previous.compareTo(owner)>=0)throw new IllegalArgumentException("Unsorted or duplicate hold member");previous=owner;}
    }
    private static List<Owner> envelope(List<Owner> effects){
        var all=new TreeSet<>(effects);int min=Math.floorDiv(Integer.MIN_VALUE,16),max=Math.floorDiv(Integer.MAX_VALUE,16);
        for(var p:effects){
            if(p.x<min||p.x>max||p.z<min||p.z>max)throw new IllegalArgumentException("Effect owner outside block coordinates");
            if(p.x>min)all.add(new Owner(p.x-1,p.z));if(p.x<max)all.add(new Owner(p.x+1,p.z));
            if(p.z>min)all.add(new Owner(p.x,p.z-1));if(p.z<max)all.add(new Owner(p.x,p.z+1));
        }
        if(all.size()>MAX_ENVELOPE||all.size()==effects.size())throw new IllegalArgumentException("Invalid native hold exterior");
        return List.copyOf(all);
    }
    public static GenerationPublicationHold create(String groupIdentity,Collection<Owner> participants){
        return new GenerationPublicationHold(groupIdentity,participants.stream().sorted().toList());
    }
    public static GenerationPublicationHold createEnvelope(String groupIdentity,Collection<Owner> effectOwners){
        var effect=effectOwners.stream().sorted().toList();sorted(effect,MAX_OWNERS);
        return new GenerationPublicationHold(groupIdentity,envelope(effect),effect);
    }
    public boolean isNativeEnvelope(){return !owners.equals(effectOwners);}
    public boolean contains(int x,int z){return Collections.binarySearch(owners,new Owner(x,z))>=0;}
    private static String body(List<Owner> members){
        StringJoiner body=new StringJoiner(";");for(Owner owner:members)body.add(owner.x()+","+owner.z());return body.toString();
    }
    public String encode(){
        if(isNativeEnvelope())return ENVELOPE_VERSION+"|"+groupIdentity+"|"+body(owners)+"|"+body(effectOwners);
        return VERSION+"|"+groupIdentity+"|"+body(owners);
    }
    public static GenerationPublicationHold decode(String encoded){
        if(encoded==null||encoded.length()>1400)throw new IllegalArgumentException("Missing or oversized generation hold");
        String[] parts=encoded.split("\\|",-1);
        boolean envelope=parts.length==4&&ENVELOPE_VERSION.equals(parts[0]);
        if(!envelope&&(parts.length!=3||!VERSION.equals(parts[0])||encoded.length()>300))throw new IllegalArgumentException("Unknown generation hold");
        try{
            var owners=parse(parts[2]);var value=new GenerationPublicationHold(parts[1],owners,envelope?parse(parts[3]):owners);
            if(!value.encode().equals(encoded))throw new IllegalArgumentException("Noncanonical generation hold");
            return value;
        }catch(IllegalArgumentException ex){throw new IllegalArgumentException("Invalid generation publication hold",ex);}
    }
    private static List<Owner> parse(String body){
        List<Owner> owners=new ArrayList<>();
        for(String row:body.split(";",-1)){String[] c=row.split(",",-1);if(c.length!=2)throw new IllegalArgumentException("Invalid hold member");owners.add(new Owner(Integer.parseInt(c[0]),Integer.parseInt(c[1])));}
        return owners;
    }
}
