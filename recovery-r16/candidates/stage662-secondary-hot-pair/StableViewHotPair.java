package org.powernukkitx.terra.delegate;

/** Owner-thread identity-only two-entry hint. Existing bounded identity map remains authoritative. */
final class StableViewHotPair<B,V> {
    private final boolean secondEnabled;
    private B base, fluid, secondBase, secondFluid;
    private V view, secondView;
    private boolean lastSecondary;
    StableViewHotPair(){this(false);}
    StableViewHotPair(boolean secondEnabled){this.secondEnabled=secondEnabled;}
    V find(B b,B f){
        lastSecondary=false;
        if(view!=null&&base==b&&fluid==f)return view;
        if(secondEnabled&&secondView!=null&&secondBase==b&&secondFluid==f){
            B previousBase=base,previousFluid=fluid;V previousView=view;
            base=secondBase;fluid=secondFluid;view=secondView;
            secondBase=previousBase;secondFluid=previousFluid;secondView=previousView;
            lastSecondary=true;return view;
        }
        return null;
    }
    boolean wasSecondary(){return lastSecondary;}
    void remember(B b,B f,V v){
        java.util.Objects.requireNonNull(v);
        if(view!=null&&base==b&&fluid==f){view=v;return;}
        if(secondEnabled){secondBase=base;secondFluid=fluid;secondView=view;}
        base=b;fluid=f;view=v;
    }
    void clear(){base=null;fluid=null;view=null;secondBase=null;secondFluid=null;secondView=null;lastSecondary=false;}
}
