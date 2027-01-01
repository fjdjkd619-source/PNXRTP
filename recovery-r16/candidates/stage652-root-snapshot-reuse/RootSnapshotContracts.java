package org.powernukkitx.terra.delegate;

import java.util.ArrayList;
import java.util.List;

public final class RootSnapshotContracts {
    private static void rejects(List<?> a,List<?> b){
        boolean rejected=false;
        try{RootSnapshotReuse.assertSameOrder(a,b);}catch(IllegalStateException expected){rejected=true;}
        if(!rejected) throw new AssertionError("incorrectly admitted changed order/reference");
    }
    public static void main(String[] args) {
        if(args.length!=1 || RootSnapshotReuse.FAST!=Boolean.parseBoolean(args[0]))
            throw new AssertionError("fixture flag");
        Object x=new String("same"),y=new String("same"),z=new Object();
        var list=new ArrayList<>(List.of(x,y,z));
        RootSnapshotReuse.assertSameOrder(list,new ArrayList<>(list));
        RootSnapshotReuse.assertSameOrder(new ArrayList<>(),new ArrayList<>());
        rejects(list,new ArrayList<>(List.of(y,x,z)));
        rejects(list,new ArrayList<>(List.of(new String("same"),y,z)));
        rejects(list,new ArrayList<>(List.of(x,y)));
        rejects(list,list);
        System.out.println("P121_ROOT_SNAPSHOT_CONTRACT fast="+RootSnapshotReuse.FAST+" exactReferenceOrder=true mismatchRejected=true");
    }
}
