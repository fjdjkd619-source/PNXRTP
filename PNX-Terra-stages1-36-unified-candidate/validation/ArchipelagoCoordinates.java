package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;
/** Direct final provider at named coordinates; does not replace a biome or edit a generated world. */
public final class ArchipelagoCoordinates {
    public static void main(String[] a)throws Exception {
        if(a.length!=2)throw new IllegalArgumentException("pointset new-native-result");
        var output=Path.of(a[1]);var lines=Files.readAllLines(Path.of(a[0]));
        if(lines.isEmpty()||lines.size()>1800||!lines.get(0).equals("seed\tx\ty\tz\tanchor\texpectedPrior"))throw new IllegalArgumentException("invalid bounded point set");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var entries=platform.getConfigRegistry().entries();
        if(entries.size()!=1)throw new IllegalStateException("pack count");var pack=entries.iterator().next();var provider=pack.getBiomeProvider();
        if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new IllegalStateException("only full conservative native provider");
        Object current=provider;var chain=new ArrayList<String>();for(int i=0;i<5;i++){
            chain.add(current.getClass().getName());try {Object next=current.getClass().getMethod("getDelegate").invoke(current);if(next==null||next==current)break;current=next;}catch(NoSuchMethodException absent){break;}
        }
        System.out.println("ACTUAL ARCHIPELAGO PROVIDER CHAIN "+chain);
        var counts=new TreeMap<String,Integer>();try(var w=Files.newBufferedWriter(output,StandardOpenOption.CREATE_NEW)){
            w.write(lines.get(0)+"\tactual\n");for(String line:lines.subList(1,lines.size())){var s=line.split("\t",-1);if(s.length!=6)throw new IllegalArgumentException("malformed coordinates");
                String actual=provider.getBiome(Integer.parseInt(s[1]),Integer.parseInt(s[2]),Integer.parseInt(s[3]),Long.parseLong(s[0])).getID();
                counts.merge(actual,1,Integer::sum);w.write(line+"\t"+actual+"\n");
            }
        }
        System.out.println("NATIVE ARCHIPELAGO POINTS "+(lines.size()-1)+" actual="+counts.getOrDefault("ARCHIPELAGO",0)+" frozen="+counts.getOrDefault("FROZEN_ARCHIPELAGO",0));
    }
}
