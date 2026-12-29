package com.dfsek.terra.addons.terrascript.script;

import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import com.dfsek.terra.addons.terrascript.parser.Parser;
import com.dfsek.terra.addons.terrascript.parser.lang.*;
import com.dfsek.terra.addons.terrascript.parser.lang.functions.*;
import com.dfsek.terra.addons.terrascript.tokenizer.Position;

/** Independent exact line comparison across the full composed source and native
 * parser execution on positive/negative mock material and ordered reads/writes. */
public final class AuthorGuardCompactorContracts {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static final Pattern SLOT=Pattern.compile("allowed=false;allowed="+AuthorGuardCompactor.FUNCTION+"\\(material,(\\d+)\\);");
    static final Pattern MATERIAL=Pattern.compile("if\\(material==\"(minecraft:[a-z0-9_]+)\"\\)allowed=true;");
    static final String HEADER="// R16 initial test alias, not production admission.\n// Full exact preflight: all checks precede any physical or actor write.\nstr material=\"minecraft:air\";bool allowed=false;\n";
    static final class State implements ImplementationArguments {
        final String[] materials;
        final List<String> events=new ArrayList<>();
        int read;
        State(String... materials){this.materials=materials;}
    }
    static FunctionBuilder<Function<String>> readBuilder(){
        return new FunctionBuilder<>(){
            public int argNumber(){return 3;}
            public Returnable.ReturnType getArgument(int i){return i>=0&&i<3?Returnable.ReturnType.NUMBER:null;}
            public Function<String> build(List<Returnable<?>> a,Position p){
              return new Function<>(){
                public ReturnType returnType(){return ReturnType.STRING;}
                public Position getPosition(){return p;}
                public String apply(ImplementationArguments impl,Scope scope){
                    State s=(State)impl;
                    int x=((Number)a.get(0).apply(impl,scope)).intValue(),y=((Number)a.get(1).apply(impl,scope)).intValue(),z=((Number)a.get(2).apply(impl,scope)).intValue();
                    s.events.add("read:"+x+","+y+","+z);
                    return s.materials[s.read++];}
              };
            }
        };
    }
    static FunctionBuilder<Function<Void>> writeBuilder(){
        return new FunctionBuilder<>(){
            public int argNumber(){return 2;}
            public Returnable.ReturnType getArgument(int i){return i==0?Returnable.ReturnType.STRING:i==1?Returnable.ReturnType.BOOLEAN:null;}
            public Function<Void> build(List<Returnable<?>> a,Position p){
                return new Function<>(){
                   public ReturnType returnType(){return ReturnType.VOID;}
                   public Position getPosition(){return p;}
                   public Void apply(ImplementationArguments impl,Scope scope){
                       ((State)impl).events.add("write:"+a.get(0).apply(impl,scope)+":"+a.get(1).apply(impl,scope));return null;}
                };
            }
        };
    }
    public static void main(String[] args)throws Exception{
        long bytes=0,compact=0,lines=0;int scripts=0;
        try(var stream=Files.list(Path.of(args[0]))){
            for(var p:stream.filter(q->q.getFileName().toString().startsWith("fantasy_r16_author_")&&q.toString().endsWith(".tesf")).sorted().toList()){
                String src=Files.readString(p);String id=p.getFileName().toString().replace(".tesf","");
                var r=AuthorGuardCompactor.compact(id,src);
                String[] old=src.split("\n",-1),now=r.source().split("\n",-1);must(old.length==now.length,id);
                int seen=0;boolean writes=false;
                for(int i=0;i<old.length;i++){
                    if(old[i].contains("block("))writes=true;
                    if(old[i].equals(now[i]))continue;
                    must(!writes,id+" guard after first physical write");
                    Matcher n=SLOT.matcher(now[i]);must(n.find(),id+" missing exact compact slot");
                    int slot=Integer.parseInt(n.group(1)),start=old[i].indexOf("allowed=false;"),end=old[i].lastIndexOf("if(!allowed)fail;");
                    must(start>=0&&end>start,id+" no original comparison chain");
                    String prefix=old[i].substring(0,start),suffix=old[i].substring(end);
                    must(now[i].substring(0,n.start()).equals(prefix)&&now[i].substring(n.end()).equals(suffix),id+" coordinates/suffix changed");
                    var material=new TreeSet<String>();Matcher m=MATERIAL.matcher(old[i].substring(start+"allowed=false;".length(),end));int at=0;
                    while(m.find()){must(m.start()==at&&material.add(m.group(1)),id+" malformed original chain");at=m.end();}
                    must(at==end-start-"allowed=false;".length()&&material.equals(r.groups().get(slot)),id+" membership differs");
                    seen++;
                }
                must(seen==r.replaced()&&seen>0,id+" no exact compaction");lines+=seen;bytes+=src.length();compact+=r.source().length();scripts++;
            }
        }
        must(scripts==Integer.parseInt(args[1])&&compact<bytes/2,"count or savings");
        String chain="allowed=false;if(material==\"minecraft:stone\")allowed=true;if(material==\"minecraft:air\")allowed=true;if(!allowed)fail;";
        String src=HEADER+"for(num x=-1;x<=1;x=x+1){material=getBlock(x,0,2);"+chain+"}\nmaterial=getBlock(0,-1,2);"+chain+"\nwrite(material,allowed);\n";
        var r=AuthorGuardCompactor.compact("fantasy_r16_author_test",src);must(r.replaced()==2&&r.groups().size()==1,"mini compaction");
        var old=new Parser(src).registerFunction("getBlock",readBuilder()).registerFunction("write",writeBuilder()).parse();
        var now=new Parser(r.source()).registerFunction("getBlock",readBuilder()).registerFunction("write",writeBuilder()).registerFunction(AuthorGuardCompactor.FUNCTION,r.builder()).parse();
        int scenarios=0;
        for(String a:List.of("minecraft:stone","minecraft:air","minecraft:stone_bricks","minecraft:water"))
            for(String b:List.of("minecraft:stone","minecraft:air","unknown")){
                State x=new State(a,b,"minecraft:air","minecraft:stone"),y=new State(a,b,"minecraft:air","minecraft:stone");
                must(old.execute(x)==now.execute(y)&&x.events.equals(y.events),"native parser behavior differs "+a+" "+b);scenarios++;
            }
        must(AuthorGuardCompactor.compact("foreign",src).source().equals(src),"foreign ID rewritten");
        for(String changed:List.of(src.replace("allowed=false;","allowed=true;"),src.replace("material==","material!="),src.replace("write(material,allowed);","write(material,allowed); // "+AuthorGuardCompactor.FUNCTION),src.replace(HEADER,HEADER+"// arbitrary comment\n"))) {
            var c=AuthorGuardCompactor.compact("fantasy_r16_author_test",changed);
            must(c.replaced()==0&&c.source().equals(changed),"unexpected rewrite unrelated syntax");
        }
        System.out.printf("AUTHOR_GUARD_COMPACTOR_CONTRACT_PASS scripts=%d exactGuards=%d originalChars=%d compactChars=%d nativeCases=%d refused=5%n",scripts,lines,bytes,compact,scenarios);
    }
}
