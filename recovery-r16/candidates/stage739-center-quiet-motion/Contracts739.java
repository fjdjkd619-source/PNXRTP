public final class Contracts739 {
    public static void main(String[] args)throws Exception{
        String arm=args[0];
        Class<?> c=Class.forName("com.dfsek.terra.addons.chunkgenerator.generation.math.interpolation.CenterRead724");
        var cloud=c.getDeclaredField("CLOUD");cloud.setAccessible(true);
        var en=c.getDeclaredField("ENABLED");en.setAccessible(true);
        var shadow=c.getDeclaredField("SHADOW");shadow.setAccessible(true);
        var pin=c.getDeclaredField("CLASS_PIN");pin.setAccessible(true);
        if((Boolean)cloud.get(null)!=!arm.equals("bad")||(Boolean)en.get(null)!=arm.equals("on")||(Boolean)shadow.get(null))throw new AssertionError("admission");
        if(((ClassValue<?>)pin.get(null)).get(String.class)!=Boolean.FALSE)throw new AssertionError("unknown class accepted");
        var report=c.getDeclaredMethod("report",boolean.class,int.class,int.class,int.class,long.class);report.setAccessible(true);
        for(int i=0;i<30;i++)report.invoke(null,false,0,0,0,999L);
        for(int i=0;i<100;i++)report.invoke(null,true,2400,0,2400,999L);
        System.out.println("CONTRACT739 PASS "+arm);
    }
}
