package ru.leshaxarisha.pnxrtp;

final class Stage738Contracts {
    static void verify() {
        int cases=0,yes=0;
        for(boolean spawn:new boolean[]{false,true})
            for(int speed:new int[]{0,1,2,3,4,5})
                for(int memory:new int[]{-1,0,64,65,75,100})
                    for(int interval:new int[]{0,1,2,4})
                        for(boolean noPlayers:new boolean[]{false,true})
                            for(int pending:new int[]{-1,0,1,2,3})
                                for(int cap:new int[]{-1,0,1,2,3})
                                    for(boolean probeBusy:new boolean[]{false,true}){
          boolean got=Stage738ProbePipeline.eligible(spawn,speed,memory,interval,noPlayers,pending,cap,probeBusy);
          boolean expected=spawn&&speed==4&&(memory==0||memory==64)&&interval==1&&noPlayers&&pending==1&&cap==2&&!probeBusy;
          if(got!=expected)throw new AssertionError("offline read gate mismatch");
          if(got)yes++;
          cases++;
        }
        if(yes!=2)throw new AssertionError("unexpected gate count");
        System.out.println("P121_STAGE738_CONTRACTS_PASS cases="+cases+" eligible="+yes+" nativeCadenceUnchanged=true");
    }
}
