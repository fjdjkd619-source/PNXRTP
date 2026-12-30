package com.dfsek.terra.addons.terrascript.script;

import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import com.dfsek.terra.addons.terrascript.parser.Parser;
import com.dfsek.terra.addons.terrascript.script.builders.BlockFunctionBuilder;
import com.dfsek.terra.addons.terrascript.script.builders.CheckBlockFunctionBuilder;
import com.dfsek.terra.api.Platform;
import com.dfsek.terra.api.handle.WorldHandle;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;

public final class AuthorCuboidCompactorContracts {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static Pattern CALL=Pattern.compile(AuthorCuboidCompactor.FUNCTION+"\\((\\d+)\\);");
    static final String HEADER="// R16 initial test alias, not production admission.\n// Full exact preflight: all checks precede any physical or actor write.\nstr material=\"minecraft:air\";bool allowed=false;\n";
    static String serialize(AuthorCuboidCompactor.Box b){
        int[] lo={b.x0(),b.y0(),b.z0()},hi={b.x1(),b.y1(),b.z1()};var pre=new StringBuilder();var pos=new ArrayList<String>();int loops=0;
        for(int i=0;i<3;i++){char a=(char)('x'+i);if(lo[i]==hi[i])pos.add(""+lo[i]);else{
            loops++;pos.add(""+a);pre.append("for(num ").append(a).append('=').append(lo[i]).append(';').append(a).append("<=").append(hi[i]).append(';').append(a).append('=').append(a).append("+1){");
        }}
        return pre+"block("+String.join(",",pos)+",\""+b.material()+"\",true);"+"}".repeat(loops)+"\n";
    }
    static BlockState state(String id){
        return (BlockState)Proxy.newProxyInstance(AuthorCuboidCompactorContracts.class.getClassLoader(),new Class<?>[]{BlockState.class},(p,m,a)->switch(m.getName()){
            case "getAsString","toString"->id;
            case "isAir"->id.equals("minecraft:air");
            default->throw new AssertionError("unexpected state method "+m.getName());});
    }
    static Platform platform(){
        var wh=(WorldHandle)Proxy.newProxyInstance(AuthorCuboidCompactorContracts.class.getClassLoader(),new Class<?>[]{WorldHandle.class},(p,m,a)->{
            if(m.getName().equals("createBlockState"))return state((String)a[0]);throw new AssertionError(m.getName());});
        return (Platform)Proxy.newProxyInstance(AuthorCuboidCompactorContracts.class.getClassLoader(),new Class<?>[]{Platform.class},(p,m,a)->{
            if(m.getName().equals("getWorldHandle"))return wh;throw new AssertionError(m.getName());});
    }
    static List<String> run(String source,Platform platform,AuthorGuardCompactor.Result g,AuthorCuboidCompactor.Result c,Rotation r,boolean allow){
        var p=new Parser(source).registerFunction("getBlock",new CheckBlockFunctionBuilder()).registerFunction("block",new BlockFunctionBuilder(platform));
        if(g!=null)p.registerFunction(AuthorGuardCompactor.FUNCTION,g.builder());
        if(c!=null)p.registerFunction(AuthorCuboidCompactor.FUNCTION,c.builder(platform));
        var events=new ArrayList<String>();
        var world=(WritableWorld)Proxy.newProxyInstance(AuthorCuboidCompactorContracts.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,args)->{
            if(m.isDefault())return InvocationHandler.invokeDefault(o,m,args);
            if(m.getName().equals("getBlockState")){events.add("r:"+args[0]+","+args[1]+","+args[2]);return state(allow?"minecraft:stone":"minecraft:water");}
            if(m.getName().equals("setBlockState")){
                events.add("w:"+args[0]+","+args[1]+","+args[2]+":"+((BlockState)args[3]).getAsString()+":"+args[4]);return null;}
            throw new AssertionError("unexpected world method "+m);
        });
        boolean ok=p.parse().execute(new TerraImplementationArguments(Vector3Int.of(12,80,-7),r,new Random(42),world,0));events.add("result:"+ok);return events;
    }
    public static void main(String[] args)throws Exception{
        long orig=0,compact=0,boxes=0,writes=0,actors=0;int scripts=0;
        try(var stream=Files.list(Path.of(args[0]))){
            for(var p:stream.filter(q->q.getFileName().toString().startsWith("fantasy_r16_author_")&&q.toString().endsWith(".tesf")).sorted().toList()){
                String src=Files.readString(p);String id=p.getFileName().toString().replace(".tesf","");
                var g=AuthorGuardCompactor.compact(id,src);var c=AuthorCuboidCompactor.compact(g);
                must(c.boxes()>0,"not compacted "+id);
                var expanded=new StringBuilder();int count=0;long volume=0;int cursor=g.preflightEnd();
                for(String line:c.source().substring(cursor).split("\n",-1)){
                    if(line.isEmpty())continue;
                    Matcher call=CALL.matcher(line);
                    if(call.matches()){int k=Integer.parseInt(call.group(1));must(k==count++,"batch order "+id);for(var box:c.batches().get(k)){expanded.append(serialize(box));volume+=box.volume();}}
                    else{expanded.append(line).append('\n');actors++;}
                }
                must(expanded.toString().equals(g.source().substring(cursor))&&count==c.batches().size()&&volume==c.writes(),"exact suffix write roundtrip "+id);
                orig+=g.source().length();compact+=c.source().length();boxes+=c.boxes();writes+=c.writes();scripts++;
            }
        }
        must(scripts==Integer.parseInt(args[1])&&compact<orig/2,"wrong source count/savings");
        String chain="material=getBlock(0,-1,0);allowed=false;if(material==\"minecraft:stone\")allowed=true;if(material==\"minecraft:air\")allowed=true;if(!allowed)fail;\n";
        String s=HEADER+chain+"for(num x=-2;x<=2;x=x+1){for(num y=0;y<=1;y=y+1){block(x,y,3,\"minecraft:stone\",true);}}\nblock(0,2,3,\"minecraft:chest{test:1}\",true);\nblock(1,2,3,\"minecraft:oak_leaves[persistent=true]\",true);\n";
        var g=AuthorGuardCompactor.compact("fantasy_r16_author_test",s);var c=AuthorCuboidCompactor.compact(g);must(c.boxes()==2&&c.batches().size()==2&&c.writes()==11,"mini counts");
        Platform p=platform();int cases=0;
        for(Rotation r:Rotation.values())for(boolean allow:List.of(true,false)){
            var a=run(s,p,null,null,r,allow);var b=run(c.source(),p,g,c,r,allow);
            must(a.equals(b)&&a.getLast().equals("result:"+allow),"native ordered reads/writes/physics differ "+r+" "+allow+" "+a+" "+b);cases++;
        }
        for(String bad:List.of(s.replace("x=x+1","x=x+2"),s.replace(",true);",",false);"),s+"print(\"unrecognized\");\n",s.replace("block(1,2,3","block(x,2,3"),s+"// "+AuthorCuboidCompactor.FUNCTION+"\n")){
            var bg=AuthorGuardCompactor.compact("fantasy_r16_author_test",bad);var bc=AuthorCuboidCompactor.compact(bg);
            must(bc.boxes()==0&&bc.source().equals(bg.source()),"unknown suffix rewritten");
        }
        System.out.printf("AUTHOR_CUBOID_COMPACTOR_CONTRACT_PASS scripts=%d exactCuboids=%d exactCells=%d actorLinesUnchanged=%d inputChars=%d outputChars=%d nativeCases=%d refused=5%n",scripts,boxes,writes,actors,orig,compact,cases);
    }
}
