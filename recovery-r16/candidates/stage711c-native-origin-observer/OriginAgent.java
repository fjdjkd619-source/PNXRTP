package stage711c;

import java.lang.instrument.*;
import java.nio.file.*;
import java.security.*;
import java.util.HexFormat;
import java.util.concurrent.atomic.AtomicInteger;

/** Observation only. Never returns transformed bytes or redefines any class. */
public final class OriginAgent {
    public static void premain(String arg, Instrumentation inst) throws Exception {
        Path out=Path.of(arg).toAbsolutePath().normalize();
        Files.createDirectory(out); // unique phase-owned evidence directory
        // Warm dependencies before installing the observer.
        MessageDigest.getInstance("SHA-256").digest(new byte[0]);
        HexFormat.of().formatHex(new byte[0]);
        Files.writeString(out.resolve("ready"),"Stage711c observation-only\n",StandardOpenOption.CREATE_NEW);
        inst.addTransformer(new Observer(out),false);
    }
    private static String identity(ClassLoader loader){
        if(loader==null)return "bootstrap";
        return loader.getClass().getName()+"@"+Integer.toHexString(System.identityHashCode(loader));
    }
    private static String safe(String value){
        return value.replace("\\","/").replace("\n"," ").replace("\r"," ").replace("\t"," ");
    }
    private static final class Observer implements ClassFileTransformer {
        private final Path out;
        private final AtomicInteger generated=new AtomicInteger(), tracked=new AtomicInteger(), errors=new AtomicInteger();
        Observer(Path out){this.out=out;}
        @Override public byte[] transform(ClassLoader loader,String name,Class<?> redef,ProtectionDomain domain,byte[] buffer){
            if(name==null || redef!=null)return null;
            boolean gen=name.startsWith("com/dfsek/paralithic/ExpressionIMPL") || name.contains("ExpressionIMPL");
            boolean target=name.equals("com/dfsek/paralithic/util/DynamicClassLoader") ||
                name.equals("com/dfsek/paralithic/eval/ExpressionBuilder") ||
                name.equals("com/dfsek/paralithic/eval/parser/Parser") ||
                name.equals("com/dfsek/paralithic/Expression") ||
                name.equals("com/dfsek/paralithic/util/ExpressionScratch711") ||
                name.equals("com/dfsek/terra/addons/noise/samplers/noise/ExpressionFunction");
            if(!gen&&!target)return null;
            int id=gen?generated.incrementAndGet():tracked.incrementAndGet();
            if(id>(gen?128:64))return null;
            try {
                String label=(gen?"generated-":"class-")+id;
                String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(buffer));
                String code=domain==null||domain.getCodeSource()==null||domain.getCodeSource().getLocation()==null
                    ?"<none>":domain.getCodeSource().getLocation().toString();
                StringBuilder details=new StringBuilder("name\t").append(safe(name))
                    .append("\nloader\t").append(identity(loader))
                    .append("\nparent\t").append(identity(loader==null?null:loader.getParent()))
                    .append("\nsource\t").append(safe(code))
                    .append("\nbytes\t").append(buffer.length)
                    .append("\nsha256\t").append(sha).append("\n");
                if(buffer.length<=262144) {
                    Files.write(out.resolve(label+".class"),buffer,StandardOpenOption.CREATE_NEW);
                    details.append("captured\ttrue\n");
                } else details.append("captured\tfalse\n");
                int frames=0;
                for(StackTraceElement s:Thread.currentThread().getStackTrace()) {
                    if(frames++>=32)break;
                    details.append("stack\t").append(safe(s.toString())).append("\n");
                }
                Files.writeString(out.resolve(label+".txt"),details.toString(),StandardOpenOption.CREATE_NEW);
            } catch(Exception|LinkageError failure){
                if(errors.incrementAndGet()<=4)System.err.println("P121_STAGE711C_OBSERVATION_ERROR "+failure.getClass().getName()+": "+failure.getMessage());
            }
            return null;
        }
    }
}
