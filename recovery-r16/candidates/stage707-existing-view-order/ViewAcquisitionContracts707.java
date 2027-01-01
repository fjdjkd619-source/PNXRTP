package org.powernukkitx.level;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.util.*;

public final class ViewAcquisitionContracts707 {
    static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
    static long[] consume(it.unimi.dsi.fastutil.longs.LongIterator i,int n){
        long[] a=new long[n];int j=0;
        while(i.hasNext()){need(j<n,"extra acquisition");a[j++]=i.nextLong();}
        need(j==n,"missing acquisition");return a;
    }
    static void sameSet(LongOpenHashSet s,long[] a){
        LongOpenHashSet copy=new LongOpenHashSet(a);
        need(copy.size()==a.length&&copy.equals(s),"exact original view membership");
    }
    static long h(int x,int z){return Level.chunkHash(x,z);}
    public static void main(String[] args){
        need(!ViewAcquisitionOrder707.traceEnabled(),"no test trace");
        int cases=0;
        for(int cx:new int[]{0,-17,1_874_960,-1_874_960})
            for(int cz:new int[]{-11,0,1_874_960})
                for(int radius:new int[]{4,8,12,24})
                    for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                        List<Long> points=new ArrayList<>();
                        for(int x=-radius;x<=radius;x++)for(int z=-radius;z<=radius;z++)
                            if(Math.abs(x)+Math.abs(z)<=radius*3/2||Math.max(Math.abs(x),Math.abs(z))<=4)
                                points.add(h(cx+x,cz+z));
                        Collections.shuffle(points,new Random(42L+radius));
                        LongOpenHashSet view=new LongOpenHashSet();
                        for(long v:points)view.add(v);
                        long[] original=consume(view.longIterator(),view.size());
                        long[] sorted=ViewAcquisitionOrder707.orderedSnapshot(view,cx,cz,dx,dz);
                        need(sorted!=null,"ordinary bounded profile");
                        sameSet(view,sorted);
                        need(Arrays.equals(original,consume(view.longIterator(),view.size())),"scratch set/order untouched");
                        need(sorted[0]==h(cx,cz),"center first");
                        int near=0;boolean outside=false;
                        for(int i=0;i<sorted.length;i++){
                            int ring=ViewAcquisitionOrder707.ring(sorted[i],cx,cz);
                            if(ring>4)outside=true;else{need(!outside,"closure prefix");near++;}
                            if(i>0)need(ViewAcquisitionOrder707.compare(sorted[i-1],sorted[i],cx,cz,dx,dz)<0,"strict deterministic shell order");
                        }
                        need(near==81,"near3x3 with radius3 closure all81");
                        Collections.reverse(points);LongOpenHashSet reverse=new LongOpenHashSet();
                        for(long v:points)reverse.add(v);
                        need(Arrays.equals(sorted,ViewAcquisitionOrder707.orderedSnapshot(reverse,cx,cz,dx,dz)),"independent hash iteration");
                        var actual=consume(ViewAcquisitionOrder707.ordered(view,cx,cz,cx-dx,cz-dz,false),view.size());
                        need(Arrays.equals(actual,ViewAcquisitionOrder707.enabled()?sorted:original),"runtime opt-in iterator");
                        cases++;
                    }
        LongOpenHashSet small=new LongOpenHashSet();
        for(int x=-1;x<=1;x++)for(int z=-1;z<=1;z++)small.add(h(x,z));
        need(ViewAcquisitionOrder707.orderedSnapshot(small,0,0,1,0)[1]==h(1,0),"forward only tie within ring");
        need(Arrays.equals(ViewAcquisitionOrder707.direction(1,1,0,0,false),new int[]{1,1}),"native adjacent motion");
        need(Arrays.equals(ViewAcquisitionOrder707.direction(1,1,0,0,true),new int[]{0,0}),"forced teleport ignores prior direction");
        need(Arrays.equals(ViewAcquisitionOrder707.direction(100,0,0,0,false),new int[]{0,0}),"jump ignores prior direction");
        need(Arrays.equals(ViewAcquisitionOrder707.direction(0,0,Integer.MIN_VALUE,0,false),new int[]{0,0}),"initial view direction-neutral");
        LongOpenHashSet tooBig=new LongOpenHashSet();
        for(int i=0;i<4097;i++)tooBig.add(h(i,0));
        need(ViewAcquisitionOrder707.orderedSnapshot(tooBig,0,0,0,0)==null,"bounded one primitive snapshot");
        var fallback=consume(ViewAcquisitionOrder707.ordered(tooBig,0,0,0,0,false),tooBig.size());
        need(Arrays.equals(fallback,consume(tooBig.longIterator(),tooBig.size())),"oversize native fallback");
        System.out.println("P121_STAGE707_CONTRACTS_PASS enabled="+ViewAcquisitionOrder707.enabled()+" cases="+cases+" exactMembership=true closure81=true");
    }
}
