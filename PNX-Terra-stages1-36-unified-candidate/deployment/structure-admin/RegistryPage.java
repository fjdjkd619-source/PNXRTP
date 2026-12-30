package org.powernukkitx.terra.admin;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.Supplier;

/** Pure bounded listing. The supplier is never called for denied or malformed requests. */
final class RegistryPage {
    static final int PAGE_SIZE=8, MAX_ENTRIES=8192;
    static final String PERMISSION="pnxrtp.structures.list";
    static final String USAGE="Usage: /r16structures list [id-prefix|*] [page]";
    private RegistryPage() {}
    static List<String> render(boolean allowed,String[] args,Supplier<List<String>> keys) {
        if(!allowed)return List.of("Permission denied: "+PERMISSION);
        if(args.length<1||args.length>3||!"list".equalsIgnoreCase(args[0]))return List.of(USAGE);
        String prefix=args.length>1?args[1].toLowerCase(Locale.ROOT):"*";
        if(!prefix.equals("*")&&!prefix.matches("[a-z0-9_-]{1,64}"))return List.of(USAGE);
        int page=1;
        if(args.length==3) {
            if(!args[2].matches("[1-9][0-9]{0,3}"))return List.of(USAGE);
            page=Integer.parseInt(args[2]);
        }
        List<String> present=keys.get(); if(present.size()>MAX_ENTRIES)throw new IllegalStateException("Registry too large");
        var matches=new ArrayList<String>();
        for(String key:present) {
            int i=key.indexOf(':');
            if(i<=0||i==key.length()-1||key.length()>256)throw new IllegalStateException("Malformed registry key");
            if(prefix.equals("*")||key.substring(i+1).toLowerCase(Locale.ROOT).startsWith(prefix))matches.add(key);
        }
        matches.sort(String::compareTo);
        if(matches.isEmpty())return List.of("R16 structures: 0 matches.");
        int pages=1+(matches.size()-1)/PAGE_SIZE;
        if(page>pages)return List.of("R16 structures: page outside 1.."+pages+".");
        var result=new ArrayList<String>();result.add("R16 structures: "+matches.size()+" matches; page "+page+"/"+pages+".");
        int first=(page-1)*PAGE_SIZE;
        result.addAll(matches.subList(first,Math.min(first+PAGE_SIZE,matches.size())));
        return List.copyOf(result);
    }
}
