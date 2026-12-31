from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage464 exact preimage "+a[:150]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=Path("recovery-r16/candidates/stage414-raw-target-digest/RawBlockOnlyDigest.java");s=p.read_text()
a=""" static RegionalEventRouting.Route routeOrNull(byte[] raw)throws IOException{
  if(raw.length<10||raw[0]!=4||raw[1]!=1)return null;"""
b=""" private record ValidatedBlockRoute(PlacementJournal.CurrentPlacementHeader header,it.unimi.dsi.fastutil.longs.LongOpenHashSet targets){}
 static PlacementJournal.CurrentPlacementHeader validateSelectedBlockOnly(byte[] raw)throws IOException{
  var checked=validateBlockRoute(raw);return checked==null?null:checked.header();
 }
 static RegionalEventRouting.Route routeOrNull(byte[] raw)throws IOException{
  var checked=validateBlockRoute(raw);if(checked==null)return null;
  var header=checked.header();var key=header.key();var regions=new java.util.TreeMap<RegionalEventRouting.Region,java.util.List<ChunkPos>>();
  for(var iterator=checked.targets().iterator();iterator.hasNext();){long packed=iterator.nextLong();
   var target=new ChunkPos((int)(packed>>32),(int)packed);
   regions.computeIfAbsent(RegionalEventRouting.region(key.worldKey(),target),r->new java.util.ArrayList<>()).add(target);
  }
  return new RegionalEventRouting.Route(header.sequence(),RegionalEventRouting.region(key.worldKey(),key.anchor()),regions,java.util.Set.of());
 }
 private static ValidatedBlockRoute validateBlockRoute(byte[] raw)throws IOException{
  if(raw.length<10||raw[0]!=4||raw[1]!=1)return null;"""
s=once(s,a,b)
a="""   var key=header.key();var regions=new java.util.TreeMap<RegionalEventRouting.Region,java.util.List<ChunkPos>>();
   for(var iterator=targets.iterator();iterator.hasNext();){long packed=iterator.nextLong();
    var target=new ChunkPos((int)(packed>>32),(int)packed);
    regions.computeIfAbsent(RegionalEventRouting.region(key.worldKey(),target),r->new java.util.ArrayList<>()).add(target);
   }
   return new RegionalEventRouting.Route(header.sequence(),RegionalEventRouting.region(key.worldKey(),key.anchor()),regions,java.util.Set.of());"""
s=once(s,a,"   return new ValidatedBlockRoute(header,targets);")
p.write_text(s)
p=Path("recovery-r16/candidates/stage298-sealed-regional-segments/SealedRegionalWal.java");s=p.read_text()
s=once(s,"    static Frame next(DataInputStream in,long expected,String world)throws IOException{",'''    private static final java.util.concurrent.atomic.AtomicLong SELECTED_NATIVE=new java.util.concurrent.atomic.AtomicLong(),SELECTED_NATIVE_SHADOW=new java.util.concurrent.atomic.AtomicLong();
    /** Selected historical frame already has authenticated segment file and
     * locator; preserve exact frame CRC, length, sequence, world and all
     * block-only payload validation. Region-owner/target map is discarded by
     * the selected reader, so avoid reconstructing that map here only.
     * Full scans and all complex records keep original native routing.
     */
    static void verifySelectedNativeFrame(byte[] raw,long expected,String world)throws IOException{
        require(raw.length>=22,"Invalid selected frame size");
        var b=ByteBuffer.wrap(raw);require(b.getInt()==MAGIC,"Invalid frame magic");
        int len=b.getInt();require(len>=10&&len<=MAX_FRAME&&raw.length==len+12,"Invalid bounded frame length");
        var crc=new CRC32C();crc.update(raw,8,len);require((int)crc.getValue()==ByteBuffer.wrap(raw,len+8,4).getInt(),"Frame CRC mismatch");
        require(raw[8]==4,"Only current v4 frames accepted");
        byte[] payload=Arrays.copyOfRange(raw,8,len+8);
        var header=RawBlockOnlyDigest.validateSelectedBlockOnly(payload);
        if(header==null){
            var route=RegionalEventRouting.route(PlacementJournal.decode(payload));
            require(route.sequence()==expected,"Noncontiguous authoritative sequence");
            require(route.owner().worldKey().equals(world),"Unexpected world/dimension");
        }else{
            require(header.sequence()==expected,"Noncontiguous authoritative sequence");
            require(header.key().worldKey().equals(world),"Unexpected world/dimension");
        }
        long n=SELECTED_NATIVE.incrementAndGet();
        if(Boolean.getBoolean("pnxterra.fixture.selectedNativeVerifyShadow")&&SELECTED_NATIVE_SHADOW.get()<32768){
            long count=SELECTED_NATIVE_SHADOW.incrementAndGet();
            if(count<=32768)try(var in=new DataInputStream(new ByteArrayInputStream(raw))){
                Frame exact=next(in,expected,world);
                require(exact!=null&&Arrays.equals(exact.raw(),raw)&&in.read()==-1,"Selected native verification shadow differs");
                if(count<=8||(count&4095)==0)System.out.printf("P121_SELECTED_NATIVE_SHADOW n=%d%n",count);
            }
        }
        if(n<=8||(n&4095)==0)System.out.printf("P121_SELECTED_NATIVE_VERIFY n=%d blockOnly=%b%n",n,header!=null);
    }
    static Frame next(DataInputStream in,long expected,String world)throws IOException{''')
p.write_text(s)
p=Path("recovery-r16/candidates/stage398-atomic-capacity-boundary/IncrementalEpoch.java");s=p.read_text()
a="""   try(var in=new DataInputStream(new ByteArrayInputStream(raw))){
    var frame=SealedRegionalWal.next(in,sequence,p.world());
    req(frame!=null&&frame.raw().length==length&&in.read()==-1,"exact selected native frame");
   }"""
b="""   if(Boolean.getBoolean("pnxterra.fixture.selectedNativeVerify"))SealedRegionalWal.verifySelectedNativeFrame(raw,sequence,p.world());
   else try(var in=new DataInputStream(new ByteArrayInputStream(raw))){
    var frame=SealedRegionalWal.next(in,sequence,p.world());
    req(frame!=null&&frame.raw().length==length&&in.read()==-1,"exact selected native frame");
   }"""
s=once(s,a,b);p.write_text(s)
