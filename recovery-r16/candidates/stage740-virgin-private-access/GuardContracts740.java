import java.lang.reflect.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.function.*;

/**
 * Deliberately isolated native-class contract, no world/server initialization,
 * no real Level capability, no network. Unsafe only allocates dummy instances
 * of the actual class; reflection populates artificial ThreadLocals solely to
 * observe the guard's reads. Never a real private-runtime admission proof.
 */
public final class GuardContracts740 {
    static final String LEVEL="org.powernukkitx.level.Level";
    static final String PROPERTY="pnxterra.fixture.stage740.privateAccessFastReject";
    static final String TRACE="pnxterra.fixture.stage740.privateAccessTrace";
    static final String MARK="stage740EverEnteredPrivateColdScope";
    static final String INIT="stage740PrivateAccessInitialized";
    static final String ENTRY="stage740EntryReported";
    static final String BYPASS="stage740BypassReported";
    static Class<?> level;static Method guard,traceEntry;static Field coldField,envField,initialized,marked,entry,bypass;
    static Object unsafe;static Method allocate;
    static boolean patched,enabled,trace;
    static int checks;
    static void need(boolean yes,String message){if(!yes)throw new AssertionError(message);}
    static Field f(String name)throws Exception{Field x=level.getDeclaredField(name);x.setAccessible(true);return x;}
    static Method m(String name,Class<?>... arg)throws Exception{Method x=level.getDeclaredMethod(name,arg);x.setAccessible(true);return x;}
    static final class Counting extends ThreadLocal<Object>{
        final AtomicInteger calls=new AtomicInteger();
        volatile boolean fail;
        @Override public Object get(){calls.incrementAndGet();if(fail)throw new IllegalStateException("guard-test-failure");return super.get();}
    }
    record Fixture(Object instance,Counting cold,Counting envelope){}
    static Object newDummy()throws Exception{return allocate.invoke(unsafe,level);}
    static Fixture dummy()throws Exception{
        Object instance=newDummy();Counting c=new Counting(),e=new Counting();
        coldField.set(instance,c);envField.set(instance,e);
        if(patched){need(!initialized.getBoolean(instance)&&!marked.getBoolean(instance),"unsafe dummy default flags");}
        return new Fixture(instance,c,e);
    }
    static void init(Fixture f)throws Exception{if(patched)initialized.setBoolean(f.instance(),true);}
    static void enter(Fixture f)throws Exception{
        if(patched){
            // A model of the exact bytecode marker-before-set ordering,
            // not a call to native private dispatch/settlement.
            marked.setBoolean(f.instance(),true);traceEntry.invoke(null,f.instance());
        }
    }
    static boolean call(Object o)throws Exception{
        try{return (Boolean)guard.invoke(o);}
        catch(InvocationTargetException x){if(x.getCause() instanceof Exception e)throw e;throw x;}
    }
    static void expect(Fixture f,boolean expected,int coldDelta,int envDelta,String label)throws Exception{
        int a=f.cold.calls.get(),b=f.envelope.calls.get();
        need(call(f.instance())==expected,label+" value");
        need(f.cold.calls.get()-a==coldDelta&&f.envelope.calls.get()-b==envDelta,label+" actual get counts");
        checks++;System.out.println("CONTRACT "+label+"="+expected);
    }
    static void expectFail(Object instance,Class<? extends Throwable> expected,String label)throws Exception{
        try{
            call(instance);throw new AssertionError(label+" did not reject");
        }catch(Exception e){need(expected.isInstance(e),label+" wrong exception "+e.getClass());}
        checks++;System.out.println("CONTRACT "+label+"="+expected.getSimpleName());
    }
    static void closeReadContract(Fixture main)throws Exception{
        AtomicReference<Throwable> failed=new AtomicReference<>();CountDownLatch ready=new CountDownLatch(1);
        Thread t=new Thread(()->{
            try{
                ready.countDown();
                expect(main,false,1,1,"other-thread-no-authority");
                main.envelope.set(new Object());
                expect(main,true,1,1,"other-thread-own-envelope");
                main.envelope.remove();
            }catch(Throwable failure){failed.set(failure);}
        });
        t.start();need(ready.await(5,TimeUnit.SECONDS),"thread start timeout");
        t.join(5000);need(!t.isAlive()&&failed.get()==null,"thread-local isolation "+failed.get());
    }
    public static void main(String[] args)throws Exception{
        need(args.length==1||args.length==2,"mode frozen/off/on/on-trace [surrogate-only]");
        String mode=args[0];need(java.util.Set.of("frozen","off","on","on-trace").contains(mode),"mode");
        patched=!mode.equals("frozen");enabled=mode.startsWith("on");trace=mode.equals("on-trace");
        need(Boolean.getBoolean(PROPERTY)==enabled&&Boolean.getBoolean(TRACE)==trace,"unexpected test flags");
        boolean surrogate=args.length==2;need(!surrogate||args[1].equals("surrogate-only"),"unexpected test class mode");
        level=Class.forName(LEVEL);
        guard=m("hasPrivateColdAccess");
        coldField=f("coldGenerationAccess");envField=f("nativeEnvelopeAccess");
        for(Field x:new Field[]{coldField,envField})need(x.getType()==ThreadLocal.class&&Modifier.isPrivate(x.getModifiers())&&Modifier.isFinal(x.getModifiers()),"original final ThreadLocal");
        if(patched){
            initialized=f(INIT);marked=f(MARK);entry=f(ENTRY);bypass=f(BYPASS);
            for(Field x:new Field[]{initialized,marked,entry,bypass})need(x.getType()==boolean.class&&Modifier.isPrivate(x.getModifiers())&&Modifier.isVolatile(x.getModifiers()),"new instance volatile marker");
            traceEntry=m("stage740TraceEntry",level);
        } else {
            for(String name:new String[]{MARK,INIT,ENTRY,BYPASS})try{f(name);throw new AssertionError("frozen contains marker");}catch(NoSuchFieldException expected){}
        }
        if(!surrogate){
            // Resolve actual native nestmates under -Xverify:all, not mocks.
            for(String n:new String[]{"$ColdGenerationReservation","$ColdNativeEnvelopeReservation"}){
                Class<?> c=Class.forName(LEVEL+n,false,level.getClassLoader());
                need(c.getNestHost()==level&&c.getDeclaredMethods().length>0,"native nestmate unexpectedly absent");
            }
        }
        Class<?> uc=Class.forName("sun.misc.Unsafe");Field uf=uc.getDeclaredField("theUnsafe");uf.setAccessible(true);
        unsafe=uf.get(null);allocate=uc.getMethod("allocateInstance",Class.class);
        Object uninitialized=newDummy();
        expectFail(uninitialized,NullPointerException.class,"uninitialized-preserves-original-reject");
        Fixture main=dummy(),other=dummy();
        // Both actual ThreadLocals installed, but initialized publication not
        // performed: ON must still invoke both native gets.
        expect(main,false,1,1,"before-initialized-falls-back");
        init(main);init(other);
        int delta=enabled?0:1;
        expect(main,false,delta,delta,"ordinary-empty");
        expect(main,false,delta,delta,"ordinary-repeat");
        expect(other,false,delta,delta,"other-level-empty");
        if(patched&&trace){
            // Race the FIRST bypass of a fresh dummy Level; exactly one
            // diagnostic flag is set under the bounded trace-only monitor.
            Fixture raced=dummy();init(raced);
            AtomicReference<Throwable> err=new AtomicReference<>();
            CountDownLatch start=new CountDownLatch(1);
            Thread[] threads=new Thread[8];
            for(int i=0;i<threads.length;i++)threads[i]=new Thread(()->{try{
                need(start.await(5,TimeUnit.SECONDS),"race start");
                for(int j=0;j<20;j++)need(!call(raced.instance()),"raced bypass");
            }catch(Throwable e){err.set(e);}});
            for(Thread t:threads)t.start();start.countDown();for(Thread t:threads)t.join(5000);
            need(java.util.Arrays.stream(threads).noneMatch(Thread::isAlive)&&err.get()==null
                &&raced.cold.calls.get()==0&&raced.envelope.calls.get()==0&&bypass.getBoolean(raced.instance())
                &&!entry.getBoolean(raced.instance()),"trace fast branch first-call race contract");
        }
        enter(main);
        expect(main,false,1,1,"entry-attempt-before-native-set");
        main.cold.set(new Object());
        expect(main,true,1,0,"entered-cold-owner-short-circuit");
        main.envelope.fail=true;
        expect(main,true,1,0,"entered-cold-owner-skips-second-failure");
        main.envelope.fail=false;main.cold.remove();
        main.envelope.set(new Object());
        expect(main,true,1,1,"entered-envelope-owner");
        main.envelope.remove();
        expect(main,false,1,1,"after-remove-never-fast-again");
        enter(main);
        expect(main,false,1,1,"second-attempt-no-reset");
        main.cold.fail=true;expectFail(main.instance(),IllegalStateException.class,"entered-preserves-native-get-failure");
        main.cold.fail=false;
        closeReadContract(main);
        expect(other,false,delta,delta,"other-level-unaffected");
        if(patched){
            need(marked.getBoolean(main.instance())&&!marked.getBoolean(other.instance()),"monotonic isolated level markers");
            need(entry.getBoolean(main.instance())==trace&&bypass.getBoolean(main.instance())==trace
                 &&!entry.getBoolean(other.instance())&&bypass.getBoolean(other.instance())==trace,"bounded diagnostics");
        }
        System.out.println("CONTRACT PASS");
        System.out.println("P121_STAGE740_GUARD_CONTRACT mode="+mode+" checks="+checks+" surrogate="+surrogate+
                " otherColdGets="+other.cold.calls.get()+" otherEnvelopeGets="+other.envelope.calls.get());
    }
}
