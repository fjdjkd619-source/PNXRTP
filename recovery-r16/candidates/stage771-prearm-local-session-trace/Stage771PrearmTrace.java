package org.powernukkitx.network.process.handler;

import org.powernukkitx.network.process.PlayerSessionHolder;
import java.net.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;

final class Stage771PrearmTrace {
    static final String FLAG="pnxterra.stage771.prearmTrace";
    static final String BASE_SHA="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02";
    static final String MARKER=".pnxterra-stage771-prearm";
    private static final boolean ENABLED=permit(Boolean.getBoolean(FLAG));
    private static final TraceCounter COUNTER=new TraceCounter();
    private Stage771PrearmTrace(){}
    static boolean guarded(){return ENABLED;}
    static boolean permit(boolean flag) {
        if(!flag)return false;
        try {
            Path root=Path.of("").toRealPath();
            if(!root.getParent().getFileName().toString().equals("build771")||!root.getFileName().toString().startsWith("paired-"))return false;
            Path marker=root.resolve(MARKER), baseline=root.resolve("powernukkitx.jar"), engine=root.resolve("engine/powernukkitx.jar");
            if(!regular(marker)||!regular(baseline)||!regular(engine)||Files.isSymbolicLink(engine.getParent()))return false;
            if(!Files.readString(marker).equals("PNXRTP-STAGE771-PREARM-v1\n"+root+"\n"+BASE_SHA+"\n"))return false;
            Path code=Path.of(Stage771PrearmTrace.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
            if(!code.equals(engine)||LoginHandler.class.getClassLoader()!=Stage771PrearmTrace.class.getClassLoader()||
                !Path.of(LoginHandler.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(code))return false;
            MessageDigest md=MessageDigest.getInstance("SHA-256");
            try(var in=Files.newInputStream(baseline)){byte[] b=new byte[1048576];for(int n;(n=in.read(b))!=-1;)md.update(b,0,n);}
            return HexFormat.of().formatHex(md.digest()).equals(BASE_SHA);
        } catch(Exception|LinkageError ignored){return false;}
    }
    private static boolean regular(Path p){return Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&!Files.isSymbolicLink(p);}
    static boolean local(SocketAddress a){return a instanceof InetSocketAddress inet&&inet.getAddress()!=null&&inet.getAddress().isLoopbackAddress();}
    static final class TraceCounter {
        private final IdentityHashMap<Object,Integer> ids=new IdentityHashMap<>();
        private int rows;
        synchronized int claim(Object h){
            if(h==null||rows>=64)return 0;
            Integer id=ids.get(h);
            if(id==null){if(ids.size()>=2)return 0;id=ids.size()+1;ids.put(h,id);}
            rows++;return id;
        }
    }
    static void event(PlayerSessionHolder h,String stage,String detail) {
        if(!ENABLED)return;
        try{
            if(!local(h.getSession().getSocketAddress()))return;
            int id=COUNTER.claim(h);
            if(id==0)return;
            System.out.printf(Locale.ROOT,"P121_STAGE771_SERVER id=%d nano=%d stage=%s detail=%s mapping=unknown%n",id,System.nanoTime(),stage,detail);
        }catch(RuntimeException|LinkageError ignored){}
    }
    static void failure(PlayerSessionHolder h,String stage,Throwable t){
        if(!ENABLED)return;
        event(h,stage,t instanceof AssertionError?"ASSERTION":t instanceof LinkageError?"LINKAGE":t instanceof java.security.GeneralSecurityException?"SECURITY":t instanceof IllegalArgumentException?"ARGUMENT":t instanceof IllegalStateException?"STATE":"OTHER");
    }
}
