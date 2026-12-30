package com.dfsek.terra.addons.terrascript.script;

import java.util.*;
import java.util.regex.*;
import org.slf4j.LoggerFactory;
import com.dfsek.terra.addons.terrascript.parser.lang.ImplementationArguments;
import com.dfsek.terra.addons.terrascript.parser.lang.Returnable;
import com.dfsek.terra.addons.terrascript.parser.lang.Scope;
import com.dfsek.terra.addons.terrascript.parser.lang.constants.NumericConstant;
import com.dfsek.terra.addons.terrascript.parser.lang.functions.Function;
import com.dfsek.terra.addons.terrascript.parser.lang.functions.FunctionBuilder;
import com.dfsek.terra.addons.terrascript.tokenizer.Position;
import com.dfsek.terra.api.Platform;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.util.RotationUtil;
import com.dfsek.terra.api.util.vector.Vector2;
import com.dfsek.terra.api.util.vector.Vector3;

/** Private exact generated authored cuboid compilation; normal TerraScript and
 * arbitrary actor expressions still use the original parser. Compact only when
 * the complete post-preflight suffix matches the generated grammar. */
final class AuthorCuboidCompactor {
    static final String FUNCTION="pnxR16PrivateWriteCuboids";
    private static final Pattern LOOP=Pattern.compile("for\\(num ([xyz])=(-?\\d{1,6});\\1<=(-?\\d{1,6});\\1=\\1\\+1\\)\\{");
    private static final String COORD="([xyz]|-?\\d{1,6})";
    private static final Pattern WRITE=Pattern.compile("block\\("+COORD+","+COORD+","+COORD+",\"(minecraft:[a-z0-9_]+(?:\\[persistent=true\\])?)\",true\\);(\\}{0,3})");
    private static final String ACTOR="block\\(-?\\d{1,6},-?\\d{1,6},-?\\d{1,6},\"minecraft:(?:chest|mob_spawner|trial_spawner|vault)(?:[^\\\"\\\\]|\\\\.)*\",true\\);";
    private static final Pattern ACTOR_SINGLE=Pattern.compile(ACTOR),ACTOR_ROT=Pattern.compile("if\\(rotationDegrees\\(\\)==(?:0|90|180|270)\\)\\{"+ACTOR+"\\}");
    private static final long MAX_WRITES=2_000_000;
    private static final int MAX_LINE=65536,MAX_BATCHES=8192,MAX_MATERIALS=512;
    private AuthorCuboidCompactor(){}
    record Box(int x0,int y0,int z0,int x1,int y1,int z1,String material) {
        long volume(){return ((long)x1-x0+1)*((long)y1-y0+1)*((long)z1-z0+1);}
    }
    record Result(String source,List<List<Box>> batches,int boxes,long writes){
        FunctionBuilder<Function<Void>> builder(Platform platform){return new BatchBuilder(platform,batches);}
    }
    static Result compact(AuthorGuardCompactor.Result guarded) {
        String source=guarded.source();
        if(guarded.preflightEnd()<=0||source.contains(FUNCTION))return unchanged(source);
        var out=new StringBuilder(Math.min(source.length(),1<<20));out.append(source,0,guarded.preflightEnd());
        var batches=new ArrayList<List<Box>>(); var current=new ArrayList<Box>();
        var materials=new HashMap<String,String>();
        int start=guarded.preflightEnd(),boxes=0;long writes=0;
        while(start<source.length()){
            int end=source.indexOf('\n',start);
            if(end<0||end-start>MAX_LINE)return unchanged(source);
            String line=source.substring(start,end);
            Box box=parseBox(line,materials);
            if(box!=null){
                long n=box.volume();if(n<=0||n>MAX_WRITES-writes||materials.size()>MAX_MATERIALS)return unchanged(source);
                writes+=n;boxes++;current.add(box);
            }else if(ACTOR_SINGLE.matcher(line).matches()||ACTOR_ROT.matcher(line).matches()){
                if(!flush(out,batches,current))return unchanged(source);
                out.append(line).append('\n');
            }else return unchanged(source);
            start=end+1;
        }
        if(!flush(out,batches,current)||boxes==0)return unchanged(source);
        return new Result(out.toString(),List.copyOf(batches),boxes,writes);
    }
    private static Result unchanged(String source){return new Result(source,List.of(),0,0);}
    private static boolean flush(StringBuilder out,List<List<Box>> batches,List<Box> current){
        if(current.isEmpty())return true;
        if(batches.size()>=MAX_BATCHES)return false;
        out.append(FUNCTION).append('(').append(batches.size()).append(");\n");
        batches.add(List.copyOf(current));current.clear();return true;
    }
    private static Box parseBox(String line,Map<String,String> materials){
        int[] low=new int[3],high=new int[3];boolean[] looped=new boolean[3];
        int at=0,previous=-1,n=0;
        Matcher loops=LOOP.matcher(line);
        while(loops.region(at,line.length()).lookingAt()){
            int axis=loops.group(1).charAt(0)-'x'; // x/y/z are contiguous
            if(axis<=previous||n==3)return null;
            int lo=Integer.parseInt(loops.group(2)),hi=Integer.parseInt(loops.group(3));
            if(lo>=hi||lo<-4096||hi>4096)return null;
            low[axis]=lo;high[axis]=hi;looped[axis]=true;previous=axis;n++;at=loops.end();
        }
        Matcher write=WRITE.matcher(line);write.region(at,line.length());
        if(!write.matches()||write.group(5).length()!=n)return null;
        for(int i=0;i<3;i++){
            String c=write.group(i+1);
            if(looped[i]){if(!c.equals(String.valueOf((char)('x'+i))))return null;}
            else{if(c.length()==1&&Character.isLetter(c.charAt(0)))return null;int v=Integer.parseInt(c);if(v<-4096||v>4096)return null;low[i]=v;high[i]=v;}
        }
        String material=materials.computeIfAbsent(write.group(4),v->v);
        return new Box(low[0],low[1],low[2],high[0],high[1],high[2],material);
    }
    private record CompiledBox(Box box,BlockState state){}
    private static final class BatchBuilder implements FunctionBuilder<Function<Void>>{
        private final Platform platform;
        private final List<List<Box>> batches;
        private final Map<String,BlockState> materials=new HashMap<>();
        BatchBuilder(Platform platform,List<List<Box>> batches){this.platform=platform;this.batches=batches;}
        public int argNumber(){return 1;}
        public Returnable.ReturnType getArgument(int i){return i==0?Returnable.ReturnType.NUMBER:null;}
        public Function<Void> build(List<Returnable<?>> a,Position p){
            if(a.size()!=1||!(a.get(0) instanceof NumericConstant literal))throw new IllegalArgumentException("exact cuboid batch index");
            double n=literal.getConstant().doubleValue();int index=(int)n;
            if(n!=index||index<0||index>=batches.size())throw new IllegalArgumentException("invalid cuboid batch");
            // Only ordinary block states (no actor or NBT literals) are shared.
            List<CompiledBox> boxes=batches.get(index).stream().map(b->new CompiledBox(b,materials.computeIfAbsent(b.material(),platform.getWorldHandle()::createBlockState))).toList();
            return new Function<>(){
                public ReturnType returnType(){return ReturnType.VOID;}
                public Position getPosition(){return p;}
                public Void apply(ImplementationArguments impl,Scope scope){
                    TerraImplementationArguments a=(TerraImplementationArguments)impl;
                    for(var c:boxes){
                        Box b=c.box();
                        for(int x=b.x0();x<=b.x1();x++)for(int y=b.y0();y<=b.y1();y++)for(int z=b.z0();z<=b.z1();z++){
                            Vector2 xz=RotationUtil.rotateVector(Vector2.of(x,z),a.getRotation());
                            try{
                                Vector3.Mutable set=Vector3.of((int)Math.round(xz.getX()),y,(int)Math.round(xz.getZ())).mutable().add(a.getOrigin());
                                // Same native BlockFunction path for literal overwrite=true,
                                // default physics=false, including its implicit read.
                                a.getWorld().getBlockState(set);
                                a.getWorld().setBlockState(set,c.state(),false);
                            }catch(RuntimeException e){LoggerFactory.getLogger(AuthorCuboidCompactor.class).error("Failed to place block at location {}",a.getOrigin(),e);}
                        }
                    }
                    return null;
                }
            };
        }
    }
}
