package org.powernukkitx.terra;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

public final class RootPhaseContracts {
    private static void require(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    private static long[] field(String line,String name,int n){
        String prefix=" "+name+"=";int i=line.indexOf(prefix);
        require(i>=0,"missing "+name);
        String s=line.substring(i+prefix.length()).split(" ")[0];
        long[] result=Arrays.stream(s.split(",")).mapToLong(Long::parseLong).toArray();
        require(result.length==n,"length "+name);
        return result;
    }
    public static void main(String[] args) {
        boolean enabled=Boolean.getBoolean("pnxterra.fixture.sourceRootPhaseProfile");
        ByteArrayOutputStream bytes=new ByteArrayOutputStream();
        PrintStream previous=System.out;
        try(PrintStream stream=new PrintStream(bytes,true,StandardCharsets.UTF_8)){
            System.setOut(stream);
            try(var profile=SourceStageProfile.begin(2,-3)){
                require(profile!=null,"source fixture enabled");
                for(int stage=0;stage<16;stage++){
                    profile.enter(stage);
                    if(stage==0||stage==5||stage==10||stage==11||stage==1){
                        SourceStageProfile.rootAttempt();
                        var b=SourceStageProfile.measure(0);
                        SourceStageProfile.rootRejected(true);
                        SourceStageProfile.finishMeasure(b);
                        SourceStageProfile.rootAttempt();
                        b=SourceStageProfile.measure(0);
                        SourceStageProfile.rootAccepted();
                        SourceStageProfile.finishMeasure(b);
                        try {
                            var c=SourceStageProfile.measure(1);
                            try {throw new IllegalStateException("fixture");}
                            finally {SourceStageProfile.finishMeasure(c);}
                        }catch(IllegalStateException expected){}
                        for(int j=0;j<64;j++){
                            SourceStageProfile.finishMeasure(SourceStageProfile.measure(2));
                            SourceStageProfile.finishMeasure(SourceStageProfile.measure(3));
                            SourceStageProfile.waterDecision((j&1)==0,(j&3)==0,false);
                        }
                    }
                    profile.leave(stage);
                }
            }
        }finally{System.setOut(previous);}
        String[] lines=bytes.toString(StandardCharsets.UTF_8).split("\\R");
        require(lines.length==(enabled?2:1),"line count "+Arrays.toString(lines));
        require(lines[0].startsWith("P121_SOURCE_STAGE n=1 x=2 z=-3"),"base profile retained");
        if(enabled){
            String l=lines[1];require(l.startsWith("P121_ROOT_PHASE n=1 x=2 z=-3"),"phase identity");
            long[] calls=field(l,"calls",52),samples=field(l,"samples",52),wall=field(l,"wall",52),cpu=field(l,"cpu",52),cs=field(l,"cpuSamples",52);
            long[] blank=field(l,"blank",13),unsupported=field(l,"unsupported",13);
            long[] wd=field(l,"waterDecisions",13),wo=field(l,"waterOld",13),ww=field(l,"waterWrite",13),wc=field(l,"waterClear",13);
            for(int stage=0;stage<13;stage++){
                boolean timed=stage==0||stage==5||stage==10||stage==11;
                require(wd[stage]==(timed||stage==1?64:0)&&wo[stage]==(timed||stage==1?32:0)&&ww[stage]==(timed||stage==1?16:0)&&wc[stage]==(timed||stage==1?16:0),"water decisions");
                require(blank[stage]==(timed||stage==1?1:0)&&unsupported[stage]==0,"rejections");
                for(int k=0;k<4;k++){
                    int slot=k*13+stage;
                    require(calls[slot]==(timed?(k==0?2:k==1?1:64):0),"calls");
                    require(samples[slot]==(timed?(k==0?2:k==1?1:4):0),"sampling");
                    require(cs[slot]>=0&&cs[slot]<=samples[slot]&&cpu[slot]>=0&&wall[slot]>=0,"timing");
                    if(samples[slot]==0)require(wall[slot]==0&&cpu[slot]==0,"zero sample timing");
                }
            }
        }
        System.out.println("P121_ROOT_PHASE_CONTRACTS passed enabled="+enabled);
    }
}
