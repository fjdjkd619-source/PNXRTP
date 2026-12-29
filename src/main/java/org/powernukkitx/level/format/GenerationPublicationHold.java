package org.powernukkitx.level.format;

import java.util.*;

/** Opaque durable generation publication quarantine for an exact native
 * checkpoint group. Core only owns the fence, not its adapter-specific
 * recovery semantics. Presence on disk closes the fence even when malformed. */
public record GenerationPublicationHold(String groupIdentity,List<Owner> owners) {
    public static final String EXTRA_DATA_KEY="pnx:generation-publication-hold-v1";
    private static final String VERSION="pnx-generation-publication-hold-v1";
    public static final int MAX_OWNERS=8;
    public record Owner(int x,int z) implements Comparable<Owner>{
        @Override public int compareTo(Owner o){int c=Integer.compare(x,o.x);return c==0?Integer.compare(z,o.z):c;}
    }
    public GenerationPublicationHold {
        if(groupIdentity==null||!groupIdentity.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("Invalid hold identity");
        owners=List.copyOf(owners);
        if(owners.size()<2||owners.size()>MAX_OWNERS)throw new IllegalArgumentException("Invalid generation hold group size");
        Owner previous=null;for(Owner owner:owners){
            if(previous!=null&&previous.compareTo(owner)>=0)throw new IllegalArgumentException("Unsorted or duplicate hold member");
            previous=owner;
        }
    }
    public static GenerationPublicationHold create(String groupIdentity,Collection<Owner> participants){
        return new GenerationPublicationHold(groupIdentity,participants.stream().sorted().toList());
    }
    public boolean contains(int x,int z){return Collections.binarySearch(owners,new Owner(x,z))>=0;}
    public String encode(){
        StringJoiner body=new StringJoiner(";");for(Owner owner:owners)body.add(owner.x()+","+owner.z());
        return VERSION+"|"+groupIdentity+"|"+body;
    }
    public static GenerationPublicationHold decode(String encoded){
        if(encoded==null||encoded.length()>300)throw new IllegalArgumentException("Missing or oversized generation hold");
        String[] parts=encoded.split("\\|",-1);
        if(parts.length!=3||!VERSION.equals(parts[0]))throw new IllegalArgumentException("Unknown generation hold");
        try{
            List<Owner> owners=new ArrayList<>();
            for(String row:parts[2].split(";",-1)){
                String[] c=row.split(",",-1);if(c.length!=2)throw new IllegalArgumentException("Invalid hold member");
                owners.add(new Owner(Integer.parseInt(c[0]),Integer.parseInt(c[1])));
            }
            var value=new GenerationPublicationHold(parts[1],owners);
            if(!value.encode().equals(encoded))throw new IllegalArgumentException("Noncanonical generation hold");
            return value;
        }catch(IllegalArgumentException ex){throw new IllegalArgumentException("Invalid generation publication hold",ex);}
    }
}
