package org.powernukkitx.terra;
import com.dfsek.terra.api.noise.NoiseSampler;
import com.dfsek.terra.api.properties.Properties;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import org.powernukkitx.registry.Registries;
import java.nio.file.*;
import java.util.*;
/** Do not modify the provider or select a forced biome. Use the already-installed pack's own
 * noise objects only to locate plausible rare shore sites, then evaluate the complete final provider. */
public final class NativeTidalSamplerWitness {
    record Site(long seed,int x,int z,double c,double e,double temp,boolean edge){}
    static NoiseSampler sampler(Map<?,?> m,String name)throws ReflectiveOperationException{
        var v=Objects.requireNonNull(m.get(name),name);
        return (NoiseSampler)v.getClass().getMethod("getSampler").invoke(v);
    }
    static boolean shore(NoiseSampler c,NoiseSampler border,long seed,int x,int z){
        if(border.noise(seed,x,z)>0)return true;
        for(int dx=-64;dx<=64;dx+=64)for(int dz=-64;dz<=64;dz+=64)
            if((dx!=0||dz!=0)&&c.noise(seed,x+dx,z+dz)>=0)return true;
        return false;
    }
    static final String ID="TIDAL_GROTTO_CLIFFS";
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("scan-count output selection-seed");
        int count=Integer.parseInt(args[0]);if(count<1000||count>12000000)throw new IllegalArgumentException("bounded search");
        Path out=Path.of(args[1]);if(Files.exists(out))throw new IllegalArgumentException("fresh output");
        var random=new SplittableRandom(Long.parseLong(args[2]));
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("pack count");var pack=packs.iterator().next();
        if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new AssertionError("frozen conservative fixture required");
        Class<? extends Properties> type=pack.getStages().getFirst().getClass().getClassLoader().loadClass("com.dfsek.terra.addons.noise.NoiseConfigPackTemplate").asSubclass(Properties.class);
        Object template=pack.getContext().get(type);Map<?,?> map=(Map<?,?>)type.getMethod("getSamplers").invoke(template);
        NoiseSampler cont=sampler(map,"continents"),border=sampler(map,"continentBorder"),elev=sampler(map,"elevation"),temp=sampler(map,"temperature");
        BiomeProvider provider=pack.getBiomeProvider();var selected=new PriorityQueue<Site>(Comparator.comparingDouble(Site::e));var counts=new long[5];double max=Double.NEGATIVE_INFINITY;
        // The guiding sample need not coincide with a grid vertex in every pipeline chunk;
        // neighborhood queries below -- not a high guiding score -- are the only acceptance test.
        for(int i=0;i<count;i++){
            long seed=random.nextLong();int x=Math.multiplyExact(random.nextInt(-20000,20001),64),z=Math.multiplyExact(random.nextInt(-20000,20001),64);double c=cont.noise(seed,x,z);
            if(!(c>=-.18&&c<0))continue;counts[0]++;double t=temp.noise(seed,x,z);
            if(!(t>=-7d/9&&t< -1d/3))continue;counts[1]++;
            double e=elev.noise(seed,x,z);if(!Double.isFinite(e))throw new AssertionError("nonfinite elevation");if(e>.4)counts[2]++;
            if((selected.size()==96&&e<=selected.peek().e)||!shore(cont,border,seed,x,z))continue;
            counts[3]++;max=Math.max(e,max);selected.add(new Site(seed,x,z,c,e,t,true));if(selected.size()>96)selected.remove();
        }
        var sites=new ArrayList<>(selected);sites.sort(Comparator.comparingDouble(Site::e).reversed());
        int hits=0,queries=0;var actual=new TreeMap<String,Integer>();Set<Long> foundSeeds=new HashSet<>();
        try(var w=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
            w.write("seed\tx\ty\tz\tbiome\n");
            search:for(Site s:sites){
                System.out.printf(Locale.ROOT,"NATIVE TIDAL CANDIDATE seed=%d x=%d z=%d continents=%.8f elevation=%.8f temperature=%.8f%n",s.seed,s.x,s.z,s.c,s.e,s.temp);
                for(int d:new int[]{0,8,16,24,32,48,64,96})for(int dx:new int[]{0,-1,1})for(int dz:new int[]{0,-1,1}){
                    if(d==0&&(dx!=0||dz!=0)||d!=0&&dx==0&&dz==0)continue;
                    int x=s.x+dx*d,z=s.z+dz*d;String b=provider.getBiome(x,96,z,s.seed).getID();actual.merge(b,1,Integer::sum);queries++;
                    if(b.equals(ID)){w.write(s.seed+"\t"+x+"\t96\t"+z+"\t"+b+"\n");w.flush();hits++;foundSeeds.add(s.seed);if(foundSeeds.size()>=2||hits>=8)break search;break;}
                }
            }
        }
        System.out.printf(Locale.ROOT,"NATIVE TIDAL SEARCH total=%d candidateOceanBand=%d candidateBoreal=%d candidateHighlands=%d selectedUpdates=%d maxSelectedElevation=%.9f actualFinalQueries=%d actualHits=%d distinctHitSeeds=%d resultCounts=%s%n",count,counts[0],counts[1],counts[2],counts[3],max,queries,hits,foundSeeds.size(),actual);
    }
}
