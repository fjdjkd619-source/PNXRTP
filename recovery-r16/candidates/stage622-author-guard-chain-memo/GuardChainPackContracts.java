package com.dfsek.terra.addons.terrascript.script;

import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;

/** Execute the actual compactor against every frozen author script separately
 * with the original jar, patched off and patched on; compare full output SHA,
 * ordered group membership, source SHA, replacements and preflight cutoff. */
public final class GuardChainPackContracts {
    static String sha(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8)));}
    public static void main(String[]args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("pack root, result TSV");
        Path root=Path.of(args[0]);List<Path> scripts;
        try(var stream=Files.walk(root)){
            scripts=stream.filter(Files::isRegularFile).filter(p->p.getFileName().toString().startsWith("fantasy_r16_author_")&&p.toString().endsWith(".tesf")).sorted().toList();
        }
        if(scripts.size()!=151)throw new AssertionError("frozen author script count "+scripts.size());
        var ids=new HashSet<String>();long replaced=0;var out=new ArrayList<String>();
        for(Path p:scripts){
            String name=p.getFileName().toString(),id=name.substring(0,name.length()-5);
            if(!ids.add(id))throw new AssertionError("duplicate script "+id);
            String src=Files.readString(p);
            var result=AuthorGuardCompactor.compact(id,src);
            var groups=new ArrayList<String>();
            for(Set<String> values:result.groups())groups.add(String.join(",",new TreeSet<>(values)));
            replaced+=result.replaced();
            out.add(root.relativize(p).toString()+"\t"+sha(src)+"\t"+sha(result.source())+
                    "\t"+result.replaced()+"\t"+result.preflightEnd()+"\t"+sha(String.join("\n",groups)));
        }
        if(replaced<=0)throw new AssertionError("no actual group compaction");
        Files.write(Path.of(args[1]),out,StandardCharsets.UTF_8);
        System.out.println("P121_GUARD_CHAIN_PACK_CONTRACT scripts="+scripts.size()+" replaced="+replaced);
    }
}
