package org.powernukkitx.terra;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import java.lang.reflect.*;
import java.util.*;
import org.powernukkitx.registry.Registries;

/** The ground truth reads the actual loaded sampler directly at expected world coordinates.
 * The subject instead executes a real compiled, rotated TerraScript check(+7,0,+13). */
public final class CheckNoiseOrientationWitness {
    record Witness(ConfigPack pack, ChunkGenerator gen, ExactGeometryProbe.Recorder rec, WritableWorld world, Structure script,
                    Object provider, Method atChunk, Method sample, long seed) {
        boolean expected(int x,int y,int z) throws Exception {
            if(y<world.getMinHeight() || y>=world.getMaxHeight())return false;
            int cx=x>>4,cz=z>>4;
            Object s=atChunk.invoke(provider,cx,cz,world,pack.getBiomeProvider());
            return (Double)sample.invoke(s,(double)(x-(cx<<4)),(double)y,(double)(z-(cz<<4)))>0;
        }
        boolean actual(int x,int y,int z,Rotation r){
            rec.writes.clear();rec.attempts=rec.reads=0;rec.failure="";
            boolean ok=script.generate(Vector3Int.of(x,y,z),world,new Random(seed),r);
            if(!ok||rec.attempts>1||!rec.failure.isEmpty())throw new AssertionError("script execution failure: "+rec.failure);
            return rec.attempts==1;
        }
    }
    static void same(boolean a,boolean b,String error){if(a!=b)throw new AssertionError(error+" expected="+b+" actual="+a);}
    public static void main(String[] args) throws Exception {
        if(args.length!=2||!Set.of("original","corrected").contains(args[0]))throw new IllegalArgumentException("original|corrected seed");
        boolean corrected=args[0].equals("corrected");long seed=Long.parseLong(args[1]);
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();
        if(packs.size()!=1)throw new AssertionError("wrong pack count");var p=packs.iterator().next();
        if(platform.dependencyReach(p)!=256)throw new AssertionError("changed fixture must fall back to 256");
        var g=p.getGeneratorProvider().newInstance(p);var h=platform.getWorldHandle();var rec=new ExactGeometryProbe.Recorder(p,g,h.air(),h.createBlockState("minecraft:stone"),seed);
        var world=(WritableWorld)Proxy.newProxyInstance(CheckNoiseOrientationWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},rec);
        var provider=g.getClass().getMethod("samplerProvider").invoke(g);
        var at=Arrays.stream(provider.getClass().getMethods()).filter(m->m.getName().equals("getChunk")&&m.getParameterCount()==4).findFirst().orElseThrow();
        var sample=at.getReturnType().getMethod("sample",double.class,double.class,double.class);
        var w=new Witness(p,g,rec,world,p.getRegistry(Structure.class).getByID("fantasy_floating_island").orElseThrow(),provider,at,sample,seed);
        int examples=0;boolean unrotatedLand=false,unrotatedAir=false;int negativeSide=0;
        for(int x=-96;x<=96;x+=9) for(int z=-96;z<=96;z+=11) for(int y=40;y<=112;y+=3){
            boolean n=w.expected(x+7,y,z+13),right=w.expected(x+13,y,z-7);
            if(n==right || (n?unrotatedLand:unrotatedAir))continue;
            same(w.actual(x,y,z,Rotation.NONE),n,"unrotated");
            int[][] offsets={{13,-7},{-7,-13},{-13,7}};
            Rotation[] rs={Rotation.CW_90,Rotation.CW_180,Rotation.CCW_90};
            for(int i=0;i<rs.length;i++)same(w.actual(x,y,z,rs[i]),corrected?w.expected(x+offsets[i][0],y,z+offsets[i][1]):n,"rotation "+rs[i]);
            System.out.printf("ASYMMETRIC mode=%s origin=%d,%d,%d normalLand=%s rotated90Land=%s%n",args[0],x,y,z,n,right);
            if(n)unrotatedLand=true;else unrotatedAir=true;examples++;
        }
        if(examples!=2)throw new AssertionError("missing both signs at asymmetric sites");
        for(int y:new int[]{-64,-33,-1}){
            boolean found=false;
            for(int x=-40;x<=40&&!found;x+=7)for(int z=-40;z<=40&&!found;z+=8){
                if(!w.expected(x+7,y,z+13))continue;
                same(w.actual(x,y,z,Rotation.NONE),corrected,"below zero valid land");
                found=true;negativeSide++;
            }if(!found)throw new AssertionError("no direct subsurface land control at "+y);
        }
        same(w.actual(0,-65,0,Rotation.NONE),false,"below minimum");
        same(w.actual(0,320,0,Rotation.NONE),false,"exclusive maximum");
        System.out.printf("CHECK_NOISE_CONTROLS=PASS mode=%s seed=%d asymmetricSites=%d rotationsPerSite=4 negativeLand=%d rejectedVerticalLimits=2 conservativeReach=256%n",args[0],seed,examples,negativeSide);
    }
}
