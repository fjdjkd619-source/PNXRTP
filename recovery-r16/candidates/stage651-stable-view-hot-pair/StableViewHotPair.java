package org.powernukkitx.terra.delegate;

/** Owner-thread last-pair hint. The existing bounded identity map remains authoritative. */
final class StableViewHotPair<B,V> {
    private B base, fluid;
    private V view;
    V find(B b,B f){return view!=null&&base==b&&fluid==f?view:null;}
    void remember(B b,B f,V v){base=b;fluid=f;view=java.util.Objects.requireNonNull(v);}
    void clear(){base=null;fluid=null;view=null;}
}
