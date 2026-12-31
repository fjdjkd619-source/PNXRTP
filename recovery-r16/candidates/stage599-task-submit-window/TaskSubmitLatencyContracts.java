package org.powernukkitx.level.generator;
public final class TaskSubmitLatencyContracts {
    static void must(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] args) {
        var t=new TaskSubmitLatency.Tracker(2);
        var a=new String("same");var b=new String("same");var c=new Object();
        var e=new TaskSubmitLatency.Entry(7L,-2,3);
        must(t.submit(a,e));must(!t.submit(a,e));must(t.submit(b,new TaskSubmitLatency.Entry(8L,3,-2)));
        must(!t.submit(c,e)&&t.size()==2);must(t.take(c)==null);must(t.take(a).equals(e));must(t.take(a)==null);
        must(t.submit(c,e));must(t.take(b).nano()==8L);must(t.take(c)==e);must(t.size()==0);
        System.out.println("P121_TASK_SUBMIT_LATENCY_CONTRACT_PASS");
    }
}
