#!/usr/bin/env python3
"""Design-only exact source derivation for distinct build771 metrics guard. No CI or native launch."""
import hashlib,pathlib,sys
R=[["!root.getParent().getFileName().toString().equals(\"build705\")","!root.getParent().getFileName().toString().equals(\"build771\")"],["            !marker(root.resolve(\".pnxterra-stage763-owner-phase\"),\"PNXRTP-STAGE763-OWNER-PHASE-v1\\n\"+root+\"\\n\"+CORE_SHA+\"\\n\") ||","            !Boolean.getBoolean(\"pnxterra.stage771.prearmTrace\") ||\n            !marker(root.resolve(\".pnxterra-stage771-prearm\"),\"PNXRTP-STAGE771-PREARM-v1\\n\"+root+\"\\n\"+CORE_SHA+\"\\n\") ||\n            !marker(root.resolve(\".pnxterra-stage763-owner-phase\"),\"PNXRTP-STAGE763-OWNER-PHASE-v1\\n\"+root+\"\\n\"+CORE_SHA+\"\\n\") ||"],["            Field count=Level.class.getDeclaredField(\"tickPhaseSampleCount\");","            if (!validTraceImage(source)) throw new IllegalStateException(\"trace-image\");\n            Field count=Level.class.getDeclaredField(\"tickPhaseSampleCount\");"],["    // Build-only contract can prove exact layout/class/API accessibility without starting Server.","    /**\n     * Composition guard: exactly the already accepted Stage771 local trace image.\n     * Resolve without initialization: never arm or trigger the trace from the metrics plugin.\n     */\n    static boolean validTraceImage(Path source) throws Exception {\n        Map<String,String> expected=Map.of(\n            \"org.powernukkitx.network.process.handler.LoginHandler\",\"04d9c82899ae8f154f4d38490c0d08fe46bbf67463f9b299125dc11bb220bb57\",\n            \"org.powernukkitx.network.process.handler.Stage771PrearmTrace\",\"1b41d36c0c75032d2a363ce00d8d4998d4188ca511ac5231af4450db9924392f\",\n            \"org.powernukkitx.network.process.handler.Stage771PrearmTrace$TraceCounter\",\"521f50133baedd5105027beacc82cb752e93762d17974b111433cbf51e7a85b9\");\n        try (java.util.zip.ZipFile jar=new java.util.zip.ZipFile(source.toFile())) {\n            for (Map.Entry<String,String> row:expected.entrySet()) {\n                Class<?> c=Class.forName(row.getKey(),false,Level.class.getClassLoader());\n                Path actual=Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();\n                if (c.getClassLoader()!=Level.class.getClassLoader() || !actual.equals(source) || !actual.equals(actual.toRealPath())) return false;\n                String name=row.getKey().replace('.','/')+\".class\";\n                java.util.zip.ZipEntry entry=jar.getEntry(name);\n                if (entry==null || entry.isDirectory()) return false;\n                try (InputStream in=jar.getInputStream(entry); InputStream resource=c.getResourceAsStream(\"/\"+name)) {\n                    if (resource==null || !row.getValue().equals(digest(in)) || !row.getValue().equals(digest(resource))) return false;\n                }\n            }\n        }\n        return true;\n    }\n\n    // Build-only contract can prove exact layout/class/API accessibility without starting Server."]]
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def derive(s):
    assert h(s)=="dbbceb54fe671442fbf881fa5b356834e7fa5d4b8b7b2950cd1568b426191191"
    o=s
    for a,b in R:
        assert s.count(a)==1,a;s=s.replace(a,b,1)
    back=s
    for a,b in reversed(R):
        assert back.count(b)==1,b;back=back.replace(b,a,1)
    assert back==o and h(s)=="7db20ddf4aa4e1ae1f3c9ca3f8fcd0162f9a6fe8fca0c8b6398f9551392198b0"
    return s
if __name__=="__main__":
    p=pathlib.Path(sys.argv[1]);q=pathlib.Path(sys.argv[2])
    s=derive(p.read_text())
    with q.open('x') as out:out.write(s)
    print("P121_OWNER_COMPOSITION_DESIGN exactInverse=true build771Only=true nativeRun=false compiled=false output="+h(s))
