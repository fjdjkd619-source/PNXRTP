package stage778;
public final class Verify {
    public static void main(String[] args)throws Exception {
        ClassLoader l=Verify.class.getClassLoader();
        for(String n:new String[]{"org.powernukkitx.level.Level","org.powernukkitx.scheduler.ServerScheduler","org.powernukkitx.scheduler.TaskHandler","org.powernukkitx.scheduler.AsyncTask","stage778.HeartbeatProbe","stage778.HeartbeatProbe$Session"}) {
            Class<?> c=Class.forName(n,false,l);
            c.getDeclaredMethods(); // force signature resolution without class initialization
        }
        System.out.println("PASS: actual frozen modified classes verified/linked, no class initialization requested");
    }
}
