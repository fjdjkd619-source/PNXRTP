package org.powernukkitx.level.generator;

import java.util.*;

final class NearRoots753Contracts {
    static void req(boolean b){if(!b)throw new AssertionError();}
    static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    static int x(long k){return (int)(k>>32);}
    static int z(long k){return (int)k;}
    static long dist(long a,long b){return Math.max(Math.abs((long)x(a)-x(b)),Math.abs((long)z(a)-z(b)));}
    static long distance(long k,long[] a){long d=Long.MAX_VALUE;for(long c:a)d=Math.min(d,dist(k,c));return d;}
    static Long offset(long k,int dx,int dz){
        long a=(long)x(k)+dx,b=(long)z(k)+dz;
        return a<Integer.MIN_VALUE||a>Integer.MAX_VALUE||b<Integer.MIN_VALUE||b>Integer.MAX_VALUE?null:key((int)a,(int)b);
    }
    public static void main(String[] args){
        Random r=new Random(753);
        req(ExactBarrierRank749.nearKeys(new long[0],Set.of()).isEmpty());
        req(ExactBarrierRank749.nearKeys(new long[3],Set.of(0L)).isEmpty());
        for(int t=0;t<100_000;t++){
            int n=1+r.nextInt(2);long[] centers=new long[n];
            centers[0]=key(t%47==0?Integer.MAX_VALUE:t%53==0?Integer.MIN_VALUE:r.nextInt(),t%59==0?Integer.MIN_VALUE:t%61==0?Integer.MAX_VALUE:r.nextInt());
            if(n==2){Long close=offset(centers[0],r.nextInt(7)-3,r.nextInt(7)-3);centers[1]=t%2==0&&close!=null?close:key(r.nextInt(),r.nextInt());}
            Set<Long> snapshot=new HashSet<>(),expected=new HashSet<>();
            for(long c:centers)for(int dx=-3;dx<=3;dx++)for(int dz=-3;dz<=3;dz++){
                Long k=offset(c,dx,dz);if(k!=null&&r.nextBoolean())snapshot.add(k);
            }
            for(long k:snapshot)if(distance(k,centers)<=1)expected.add(k);
            List<Long> got=ExactBarrierRank749.nearKeys(centers,snapshot);
            req(got.size()<=18&&got.size()==expected.size()&&new HashSet<>(got).equals(expected));
            for(int i=1;i<got.size();i++){
                long a=got.get(i-1),b=got.get(i);long da=distance(a,centers),db=distance(b,centers);
                req(da<db||da==db&&Long.compare(a,b)<0);
            }
            Set<Long> neighbors=new HashSet<>();
            for(long k:got)for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                if(dx==0&&dz==0)continue;Long q=offset(k,dx,dz);if(q!=null)neighbors.add(q);
            }
            req(neighbors.size()<=50&&neighbors.stream().allMatch(k->distance(k,centers)<=2));
            int targetCount=1+r.nextInt(50),cap=ExactBarrierRank749.targetCheckCap(targetCount);
            req(cap==Math.min(targetCount,8));long op=r.nextLong();Set<Integer> check=new HashSet<>();
            for(int i=0;i<cap;i++){int j=ExactBarrierRank749.targetIndex(targetCount,op,i);req(j>=0&&j<targetCount&&check.add(j));}
            long a=r.nextLong(),b=r.nextLong();int ia=r.nextInt(16384),ib=r.nextInt(16384);
            req(ExactBarrierRank749.olderRequest(a,ia,b,ib)==(a<b||a==b&&ia<ib));
            req(ExactBarrierRank749.olderRequest(a,ia,a,ib)==(ia<ib));
        }
        // Existing opportunity count produces rotation without per-refill mutable cursor;
        // this proves geometry/ordering, not any native target scheduling guarantee.
        for(int n=1;n<=50;n++){
            Set<Integer> all=new HashSet<>();
            for(long op=0;op<8L*n;op++)all.add(ExactBarrierRank749.targetIndex(n,op,0));
            req(all.size()==n);
        }
        System.out.println("P121_STAGE753_GEOMETRY_CONTRACT 100000 exact near intersection/bound/rotation/age tests; synthetic only");
    }
}
