package com.dfsek.terra.addons.terrascript.script;

import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import com.dfsek.terra.addons.terrascript.parser.lang.ImplementationArguments;
import com.dfsek.terra.addons.terrascript.parser.lang.Returnable;
import com.dfsek.terra.addons.terrascript.parser.lang.Scope;
import com.dfsek.terra.addons.terrascript.parser.lang.constants.NumericConstant;
import com.dfsek.terra.addons.terrascript.parser.lang.functions.Function;
import com.dfsek.terra.addons.terrascript.parser.lang.functions.FunctionBuilder;
import com.dfsek.terra.addons.terrascript.tokenizer.Position;

/**
 * Compact only the exact machine-authored R16 preflight guard syntax.
 * The pack on disk and its bounds remain untouched; reads, writes, actor
 * literals, statement order and final material/allowed variable values are
 * identical. Unknown syntax is left to the original parser.
 */
final class AuthorGuardCompactor {
    static final String FUNCTION = "pnxR16PrivateGuardMaterialIn";
    private static final String HEADER =
        "// R16 initial test alias, not production admission.\n"
        + "// Full exact preflight: all checks precede any physical or actor write.\n"
        + "str material=\"minecraft:air\";bool allowed=false;\n";
    private static final String LOOP = "for\\(num [xyz]=-?\\d{1,6};[xyz]<=-?\\d{1,6};[xyz]=[xyz]\\+1\\)\\{";
    private static final String COORD = "(?:[xyz]|-?\\d{1,6})";
    private static final String XYZ = COORD + "," + COORD + "," + COORD;
    private static final Pattern MULTI = Pattern.compile("^((?:" + LOOP + "){0,3}material=getBlock\\(" + XYZ
        + "\\);)allowed=false;(.+)if\\(!allowed\\)fail;(\\}{0,3})$");
    private static final Pattern SINGLE = Pattern.compile("^(?:" + LOOP + "){0,3}if\\(getBlock\\(" + XYZ
        + "\\)!=\"minecraft:[a-z0-9_]+\"\\)fail;\\}{0,3}$");
    private static final Pattern COMPARISON = Pattern.compile("if\\(material==\"(minecraft:[a-z0-9_]+)\"\\)allowed=true;");
    private static final Pattern ID = Pattern.compile("fantasy_r16_author_[a-z0-9_]+");
    private static final int MAX_GROUPS = 32, MAX_ALLOWED = 64, MAX_LINE = 16384;

    record Result(String source, List<Set<String>> groups, int replaced, int preflightEnd) {
        FunctionBuilder<Function<Boolean>> builder() {
            if (groups.isEmpty()) throw new IllegalStateException("No compact guard groups");
            return new MembershipBuilder(groups);
        }
    }

    private AuthorGuardCompactor() {}

    static Result compact(String id, String source) {
        if (!ID.matcher(id).matches() || !source.startsWith(HEADER) || source.contains(FUNCTION)) {
            return new Result(source, List.of(), 0, 0);
        }
        var groups = new LinkedHashMap<Set<String>, Integer>();
        var out = new StringBuilder(Math.min(source.length(), 1 << 20));
        out.append(HEADER);
        int start = HEADER.length(), replaced = 0;
        // Only the contiguous generated preflight prefix is recognized.
        // On the first unknown line stop and append the exact untouched suffix.
        while (start < source.length()) {
            int end = source.indexOf('\n', start);
            if (end < 0 || end - start > MAX_LINE) break;
            String line = source.substring(start, end);
            Matcher multi = MULTI.matcher(line);
            if (multi.matches()) {
                Set<String> values = parseGroup(multi.group(2));
                if (values.size() < 2) break;
                Integer group = groups.get(values);
                if (group == null) {
                    if (groups.size() == MAX_GROUPS) break;
                    group = groups.size();
                    groups.put(values, group);
                }
                out.append(multi.group(1)).append("allowed=false;allowed=").append(FUNCTION)
                    .append("(material,").append(group).append(");if(!allowed)fail;")
                    .append(multi.group(3)).append('\n');
                replaced++;
            } else if (SINGLE.matcher(line).matches()) {
                out.append(line).append('\n');
            } else break;
            start = end + 1;
        }
        if (start == HEADER.length()) return new Result(source, List.of(), 0, 0);
        int preflightEnd=out.length();
        out.append(source, start, source.length());
        return new Result(out.toString(), List.copyOf(groups.keySet()), replaced, preflightEnd);
    }

    private static Set<String> parseGroup(String chain) {
        var values = new LinkedHashSet<String>();
        Matcher m = COMPARISON.matcher(chain);
        int at = 0, count = 0;
        while (at < chain.length()) {
            m.region(at, chain.length());
            if (!m.lookingAt() || ++count > MAX_ALLOWED) return Set.of();
            values.add(m.group(1));
            at = m.end();
        }
        return count == values.size() ? Set.copyOf(values) : Set.of();
    }

    private static final class MembershipBuilder implements FunctionBuilder<Function<Boolean>> {
        private final List<Set<String>> groups;
        MembershipBuilder(List<Set<String>> groups) { this.groups = groups; }

        @Override public int argNumber() { return 2; }
        @Override public Returnable.ReturnType getArgument(int position) {
            return switch (position) {
                case 0 -> Returnable.ReturnType.STRING;
                case 1 -> Returnable.ReturnType.NUMBER;
                default -> null;
            };
        }

        @Override @SuppressWarnings("unchecked")
        public Function<Boolean> build(List<Returnable<?>> args, Position position) {
            if (args.size() != 2 || !(args.get(1) instanceof NumericConstant literal)) {
                throw new IllegalArgumentException("Compact guard requires exact compiled index");
            }
            double number = literal.getConstant().doubleValue();
            int index = (int) number;
            if (number != index || index < 0 || index >= groups.size()) {
                throw new IllegalArgumentException("Invalid compact guard index");
            }
            Returnable<String> value = (Returnable<String>) args.get(0);
            Set<String> allowed = groups.get(index);
            return new Function<>() {
                @Override public ReturnType returnType() { return ReturnType.BOOLEAN; }
                @Override public Boolean apply(ImplementationArguments arguments, Scope scope) {
                    String material = value.apply(arguments, scope);
                    return allowed.contains(java.util.Objects.requireNonNull(material));
                }
                @Override public Position getPosition() { return position; }
            };
        }
    }
}
