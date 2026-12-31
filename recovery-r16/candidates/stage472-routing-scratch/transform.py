from pathlib import Path
P=Path("recovery-r16/candidates")
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def edit(p,a,b):
 s=p.read_text()
 if s.count(a)!=1:raise SystemExit("Stage472 exact shard routing preimage "+str(p)+" "+str(s.count(a)))
 p.write_text(s.replace(a,b))
edit(P/"stage325-native-shard-catalog/NativeShardCatalog.java",'''  family(family);byte[] k=key.getBytes(StandardCharsets.UTF_8);req(k.length>0&&k.length<=4096,"key bytes");''','''  family(family);
  if(NativeRoutingScratch.ENABLED)return NativeRoutingScratch.route(family,key,true);
  byte[] k=key.getBytes(StandardCharsets.UTF_8);req(k.length>0&&k.length<=4096,"key bytes");''')
edit(S/"JournalShardedIndex.java",'''    private static int shardId(String family, String key) throws IOException {
        try {''','''    private static int shardId(String family, String key) throws IOException {
        if(NativeRoutingScratch.ENABLED)return NativeRoutingScratch.route(family,key,false);
        try {''')
