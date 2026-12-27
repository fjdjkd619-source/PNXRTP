package org.powernukkitx.level.generator;
import java.util.*;
/** Pure tests of the exact methods compiled into the optional laboratory core, not a server performance proof. */
public final class ViewClosureFairnessWitness {
    record Ticket(int arrival){}
    static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
    public static void main(String[] args) {
        need(ChunkGenerationManager.fixtureBandScore(4,0,0,0,0)==0,"target first");
        for(int x=-8;x<=8;x++)for(int z=-8;z<=8;z++){
            long r=Math.max(Math.abs(x),Math.abs(z));
            need(ChunkGenerationManager.fixtureBandScore(2,x,z,0,0)==16+r,"square anchor support");
            need(ChunkGenerationManager.fixtureBandScore(8,x,z,0,0)==(r<=3?r:Long.MAX_VALUE),"finalization only if visible/light support");}
        need(ChunkGenerationManager.fixtureBandScore(2,9,0,0,0)==Long.MAX_VALUE,"outside still normal");
        need(ChunkGenerationManager.fixtureBandScore(2,Integer.MIN_VALUE,0,Integer.MAX_VALUE,0)==Long.MAX_VALUE,"distant negative overflow");
        need(ChunkGenerationManager.fixtureBandScore(8,-130,-128,-128,-128)==2,"negative location translation");
        var random=new Random(56344);
        for(int i=1;i<=128;i++){
            List<Ticket> a=new ArrayList<>();for(int n=0;n<i;n++)a.add(new Ticket(n));List<Ticket> pref=new ArrayList<>(a);Collections.shuffle(pref,random);
            for(long phase:new long[]{0,6,7,8,Long.MAX_VALUE-4,Long.MIN_VALUE+3}){
                int slots=random.nextInt(i+1);var out=ChunkGenerationManager.fixtureInterleave(pref,a,phase,slots);
                need(out.size()==a.size() && new HashSet<>(out).size()==a.size() && new HashSet<>(out).equals(new HashSet<>(a)),"all candidates conserved");
                var outstanding=new ArrayList<>(a);for(int k=0;k<slots;k++){
                    if(((phase+k)&7)==7)need(out.get(k)==outstanding.getFirst(),"oldest not served");
                    outstanding.remove(out.get(k));}
            }}
        // An adversary adds one new preferred ticket per opportunity. Every eighth opportunity
        // still drains an older continuously eligible request, even with refill size one.
        List<Ticket> q=new ArrayList<>();for(int i=0;i<32;i++)q.add(new Ticket(i));
        int nextId=32,old=0;
        for(int phase=0;phase<8*32;phase++){
            q.add(new Ticket(nextId++));var preferred=new ArrayList<>(q);Collections.reverse(preferred);
            Ticket pick=ChunkGenerationManager.fixtureInterleave(preferred,q,phase,1).getFirst();q.remove(pick);
            if(pick.arrival()<32)old++;
        }
        need(old==32,"finite old backlog starved by continuous foreground arrival");
        System.out.println("PASS known stencil and overflow; 768 phase/refill permutations; 32 old continuously runnable tickets served during 256 adversarial single-slot refills; no request removed from queue");
    }
}
