import java.util.concurrent.*;
import org.powernukkitx.level.generator.ControlledGenerationShutdownException;
import org.powernukkitx.level.generator.PermanentGenerationException;
public final class ControlledGenerationShutdownContracts {
 public static void main(String[] args){
  var c=new ControlledGenerationShutdownException("expected controlled shutdown");
  if(!ControlledGenerationShutdownException.isExpected(c,true)
    ||!ControlledGenerationShutdownException.isExpected(new CompletionException(new ExecutionException(c)),true)
    ||ControlledGenerationShutdownException.isExpected(c,false)
    ||ControlledGenerationShutdownException.isExpected(new IllegalStateException(c.getMessage()),true)
    ||ControlledGenerationShutdownException.isExpected(new RuntimeException(c),true)
    ||ControlledGenerationShutdownException.isExpected(new PermanentGenerationException("actual journal fail",c),true)
    ||ControlledGenerationShutdownException.isExpected(null,true))throw new AssertionError("typed isolation");
  System.out.println("CONTROLLED_GENERATION_SHUTDOWN_CONTRACT_PASS typed only, exact closing owner, no generic or permanent failure suppression");
 }
}
