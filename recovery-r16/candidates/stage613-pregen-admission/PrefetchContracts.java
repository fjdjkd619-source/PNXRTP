package ru.leshaxarisha.pnxrtp;

import java.util.*;
import java.nio.*;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.leveldb.LevelDBChunkSerializer;
import org.powernukkitx.migration.leveldb.LevelDBMigrationVersionStore;
import org.powernukkitx.nbt.tag.CompoundTag;

public final class PrefetchContracts {
    static void require(boolean value,String desc){if(!value)throw new AssertionError(desc);}
    static byte[] state(int n){return ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putInt(n).array();}
    public static void main(String[] args)throws Exception{
        int cases=0;
        for(int x:new int[]{-10003,-17,-16,-15,-1,0,15,16,10003})
        for(int z:new int[]{-39,-16,-1,0,1,16,39})
        for(int view:new int[]{2,6,12,24})
        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            if(dx==0&&dz==0)continue;
            var rows=PrefetchPlanner.ahead(x,z,dx*5,dz*5,view,4);
            require(!rows.isEmpty()&&rows.size()<=12&&new HashSet<>(rows).size()==rows.size(),"bounded unique lead");
            int cx=Math.floorDiv(x,16),cz=Math.floorDiv(z,16);
            for(var c:rows){
                long rx=c.x()-cx,rz=c.z()-cz;
                require(Math.max(Math.abs(rx),Math.abs(rz))>view&&rx*dx+rz*dz>0,"outside view and ahead");
            }
            var near=PrefetchPlanner.approach(x,z,dx*5,dz*5,view,4);
            require(!near.isEmpty()&&near.size()<=12&&new HashSet<>(near).size()==near.size(),"bounded unique safety corridor");
            var first=near.getFirst();require(Math.max(Math.abs(first.x()-cx),Math.abs(first.z()-cz))<=3,"first near before exterior");
            for(var c:near){long rx=c.x()-cx,rz=c.z()-cz;require(rx*dx+rz*dz>0,"no rear safety speculation");}
            cases++;
        }
        require(PrefetchPlanner.approach(0,0,0,0,6,2).isEmpty(),"near idle");
        require(PrefetchPlanner.approach(0,0,100,0,6,2).isEmpty(),"near teleport");
        require(PrefetchPlanner.approach(30_000_000,0,5,0,6,4).isEmpty(),"near border");
        require(PrefetchPlanner.ahead(0,0,0,0,6,2).isEmpty(),"idle");
        require(PrefetchPlanner.ahead(0,0,100,0,6,2).isEmpty(),"teleport");
        require(PrefetchPlanner.ahead(Double.NaN,0,1,0,6,2).isEmpty(),"invalid");
        var a=PrefetchPlanner.ahead(0,0,4,0,6,4);var b=PrefetchPlanner.ahead(5000,5000,-4,0,6,4);
        var merged=PrefetchPlanner.mergeFair(List.of(a,b),0,24);
        require(merged.get(0).equals(a.getFirst())&&merged.get(1).equals(b.getFirst()),"two-player alternating");
        require(PrefetchPlanner.mergeFair(List.of(a,b),1,24).get(0).equals(b.getFirst()),"rotation");
        require(PrefetchPlanner.mergeFair(List.of(a,a),0,24).equals(a),"overlap duplicate suppression");
        var edge=PrefetchPlanner.ahead(30_000_000,0,5,0,6,4);
        require(edge.isEmpty(),"world border safe");
        for(int radius:new int[]{32,64,100,128,1000}){
            var cursor=new PrefetchPlanner.SpawnCursor(-3,4,radius);
            var all=new HashSet<PrefetchPlanner.Coord>();
            while(!cursor.exhausted())for(var c:cursor.batch(24,128)) require(all.add(c),"spawn duplicate");
            var expected=new HashSet<PrefetchPlanner.Coord>();
            int ring=(radius+15)/16;
            for(int i=-ring;i<=ring;i++)for(int j=-ring;j<=ring;j++)
                if(256L*(i*i+j*j)<=(long)radius*radius)expected.add(new PrefetchPlanner.Coord(i-3,j+4));
            require(all.equals(expected),"spawn complete radius "+radius);cases++;
        }
        byte[] version={(byte)IChunk.VERSION};
        CompoundTag tag=new CompoundTag();LevelDBMigrationVersionStore.writeRuntimeVersions(tag);
        byte[] metadata=LevelDBChunkSerializer.INSTANCE.writeBigEndian(tag);
        require(StoredChunkCheck.classify(null,null,null)==StoredChunkCheck.Result.MISSING,"missing");
        require(StoredChunkCheck.classify(version,state(0),metadata)==StoredChunkCheck.Result.INCOMPLETE,"terrain not done");
        require(StoredChunkCheck.classify(version,state(1),metadata)==StoredChunkCheck.Result.INCOMPLETE,"still population");
        require(StoredChunkCheck.classify(version,state(2),metadata)==StoredChunkCheck.Result.PERSISTED_DONE,"done metadata");
        require(StoredChunkCheck.classify(new byte[]{(byte)(IChunk.VERSION+1)},state(2),metadata)==StoredChunkCheck.Result.INVALID,"unsupported version");
        require(StoredChunkCheck.classify(version,state(3),metadata)==StoredChunkCheck.Result.INVALID,"unknown state");
        require(StoredChunkCheck.classify(version,state(2),null)==StoredChunkCheck.Result.INVALID,"VERSION alone insufficient");
        tag.putString(GenerationPublicationHold.EXTRA_DATA_KEY,"held");
        require(StoredChunkCheck.classify(version,state(2),LevelDBChunkSerializer.INSTANCE.writeBigEndian(tag))==StoredChunkCheck.Result.HOLD,"publication hold never skipped/chosen");
        var circuit=new FailureCircuit();
        require(!circuit.failed()&&!circuit.failed()&&circuit.failed()&&circuit.failed(),"failure circuit opens and stays");
        circuit.reset();
        require(!circuit.failed(),"success/manual resume resets failure circuit");
        PrefetchAdmissionContracts.verify();
        System.out.println("PREFETCH_CONTRACTS_PASS geometryCases="+cases+" plus fairness, idle, border, exact coverage, LevelDB finalized/hold metadata");
    }
}
