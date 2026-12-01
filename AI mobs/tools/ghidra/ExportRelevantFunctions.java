import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.Reference;
import java.io.*;
import java.util.*;
import java.util.regex.Pattern;

public class ExportRelevantFunctions extends GhidraScript {
    private static final Pattern TOPIC = Pattern.compile(
        "villager|trade|recipe|profession|merchant|entity|mob|spawn|population|despawn|" +
        "behavior|behaviour|goal|navigation|pathfind|sensor|schedule|workstation|bed|" +
        "brain|tick|golem|breed|memory|inventory|actor", Pattern.CASE_INSENSITIVE);

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 1) throw new IllegalArgumentException("Output directory argument required");
        File out = new File(args[0]);
        out.mkdirs();
        FunctionManager fm = currentProgram.getFunctionManager();
        Listing listing = currentProgram.getListing();
        Map<String, Function> candidates = new TreeMap<>();
        int functionCount = 0;
        try (PrintWriter all = new PrintWriter(new File(out, "functions.tsv"), "UTF-8");
             PrintWriter refs = new PrintWriter(new File(out, "string-xrefs.tsv"), "UTF-8")) {
            all.println("entry\tname\tbody_bytes\tnamespace");
            FunctionIterator fit = fm.getFunctions(true);
            while (fit.hasNext()) {
                Function f = fit.next();
                functionCount++;
                String ns = f.getParentNamespace().getName(true);
                all.printf("%s\t%s\t%d\t%s%n", f.getEntryPoint(), f.getName(),
                    f.getBody().getNumAddresses(), ns.replace('\t',' '));
            }
            DataIterator dit = listing.getDefinedData(true);
            while (dit.hasNext()) {
                monitor.checkCancelled();
                Data d = dit.next();
                Object value = d.getValue();
                if (value == null) continue;
                String s = value.toString();
                if (s.length() < 4 || !TOPIC.matcher(s).find()) continue;
                Reference[] rr = getReferencesTo(d.getAddress());
                for (Reference r : rr) {
                    Function f = fm.getFunctionContaining(r.getFromAddress());
                    if (f == null) continue;
                    candidates.put(f.getEntryPoint().toString(), f);
                    refs.printf("%s\t%s\t%s\t%s%n", d.getAddress(), s.replace('\t',' ').replace('\n',' '),
                        r.getFromAddress(), f.getName().replace('\t',' '));
                }
            }
        }
        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);
        int dumped = 0;
        try (PrintWriter c = new PrintWriter(new File(out, "relevant-decompilations.c"), "UTF-8")) {
            c.println("// Decompiled candidate functions selected by xrefs to AI, entity, spawn, villager and trade strings.");
            c.println("// Pseudocode is reconstructed; it is not original Microsoft source.");
            for (Function f : candidates.values()) {
                monitor.checkCancelled();
                if (dumped >= 300) break;
                DecompileResults result = decomp.decompileFunction(f, 45, monitor);
                c.printf("\n/* %s | %s | size=%d */\n", f.getEntryPoint(), f.getName(), f.getBody().getNumAddresses());
                if (result != null && result.decompileCompleted() && result.getDecompiledFunction() != null) {
                    c.println(result.getDecompiledFunction().getC());
                } else {
                    c.println("/* decompilation failed or timed out */");
                }
                dumped++;
            }
        } finally {
            decomp.dispose();
        }
        try (PrintWriter meta = new PrintWriter(new File(out, "ghidra-summary.txt"), "UTF-8")) {
            meta.println("Program: " + currentProgram.getName());
            meta.println("Language: " + currentProgram.getLanguageID());
            meta.println("Compiler: " + currentProgram.getCompilerSpec().getCompilerSpecID());
            meta.println("Functions enumerated: " + functionCount);
            meta.println("Functions selected by topic-string xrefs: " + candidates.size());
            meta.println("Functions decompiled: " + dumped);
        }
        println("Ghidra export complete. Functions=" + functionCount +
            ", candidates=" + candidates.size() + ", decompiled=" + dumped);
    }
}