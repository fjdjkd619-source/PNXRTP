from pathlib import Path
p=Path("recovery-r16/candidates/stage386-selected-cow-retire/PackedCowObjects.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage513 exact preimage "+a[:140]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once(" private record Lookup(Path root,String sha){}",''' private static final boolean LOOKUP_STATS=Boolean.getBoolean("pnxterra.fixture.packedLookupStats");
 private static long lookupCalls,recentHits,packVisits,indexHits,indexLoads,indexReadBytes,found,misses,maxPacks,maxDepth;
 // find is already synchronized; all counters occur under its existing lock.
 // No extra read, changed order, retained cache, identity or admission.
 private static void lookupStats(int depth,boolean recentHit,boolean foundObject){
  if(!LOOKUP_STATS)return;
  lookupCalls++;if(recentHit)recentHits++;if(foundObject)found++;else misses++;
  maxDepth=Math.max(maxDepth,depth);
  if(lookupCalls<=8||(lookupCalls&4095L)==0)System.out.printf("P121_PACK_LOOKUP_STATS n=%d recent=%d visits=%d indexHits=%d indexLoads=%d indexBytes=%d found=%d misses=%d maxPacks=%d maxDepth=%d%n",lookupCalls,recentHits,packVisits,indexHits,indexLoads,indexReadBytes,found,misses,maxPacks,maxDepth);
 }
 private record Lookup(Path root,String sha){}''')
once("  Index prior=indices.get(path);if(prior!=null)return prior;","  Index prior=indices.get(path);if(prior!=null){if(LOOKUP_STATS)indexHits++;return prior;}")
once("   var b=ByteBuffer.allocate(refBytes+4);readExact(ch,b,HEADER);","   var b=ByteBuffer.allocate(refBytes+4);readExact(ch,b,HEADER);if(LOOKUP_STATS){indexLoads++;indexReadBytes+=HEADER+refBytes+4L;}")
once("  var key=new Lookup(root,digest);Ref cached=recent.get(key);if(cached!=null)return cached;","  var key=new Lookup(root,digest);Ref cached=recent.get(key);if(cached!=null){lookupStats(0,true,true);return cached;}")
once("  for(Path path:packs(root)){","  var list=packs(root);if(LOOKUP_STATS)maxPacks=Math.max(maxPacks,list.size());int depth=0;\n  for(Path path:list){depth++;if(LOOKUP_STATS)packVisits++;")
once("     recent.put(key,hit);trim(recent,32768);return hit;","     recent.put(key,hit);trim(recent,32768);lookupStats(depth,false,true);return hit;")
once("  return null;\n }\n}","  lookupStats(depth,false,false);return null;\n }\n}")
p.write_text(s)
