from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java")
s=p.read_text();a="                    publishShard(path,shard);"
# Insert only inside new block-only WAL batch method, after actual first derived shard publication.
start=s.index("    void publishWalBlockOnlyBatch(");end=s.index("    private static final java.util.concurrent.atomic.AtomicLong LIVE_BLOCK_BATCH",start)
t=s[start:end]
if t.count(a)!=1:raise SystemExit("Stage433 exact batch preimage")
t=t.replace(a,a+'''
                    if(Boolean.getBoolean("pnxterra.fixture.haltAfterOneDerivedShard")&&thinPath(path)&&!this.root.relativize(path).getName(0).toString().equals("placements")){
                        Path root=Path.of(".").toRealPath(),marker=root.resolve(".pnxterra-local-protocol-fixture");
                        if(!Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)||!Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n"))
                            throw new IOException("Crash injection requires exact disposable fixture marker");
                        System.out.println("P121_FULL_TAIL_HALT_AFTER_EPHEMERAL_METADATA");System.out.flush();
                        Runtime.getRuntime().halt(23);
                    }''')
p.write_text(s[:start]+t+s[end:])
