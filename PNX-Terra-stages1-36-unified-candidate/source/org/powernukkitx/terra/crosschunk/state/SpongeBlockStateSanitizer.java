package org.powernukkitx.terra.crosschunk.state;

/**
 * Removes Sponge schematic palette block-entity SNBT from a block-state key.
 * Terra's BlockState API and PNX JeBlockState represent block IDs/properties,
 * not block-entity NBT. Keeping the SNBT in the identifier makes valid blocks
 * (chests, suspicious sand/gravel) fail mapping and become AIR.
 */
public final class SpongeBlockStateSanitizer {
    private SpongeBlockStateSanitizer() { }

    public static String stripBlockEntityNbt(String state) {
        return splitBlockEntityNbt(state)[0];
    }

    /** Returns the block-state key and its optional inline SNBT payload without discarding either. */
    public static String[] splitBlockEntityNbt(String state) {
        if (state == null || state.isBlank()) {
            throw new IllegalArgumentException("Sponge block state is required");
        }
        StringBuilder result = new StringBuilder(state.length());
        int depth = 0;
        char quote = 0;
        boolean escaped = false;
        for (int i = 0; i < state.length(); i++) {
            char c = state.charAt(i);
            if (depth > 0) {
                if (quote != 0) {
                    if (escaped) escaped = false;
                    else if (c == '\\') escaped = true;
                    else if (c == quote) quote = 0;
                } else if (c == '\'' || c == '"') {
                    quote = c;
                } else if (c == '{') {
                    depth++;
                } else if (c == '}') {
                    depth--;
                }
                continue;
            }
            if (c == '{') {
                depth = 1;
            } else if (c == '}') {
                throw new IllegalArgumentException("Unexpected closing brace in Sponge block state: " + state);
            } else {
                result.append(c);
            }
        }
        if (depth != 0 || quote != 0) {
            throw new IllegalArgumentException("Unterminated Sponge block-entity payload: " + state);
        }
        String normalized = result.toString().trim();
        int payloadStart = state.indexOf('{');
        if (payloadStart < 0) return new String[]{normalized, null};
        String raw = state.substring(payloadStart).trim();
        if (!raw.endsWith("}")) throw new IllegalArgumentException("Trailing data after Sponge block-entity payload: " + state);
        return new String[]{normalized, raw};
    }
}
