import java.util.*;
import org.powernukkitx.level.format.GenerationPublicationHold;

/** Actual shipped Core V1 backward compatibility and V2 role separation. */
public final class ShippedEnvelopeHoldProbe {
 static int checks;
 static void yes(boolean value,String detail){checks++;if(!value)throw new AssertionError(detail);}
 static void refuses(Runnable action){try{action.run();throw new AssertionError("invalid native envelope admitted");}catch(IllegalArgumentException expected){checks++;}}
 public static void main(String[] args){
  var effects=List.of(new GenerationPublicationHold.Owner(18,18),new GenerationPublicationHold.Owner(18,19),new GenerationPublicationHold.Owner(19,18),new GenerationPublicationHold.Owner(19,19));
  String sha="a".repeat(64);
  var v1=GenerationPublicationHold.create(sha,effects);
  yes(v1.encode().equals("pnx-generation-publication-hold-v1|"+sha+"|18,18;18,19;19,18;19,19")&&GenerationPublicationHold.decode(v1.encode()).equals(v1)&&!v1.isNativeEnvelope(),"legacy exact byte form");
  var v2=GenerationPublicationHold.createEnvelope(sha,effects);
  yes(v2.isNativeEnvelope()&&v2.owners().size()==12&&v2.effectOwners().equals(effects),"4 effects, 8 outer");
  yes(GenerationPublicationHold.decode(v2.encode()).equals(v2),"v2 canonical round trip");
  yes(v2.contains(17,18)&&!v2.effectOwners().contains(new GenerationPublicationHold.Owner(17,18))&&!v2.contains(17,17),"frontier role distinct from effect owners");
  var missing=new TreeSet<>(v2.owners());missing.remove(new GenerationPublicationHold.Owner(17,18));
  refuses(()->new GenerationPublicationHold(sha,List.copyOf(missing),effects));
  var extra=new TreeSet<>(v2.owners());extra.add(new GenerationPublicationHold.Owner(17,17));
  refuses(()->new GenerationPublicationHold(sha,List.copyOf(extra),effects));
  refuses(()->GenerationPublicationHold.create(sha,v2.owners()));
  refuses(()->GenerationPublicationHold.decode(v2.encode().replace("17,18;","")));
  refuses(()->GenerationPublicationHold.createEnvelope(sha,List.of(effects.getFirst(),effects.getFirst())));
  var max=Math.floorDiv(Integer.MAX_VALUE,16);
  var edge=GenerationPublicationHold.createEnvelope(sha,List.of(new GenerationPublicationHold.Owner(max,0),new GenerationPublicationHold.Owner(max,1)));
  yes(edge.owners().size()==6&&!edge.contains(max+1,0),"coordinate clipping");
  refuses(()->GenerationPublicationHold.createEnvelope(sha,List.of(new GenerationPublicationHold.Owner(max,0),new GenerationPublicationHold.Owner(max+1,0))));
  System.out.println("SHIPPED_NATIVE_ENVELOPE_HOLD_PASS checks="+checks);
 }
}
