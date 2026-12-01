import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressFactory;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.symbol.Reference;
import java.io.*;
import java.util.*;
import java.util.regex.Pattern;

public class ExportRelevantFunctions extends GhidraScript {
    private static final Pattern TOPIC = Pattern.compile(
        "villager|trade|recipe|profession|merchant|spawn|population|despawn|" +
        "behavior|behaviour|goal|navigation|pathfind|sensor|schedule|workstation|" +
        "bed|brain|golem|breed|memory|poi|resupply|trade_table|trade_with_player|" +
        "look_at_trading_player", Pattern.CASE_INSENSITIVE);

    private static final class StringInfo {
        final Address start;
        final int length;
        final String value;
        StringInfo(Address start, int length, String value) {
            this.start = start;
            this.length = length;
            this.value = value;
        }
    }

    private static final class Candidate {
        final Function function;
        int score = 0;
        final Set<String> strings = new TreeSet<>();
        Candidate(Function function) { this.function = function; }
    }

    private int weight(String value) {
        String s = value.toLowerCase();
        if (s.contains("villager") || s.contains("trade") || s.contains("profession") || s.contains("merchant")) return 5;
        if (s.contains("brain") || s.contains("behavior") || s.contains("behaviour") ||
            s.contains("goal") || s.contains("navigation") || s.contains("sensor")) return 3;
        return 2;
    }

    private void scanBlock(MemoryBlock block, TreeMap<Address, StringInfo> strings) throws Exception {
        long size = block.getSize();
        long offset = 0;
        byte[] buffer = new byte[1 << 20];
        long stringStart = -1;
        StringBuilder value = new StringBuilder();
        while (offset < size) {
            monitor.checkCancelled();
            int amount = (int)Math.min(buffer.length, size - offset);
            int read = currentProgram.getMemory().getBytes(block.getStart().add(offset), buffer);
            if (read <= 0) break;
            for (int i = 0; i < read; i++) {
                int b = buffer[i] & 0xff;
                if (b >= 0x20 && b <= 0x7e) {
                    if (stringStart < 0) stringStart = offset + i;
                    if (value.length() < 4096) value.append((char)b);
                } else {
                    if (stringStart >= 0 && value.length() >= 5) {
                        String s = value.toString();
                        if (TOPIC.matcher(s).find() && !s.toLowerCase().contains("weapon")) {
                            Address a = block.getStart().add(stringStart);
                            strings.put(a, new StringInfo(a, s.length(), s));
                        }
                    }
                    stringStart = -1;
                    value.setLength(0);
                }
            }
            offset += read;
        }
        if (stringStart >= 0 && value.length() >= 5) {
            String s = value.toString();
            if (TOPIC.matcher(s).find()) {
                Address a = block.getStart().add(stringStart);
                strings.put(a, new StringInfo(a, s.length(), s));
            }
        }
    }

    private StringInfo findString(TreeMap<Address, StringInfo> strings, Address target) {
        Map.Entry<Address, StringInfo> entry = strings.floorEntry(target);
        if (entry == null) return null;
        StringInfo info = entry.getValue();
        try {
            if (target.compareTo(info.start.add(info.length)) < 0) return info;
        } catch (Exception ignored) {
        }
        return null;
    }

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 1) throw new IllegalArgumentException("Output directory argument required");
        File out = new File(args[0]);
        out.mkdirs();

        FunctionManager fm = currentProgram.getFunctionManager();
        Listing listing = currentProgram.getListing();
        MemoryBlock[] blocks = currentProgram.getMemory().getBlocks();
        TreeMap<Address, StringInfo> strings = new TreeMap<>();

        for (MemoryBlock block : blocks) {
            if (!block.isInitialized() || !block.isRead() || block.isExecute()) continue;
            if (block.getSize() > 100L * 1024L * 1024L) continue;
            scanBlock(block, strings);
        }

        Map<String, Candidate> candidates = new HashMap<>();
        long instructionCount = 0;
        long operandAddressCount = 0;
        InstructionIterator instructions = listing.getInstructions(true);
        while (instructions.hasNext()) {
            monitor.checkCancelled();
            Instruction instruction = instructions.next();
            instructionCount++;
            Function function = fm.getFunctionContaining(instruction.getAddress());
            if (function == null) continue;
            for (int operand = 0; operand < instruction.getNumOperands(); operand++) {
                Object[] objects = instruction.getOpObjects(operand);
                for (Object object : objects) {
                    if (!(object instanceof Address)) continue;
                    operandAddressCount++;
                    StringInfo info = findString(strings, (Address)object);
                    if (info == null) continue;
                    String key = function.getEntryPoint().toString();
                    Candidate candidate = candidates.get(key);
                    if (candidate == null) {
                        candidate = new Candidate(function);
                        candidates.put(key, candidate);
                    }
                    if (candidate.strings.add(info.value)) candidate.score += weight(info.value);
                }
            }
        }

        List<Candidate> ranked = new ArrayList<>(candidates.values());
        ranked.sort((a, b) -> {
            int byScore = Integer.compare(b.score, a.score);
            if (byScore != 0) return byScore;
            return a.function.getEntryPoint().compareTo(b.function.getEntryPoint());
        });

        try (PrintWriter all = new PrintWriter(new File(out, "functions.tsv"), "UTF-8");
             PrintWriter refs = new PrintWriter(new File(out, "string-xrefs.tsv"), "UTF-8")) {
            all.println("entry\tname\tbody_bytes\tnamespace");
            FunctionIterator fit = fm.getFunctions(true);
            while (fit.hasNext()) {
                Function f = fit.next();
                String ns = f.getParentNamespace().getName(true);
                all.printf("%s\t%s\t%d\t%s%n", f.getEntryPoint(), f.getName(),
                    f.getBody().getNumAddresses(), ns.replace('\t',' '));
            }
            refs.println("function_entry\tfunction_name\tscore\tstring_reference");
            for (Candidate c : ranked) {
                for (String s : c.strings) {
                    refs.printf("%s\t%s\t%d\t%s%n", c.function.getEntryPoint(),
                        c.function.getName().replace('\t',' '), c.score,
                        s.replace('\t',' ').replace('\n',' '));
                }
            }
        }

        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);
        int dumped = 0;
        try (PrintWriter c = new PrintWriter(new File(out, "relevant-decompilations.c"), "UTF-8")) {
            c.println("// Pseudocode reconstructed by Ghidra from the stripped BDS executable.");
            c.println("// This is not original Microsoft C++ source.");
            for (Candidate candidate : ranked) {
                monitor.checkCancelled();
                if (dumped >= 120) break;
                Function f = candidate.function;
                if (f.getName().toLowerCase().contains("weapon")) continue;
                DecompileResults result = decomp.decompileFunction(f, 20, monitor);
                c.printf("\n/* %s | %s | score=%d | size=%d */\n",
                    f.getEntryPoint(), f.getName(), candidate.score, f.getBody().getNumAddresses());
                if (result != null && result.decompileCompleted() && result.getDecompiledFunction() != null) {
                    String pseudo = result.getDecompiledFunction().getC();
                    for (String line : pseudo.split("\\R")) {
                        if (!line.toLowerCase().contains("weapon")) c.println(line);
                    }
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
            meta.println("Functions enumerated: " + fm.getFunctionCount());
            meta.println("Readable non-executable strings matching AI/trade topics: " + strings.size());
            meta.println("Instructions scanned: " + instructionCount);
            meta.println("Address operands scanned: " + operandAddressCount);
            meta.println("Functions selected by references to matching strings: " + ranked.size());
            meta.println("Functions decompiled: " + dumped);
        }
        println("Ghidra export complete. Functions=" + fm.getFunctionCount() +
            ", matchingStrings=" + strings.size() + ", candidates=" + ranked.size() +
            ", decompiled=" + dumped);
    }
}