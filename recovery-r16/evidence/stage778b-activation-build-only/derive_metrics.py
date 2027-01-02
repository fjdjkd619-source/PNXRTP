#!/usr/bin/env python3
"""Exact Stage775b source -> Stage778B metrics activation helper derivation. No native run."""
import hashlib,json,pathlib,sys
D=pathlib.Path
H=lambda s:hashlib.sha256(s.encode()).hexdigest()
original=D(sys.argv[1]).read_text();pins=json.loads(D(sys.argv[2]).read_text())
assert H(original)=='7db20ddf4aa4e1ae1f3c9ca3f8fcd0162f9a6fe8fca0c8b6398f9551392198b0'
assert set(pins)=={'org/powernukkitx/level/Level.class','org/powernukkitx/scheduler/ServerScheduler.class','stage778/HeartbeatProbe.class','stage778/HeartbeatProbe$Session.class'}
assert pins['org/powernukkitx/level/Level.class']=='8915761fef1c31a258bbce183c76ea7ed55d2844d7bf5bc68d93034702802482'
assert pins['org/powernukkitx/scheduler/ServerScheduler.class']=='30a515c3088665e653705344f80096de55d06e47a08767833081079448a16376'
assert all(len(v)==64 and all(c in '0123456789abcdef' for c in v) for v in pins.values())
pairs=',\n            '.join('"'+n.replace('/','.').removesuffix('.class')+'","'+h+'"' for n,h in sorted(pins.items()))
R=[
('import org.powernukkitx.level.Level;', 'import org.powernukkitx.level.Level;\nimport stage778.HeartbeatProbe;'),
('static final String LEVEL_SHA = "1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01";',
 'static final String LEVEL_SHA = "'+pins['org/powernukkitx/level/Level.class']+'";\n    static final String HEARTBEAT_FLAG="pnx.stage778.heartbeatProbe";'),
('    private boolean done;', '    private boolean done,heartbeatArmed;\n    private int heartbeatRows;'),
('            if (!validTraceImage(source)) throw new IllegalStateException("trace-image");',
 '            if (!validTraceImage(source)) throw new IllegalStateException("trace-image");\n            if (!validHeartbeatImage(source)) throw new IllegalStateException("heartbeat-image");'),
('            System.out.println("P121_STAGE763_PROFILE_READY nativeLevelSHA="+LEVEL_SHA+" noCoreOverlay=true");',
 '            if (Boolean.getBoolean(HEARTBEAT_FLAG) && !HeartbeatProbe.prepare()) throw new IllegalStateException("heartbeat-prepare");\n            System.out.println("P121_STAGE763_PROFILE_READY nativeLevelSHA="+LEVEL_SHA+" noCoreOverlay=false");'),
('    // Build-only contract can prove exact layout/class/API accessibility without starting Server.',
 '''    static boolean validHeartbeatImage(Path source) throws Exception {
        Map<String,String> expected=Map.of(
            '''+pairs+''');
        try (java.util.zip.ZipFile jar=new java.util.zip.ZipFile(source.toFile())) {
            for(Map.Entry<String,String> row:expected.entrySet()){
                Class<?> c=Class.forName(row.getKey(),false,Level.class.getClassLoader());
                Path actual=Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();
                if(c.getClassLoader()!=Level.class.getClassLoader()||!actual.equals(source)||!actual.equals(actual.toRealPath()))return false;
                String name=row.getKey().replace('.','/')+".class";
                java.util.zip.ZipEntry entry=jar.getEntry(name);
                if(entry==null||entry.isDirectory())return false;
                try(InputStream in=jar.getInputStream(entry);InputStream resource=c.getResourceAsStream("/"+name)){
                    if(resource==null||!row.getValue().equals(digest(in))||!row.getValue().equals(digest(resource)))return false;
                }
            }
        }
        return true;
    }

    private boolean observeHeartbeat(){
        if(!heartbeatArmed)return true;
        long[][] rows=HeartbeatProbe.snapshot();
        if(rows.length<heartbeatRows||rows.length>32)return false;
        while(heartbeatRows<rows.length){
            long[] r=rows[heartbeatRows];
            if(r.length!=10||r[9]!=heartbeatRows*32L||r[1]<0||r[3]<0||r[5]<0||r[3]>r[1]||r[5]>r[1]-r[3]||
               r[7]<0||r[8]!=1||(r[2]<0?(r[4]!=-1||r[6]!=-1):(r[4]<0||r[6]<0||r[4]>r[2]||r[6]>r[2]-r[4])))return false;
            System.out.println("P121_STAGE778_HEARTBEAT_SAMPLE n="+(++heartbeatRows)+" tick="+r[0]+" ordinal="+r[9]+
                " wallNs="+r[1]+" cpuNs="+r[2]+" syncWallNs="+r[3]+" syncCpuNs="+r[4]+" collectWallNs="+r[5]+
                " collectCpuNs="+r[6]+" syncCalls="+r[7]+" collectCalls="+r[8]);
        }
        return true;
    }

    // Build-only contract can prove exact layout/class/API accessibility without starting Server.'''),
('            if (armed==null) { arm(level,tick,at,nanos);return; }',
 '''            if (armed==null) {
                arm(level,tick,at,nanos);
                if(armed!=null && Boolean.getBoolean(HEARTBEAT_FLAG)){
                    if(!HeartbeatProbe.armVerified(server)){refuse("heartbeat-arm");return;}
                    heartbeatArmed=true;
                    System.out.println("P121_STAGE778_HEARTBEAT_ARM ordinalStart=0 stride=32 expected=32 owner=shared-primary");
                }
                return;
            }'''),
('            startAtMs=at;startNanos=nanos;startServerTick=tick;\n            if (windows>=MAX_WINDOWS) close();',
 '            if(!observeHeartbeat()){refuse("heartbeat-row-drift");return;}\n            startAtMs=at;startNanos=nanos;startServerTick=tick;\n            if (windows>=MAX_WINDOWS) close();'),
('    void close() {\n        Level level=armed==null?null:armed.get();',
 '''    void close() {
        if(heartbeatArmed){
            HeartbeatProbe.stop();
            boolean rowsValid=observeHeartbeat();
            System.out.println("P121_STAGE778_HEARTBEAT_COVERAGE rows="+heartbeatRows+" expected=32 valid="+(rowsValid&&heartbeatRows==32));
            heartbeatArmed=false;
        }
        Level level=armed==null?null:armed.get();''')
]
s=original
for a,b in R:
    assert s.count(a)==1,a;s=s.replace(a,b,1)
inverse=s
for a,b in reversed(R):
    assert inverse.count(b)==1,b;inverse=inverse.replace(b,a,1)
assert inverse==original
with D(sys.argv[3]).open('x') as out:out.write(s)
print('P121_STAGE778B_SOURCE_DERIVATION exactInverse=true stage775b='+H(original)+' output='+H(s)+' nativeRun=false')
