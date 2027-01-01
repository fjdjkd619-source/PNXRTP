package org.powernukkitx.terra.delegate;

/** Owner-confined one-entry identity hint. The original memo remains authoritative. */
final class StableRecentPair<T> {
    private Object base,fluid;
    private T value;
    T find(Object b,Object f){return value!=null&&base==b&&fluid==f?value:null;}
    void remember(Object b,Object f,T v){
        if(v==null)throw new NullPointerException("stable memo value");
        base=b;fluid=f;value=v;
    }
    void clear(){base=null;fluid=null;value=null;}
}
