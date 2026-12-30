import java.util.UUID;
import org.powernukkitx.terra.crosschunk.journal.*;
/** Run against the shipped JAR, not against compiled candidate-tree sources. */
public final class ShippedJournalGuardProbe {
    static int errors, rejects;
    static PlacementKey key(String w,String f,String s,long n){return new PlacementKey(w,42,new ChunkPos(-1,2),f,s,-11,74,40,0,n);}
    static EntitySpawnIntent entity(double y){return new EntitySpawnIntent(new UUID(1,2),"minecraft:cow",-.2,y,.9,0,0,new byte[0]);}
    static void denied(String id,Runnable call){try{call.run();System.err.println("FAILED to reject "+id);errors++;}catch(IllegalArgumentException ex){rejects++;}}
    public static void main(String[] args) {
        key("world|42|dimension=0","f","castle",0);
        denied("world delimiter",()->key("w\037v","f","s",0));
        denied("feature delimiter",()->key("w","f\037v","s",0));
        denied("structure delimiter",()->key("w","f","s\037v",0));
        denied("negative ordinal",()->key("w","f","s",-1));
        for(double y:new double[]{Integer.MIN_VALUE,Integer.MAX_VALUE,319.0,-64.0})entity(y);
        denied("Y above int",()->entity((double)Integer.MAX_VALUE+1));
        denied("Y below int",()->entity((double)Integer.MIN_VALUE-1));
        if(errors!=0 || rejects!=6)throw new AssertionError("invalid journal inputs accepted: "+errors+"/6");
        System.out.println("PASS all 6 invalid inputs rejected in shipped placement identity and entity Y contracts; valid boundary values retained");
    }
}
