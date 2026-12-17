package org.powernukkitx.terra.crosschunk.state;

import org.powernukkitx.nbt.tag.*;

/** Parses the SNBT subset used by Sponge block-entity payloads into native PNX tags. */
public final class SpongeSnbtParser {
    private static final int MAX_INPUT_LENGTH = 1_048_576;

    private SpongeSnbtParser() { }

    public static CompoundTag parseCompound(String input) {
        Parser parser = new Parser(input);
        Tag tag = parser.readValue();
        parser.skipWhitespace();
        if (!(tag instanceof CompoundTag compound) || !parser.atEnd()) {
            throw new IllegalArgumentException("Sponge block-entity payload must be one complete SNBT compound");
        }
        return compound;
    }

    private static final class Parser {
        private final String input;
        private int index;

        private Parser(String input) {
            if (input == null || input.isBlank()) throw new IllegalArgumentException("SNBT payload is empty");
            if (input.length() > MAX_INPUT_LENGTH) throw new IllegalArgumentException("SNBT payload is too large");
            this.input = input;
        }

        private Tag readValue() {
            skipWhitespace();
            if (atEnd()) throw error("Expected SNBT value");
            return switch (input.charAt(index)) {
                case '{' -> readCompound();
                case '[' -> readListOrArray();
                case '\'', '"' -> new StringTag(readQuoted());
                default -> readScalar(readToken());
            };
        }

        private CompoundTag readCompound() {
            expect('{');
            CompoundTag compound = new CompoundTag();
            skipWhitespace();
            while (!take('}')) {
                String key = readKey();
                skipWhitespace(); expect(':');
                compound.put(key, readValue());
                skipWhitespace();
                if (take('}')) break;
                expect(','); skipWhitespace();
            }
            return compound;
        }

        private Tag readListOrArray() {
            expect('['); skipWhitespace();
            if (index + 1 < input.length() && "BILbili".indexOf(input.charAt(index)) >= 0
                    && input.charAt(index + 1) == ';') {
                char type = Character.toUpperCase(input.charAt(index)); index += 2;
                return readArray(type);
            }
            ListTag<Tag> list = new ListTag<>();
            if (take(']')) return list;
            while (true) {
                Tag value = readValue();
                if (list.size() != 0 && list.type != value.getId()) throw error("SNBT list values must have one tag type");
                list.add(value);
                skipWhitespace();
                if (take(']')) return list;
                expect(',');
            }
        }

        private Tag readArray(char type) {
            java.util.List<String> values = new java.util.ArrayList<>();
            skipWhitespace();
            if (!take(']')) {
                do { values.add(readToken()); skipWhitespace(); } while (take(','));
                expect(']');
            }
            try {
                return switch (type) {
                    case 'B' -> { byte[] array = new byte[values.size()]; for (int i=0;i<array.length;i++) array[i]=Byte.parseByte(stripSuffix(values.get(i), "b")); yield new ByteArrayTag(array); }
                    case 'I' -> { int[] array = new int[values.size()]; for (int i=0;i<array.length;i++) array[i]=Integer.parseInt(values.get(i)); yield new IntArrayTag(array); }
                    case 'L' -> { long[] array = new long[values.size()]; for (int i=0;i<array.length;i++) array[i]=Long.parseLong(stripSuffix(values.get(i), "l")); yield new LongArrayTag(array); }
                    default -> throw error("Unsupported SNBT array type");
                };
            } catch (NumberFormatException exception) { throw error("Invalid SNBT array value"); }
        }

        private Tag readScalar(String token) {
            String lower = token.toLowerCase(java.util.Locale.ROOT);
            try {
                if (lower.endsWith("b")) return new ByteTag(Byte.parseByte(token.substring(0, token.length()-1)));
                if (lower.endsWith("s")) return new ShortTag(Short.parseShort(token.substring(0, token.length()-1)));
                if (lower.endsWith("l")) return new LongTag(Long.parseLong(token.substring(0, token.length()-1)));
                if (lower.endsWith("f")) return new FloatTag(Float.parseFloat(token.substring(0, token.length()-1)));
                if (lower.endsWith("d")) return new DoubleTag(Double.parseDouble(token.substring(0, token.length()-1)));
                if (lower.equals("true")) return new ByteTag((byte) 1);
                if (lower.equals("false")) return new ByteTag((byte) 0);
                if (token.matches("[-+]?[0-9]+")) return new IntTag(Integer.parseInt(token));
                if (token.matches("[-+]?(?:(?:[0-9]+\\.[0-9]*|[0-9]*\\.[0-9]+)(?:[eE][-+]?[0-9]+)?|[0-9]+[eE][-+]?[0-9]+)")) {
                    return new DoubleTag(Double.parseDouble(token));
                }
                return new StringTag(token);
            } catch (NumberFormatException exception) { throw error("Invalid SNBT scalar " + token); }
        }

        private String readKey() {
            skipWhitespace();
            if (!atEnd() && (input.charAt(index) == '\'' || input.charAt(index) == '"')) return readQuoted();
            int start = index;
            while (!atEnd() && ":,{}[] \t\r\n".indexOf(input.charAt(index)) < 0) index++;
            if (start == index) throw error("Expected compound key");
            return input.substring(start, index);
        }

        private String readToken() {
            skipWhitespace(); int start = index;
            while (!atEnd() && ",]} \t\r\n".indexOf(input.charAt(index)) < 0) index++;
            if (start == index) throw error("Expected scalar token");
            return input.substring(start, index);
        }

        private String readQuoted() {
            char quote = input.charAt(index++); StringBuilder result = new StringBuilder(); boolean escaped = false;
            while (!atEnd()) {
                char c = input.charAt(index++);
                if (escaped) {
                    if (c != quote && c != '\\') result.append('\\');
                    result.append(c);
                    escaped = false;
                }
                else if (c == '\\') escaped = true;
                else if (c == quote) return result.toString();
                else result.append(c);
            }
            throw error(escaped ? "Unterminated escape in quoted SNBT string" : "Unterminated quoted SNBT string");
        }

        private String stripSuffix(String value, String suffix) {
            return value.toLowerCase(java.util.Locale.ROOT).endsWith(suffix)
                    ? value.substring(0, value.length() - suffix.length()) : value;
        }
        private void skipWhitespace() { while (!atEnd() && Character.isWhitespace(input.charAt(index))) index++; }
        private boolean take(char expected) { if (!atEnd() && input.charAt(index) == expected) { index++; return true; } return false; }
        private void expect(char expected) { if (!take(expected)) throw error("Expected '" + expected + "'"); }
        private boolean atEnd() { return index >= input.length(); }
        private IllegalArgumentException error(String message) { return new IllegalArgumentException(message + " at SNBT offset " + index); }
    }
}
