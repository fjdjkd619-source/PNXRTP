package org.powernukkitx.terra.validation;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.command.Command;
import org.powernukkitx.command.CommandSender;
import org.powernukkitx.command.PluginIdentifiableCommand;
import org.powernukkitx.plugin.PluginBase;

/** Isolated server fixture, not connection or entity impersonation. Captured command senders are not players. */
public final class NativeRegistryCommandWitness extends PluginBase {
    private static final String PERM="pnxrtp.structures.list";
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,this::test,5);}
    void test(){
        try{
            var cwd=Path.of(".").toRealPath();
            if(!Files.readString(cwd.resolve(".r16-list-local-fixture")).equals(cwd+"\n")
                    ||!getServer().getIp().equals("127.0.0.1")||!getServer().hasWhitelist()||!getServer().getOnlinePlayers().isEmpty())
                throw new IllegalStateException("Only a marked allow-listed loopback fixture is allowed");
            var cmd=getServer().getCommandMap().getCommand("r16structures");
            if(!(cmd instanceof PluginIdentifiableCommand owner)||!owner.getPlugin().getName().equals("R16StructureRegistry")
                    ||!PERM.equals(cmd.getPermission())||!"op".equals(getServer().getPluginManager().getPermission(PERM).getDefault()))
                throw new AssertionError("Wrong owning plugin or permission");
            var deny=invoke(cmd,false,"list");
            if(!deny.equals(List.of("Permission denied: "+PERM)))throw new AssertionError("deny "+deny);
            var city=invoke(cmd,true,"list","fantasy_ancient_city","1");
            if(city.size()!=2||!city.getFirst().equals("R16 structures: 1 matches; page 1/1.")
                ||!city.get(1).toLowerCase(Locale.ROOT).endsWith(":fantasy_ancient_city"))throw new AssertionError("city "+city);
            var p1=invoke(cmd,true,"list","fantasy_","1");var p2=invoke(cmd,true,"list","fantasy_","2");
            if(p1.size()!=9||p2.size()!=9||!p1.getFirst().contains("169 matches; page 1/22")||!p2.getFirst().contains("169 matches; page 2/22")
                ||p1.get(8).compareTo(p2.get(1))>=0)throw new AssertionError("pages "+p1+" "+p2);
            if(!invoke(cmd,true,"list","unknown_r16_id").equals(List.of("R16 structures: 0 matches.")))throw new AssertionError("missing");
            if(!invoke(cmd,true,"list","fantasy_","999").equals(List.of("R16 structures: page outside 1..22.")))throw new AssertionError("range");
            if(!invoke(cmd,true,"generate","fantasy_ancient_city").getFirst().startsWith("Usage:"))throw new AssertionError("non-read operation exposed");
            if(!getServer().isPrimaryThread() || getServer().executeCommand(getServer().getConsoleSender(),"r16structures list fantasy_ancient_city 1")!=1)throw new AssertionError("console dispatch");
            getLogger().info("NATIVE_R16_LIST_PASS owner=R16StructureRegistry permission=op matched="+city.get(1)
                +" fantasyKeys=169 pages=22 pageSize=8 denied=true console=true clients=0 writtenChunks=notRequested");
        } catch(Throwable failure){getLogger().error("NATIVE_R16_LIST_FAIL",failure);}
    }
    List<String> invoke(Command cmd,boolean allowed,String...args){
        List<String> out=new ArrayList<>();
        var sender=(CommandSender)Proxy.newProxyInstance(CommandSender.class.getClassLoader(),new Class<?>[]{CommandSender.class},
            (obj,m,v)->switch(m.getName()){
                case "hasPermission" -> allowed && PERM.equals(v[0]);
                case "sendMessage" -> {out.add(String.valueOf(v[0]));yield null;}
                case "isPlayer","isEntity","isOp" -> false;
                case "getServer" -> getServer();
                case "getName","toString" -> "isolated-registry-witness";
                case "hashCode" -> System.identityHashCode(obj);
                case "equals" -> obj==v[0];
                default -> throw new UnsupportedOperationException(m.getName());
            });
        boolean ok=cmd.execute(sender,"r16structures",args);
        if(ok!=allowed)throw new AssertionError("native permission result "+ok);
        return out;
    }
}
