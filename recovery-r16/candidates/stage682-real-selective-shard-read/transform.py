"""Exact Stage680 source overlay; preserve every existing integrity check and admission."""
from pathlib import Path
import subprocess
S=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java')
PATCH=Path('recovery-r16/candidates/stage289-recovery-batching/recovery-batch.patch')
def gitsha(p):
    return subprocess.check_output(['git','hash-object',str(p)],text=True).strip()
assert gitsha(S)=='b8d9e1aceb16f12b8ec95d851310546240ee9ff5'
assert gitsha(PATCH)=='be24e9341829cab442c8b9e7c2bd1867bda73cd8'
subprocess.run(['git','apply','--include='+S.as_posix(),str(PATCH)],check=True)
original=S.read_text()
assert original.count('void putPrivateRecoveryBatch(List<Mutation> rows)')==1
root=Path('stage682-src')
base=root/'baseline'/S.name; base.parent.mkdir(parents=True,exist_ok=True)
base.write_text(original)
text=original
def replace(a,b):
    global text
    assert text.count(a)==1, a
    text=text.replace(a,b)
replace('    private ByteBuffer scratch;', '''    private ByteBuffer scratch;
    private static final boolean SELECTIVE_GET = Boolean.getBoolean("pnxterra.shard.selectiveGet");
    private static final boolean SELECTIVE_TRACE = Boolean.getBoolean("pnxterra.shard.selectiveTrace");
    // All reads retain the original process-wide admission and index lock. One bounded
    // scratch buffer for skipped payloads; every byte is still read and checked.
    private byte[] selectiveDiscardScratch;
    private long selectiveCalls;''')
replace('                byte[] value = readShard(path).get(key);',
        '                byte[] value = (SELECTIVE_GET ? readShard(path, key) : readShard(path)).get(key);')
replace('''    private TreeMap<String, byte[]> readShard(Path path) throws IOException {
        TreeMap<String, byte[]> result = new TreeMap<>();''','''    private TreeMap<String, byte[]> readShard(Path path) throws IOException {
        return readShard(path, null);
    }

    private TreeMap<String, byte[]> readShard(Path path, String onlyKey) throws IOException {
        TreeMap<String, byte[]> result = new TreeMap<>();
        // Used only as a cheap pre-decode selector. Strict UTF-8 decoding and the exact
        // decoded Java String key comparison remain mandatory, including surrogate misses.
        byte[] wantedBytes = onlyKey == null ? null : onlyKey.getBytes(StandardCharsets.UTF_8);
        long avoidedRows = 0, avoidedBytes = 0, materializedRows = 0;''')
replace('''                byte[] keyBytes = new byte[keyLength];
                byte[] value = new byte[valueLength];
                input.readFully(keyBytes);
                input.readFully(value);
                crc.update(keyBytes, 0, keyBytes.length);
                crc.update(value, 0, value.length);
                consumedPayloadBytes += keyLength + (long) valueLength;''','''                byte[] keyBytes = new byte[keyLength];
                input.readFully(keyBytes);
                boolean retain = onlyKey == null || java.util.Arrays.equals(wantedBytes, keyBytes);
                byte[] value = retain ? new byte[valueLength] : null;
                crc.update(keyBytes, 0, keyBytes.length);
                if (retain) {
                    input.readFully(value);
                    crc.update(value, 0, value.length);
                    materializedRows++;
                } else {
                    // Not a skip(): stream the entire payload, including rows after a hit.
                    // No value allocation or TreeMap node for unrelated rows.
                    if (valueLength > 0 && selectiveDiscardScratch == null)
                        selectiveDiscardScratch = new byte[8192];
                    int remaining = valueLength;
                    while (remaining > 0) {
                        int n = Math.min(remaining, selectiveDiscardScratch.length);
                        input.readFully(selectiveDiscardScratch, 0, n);
                        crc.update(selectiveDiscardScratch, 0, n);
                        remaining -= n;
                    }
                    avoidedRows++;
                    avoidedBytes += valueLength;
                }
                consumedPayloadBytes += keyLength + (long) valueLength;''')
replace('''                previous = key;
                result.put(key, value);''','''                previous = key;
                if (retain && (onlyKey == null || onlyKey.equals(key))) result.put(key, value);''')
replace('''        if (Files.size(path) != size) throw new IOException("Journal shard changed while being read");
        return result;''','''        if (Files.size(path) != size) throw new IOException("Journal shard changed while being read");
        if (onlyKey != null && SELECTIVE_TRACE) {
            long n = ++selectiveCalls;
            if (n <= 4 || (n & 4095) == 0)
                System.out.println("P121_STAGE682_SELECTIVE n=" + n + " materializedRows=" + materializedRows
                        + " avoidedRows=" + avoidedRows + " avoidedValueBytes=" + avoidedBytes
                        + " returnedRows=" + result.size() + " checkedBytes=" + size);
        }
        return result;''')
replace('        try { closed = true; scratch = null; }','        try { closed = true; scratch = null; selectiveDiscardScratch = null; }')
candidate=root/'candidate'/S.name; candidate.parent.mkdir(parents=True,exist_ok=True)
candidate.write_text(text)
print('P121_STAGE682_SOURCE_EXACT',gitsha(base),gitsha(candidate))
