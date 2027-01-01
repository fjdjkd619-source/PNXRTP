package ru.leshaxarisha.pnxrtp;

import java.util.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.PlayerChunkManager;

final class Stage686Contracts {
    static void require(boolean value,String desc){if(!value)throw new AssertionError(desc);}
    static void verify() throws Exception {
        int cases=0;
        for(int bits=0;bits<512;bits++){
            boolean[] b=new boolean[9];for(int i=0;i<9;i++)b[i]=(bits&(1<<i))!=0;
            require(ForegroundTravelGate.ready(b[0],b[1],b[2],b[3],b[4],b[5],b[6],b[7],b[8])==(bits==287),
                    "all physical/publication/sent conditions mandatory");
            cases++;
        }
        for(int ceiling:new int[]{-2,-1,0,4,8,11,12})
            for(boolean retained:new boolean[]{false,true})
                for(boolean generating:new boolean[]{false,true})
                    for(boolean completeDemand:new boolean[]{false,true}){
                        require(ForegroundTravelGate.targetBusy(retained,ceiling,generating,completeDemand)
                                ==(retained||ceiling!=-1||generating||completeDemand),"only exact absent view/demand admitted");
                        cases++;
                    }
        for(int memory:new int[]{-1,0,64,65,75})
            for(float server:new float[]{0,18,19,20,Float.NaN})
                for(float level:new float[]{0,18,19,20,Float.NaN})
                    for(int pending:new int[]{-1,0,1,32,521})
                        for(int suspended:new int[]{0,1,131})
                            for(int inFlight:new int[]{0,1,2}){
                                require(ForegroundTravelGate.spare(memory,server,level,pending,suspended,inFlight)
                                    ==(memory>=0&&memory<65&&server>=19&&level>=19&&pending==0&&suspended==0&&inFlight==0),
                                    "native work wins, no near-pressure override");
                                cases++;
                            }
        for(int cap=0;cap<=2;cap++){
            require(ForegroundTravelGate.cap(true,cap)==Math.min(cap,1),"one travel lease");
            require(ForegroundTravelGate.cap(false,cap)==cap,"manual spawn cap unchanged");
            cases+=2;
        }
        for(int x:new int[]{-10003,-17,-16,-15,-1,0,15,16,10003})
            for(int z:new int[]{-39,-16,-1,0,1,16,39})
                for(int client:new int[]{2,6,12,24})
                    for(int tick:new int[]{2,4,6,12,24})
                        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
                            if(dx==0&&dz==0)continue;
                            int radius=Math.max(client,Math.max(4,Math.min(12,tick)))+6;
                            require(ForegroundTravelGate.retainedRadius(client,tick)==radius,"exact physical server bound");
                            var rows=PrefetchPlanner.aheadRetained(x,z,dx*5,dz*5,client,tick,2);
                            require(!rows.isEmpty()&&rows.size()<=12&&new HashSet<>(rows).size()==rows.size(),"bounded unique");
                            int cx=Math.floorDiv(x,16),cz=Math.floorDiv(z,16);
                            for(var c:rows){
                                long rx=c.x()-cx,rz=c.z()-cz;
                                require(Math.max(Math.abs(rx),Math.abs(rz))>radius&&rx*dx+rz*dz>0,"outside padded view and forward");
                            }
                            cases++;
                        }
        require(PrefetchPlanner.aheadRetained(0,0,5,0,6,4,2).getFirst().equals(new PrefetchPlanner.Coord(13,0)),"actual Stage680 radius6+6");
        require(PrefetchPlanner.aheadRetained(0,0,0,0,6,4,2).isEmpty(),"idle gaze");
        require(PrefetchPlanner.aheadRetained(0,0,97,0,6,4,2).isEmpty(),"teleport jump");
        require(PrefetchPlanner.aheadRetained(0,0,5,0,25,4,2).isEmpty(),"unsupported view");
        require(PrefetchPlanner.aheadRetained(30_000_000,0,5,0,6,4,2).isEmpty(),"world border");
        var a=PrefetchPlanner.aheadRetained(0,0,5,0,6,4,2);
        var b=PrefetchPlanner.aheadRetained(10000,10000,-5,0,6,4,2);
        var both=PrefetchPlanner.mergeFair(List.of(a,b),0,24);
        require(both.get(0).equals(a.getFirst())&&both.get(1).equals(b.getFirst()),"both players");
        require(PrefetchPlanner.mergeFair(List.of(a,a),0,24).equals(a),"shared corridor dedup");
        require(Level.class.getMethod("getChunkViewProgressCeiling",long.class).getReturnType()==int.class,"frozen native view API");
        require(Level.class.getMethod("isChunkViewRetained",long.class).getReturnType()==boolean.class,"frozen retained API");
        require(PlayerChunkManager.class.getMethod("isSentChunk",long.class).getReturnType()==boolean.class,"frozen sent API");
        System.out.println("P121_STAGE686_CONTRACTS_PASS cases="+cases+" nativeViewLink=true manualSpawnUnchanged=true");
    }
}
