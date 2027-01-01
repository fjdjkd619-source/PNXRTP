"""Generate exact Stage706 native probe with only read-only BE evidence capture."""
from pathlib import Path
import subprocess
p=Path('recovery-r16/candidates/stage706-native-proto-dry-pair/Stage706ProtoBench.java')
assert subprocess.check_output(['git','hash-object',str(p)],text=True).strip()=='c3558c9133e45faa8b7fe7efbdf4092ea6ec189b'
s=p.read_text()
old='        byte[] tiles=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(t.x,t.z,dim),opts);'
new=old+'\n        captureBlockEntities714(t,tiles);'
assert s.count(old)==1;s=s.replace(old,new,1)
anchor='    static boolean water706(String id)'
method='''    /** Read-only evidence from exact checksummed LevelDB value already read by raw(). */
    private void captureBlockEntities714(Target t,byte[] tiles)throws Exception{
        req(phase.equals("fresh")||phase.equals("cold"),"BE evidence phase");
        Path root=Path.of(".").toRealPath();
        req(root.getParent().getFileName().toString().equals("cloud-stage706"),"coastal fixture only");
        req(Files.readString(root.resolve(".stage706-cloud-only")).equals("stage706-cloud-terrain-v1\\n"+root+"\\n"),"exact cloud marker");
        req(tiles==null||tiles.length<=16777216,"BE evidence size cap");
        Path base=root.resolve(".stage714-be"),dir=base.resolve(phase);
        Files.createDirectories(dir);
        req(!Files.isSymbolicLink(base)&&!Files.isSymbolicLink(dir),"BE evidence symlink");
        String stem=t.x+"_"+t.z;
        int n=0;
        if(tiles==null)Files.write(dir.resolve(stem+".absent"),new byte[0],StandardOpenOption.CREATE_NEW);
        else{
            // Preserve exact value first, even if a later decoding check fails.
            Files.write(dir.resolve(stem+".nbt"),tiles,StandardOpenOption.CREATE_NEW);
            var input=new java.io.ByteArrayInputStream(tiles);
            try(var reader=org.cloudburstmc.nbt.NbtUtils.createReaderLE(input)){
                while(input.available()>0){
                    int before=input.available();
                    Object tag=reader.readTag();
                    req(tag instanceof org.cloudburstmc.nbt.NbtMap&&input.available()<before,"native BE compound decode");
                    n++;
                    req(n<=65536,"BE compound count cap");
                }
            }
        }
        System.out.println("P121_STAGE714_BE_KEY phase="+phase+" x="+t.x+" z="+t.z+" len="+(tiles==null?-1:tiles.length)+" sha="+shaRaw(tiles)+" nativeCount="+n);
    }

'''
assert s.count(anchor)==1;s=s.replace(anchor,method+anchor,1)
Path('stage714-src').mkdir(exist_ok=False)
Path('stage714-src/Stage706ProtoBench.java').write_text(s)
print('P121_STAGE714_PROBE only exact raw BLOCK_ENTITIES capture and native reader added; source preimage pinned')
