package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.*;

public final class TargetDirectoryDigestContracts {
    static final int MAGIC=0x50585450;
    static void req(boolean value,String what){if(!value)throw new AssertionError(what);}
    interface Attempt{void run()throws Exception;}
    static void reject(Attempt attempt)throws Exception{
        try{attempt.run();throw new AssertionError("unexpected valid digest");}
        catch(IOException expected){}
    }
    static final class Fixture implements JournalTargetIndex.IndexReader {
        final ChunkPos target;
        final Map<String,byte[]> rows=new HashMap<>();
        final TreeMap<String,byte[]> placements=new TreeMap<>();
        final String key;
        int dirs,pages;
        Fixture(ChunkPos target,List<PlacementRecord> records)throws IOException{
            this.target=target; key=target.x()+":"+target.z();
            long seq=1;
            for(var record:records)placements.put(record.key().stableId(),
                PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(seq++,record)));
            rebuild();
        }
        void rebuild(){
            rows.clear();int[] counts=new int[16];var bytes=new ArrayList<List<String>>();
            for(int i=0;i<16;i++)bytes.add(new ArrayList<>());
            for(String id:placements.keySet()){int p=Character.digit(id.charAt(0),16);counts[p]++;bytes.get(p).add(id);}
            if(placements.isEmpty())return;
            ByteBuffer dir=ByteBuffer.allocate(68).putInt(MAGIC);
            for(int p=0;p<16;p++){
                dir.putInt(counts[p]);if(counts[p]==0)continue;
                ByteBuffer page=ByteBuffer.allocate(4+32*counts[p]).putInt(~counts[p]);
                for(String id:bytes.get(p))page.put(HexFormat.of().parseHex(id));
                rows.put("target-pages:"+key+"/"+Character.forDigit(p,16),page.array());
            }
            rows.put("target-directory:"+key,dir.array());
        }
        @Override public byte[] get(String family,String key){
            if(family.equals("target-directory"))dirs++;
            else if(family.equals("target-pages"))pages++;
            else throw new AssertionError("unexpected family "+family);
            byte[] data=rows.get(family+":"+key);
            return data==null?null:data.clone();
        }
        byte[] raw(String id)throws IOException{
            byte[] data=placements.get(id);if(data==null)throw new IOException("missing raw placement");
            return data;
        }
        int pageCount(){return (int)rows.keySet().stream().filter(k->k.startsWith("target-pages:")).count();}
        void reset(){dirs=pages=0;}
    }
    static String full(JournalTargetIndex index,Fixture fixture,boolean single)throws IOException{
        var proof=index.digestVisit(fixture.target,single,(count,source)->PlacementDigest.computeStreamingRaw(fixture.target,count,
            consumer->source.forEach(id->consumer.accept(id,fixture.raw(id)))));
        req(proof.expected()==fixture.placements.size()&&proof.rows()==proof.expected(),"exact count and row witness");
        req(proof.pageReads()==fixture.pageCount()&&fixture.pages==proof.pageReads(),"all actual pages retained");
        req(proof.directoryReads()==(single?1:2)&&fixture.dirs==proof.directoryReads(),"exact actual read count");
        return proof.value();
    }
    static PlacementRecord record(ChunkPos t,int n,int ordinal){
        int x=t.x()*16+1,z=t.z()*16+3;
        var key=new PlacementKey("stage661",999L,t,"feature"+n,"root"+ordinal,x,65,z,n%4,ordinal);
        var writes=List.of(new BlockWrite(x,65,z,0,new byte[]{1,2,3,(byte)ordinal}),
            new BlockWrite(x+16,66,z,1,new byte[]{4,5,6}),
            new BlockWrite(x+1,-64,z,1,new byte[]{7,8,9}));
        if(ordinal%7==0)return new PlacementRecord(key,writes,
            List.of(new BlockEntityIntent(x,65,z,"fixture",new byte[]{12,34})),
            List.of(new PhysicsIntent(x,65,z,true)),
            List.of(new EntitySpawnIntent(UUID.nameUUIDFromBytes((n+":"+ordinal).getBytes(java.nio.charset.StandardCharsets.UTF_8)),
                "minecraft:armor_stand",x+.5,65,z+.5,90,0,new byte[]{11,22})));
        return new PlacementRecord(key,writes);
    }
    static void negative(Fixture f)throws Exception{
        for(boolean single:new boolean[]{false,true}){
            f.reset();reject(()->full(new JournalTargetIndex(f),f,single));
        }
    }
    static Fixture fixed()throws IOException {
        ChunkPos t=new ChunkPos(-5,17);
        var list=new ArrayList<PlacementRecord>();for(int i=0;i<80;i++)list.add(record(t,700,i));
        return new Fixture(t,list);
    }
    public static void main(String[] args)throws Exception{
        int cases=0,allRows=0,allPages=0;
        for(int n=0;n<128;n++){
            ChunkPos t=new ChunkPos(-4096+31*n,4095-17*n);
            var records=new ArrayList<PlacementRecord>();
            for(int i=0;i<n;i++)records.add(record(t,n,i));
            Fixture f=new Fixture(t,records);var index=new JournalTargetIndex(f);
            System.clearProperty("pnxterra.fixture.rawTargetDigest");
            String decoded=PlacementDigest.compute(records,t);
            String legacy=PlacementDigest.computeStreamingRaw(t,index.count(t), consumer->
                index.forEach(t,id->consumer.accept(id,f.raw(id))));
            req(decoded.equals(legacy)&&f.dirs==2&&f.pages==f.pageCount(),"old independent stream");
            for(boolean single:new boolean[]{false,true}){
                f.reset();req(full(index,f,single).equals(decoded),"exact canonical full digest "+n);
            }
            allRows+=n;allPages+=f.pageCount();cases++;
        }
        // Re-observe the same target after an independent write. No old snapshot survives.
        Fixture f=fixed();var index=new JournalTargetIndex(f);
        String before=full(index,f,true);var newer=record(f.target,701,81);
        f.placements.put(newer.key().stableId(),PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(1000,newer)));
        f.rebuild();f.reset();String after=full(index,f,true);req(!after.equals(before),"fresh directory observed on next digest");
        f.reset();req(full(index,f,false).equals(after),"post-mutation old/new equivalence");
        var retained=new JournalTargetIndex.IdSource[1];
        index.digestVisit(f.target,true,(count,source)->{retained[0]=source;source.forEach(id->{});return "checked";});
        reject(()->retained[0].forEach(id->{}));
        reject(()->index.digestVisit(f.target,true,(count,source)->"not used"));
        reject(()->index.digestVisit(f.target,true,(count,source)->{source.forEach(id->{});source.forEach(id->{});return "twice";}));
        // Corruption/malformed directory and page: both arms reject through original readPage checks.
        Fixture bad=fixed();bad.rows.get("target-directory:"+bad.key)[0]^=1;negative(bad);
        bad=fixed();bad.rows.put("target-directory:"+bad.key,new byte[67]);negative(bad);
        bad=fixed();ByteBuffer.wrap(bad.rows.get("target-directory:"+bad.key)).putInt(4,-1);negative(bad);
        bad=fixed();String page=bad.rows.keySet().stream().filter(k->k.startsWith("target-pages:")).findFirst().orElseThrow();
        bad.rows.remove(page);negative(bad);
        bad=fixed();byte[] raw=bad.rows.get(page);raw[0]^=1;negative(bad);
        bad=fixed();raw=bad.rows.get(page);raw[4]^=(byte)0xf0;negative(bad);
        bad=fixed();Fixture same=bad;
        String multi=bad.rows.keySet().stream().filter(k->k.startsWith("target-pages:")&&same.rows.get(k).length>=68).findFirst().orElseThrow();
        raw=bad.rows.get(multi);System.arraycopy(raw,4,raw,36,32);negative(bad);
        bad=fixed();bad.placements.remove(bad.placements.firstKey());negative(bad);
        System.out.println("P121_STAGE661_DIRECTORY_CONTRACT cases="+cases+" rows="+allRows+" pages="+allPages+" negatives=19 exact=true");
    }
}
