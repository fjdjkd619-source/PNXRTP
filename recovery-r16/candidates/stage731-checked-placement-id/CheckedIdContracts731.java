package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.util.*;

/** Frozen/OFF/ON use exact native typed serializer and event decoder. */
public final class CheckedIdContracts731 {
    interface Checked {void run() throws Exception;}
    static void req(boolean value,String label){if(!value)throw new AssertionError(label);}
    static String digest(ChunkPos target,List<PlacementRecord> records,int n)throws IOException {
        return PlacementDigest.computeStreaming(target,n,consumer->{for(var r:records)consumer.accept(r);});
    }
    static void rejects(String name,Checked f)throws Exception{
        try{f.run();}catch(IOException|IllegalArgumentException|NullPointerException expected){System.out.println("CONTRACT reject "+name+" "+expected.getClass().getName());return;}
        throw new AssertionError("accepted "+name);
    }
    static PlacementRecord record(int n,ChunkPos t,boolean typed){
        int x=t.x()*16,z=t.z()*16;
        String suffix=n%2==0?"эфир-星-\uD83C\uDF1F":"plain";
        var key=new PlacementKey("world|999|dimension=0",n%2==0?Long.MIN_VALUE:Long.MAX_VALUE,t,
                "feature-"+suffix+n,"structure-"+n,x,-63,z,n&3,n);
        var writes=new ArrayList<BlockWrite>();
        byte[] source={(byte)n,(byte)(n>>8),(byte)0x80,(byte)0xFF};
        writes.add(new BlockWrite(x,-63,z,0,source));source[0]^=0x7f; // actual immutable owned payload
        if(typed){
            writes.add(new BlockWrite(x+15,319,z+15,1,new byte[]{10,0,0,0}));
            writes.add(new BlockWrite(x-1,12,z+16,0,new byte[]{1,2,3}));
            var entities=List.of(new BlockEntityIntent(x+3,10,z+4,"Chest",new byte[]{10,0,0,8,2,0,105,100,0,0,0}),
                    new BlockEntityIntent(x+1,-2,z+2,"Vault",new byte[]{10,0,0,0}),
                    new BlockEntityIntent(x-1,0,z,"Dispenser",new byte[]{1}));
            var physics=List.of(new PhysicsIntent(x+2,1,z+4,true),new PhysicsIntent(x,-1,z,false),new PhysicsIntent(x+16,0,z,true));
            var spawn=List.of(new EntitySpawnIntent(new UUID(0,2),"minecraft:bat",x+5.25,-2.5,z+4.25,-17.5f,31.0f,new byte[]{10,0,0,0}),
                    new EntitySpawnIntent(new UUID(0,1),"minecraft:cat",x+.5,1.0,z+.75,0,0,new byte[0]),
                    new EntitySpawnIntent(new UUID(0,3),"minecraft:zombie",x-1.0,12,z+1,0,0,new byte[]{1}));
            return new PlacementRecord(key,writes,entities,physics,spawn);
        }
        return new PlacementRecord(key,writes);
    }
    public static void main(String[] args)throws Exception {
        for(int i=0;i<128;i++){
            ChunkPos t=new ChunkPos((i&1)==0?-17:31,(i&2)==0?-19:47);
            var records=new ArrayList<PlacementRecord>();
            for(int j=0;j<1+(i%7);j++){
                var r=record(i*7+j,t,(i+j)%3!=0);
                var e=PlacementJournal.decode(PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1+j,r)));
                req(e instanceof JournalEvent.PlacementCommitted,"exact decoded placement");
                records.add(((JournalEvent.PlacementCommitted)e).record());
            }
            records.sort(Comparator.comparing(r->r.key().stableId()));
            String d=digest(t,records,records.size());
            req(d.equals(PlacementDigest.compute(records,t)),"exact public native canonical reference");
            req(d.matches("[a-f0-9]{64}"),"valid digest");
            System.out.println("CONTRACT case "+i+" "+d);
        }
        var t=new ChunkPos(-3,4);var r=record(0,t,true);var other=record(1,t,false);
        var pair=new ArrayList<>(List.of(r,other));pair.sort(Comparator.comparing(v->v.key().stableId()));
        var reversed=new ArrayList<>(pair);Collections.reverse(reversed);
        System.out.println("CONTRACT empty "+digest(t,List.of(),0));
        rejects("count-too-small",()->digest(t,pair,1));
        rejects("count-too-large",()->digest(t,pair,3));
        rejects("count-negative",()->digest(t,pair,-1));
        rejects("duplicate",()->digest(t,List.of(r,r),2));
        rejects("unordered",()->digest(t,reversed,2));
        rejects("no-target",()->digest(new ChunkPos(64,64),pair,2));
        rejects("null-record",()->digest(t,Arrays.asList((PlacementRecord)null),1));
        byte[] raw=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1,r));
        rejects("decoder-truncated",()->PlacementJournal.decode(Arrays.copyOf(raw,raw.length-1)));
        rejects("decoder-trailing",()->PlacementJournal.decode(Arrays.copyOf(raw,raw.length+1)));
        byte[] badVersion=raw.clone();badVersion[0]=0;
        rejects("decoder-version",()->PlacementJournal.decode(badVersion));
        byte[] badType=raw.clone();badType[1]=0x7f;
        rejects("decoder-type",()->PlacementJournal.decode(badType));
        // Decoder header exact source uses int-prefixed UTF-8 fields; corrupt first layer.
        try(DataInputStream in=new DataInputStream(new ByteArrayInputStream(raw))){
            in.skipNBytes(10);in.skipNBytes(in.readInt());in.skipNBytes(8+4+4);
            in.skipNBytes(in.readInt());in.skipNBytes(in.readInt());in.skipNBytes(4*4+8);
            int count=in.readInt();req(count>0,"positive first-layer contract");
            in.skipNBytes(12);int index=raw.length-in.available();
            byte[] badLayer=raw.clone();badLayer[index]=2;
            rejects("decoder-layer",()->PlacementJournal.decode(badLayer));
        }
        System.out.println("CONTRACT PASS");
    }
}
