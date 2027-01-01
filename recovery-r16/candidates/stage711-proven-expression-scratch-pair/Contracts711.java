package stage711;

import com.dfsek.paralithic.Expression;
import com.dfsek.paralithic.eval.parser.Parser;
import com.dfsek.paralithic.functions.Function;
import com.dfsek.paralithic.functions.dynamic.Context;
import com.dfsek.paralithic.functions.dynamic.DynamicFunction;
import com.dfsek.paralithic.node.Statefulness;
import com.dfsek.paralithic.util.DynamicClassLoader;
import com.dfsek.paralithic.util.ExpressionScratch711;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
import com.dfsek.terra.addons.noise.samplers.noise.ExpressionFunction;
import org.objectweb.asm.*;
import java.util.*;
import java.util.concurrent.*;
import java.security.*;
import java.nio.ByteBuffer;
import static org.objectweb.asm.Opcodes.*;

/** Uses the exact archived parser/generator/noise classes, not a surrogate model. */
public final class Contracts711 {
    static final String E="com/dfsek/paralithic/Expression";
    static final String C="Lcom/dfsek/paralithic/functions/dynamic/Context;";
    static final String D="("+C+"[D)D";
    static void req(boolean b,String why){if(!b)throw new IllegalStateException(why);}
    static abstract class Contextual implements DynamicFunction{
        final int argc;
        Contextual(int n){argc=n;}
        public double eval(double... args){throw new UnsupportedOperationException("seed context required");}
        public int getArgNumber(){return argc;}
        public Statefulness statefulness(){return Statefulness.CONTEXTUAL;}
    }
    static ExpressionFunction expr(String eq,Map<String,Function> funcs)throws Exception{
        ExpressionFunction value=new ExpressionFunction(funcs,eq,Map.of(),new Parser.ParseOptions());
        var f=ExpressionFunction.class.getDeclaredField("scratch711");f.setAccessible(true);
        req(f.get(value)!=null,"actual generated parser evaluator must be verified: "+eq);
        return value;
    }
    static void eq(double a,double b,String why){req(Double.doubleToRawLongBits(a)==Double.doubleToRawLongBits(b),why+" "+Long.toHexString(Double.doubleToRawLongBits(a))+" "+Long.toHexString(Double.doubleToRawLongBits(b)));}
    static void put(MessageDigest d,double v){d.update(ByteBuffer.allocate(Long.BYTES).putLong(Double.doubleToRawLongBits(v)).array());}
    static String hex(byte[] b){return HexFormat.of().formatHex(b);}
    static final class Seen{
        final Set<double[]> arrays=Collections.newSetFromMap(new IdentityHashMap<>());
        final Set<Context> contexts=Collections.newSetFromMap(new IdentityHashMap<>());
        int n;
    }
    static long seed(Context c){req(c instanceof SeedContext,"actual fresh SeedContext required");return ((SeedContext)c).getSeed();}
    static volatile double[] escaped;
    public static double escape(double[] args){escaped=args;return args[0];}

    static Expression generated(int id,String kind,DynamicClassLoader loader)throws Exception{
        String n="com/dfsek/paralithic/ExpressionIMPL_"+id;
        ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_FRAMES|ClassWriter.COMPUTE_MAXS);
        w.visit(V21,ACC_PUBLIC,n,null,"java/lang/Object",new String[]{E});
        MethodVisitor init=w.visitMethod(ACC_PUBLIC,"<init>","()V",null,null);init.visitCode();init.visitVarInsn(ALOAD,0);
        init.visitMethodInsn(INVOKESPECIAL,"java/lang/Object","<init>","()V",false);init.visitInsn(RETURN);init.visitMaxs(0,0);init.visitEnd();
        MethodVisitor m=w.visitMethod(ACC_PUBLIC,"evaluate",D,null,null);m.visitCode();
        switch(kind){
            case "safe" -> {m.visitVarInsn(ALOAD,2);m.visitInsn(ICONST_0);m.visitInsn(DALOAD);}
            case "escape" -> {m.visitVarInsn(ALOAD,2);m.visitMethodInsn(INVOKESTATIC,"stage711/Contracts711","escape","([D)D",false);}
            case "branch" -> {m.visitVarInsn(ALOAD,2);Label l=new Label();m.visitJumpInsn(GOTO,l);m.visitLabel(l);m.visitInsn(ICONST_0);m.visitInsn(DALOAD);}
            case "local2-store" -> {m.visitInsn(ACONST_NULL);m.visitVarInsn(ASTORE,2);m.visitInsn(DCONST_1);}
            case "bad-index" -> {m.visitVarInsn(ALOAD,2);m.visitInsn(ICONST_3);m.visitInsn(DALOAD);}
            case "array-length" -> {m.visitVarInsn(ALOAD,2);m.visitInsn(ARRAYLENGTH);m.visitInsn(I2D);}
            case "alias" -> {m.visitVarInsn(ALOAD,2);m.visitInsn(DUP);m.visitInsn(ICONST_0);m.visitInsn(DALOAD);m.visitVarInsn(DSTORE,3);m.visitInsn(POP);m.visitVarInsn(DLOAD,3);}
            default -> throw new IllegalArgumentException(kind);
        }
        m.visitInsn(DRETURN);m.visitMaxs(0,0);m.visitEnd();w.visitEnd();
        return (Expression)loader.defineClass(n.replace('/','.'),w.toByteArray()).getDeclaredConstructor().newInstance();
    }
    static void negativeGates(boolean on)throws Exception{
        DynamicClassLoader a=new DynamicClassLoader(),b=new DynamicClassLoader();
        Expression safe=generated(900001,"safe",a);var ticket=ExpressionScratch711.claim(safe.getClass());req(ticket!=null,"positive exact bytecode verifier");
        Expression also=generated(900001,"safe",b);req(also.getClass()!=safe.getClass(),"different generated class identity");
        long[] before=ExpressionScratch711.diagnostic();eq(ExpressionScratch711.evaluate(ticket,also,new SeedContext(1),5,6,7),5,"identity fallback");
        long[] after=ExpressionScratch711.diagnostic();req(after[4]==before[4]&&after[7]==before[7]+1,"wrong class must never use scratch");
        req(ExpressionScratch711.claim(also.getClass())!=null,"own exact class admission");
        int id=900002;
        for(String kind:List.of("escape","branch","local2-store","bad-index","array-length","alias")){
            Expression bad=generated(id++,kind,a);req(ExpressionScratch711.claim(bad.getClass())==null,"unsafe evaluator admitted "+kind);
            if(kind.equals("escape")){
                eq(ExpressionScratch711.evaluate(null,bad,new SeedContext(13),3,4,5),3,"escape fallback first");double[] first=escaped;
                eq(ExpressionScratch711.evaluate(null,bad,new SeedContext(13),6,7,8),6,"escape fallback second");
                req(first!=escaped&&first[0]==3&&escaped[0]==6,"unknown evaluator retained old fresh array exactly");
            }
        }
        System.out.println("P121_STAGE711_CONTRACT_GATE positive=true negatives=6 exactIdentityFallback=true");
    }

    public static void main(String[] args)throws Exception{
        boolean on=Boolean.parseBoolean(args[0]);req(ExpressionScratch711.enabled()==on&&ExpressionScratch711.trace(),"exact contract flag");
        negativeGates(on);
        MessageDigest d=MessageDigest.getInstance("SHA-256");
        ExpressionFunction x=expr("x",Map.of()),y=expr("y",Map.of()),z=expr("z",Map.of());
        double[] special={0.0,-0.0,Double.MIN_VALUE,-Double.MIN_VALUE,Double.MAX_VALUE,-Double.MAX_VALUE,
            Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY,Double.longBitsToDouble(0x7ff8000000000033L),Double.longBitsToDouble(0xfff8000000000044L)};
        for(long seed:new long[]{0L,999L,Long.MIN_VALUE,Long.MAX_VALUE,0x7fedcba987654321L})
            for(double v:special){eq(x.getNoiseRaw(seed,v,7,8),v,"raw x");eq(y.getNoiseRaw(seed,7,v,8),v,"raw y");eq(z.getNoiseRaw(seed,7,8,v),v,"raw z");
                eq(y.getNoiseRaw(seed,v,-0.0),+0.0,"2D positive zero y");eq(z.getNoiseRaw(seed,7,v),v,"2D z");
                put(d,x.getNoiseRaw(seed,v,7,8));put(d,y.getNoiseRaw(seed,7,v,8));put(d,z.getNoiseRaw(seed,7,8,v));}
        ThreadLocal<Seen> seedSeen=ThreadLocal.withInitial(Seen::new);
        ExpressionFunction seedBits=expr("seedbits(x)",Map.of("seedbits",new Contextual(1){
            public double eval(Context ctx,double... a){var seen=seedSeen.get();req(seen.arrays.add(a)&&seen.contexts.add(ctx),"dynamic arg/context identity freshness");seen.n++;return Double.longBitsToDouble(seed(ctx));}
        }));
        for(long s:new long[]{0L,Long.MIN_VALUE,Long.MAX_VALUE,0x7ff8000000000033L,0xfff8000000000044L,999L,999L}){
            double v=seedBits.getNoiseRaw(s,1,2,3);req(Double.doubleToRawLongBits(v)==s,"exact seed bits");put(d,v);}
        req(seedSeen.get().n==7,"seed context witness");
        ExpressionFunction inner=expr("x*2+y*3+z*4",Map.of());
        ThreadLocal<Seen> captures=ThreadLocal.withInitial(Seen::new);
        ExpressionFunction nested=expr("x+nested(x,y,z)+y+z",Map.of("nested",new Contextual(3){
            public double eval(Context ctx,double... a){
                var seen=captures.get();req(seen.arrays.add(a)&&seen.contexts.add(ctx),"fresh dynamic child array/context");seen.n++;
                double p=a[0],q=a[1],r=a[2];double v=inner.getNoiseRaw(seed(ctx),p+1,q-2,r*2);
                // Only dynamic function's own fresh array is mutated/captured; parent input must remain unchanged.
                a[0]=Double.longBitsToDouble(0x7ff8000000000077L);a[1]=12345;a[2]=-12345;
                return v;
            }
        }));
        ExecutorService pool=Executors.newFixedThreadPool(4);List<Future<String>> jobs=new ArrayList<>();
        for(int ti=0;ti<4;ti++){final int id=ti;jobs.add(pool.submit(()->{
            var md=MessageDigest.getInstance("SHA-256");
            for(int i=0;i<5000;i++){
                double p=(i%63)-31,q=(i%37)-18,r=(i%29)-14;long seed=(i%2==0?Long.MIN_VALUE:Long.MAX_VALUE)^id^i;
                double v=nested.getNoiseRaw(seed,p,q,r);double expected=p+((p+1)*2+(q-2)*3+(r*2)*4)+q+r;
                eq(v,expected,"nested/concurrent parent values");put(md,v);
                req(ExpressionScratch711.diagnostic()[0]==0,"reentrant worker depth release");
            }
            var seen=captures.get();req(seen.n==5000&&seen.arrays.size()==5000&&seen.contexts.size()==5000,"exact concurrent captures retained independently");
            long[] m=ExpressionScratch711.diagnostic();req(m[0]==0&&(on?m[1]>=2&&m[4]>0&&m[5]>=2:m[1]==0&&m[4]==0&&m[5]==0),"worker scratch path witness");
            return hex(md.digest());
        }));}
        try{for(var j:jobs)d.update(HexFormat.of().parseHex(j.get()));}finally{pool.shutdownNow();}
        ExpressionFunction fail=expr("x+boom(x)+z",Map.of("boom",new Contextual(1){
            public double eval(Context c,double... a){if(seed(c)==Long.MIN_VALUE)throw new IllegalStateException("intentional fixture nested exception");return a[0];}
        }));
        try{fail.getNoiseRaw(Long.MIN_VALUE,1,2,3);throw new AssertionError("exception missing");}catch(IllegalStateException e){req(e.getMessage().equals("intentional fixture nested exception"),"original exception preserved");}
        req(ExpressionScratch711.diagnostic()[0]==0,"depth after exception");
        eq(fail.getNoiseRaw(9,1,2,3),5,"post-exception clean frame");
        final ExpressionFunction[] self=new ExpressionFunction[1];
        self[0]=expr("x+descend(x,y,z)+z",Map.of("descend",new Contextual(3){
            public double eval(Context c,double... a){return a[0]==0?1:self[0].getNoiseRaw(seed(c),a[0]-1,a[1]+1,a[2]);}
        }));
        double deep=self[0].getNoiseRaw(999,70,0,2);eq(deep,2628,"bounded depth fallback exact");put(d,deep);
        long[] end=ExpressionScratch711.diagnostic();req(end[0]==0&&(on?end[1]==64&&end[6]>0&&end[5]==64:end[1]==0&&end[4]==0&&end[5]==0),"cap64/overflow real witness");
        System.out.println("P121_STAGE711_CONTRACT_BITS sha256="+hex(d.digest())+" nestedConcurrent=20000 rawSpecial=50 seedContexts=7 exception=true depthCap64=true");
        System.out.println("P121_STAGE711_CONTRACT_TRACE mode="+on+" depth="+end[0]+" maxDepth="+end[1]+" used="+end[4]+" allocated="+end[5]+" overflow="+end[6]+" unknown="+end[7]);
    }
}
