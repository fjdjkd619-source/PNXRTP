import java.util.*;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt;

public final class ShippedEnvelopePhaseProbe {
 static int n;
 static void yes(boolean value,String m){n++;if(!value)throw new AssertionError(m);}
 static void reject(Runnable op){try{op.run();throw new AssertionError("invalid phase transition accepted");}catch(IllegalArgumentException|IllegalStateException expected){n++;}}
 public static void main(String[] args){
  var owners=List.of(new GenerationPublicationHold.Owner(0,0),new GenerationPublicationHold.Owner(1,0));
  var hold=GenerationPublicationHold.createEnvelope("a".repeat(64),owners);
  var pending=GenerationEnvelopePhaseReceipt.pending(hold);var running=pending.begin();
  yes(pending.phase()==GenerationEnvelopePhaseReceipt.Phase.PENDING&&running.phase()==GenerationEnvelopePhaseReceipt.Phase.RUNNING,"phase sequence");
  yes(pending.matches(hold)&&running.matches(hold)&&running.groupIdentity().equals(pending.groupIdentity()),"immutable group identity");
  yes(GenerationEnvelopePhaseReceipt.decode(pending.encode()).equals(pending)&&GenerationEnvelopePhaseReceipt.decode(running.encode()).equals(running),"canonical round trip");
  reject(running::begin);reject(()->pending.settle("b".repeat(64)));reject(()->GenerationEnvelopePhaseReceipt.pending(GenerationPublicationHold.create("a".repeat(64),owners)));
  reject(()->GenerationEnvelopePhaseReceipt.decode(pending.encode().replace("|-|","|bad|")+"x"));
  reject(()->new GenerationEnvelopePhaseReceipt(hold.groupIdentity(),GenerationEnvelopePhaseReceipt.Phase.RUNNING,"b".repeat(64)));
  var settled=running.settle("c".repeat(64));yes(settled.phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED&&settled.matches(hold),"typed future settlement format only");
  reject(settled::begin);reject(()->settled.settle("d".repeat(64)));
  System.out.println("SHIPPED_NATIVE_ENVELOPE_PHASE_PASS checks="+n);
 }
}
