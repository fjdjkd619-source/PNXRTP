package org.powernukkitx.terra;
import com.dfsek.terra.api.util.Column;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import java.lang.ref.WeakReference;
import java.util.*;
import java.util.concurrent.atomic.AtomicIntegerArray;

/** Exact receipt-bound column memo shared by the compute workers. Cache never
 * owns a world, chunk, mutable sampler or thread. Full seed and signed address.
 * No coordinate rounding, approximation or reuse of getBiome direct queries.
 */
final class SharedColumnMemo implements BiomeProvider {
    private static final int MIN=-64,MAX=320,H=MAX-MIN+1,GROUP_CAP=256;
    private static final String PROVIDER="com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider";
    private static final String COLUMN="com.dfsek.terra.addons.biome.extrusion.BaseBiomeColumn";
    private final BiomeProvider delegate;
    private final boolean shadow=Boolean.getBoolean("pnxterra.shared.column.shadow");
    private record Key(long seed,int cx,int cz){}
    private static final class Group { final AtomicIntegerArray cells=new AtomicIntegerArray((256*H+1)/2); }
    private final IdentityHashMap<Biome,Integer> codes=new IdentityHashMap<>();
    private final Biome[] dictionary;
    private final Plan plan;
    /** Exact immutable native rule eligibility compilation. The native ReplaceExtrusion
     * method still performs all actual sampling and replacement. Each changed biome
     * reselects the next eligible rule by identity, preserving original order. */
    private static final class Plan {
        private final int count;
        private final byte[] next;
        private final java.lang.invoke.MethodHandle[] methods;
        private final Object[] rules;
        private final java.lang.reflect.Field baseField,providerField;
        private final Object provider;
        private final IdentityHashMap<Biome,Integer> codes;
        private final ThreadLocal<long[]> calls=ThreadLocal.withInitial(()->new long[1]);
        static String sha(Class<?> c)throws Exception{
            var path="/"+c.getName().replace('.','/')+".class";
            try(var in=c.getResourceAsStream(path)){
                if(in==null)throw new java.io.IOException("native class bytes unavailable");
                return java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(in.readAllBytes()));
            }
        }
        @SuppressWarnings("unchecked")
        static Plan build(BiomeProvider provider,IdentityHashMap<Biome,Integer> codes,Biome[] dictionary){
            try{
                Class<?> pc=provider.getClass();ClassLoader cl=pc.getClassLoader();
                Class<?> cc=Class.forName(COLUMN,false,cl),rc=Class.forName("com.dfsek.terra.addons.biome.extrusion.extrusions.ReplaceExtrusion",false,cl);
                if(!sha(pc).equals("45f2750e55746a2407264d26d900447a5d934c6f5bf6cf37a48034cfb64e2b63")
                   ||!sha(cc).equals("f3c26db1a3c0dcc0983a27b9016bb79d505df5e549772a1d6f8ec9a206a8d62f")
                   ||!sha(rc).equals("3c639f18b11053d3ea7ad4486a829e7f773495e2ff6955aea11c94f3d2c2dd07"))return null;
                var ef=pc.getDeclaredField("extrusions");var bf=cc.getDeclaredField("base");var pf=cc.getDeclaredField("biomeProvider");
                var tf=rc.getDeclaredField("hasTag");var rf=rc.getDeclaredField("range");
                for(var f:new java.lang.reflect.Field[]{ef,bf,pf,tf,rf})if(!f.trySetAccessible())return null;
                var list=(List<?>)ef.get(provider);if(list.isEmpty()||list.size()>126)return null;
                int n=list.size();Object[] rules=list.toArray();var methods=new java.lang.invoke.MethodHandle[n];
                var allowed=new boolean[n][dictionary.length];var vertical=new boolean[n][H];
                for(int i=0;i<n;i++){
                    Object rule=rules[i];if(rule.getClass()!=rc)return null;
                    var predicate=(java.util.function.Predicate<Biome>)tf.get(rule);
                    var range=(com.dfsek.terra.api.util.Range)rf.get(rule);
                    methods[i]=java.lang.invoke.MethodHandles.publicLookup().unreflect(rc.getMethod("extrude",Biome.class,int.class,int.class,int.class,long.class)).asType(java.lang.invoke.MethodType.methodType(Biome.class,Object.class,Biome.class,int.class,int.class,int.class,long.class));
                    for(int b=1;b<dictionary.length;b++)allowed[i][b]=predicate.test(dictionary[b]);
                    for(int y=MIN;y<=MAX;y++)vertical[i][y-MIN]=range.isInRange(y);
                }
                long size=(long)dictionary.length*H*(n+1);if(size>8*1024*1024)return null;
                byte[] table=new byte[(int)size];
                for(int b=1;b<dictionary.length;b++)for(int y=0;y<H;y++){
                    int offset=(b*H+y)*(n+1),candidate=n;
                    table[offset+n]=(byte)n;
                    for(int i=n-1;i>=0;i--){if(allowed[i][b]&&vertical[i][y])candidate=i;table[offset+i]=(byte)candidate;}
                }
                System.out.printf("P121_EXTRUSION_PLAN_ENABLED rules=%d biomes=%d bytes=%d%n",n,dictionary.length,table.length);
                return new Plan(n,table,methods,rules,bf,pf,provider,codes);
            }catch(Exception e){System.out.printf("P121_EXTRUSION_PLAN_FALLBACK %s%n",e.getClass().getName());return null;}
        }
        private Plan(int count,byte[] next,java.lang.invoke.MethodHandle[] methods,Object[] rules,java.lang.reflect.Field baseField,java.lang.reflect.Field providerField,Object provider,IdentityHashMap<Biome,Integer> codes){
            this.count=count;this.next=next;this.methods=methods;this.rules=rules;this.baseField=baseField;this.providerField=providerField;this.provider=provider;this.codes=codes;
        }
        Biome base(Column<Biome> source){
            try{return providerField.get(source)==provider?(Biome)baseField.get(source):null;}
            catch(IllegalAccessException|IllegalArgumentException e){return null;}
        }
        Biome compute(Biome base,int x,int y,int z,long seed){
            Biome b=base;int start=0,executed=0;
            while(start<count){
                Integer code=codes.get(b);if(code==null)return null;
                int i=next[(code*H+y-MIN)*(count+1)+start]&255;
                if(i==count)break;
                try{b=(Biome)methods[i].invokeExact(rules[i],b,x,y,z,seed);}
                catch(RuntimeException|Error e){throw e;}
                catch(Throwable e){throw new IllegalStateException("Exact extrusion invocation failed",e);}
                executed++;start=i+1;
            }
            long n=++calls.get()[0];if(n==1||(n&1048575L)==0)System.out.printf("P121_EXTRUSION_PLAN_CALLS %d executedLast=%d of %d%n",n,executed,count);
            return b;
        }
    }

    private static final class Counts {long hits,misses;}
    private final ThreadLocal<Counts> counters=ThreadLocal.withInitial(Counts::new);
    private final LinkedHashMap<Key,Group> groups=new LinkedHashMap<>(GROUP_CAP,.75f,true);
    static BiomeProvider wrap(BiomeProvider p,boolean immutable){
        return immutable&&Boolean.getBoolean("pnxterra.shared.column")&&p.getClass().getName().equals(PROVIDER)?new SharedColumnMemo(p):p;
    }
    private SharedColumnMemo(BiomeProvider p){
        delegate=p;
        var list=new ArrayList<Biome>();list.add(null);
        for(Biome biome:p.getBiomes())if(!codes.containsKey(biome)){
            if(list.size()>=65536)throw new IllegalStateException("Too many immutable biome codes");
            codes.put(biome,list.size());list.add(biome);
        }
        dictionary=list.toArray(Biome[]::new);
        plan=Plan.build(delegate,codes,dictionary);
        System.out.println("P121_SHARED_COLUMN enabled=true shadow="+shadow+" packedGroupCap="+GROUP_CAP+" dictionary="+dictionary.length);
    }
    private synchronized Group getGroup(Key key){
        Group g=groups.get(key);
        if(g!=null)return g;
        if(groups.size()>=GROUP_CAP)groups.pollFirstEntry();
        g=new Group();groups.put(key,g);return g;
    }
    public Biome getBiome(int x,int y,int z,long seed){return delegate.getBiome(x,y,z,seed);}
    public Optional<Biome> getBaseBiome(int x,int z,long seed){return delegate.getBaseBiome(x,z,seed);}
    public Iterable<Biome> getBiomes(){return delegate.getBiomes();}
    public int resolution(){return delegate.resolution();}
    public Column<Biome> getColumn(int x,int z,long seed,int min,int max){
        Column<Biome> source=delegate.getColumn(x,z,seed,min,max);
        if(!source.getClass().getName().equals(COLUMN))return source;
        final Biome base=plan==null?null:plan.base(source);
        var key=new Key(seed,x>>4,z>>4);
        int offset=((x&15)*16+(z&15))*H;
        return new Column<>() {
            private volatile WeakReference<Group> cached=new WeakReference<>(getGroup(key));
            public int getMinY(){return source.getMinY();}
            public int getMaxY(){return source.getMaxY();}
            public int getX(){return source.getX();}
            public int getZ(){return source.getZ();}
            public Biome get(int y){
                if(y<MIN||y>MAX)return source.get(y);
                Group group=cached.get();if(group==null){group=getGroup(key);cached=new WeakReference<>(group);}
                int index=offset+y-MIN,slot=index>>>1,shift=(index&1)*16,mask=0xffff<<shift;
                int word=group.cells.get(slot),code=(word>>>shift)&0xffff;
                Counts stats=counters.get();
                if(code!=0){
                    Biome value=dictionary[code];
                    if(shadow&&source.get(y)!=value)throw new IllegalStateException("Shared immutable column mismatch");
                    long n=++stats.hits;
                    if(n==1||(n&1048575L)==0)System.out.printf("P121_SHARED_COLUMN_HITS %d shadow=%s misses=%d%n",n,shadow,stats.misses);
                    return value;
                }
                Biome fresh=base==null?null:plan.compute(base,x,y,z,seed);
                if(fresh==null)fresh=source.get(y);
                else if(shadow&&source.get(y)!=fresh)throw new IllegalStateException("Compiled extrusion native identity mismatch");
                stats.misses++;
                if(fresh==null)return null;
                Integer encoded=codes.get(fresh);
                if(encoded==null)return fresh;
                for(;;){
                    int previous=(word>>>shift)&0xffff;
                    if(previous!=0){
                        Biome raced=dictionary[previous];
                        if(raced!=fresh)throw new IllegalStateException("Shared immutable column race mismatch");
                        return raced;
                    }
                    if(group.cells.compareAndSet(slot,word,(word&~mask)|(encoded<<shift)))return fresh;
                    word=group.cells.get(slot);
                }
            }
        };
    }
}
