from pathlib import Path
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage417 preimage "+a[:140]+" count="+str(s.count(a)))
    return s.replace(a,b)
p=Path("recovery-r16/candidates/stage414-raw-target-digest/RawBlockOnlyDigest.java");s=p.read_text()
a=" private RawBlockOnlyDigest(){}"
s=once(s,a,''' /** Complete route-admission-equivalent validation for block-only v4 records.
  * Complex legacy/NBT/physics/entity cases retain the original decoded route. */
 static RegionalEventRouting.Route routeOrNull(byte[] raw)throws IOException{
  if(raw.length<10||raw[0]!=4||raw[1]!=1)return null;
  var header=PlacementJournal.currentPlacementHeader(raw);var b=ByteBuffer.wrap(raw);b.position(header.writesOffset());
  try{
   int count=b.getInt();if(count<0||count>2_000_000)throw new IOException("Invalid write count");
   var targets=new it.unimi.dsi.fastutil.longs.LongOpenHashSet(16);long previous=0;boolean seen=false;
   for(int i=0;i<count;i++){
    int x=b.getInt();b.getInt();int z=b.getInt();int layer=Byte.toUnsignedInt(b.get()),n=b.getInt();
    if(layer>1||n<1||n>65536||n>b.remaining())throw new IOException("Invalid raw route layer/state payload");
    long chunk=((long)(x>>4)<<32)|((z>>4)&0xffffffffL);
    if(!seen||previous!=chunk){targets.add(chunk);if(targets.size()>256)throw new IOException("Raw route target fan-out");previous=chunk;seen=true;}
    b.position(b.position()+n);
   }
   int tiles=b.getInt();if(tiles<0||tiles>65536)throw new IOException("Invalid tile count");if(tiles!=0)return null;
   int physics=b.getInt();if(physics<0||physics>2_000_000)throw new IOException("Invalid physics count");if(physics!=0)return null;
   int spawns=b.getInt();if(spawns<0||spawns>65536)throw new IOException("Invalid spawn count");if(spawns!=0)return null;
   if(b.hasRemaining()||count==0)throw new IOException("Invalid block-only route tail/empty record");
   var key=header.key();var regions=new java.util.TreeMap<RegionalEventRouting.Region,java.util.List<ChunkPos>>();
   for(var iterator=targets.iterator();iterator.hasNext();){long packed=iterator.nextLong();
    var target=new ChunkPos((int)(packed>>32),(int)packed);
    regions.computeIfAbsent(RegionalEventRouting.region(key.worldKey(),target),r->new java.util.ArrayList<>()).add(target);
   }
   return new RegionalEventRouting.Route(header.sequence(),RegionalEventRouting.region(key.worldKey(),key.anchor()),regions,java.util.Set.of());
  }catch(BufferUnderflowException|IllegalArgumentException invalid){throw new IOException("Truncated/malformed raw route",invalid);}
 }
'''+a)
p.write_text(s)
p=Path("recovery-r16/candidates/stage298-sealed-regional-segments/SealedRegionalWal.java");s=p.read_text()
a="    static Frame next(DataInputStream in,long expected,String world)throws IOException{"
s=once(s,a,'''    private static final java.util.concurrent.atomic.AtomicLong RAW_ROUTE_CALLS=new java.util.concurrent.atomic.AtomicLong(), RAW_ROUTE_SHADOWS=new java.util.concurrent.atomic.AtomicLong();
'''+a)
a='''        var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,len+8));
        var route=RegionalEventRouting.route(event);'''
s=once(s,a,'''        byte[] payload=Arrays.copyOfRange(raw,8,len+8);
        RegionalEventRouting.Route route=null;
        if(Boolean.getBoolean("pnxterra.fixture.rawFrameRoute"))route=RawBlockOnlyDigest.routeOrNull(payload);
        if(route!=null){
            long n=RAW_ROUTE_CALLS.incrementAndGet();
            if(Boolean.getBoolean("pnxterra.fixture.rawFrameRouteShadow")&&RAW_ROUTE_SHADOWS.get()<128&&RAW_ROUTE_SHADOWS.incrementAndGet()<=128){
                if(!route.equals(RegionalEventRouting.route(PlacementJournal.decode(payload))))throw new IOException("Raw block route differs from exact native route");
                System.out.println("P121_RAW_FRAME_ROUTE_SHADOW");
            }
            if(n<=8||(n&4095)==0)System.out.println("P121_RAW_FRAME_ROUTE n="+n);
        }else route=RegionalEventRouting.route(PlacementJournal.decode(payload));''')
p.write_text(s)
p=Path("recovery-r16/candidates/stage397-compact-locator-capacity/CompositeEpoch.java");s=p.read_text()
s=once(s,"// readVerifiedFrame already fully decoded, checked world, CRC, sequence and","// readVerifiedFrame already fully validated, checked world, CRC, sequence and")
p.write_text(s)
