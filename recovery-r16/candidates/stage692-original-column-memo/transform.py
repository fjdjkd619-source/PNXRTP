"""Exact Stage680 source only: constrain memo wrapper to pure generation inputs."""
from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]);raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="16837cdb4d292dc4a61d56fb76f7ec62851a55797072f263204b47c3cd7c7baa","wrong Stage680 source preimage"
s=raw.decode()
def once(a,b):
    global s
    assert s.count(a)==1,("unexpected exact preimage",a[:120],s.count(a))
    s=s.replace(a,b)
a='    private final BiomeProvider biomeProvider;\n'
once(a,a+'    private final BiomeProvider generationBiomeProvider;\n')
a='        this.sparseReach = adaptiveReach==null?null:org.powernukkitx.terra.crosschunk.bounds.P121SparseReach.create(configPack);'
once(a,a+'''
        this.generationBiomeProvider=OriginalColumnMemo.wrap(this.biomeProvider,this.chunkGenerator,this.configPack,
                productionImmutableBase&&sparseReach!=null);''')
a='''            if ((boolean) options.getOrDefault("structures", true)) {
                getJournalRuntime(context.getLevel());
            }'''
once(a,'''            if ((boolean) options.getOrDefault("structures", true)) {
                getJournalRuntime(context.getLevel());
                if(generationBiomeProvider instanceof OriginalColumnMemo memo)
                    memo.bind(context.getLevel(),journalRuntime,configPack);
            }''')
a='chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,biomeProvider,'
assert s.count(a)==2; s=s.replace(a,'chunkGenerator.generateChunkData(new PNXProtoChunk(chunk),worldProperties,generationBiomeProvider,')
a='                biomeProvider.getColumn(chunkX*16+x,chunkZ*16+z,level.getSeed(),minHeight,maxHeight+1)'
once(a,a.replace('biomeProvider','generationBiomeProvider'))
# Do not change the original external getBiomeProvider/native biome query/climate/actor/ACK logic.
p.write_bytes(s.encode())
print("P121_STAGE692_SOURCE_EXACT",hashlib.sha256(raw).hexdigest(),hashlib.sha256(s.encode()).hexdigest())
