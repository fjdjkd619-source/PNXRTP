package com.dfsek.terra.addons.terrascript.script;

import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import com.dfsek.terra.addons.terrascript.parser.Parser;
import com.dfsek.terra.addons.terrascript.script.builders.BlockFunctionBuilder;
import com.dfsek.terra.addons.terrascript.script.builders.CheckBlockFunctionBuilder;
import com.dfsek.terra.api.Platform;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;

public final class AuthorNativePreflightContracts {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static String serialize(AuthorNativePreflight.Check c){
        int[] lo={c.x0(),c.y0(),c.z0()},hi={c.x1(),c.y1(),c.z1()};var pre=new StringBuilder();var pos=new ArrayList<String>();int loops=0;
        for(int i=0;i<3;i++){char a=(char)('x'+i);if(lo[i]==hi[i])pos.add(""+lo[i]);else{
            loops++;pos.add(""+a);pre.append("for(num ").append(a).append('=').append(lo[i]).append(';').append(a).append("<=").append(hi[i]).append(';').append(a).append('=').append(a).append("+1){");
        }}
        String xyz=String.join(",",pos),body=c.group()<0?"if(getBlock("+xyz+")!=\""+c.materials().iterator().next()+"\")fail;":
             "material=getBlock("+xyz+");allowed=false;allowed="+AuthorGuardCompactor.FUNCTION+"(material,"+c.group()+");if(!allowed)fail;";
        return pre+body+"}".repeat(loops)+"\n";
    }
    static List<String> run(String source,Platform platform,AuthorCuboidCompactor.Result c,AuthorNativePreflight.Result n,Rotation r,int failAt){
        var p=new Parser(source).registerFunction("getBlock",new CheckBlockFunctionBuilder()).registerFunction("block",new BlockFunctionBuilder(platform));
        if(c!=null)p.registerFunction(AuthorCuboidCompactor.FUNCTION,c.builder(platform));
        if(n!=null)p.registerFunction(AuthorNativePreflight.FUNCTION,n.builder());
        var events=new ArrayList<String>();int[] read={0};
        var world=(WritableWorld)Proxy.newProxyInstance(AuthorNativePreflightContracts.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,args)->{
            if(m.isDefault())return InvocationHandler.invokeDefault(o,m,args);
            if(m.getName().equals("getBlockState")){
                events.add("r:"+args[0]+","+args[1]+","+args[2]);
                return AuthorCuboidCompactorContracts.state(++read[0]==failAt?"minecraft:water":"minecraft:stone[variant=normal]");}
            if(m.getName().equals("setBlockState")){
                events.add("w:"+args[0]+","+args[1]+","+args[2]+":"+((BlockState)args[3]).getAsString()+":"+args[4]);return null;}
            throw new AssertionError("unexpected world method "+m);
        });
        boolean ok=p.parse().execute(new TerraImplementationArguments(Vector3Int.of(12,80,-7),r,new Random(42),world,0));events.add("result:"+ok);return events;
    }
    public static void main(String[] args)throws Exception{
        long orig=0,compact=0,boxes=0,reads=0;int scripts=0;
        try(var stream=Files.list(Path.of(args[0]))){
            for(var p:stream.filter(q->q.getFileName().toString().startsWith("fantasy_r16_author_")&&q.toString().endsWith(".tesf")).sorted().toList()){
                String src=Files.readString(p);String id=p.getFileName().toString().replace(".tesf","");
                var g=AuthorGuardCompactor.compact(id,src);var c=AuthorCuboidCompactor.compact(g);var n=AuthorNativePreflight.compact(g,c);
                must(!n.checks().isEmpty(),"not compacted "+id);
                var expanded=new StringBuilder(AuthorNativePreflight.HEADER);long volume=0;
                for(var check:n.checks()){expanded.append(serialize(check));volume+=check.volume();}
                must(expanded.toString().equals(g.source().substring(0,g.preflightEnd()))&&volume==n.reads(),"exact preflight roundtrip "+id);
                String marker="if(!"+AuthorNativePreflight.FUNCTION+"())fail;\n";
                int at=n.source().indexOf(marker);must(at>=0&&n.source().substring(at+marker.length()).equals(c.source().substring(g.preflightEnd())),"suffix changed "+id);
                orig+=c.source().length();compact+=n.source().length();boxes+=n.checks().size();reads+=n.reads();scripts++;
            }
        }
        must(scripts==Integer.parseInt(args[1])&&compact<orig/8,"wrong source count/savings");
        String chain="material=getBlock(x,-1,0);allowed=false;if(material==\"minecraft:stone\")allowed=true;if(material==\"minecraft:air\")allowed=true;if(!allowed)fail;";
        String s=AuthorNativePreflight.HEADER+"for(num x=-2;x<=2;x=x+1){"+chain+"}\nif(getBlock(0,-2,0)!=\"minecraft:stone\")fail;\nfor(num z=-1;z<=1;z=z+1){block(1,2,z,\"minecraft:stone\",true);}\nblock(0,2,0,\"minecraft:chest{test:1}\",true);\n";
        var g=AuthorGuardCompactor.compact("fantasy_r16_author_test",s);var c=AuthorCuboidCompactor.compact(g);var n=AuthorNativePreflight.compact(g,c);must(n.checks().size()==2&&n.reads()==6,"mini guard counts");
        Platform p=AuthorCuboidCompactorContracts.platform();int cases=0;
        for(Rotation r:Rotation.values())for(int fail=0;fail<=6;fail++){
            var a=run(s,p,null,null,r,fail);var b=run(n.source(),p,c,n,r,fail);
            must(a.equals(b)&&a.getLast().equals("result:"+(fail==0)),"native ordered early failure/write/physics differ "+r+" "+fail+" "+a+" "+b);cases++;
        }
        for(String bad:List.of(s+"print(material);\n",s.replace("x=x+1","x=x+2"),s.replace("x<=2","y<=2"),s+"// "+AuthorNativePreflight.FUNCTION+"\n",s.replace(",true);",",false);"))) {
            var bg=AuthorGuardCompactor.compact("fantasy_r16_author_test",bad);var bc=AuthorCuboidCompactor.compact(bg);var bn=AuthorNativePreflight.compact(bg,bc);
            must(bn.checks().isEmpty()&&bn.source().equals(bc.source()),"unknown guard or suffix rewritten");
        }
        System.out.printf("AUTHOR_NATIVE_PREFLIGHT_CONTRACT_PASS scripts=%d exactGuardCuboids=%d exactReads=%d inputChars=%d outputChars=%d nativeCases=%d refused=5%n",scripts,boxes,reads,orig,compact,cases);
    }
}
