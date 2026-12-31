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
    private static final boolean BASE_SHORTCUT=Boolean.getBoolean("pnxterra.biome.baseShortcut");
    private static final String PROVIDER="com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider";
    private static final String COLUMN="com.dfsek.terra.addons.biome.extrusion.BaseBiomeColumn";
    private final BiomeProvider delegate;
    private final boolean shadow=Boolean.getBoolean("pnxterra.shared.column.shadow");
    private record Key(long seed,int cx,int cz){}
    private static final class Group { final AtomicIntegerArray cells=new AtomicIntegerArray((256*H+1)/2); }
    private final IdentityHashMap<Biome,Integer> codes=new IdentityHashMap<>();
    private final Biome[] dictionary;
    private final Plan plan;
    /** Exact CellValue-only 3D specialized sampler. No lattice interpolation or quantization:
     * cached values are only native hash and fixed jitter offset by integer lattice center.
     * Every sample still compares the native nearest-distance function in original order. */
    static final class CellValueSampler implements com.dfsek.terra.api.noise.NoiseSampler {
        private final com.dfsek.terra.api.noise.NoiseSampler original;
        private final double frequency,jitter;
        private final long salt;
        private final int distance;
        private final double[] vectors;
        private final boolean shadow;
        private final boolean verticalCertificate=Boolean.getBoolean("pnxterra.cellvalue.vertical.certificate");
        private static final class Lattice {
            boolean valid,previous,certificate;int seed,x,y,z,certifiedHash;long calls,reuses,certificateHits,certificateBuilds;
            double prevX,prevY,prevZ,certX,certZ,low,high;
            final double[] distances=new double[27];
            final int[] hash=new int[27],xs=new int[27],ys=new int[27],zs=new int[27];
            final double[] dx=new double[27],dy=new double[27],dz=new double[27];
        }
        private final ThreadLocal<Lattice> last=ThreadLocal.withInitial(Lattice::new);
        private CellValueSampler(com.dfsek.terra.api.noise.NoiseSampler original,double frequency,long salt,double jitter,int distance,double[] vectors,boolean shadow){
            this.original=original;this.frequency=frequency;this.salt=salt;this.jitter=jitter;this.distance=distance;this.vectors=vectors;this.shadow=shadow;
        }
        static CellValueSampler tryBuild(Object candidate,boolean shadow){
            try{
                if(!(candidate instanceof com.dfsek.terra.api.noise.NoiseSampler nativeSampler))return null;
                Class<?> sc=candidate.getClass(),nc=sc.getSuperclass();
                if(!sc.getName().equals("com.dfsek.terra.addons.noise.samplers.noise.CellularSampler")
                   ||!Plan.sha(sc).equals("26ac315095d14eacbc73fd8b091847c39bba1f7c618eaa4703bc905e7d884b2a")
                   ||!Plan.sha(nc).equals("d33f6aa7fecff786316395aceb6ca70f0f16e068bd88bf4b50628941bcc2fa89"))return null;
                var ret=sc.getDeclaredField("returnType");var dist=sc.getDeclaredField("distanceFunction");
                var j=sc.getDeclaredField("jitterModifier");var vs=sc.getDeclaredField("RAND_VECS_3D");
                var fr=nc.getDeclaredField("frequency");var sa=nc.getDeclaredField("salt");
                for(var f:new java.lang.reflect.Field[]{ret,dist,j,vs,fr,sa})if(!f.trySetAccessible())return null;
                if(!(((Enum<?>)ret.get(candidate)).name().equals("CellValue")))return null;
                int d=((Enum<?>)dist.get(candidate)).ordinal();double frequency=fr.getDouble(candidate),jitter=0.39614353d*j.getDouble(candidate);
                if(d<0||d>3||!Double.isFinite(frequency)||!Double.isFinite(jitter)||Math.abs(jitter)>2)return null;
                double[] vector=((double[])vs.get(null)).clone();
                if(vector.length!=1024)return null;
                for(double v:vector)if(!Double.isFinite(v)||Math.abs(v)>1.001d)return null;
                return new CellValueSampler(nativeSampler,frequency,sa.getLong(candidate),jitter,d,vector,shadow);
            }catch(Exception e){return null;}
        }
        @Override public double noise(long seed,double x,double z){return original.noise(seed,x,z);}
        @Override public double noise(long seed,double x,double y,double z){
            double px=x*frequency,py=y*frequency,pz=z*frequency;
            if(!Double.isFinite(px)||!Double.isFinite(py)||!Double.isFinite(pz)
               ||Math.abs(px)>Integer.MAX_VALUE-4d||Math.abs(py)>Integer.MAX_VALUE-4d||Math.abs(pz)>Integer.MAX_VALUE-4d)
                return original.noise(seed,x,y,z);
            int s=(int)(seed+salt),cx=(int)Math.round(px),cy=(int)Math.round(py),cz=(int)Math.round(pz);
            Lattice l=last.get();
            if(!l.valid||l.seed!=s||l.x!=cx||l.y!=cy||l.z!=cz){
                l.valid=true;l.seed=s;l.x=cx;l.y=cy;l.z=cz;l.previous=false;l.certificate=false;
                int k=0;
                for(int a=cx-1;a<=cx+1;a++)for(int b=cy-1;b<=cy+1;b++)for(int c=cz-1;c<=cz+1;c++){
                    int hash=(s^(a*501125321)^(b*1136930381)^(c*1720413743))*668265261;
                    int index=hash&1020;l.hash[k]=hash;l.xs[k]=a;l.ys[k]=b;l.zs[k]=c;
                    l.dx[k]=vectors[index]*jitter;l.dy[k]=vectors[index|1]*jitter;l.dz[k]=vectors[index|2]*jitter;k++;
                }
            }else l.reuses++;
            double best=Double.MAX_VALUE;int nearest=0;
            boolean horizontalSame=verticalCertificate&&l.previous&&px==l.prevX&&pz==l.prevZ;
            boolean certHit=verticalCertificate&&distance<=1&&l.certificate&&px==l.certX&&pz==l.certZ&&py>l.low&&py<l.high;
            if(certHit){
                nearest=l.certifiedHash;long h=++l.certificateHits;
                if(h==1||(h&1048575L)==0)System.out.printf("P121_CELLVALUE_VERTICAL_CERTIFICATE hits=%d builds=%d shadow=%s%n",h,l.certificateBuilds,shadow);
            }else if(verticalCertificate&&distance<=1&&horizontalSame&&Math.abs(py-l.prevY)<=0.25d){
                // At fixed x,z and fixed rounded lattice, exact squared distance
                // differences are affine in y. Certify an OPEN interval where every
                // competitor is strictly farther; never approximate the distance.
                // Each coordinate difference is bounded by 1.5 + 2.002;
                // sum of squares < 37. Floating-point operation and slope errors
                // are below 1e-12 absolute in that domain (same cell |deltaY|<=1).
                // A deliberately conservative 1e-7 margin plus outward-rounded
                // bounds refuses near ties and all numerically uncertain endpoints.
                int winner=0;
                for(int i=0;i<27;i++){
                    double dx=l.xs[i]-px+l.dx[i],dy=l.ys[i]-py+l.dy[i],dz=l.zs[i]-pz+l.dz[i];
                    double d=dx*dx+dy*dy+dz*dz;l.distances[i]=d;
                    if(d<best){best=d;nearest=l.hash[i];winner=i;}
                }
                double lo=py-2d,hi=py+2d;boolean safe=true;
                final double margin=1e-7d;
                for(int i=0;i<27;i++)if(i!=winner){
                    double gap=l.distances[i]-best-margin;
                    if(!(gap>0)){safe=false;break;}
                    double slope=2d*((l.ys[winner]-l.ys[i])+(l.dy[winner]-l.dy[i]));
                    if(slope>0)lo=Math.max(lo,Math.nextUp(py-gap/slope));
                    else if(slope<0)hi=Math.min(hi,Math.nextDown(py-gap/slope));
                }
                l.certificate=safe&&lo<py&&py<hi;
                if(l.certificate){l.certX=px;l.certZ=pz;l.low=lo;l.high=hi;l.certifiedHash=nearest;l.certificateBuilds++;}
            }else if(distance<=1){
                for(int i=0;i<27;i++){
                    double dx=l.xs[i]-px+l.dx[i],dy=l.ys[i]-py+l.dy[i];
                    double xy=dx*dx+dy*dy;
                    // Native squared distances are finite/nonnegative in guarded bounds.
                    // Strict tie behavior means a partial distance >= best cannot win.
                    if(xy>=best)continue;
                    double dz=l.zs[i]-pz+l.dz[i],d=xy+dz*dz;
                    if(d<best){best=d;nearest=l.hash[i];}
                }
            }else if(distance==2){
                for(int i=0;i<27;i++){
                    double dx=l.xs[i]-px+l.dx[i],dy=l.ys[i]-py+l.dy[i];
                    double xy=Math.abs(dx)+Math.abs(dy);if(xy>=best)continue;
                    double dz=l.zs[i]-pz+l.dz[i],d=xy+Math.abs(dz);
                    if(d<best){best=d;nearest=l.hash[i];}
                }
            }else{
                for(int i=0;i<27;i++){
                    double dx=l.xs[i]-px+l.dx[i],dy=l.ys[i]-py+l.dy[i],dz=l.zs[i]-pz+l.dz[i];
                    double d=(Math.abs(dx)+Math.abs(dy)+Math.abs(dz))+(dx*dx+dy*dy+dz*dz);
                    if(d<best){best=d;nearest=l.hash[i];}
                }
            }
            if(verticalCertificate){l.previous=true;l.prevX=px;l.prevY=py;l.prevZ=pz;}
            double answer=nearest*4.656612873077393E-10d;
            if(shadow&&Double.doubleToRawLongBits(original.noise(seed,x,y,z))!=Double.doubleToRawLongBits(answer))
                throw new IllegalStateException("CellValue exact bit mismatch");
            long n=++l.calls;if(n==1||(n&1048575L)==0)System.out.printf("P121_CELLVALUE_CALLS %d reuse=%d shadow=%s%n",n,l.reuses,shadow);
            return answer;
        }
        long certifiedHitsForThread(){return last.get().certificateHits;}
        long certifiedBuildsForThread(){return last.get().certificateBuilds;}
    }
    private record SpecializedRule(com.dfsek.terra.api.util.collection.ProbabilityCollection<?> distribution,CellValueSampler sampler,java.lang.invoke.MethodHandle replace){
        Biome apply(Biome base,int x,int y,int z,long seed)throws Throwable{
            Object choice=distribution.get(sampler,(double)x,(double)y,(double)z,seed);
            return (Biome)replace.invokeExact(choice,base);
        }
    }

    /** Exact immutable native rule eligibility compilation. The native ReplaceExtrusion
     * method still performs all actual sampling and replacement. Each changed biome
     * reselects the next eligible rule by identity, preserving original order. */
    private static final class Plan {
        private final int count;
        private final byte[] next;
        private final java.lang.invoke.MethodHandle[] methods;
        private final Object[] rules;
        private final SpecializedRule[] specialized;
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
                var specialized=new SpecializedRule[n];int specializedCount=0;
                var sf=rc.getDeclaredField("sampler");var df=rc.getDeclaredField("biomes");
                boolean specializedFields=sf.trySetAccessible()&&df.trySetAccessible();
                var probability=com.dfsek.terra.api.util.collection.ProbabilityCollection.class;
                boolean exactProbability=sha(probability).equals("cbb38a355d366b4b0bc45e79b0bad2e1f9018edc695ebe7bee6997084425a70e");
                Class<?> replacement=Class.forName("com.dfsek.terra.addons.biome.extrusion.api.ReplaceableBiome",false,cl);
                var replace=java.lang.invoke.MethodHandles.publicLookup().unreflect(replacement.getMethod("get",Biome.class)).asType(java.lang.invoke.MethodType.methodType(Biome.class,Object.class,Biome.class));
                for(int i=0;i<n;i++){
                    Object rule=rules[i];if(rule.getClass()!=rc)return null;
                    var predicate=(java.util.function.Predicate<Biome>)tf.get(rule);
                    var range=(com.dfsek.terra.api.util.Range)rf.get(rule);
                    methods[i]=java.lang.invoke.MethodHandles.publicLookup().unreflect(rc.getMethod("extrude",Biome.class,int.class,int.class,int.class,long.class)).asType(java.lang.invoke.MethodType.methodType(Biome.class,Object.class,Biome.class,int.class,int.class,int.class,long.class));
                    if(specializedFields&&exactProbability){
                        Object distribution=df.get(rule);
                        if(distribution.getClass()==probability){
                            var d=(com.dfsek.terra.api.util.collection.ProbabilityCollection<?>)distribution;
                            var s=CellValueSampler.tryBuild(sf.get(rule),Boolean.getBoolean("pnxterra.shared.column.shadow"));
                            if(s!=null&&!d.isEmpty()){specialized[i]=new SpecializedRule(d,s,replace);specializedCount++;}
                        }
                    }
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
                System.out.printf("P121_CELLVALUE_SPECIALIZED %d%n",specializedCount);
                return new Plan(n,table,methods,rules,specialized,bf,pf,provider,codes);
            }catch(Exception e){System.out.printf("P121_EXTRUSION_PLAN_FALLBACK %s%n",e.getClass().getName());return null;}
        }
        private Plan(int count,byte[] next,java.lang.invoke.MethodHandle[] methods,Object[] rules,SpecializedRule[] specialized,java.lang.reflect.Field baseField,java.lang.reflect.Field providerField,Object provider,IdentityHashMap<Biome,Integer> codes){
            this.count=count;this.next=next;this.methods=methods;this.rules=rules;this.specialized=specialized;this.baseField=baseField;this.providerField=providerField;this.provider=provider;this.codes=codes;
        }
        Biome base(Column<Biome> source){
            try{return providerField.get(source)==provider?(Biome)baseField.get(source):null;}
            catch(IllegalAccessException|IllegalArgumentException e){return null;}
        }
        boolean baseOnly(int code,int y){return code>0&&(next[(code*H+y-MIN)*(count+1)]&255)==count;}
        Biome compute(Biome base,int x,int y,int z,long seed){
            Biome b=base;int start=0,executed=0;
            while(start<count){
                Integer code=codes.get(b);if(code==null)return null;
                int i=next[(code*H+y-MIN)*(count+1)+start]&255;
                if(i==count)break;
                try{b=specialized[i]==null?(Biome)methods[i].invokeExact(rules[i],b,x,y,z,seed):specialized[i].apply(b,x,y,z,seed);}
                catch(RuntimeException|Error e){throw e;}
                catch(Throwable e){throw new IllegalStateException("Exact extrusion invocation failed",e);}
                executed++;start=i+1;
            }
            long n=++calls.get()[0];if(n==1||(n&1048575L)==0)System.out.printf("P121_EXTRUSION_PLAN_CALLS %d executedLast=%d of %d%n",n,executed,count);
            return b;
        }
    }

    private static final class Counts {long hits,misses,baseOnly;}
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
        final int baseCode=base==null?0:codes.getOrDefault(base,0);
        var key=new Key(seed,x>>4,z>>4);
        int offset=((x&15)*16+(z&15))*H;
        return new Column<>() {
            private volatile WeakReference<Group> cached=new WeakReference<>(BASE_SHORTCUT?null:getGroup(key));
            public int getMinY(){return source.getMinY();}
            public int getMaxY(){return source.getMaxY();}
            public int getX(){return source.getX();}
            public int getZ(){return source.getZ();}
            public Biome get(int y){
                if(y<MIN||y>MAX)return source.get(y);
                // Exact frozen rule table says no rule can fire from this base
                // at this y. Native returns the original same base object.
                // Shadow still calls native for every shortcut.
                if(BASE_SHORTCUT&&plan!=null&&plan.baseOnly(baseCode,y)){
                    if(shadow&&source.get(y)!=base)throw new IllegalStateException("Exact base-only biome identity mismatch");
                    var stats=counters.get();long n=++stats.baseOnly;
                    if(n==1||(n&1048575L)==0)System.out.printf("P121_BASE_ONLY_BIOME n=%d shadow=%s%n",n,shadow);
                    return base;
                }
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
