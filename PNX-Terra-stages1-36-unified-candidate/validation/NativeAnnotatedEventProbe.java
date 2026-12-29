package org.powernukkitx.terra.validation;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.event.*;
import java.lang.reflect.InaccessibleObjectException;
import java.nio.file.*;
/** Actual native plugin event registration on unmodified Java 25 module flags. */
public final class NativeAnnotatedEventProbe extends PluginBase implements Listener {
    public static final class ProbeEvent extends Event {
        private static final HandlerList HANDLERS=new HandlerList();
        public static HandlerList getHandlers(){return HANDLERS;}
        boolean invoked=false;
    }
    private int calls;
    @EventHandler public void onProbe(ProbeEvent e){if(e.invoked)throw new AssertionError("event callback duplicated");e.invoked=true;calls++;}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                if(!Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n")||!getServer().getOnlinePlayers().isEmpty())
                    throw new AssertionError("marked isolated fixture only");
                boolean red=System.getProperty("pnxterra.privategroup.mode","").equals("event-module-red");
                if(ClassLoader.class.getModule().isOpen("java.lang",getClass().getModule()))throw new AssertionError("unexpected module open flag");
                try{getServer().getPluginManager().registerEvents(this,this);}
                catch(InaccessibleObjectException denied){
                    if(!red)throw denied;
                    getLogger().info("EVENT_MODULE_RED annotated native registration rejected without opens");return;
                }
                if(red)throw new AssertionError("old Java module error did not reproduce");
                var event=new ProbeEvent();getServer().getPluginManager().callEvent(event);
                if(calls!=1||!event.invoked)throw new AssertionError("actual reflective fallback event callback");
                getLogger().info("EVENT_MODULE_GREEN annotated native registration and callback=1 without opens");
            }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        },20);
    }
}
