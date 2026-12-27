package org.powernukkitx.terra.admin;
import java.util.*;
import java.util.function.Supplier;
public final class RegistryPageContract{
 static int pass;
 static void check(boolean b){if(!b)throw new AssertionError("case "+pass);pass++;}
 public static void main(String[] args) {
    var ids=new ArrayList<String>();for(int i=14;i>=0;i--)ids.add("pack:fantasy_"+(char)('a'+i));ids.add("pack:other");
    Supplier<List<String>> never=()->{throw new AssertionError("registry access forbidden");};
    check(RegistryPage.render(false,new String[]{"list"},never).getFirst().contains("denied"));
    for(var a:List.of(new String[0],new String[]{"generate","x"},new String[]{"list","../x"},new String[]{"list","?"},
        new String[]{"list","a","0"},new String[]{"list","a","-1"},new String[]{"list","a","10000"},
        new String[]{"list","a","1","excess"},new String[]{"list","a".repeat(65)}))
       check(RegistryPage.render(true,a,never).equals(List.of(RegistryPage.USAGE)));
    var a=RegistryPage.render(true,new String[]{"list"},()->ids);check(a.size()==9&&a.get(1).equals("pack:fantasy_a"));
    var b=RegistryPage.render(true,new String[]{"LIST","FANTASY_","2"},()->ids);
    check(b.size()==8&&b.getFirst().contains("15 matches; page 2/2")&&!b.contains("pack:other"));
    check(RegistryPage.render(true,new String[]{"list","missing"},()->ids).equals(List.of("R16 structures: 0 matches.")));
    check(RegistryPage.render(true,new String[]{"list","*","3"},()->ids).getFirst().contains("outside"));
    try{RegistryPage.render(true,new String[]{"list"},()->Collections.nCopies(8193,"n:i"));throw new AssertionError();}catch(IllegalStateException ok){pass++;}
    try{RegistryPage.render(true,new String[]{"list"},()->List.of("invalid"));throw new AssertionError();}catch(IllegalStateException ok){pass++;}
    System.out.println("REGISTRY_PAGE_CONTRACT_PASS cases="+pass);
 }
}
