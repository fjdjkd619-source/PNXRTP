"""Only Stage680 SHA-256 field framing allocation reuse; original raw decoder unchanged."""
from pathlib import Path
import subprocess
S=Path('PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/PnxDurableProjectionReadback.java')
OLD=Path('recovery-r16/candidates/stage687-real-strict-raw-readback/transform.py')
sha=lambda p:subprocess.check_output(['git','hash-object',str(p)],text=True).strip()
assert sha(S)=='262b8c234cf5f4e46809b7d16756ae9df2e7aa06'
assert sha(OLD)=='0f8d150bc7edbbb0bbb252c63a0d245278cffc14'
root=Path('stage689-src')
base=root/'baseline'/S.name;base.parent.mkdir(parents=True,exist_ok=True)
original=S.read_text();base.write_text(original)
text=original
def replace(a,b):
    global text
    assert text.count(a)==1,a
    text=text.replace(a,b)
replace('    private PnxDurableProjectionReadback() {}','''    private PnxDurableProjectionReadback() {}
    private static final boolean HEADER689=Boolean.getBoolean("pnxterra.readback.stage689.headerReuse");
''')
replace('''    public static Proof capture(ChunkPos chunk,int low,int high,NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> winners){''','''    /** Reuse one eight-byte BIG_ENDIAN header per operation, with identical byte order. */
    private static void field689(MessageDigest m,int index,byte[] value,byte[] header){
        if(header==null){field(m,index,value);return;}
        int n=value.length;
        header[0]=(byte)(index>>>24);header[1]=(byte)(index>>>16);header[2]=(byte)(index>>>8);header[3]=(byte)index;
        header[4]=(byte)(n>>>24);header[5]=(byte)(n>>>16);header[6]=(byte)(n>>>8);header[7]=(byte)n;
        m.update(header);m.update(value);
    }
    public static Proof capture(ChunkPos chunk,int low,int high,NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> winners){''')
replace('''        var md=sha();BitSet mask=new BitSet();
        for(var e:sorted.entrySet()){mask.set(e.getKey());field(md,e.getKey(),e.getValue());}''','''        var md=sha();BitSet mask=new BitSet();byte[] header=HEADER689?new byte[8]:null;
        for(var e:sorted.entrySet()){mask.set(e.getKey());field689(md,e.getKey(),e.getValue(),header);}''')
replace('''        var md=sha();int currentY=Integer.MIN_VALUE;ChunkSection section=null;''','''        var md=sha();byte[] header=HEADER689?new byte[8]:null;int currentY=Integer.MIN_VALUE;ChunkSection section=null;''')
replace('''            field(md,i,data);''','''            field689(md,i,data,header);''')
candidate=root/'candidate'/S.name;candidate.parent.mkdir(parents=True,exist_ok=True);candidate.write_text(text)
print('P121_STAGE689_SOURCE_EXACT',sha(base),sha(candidate))
