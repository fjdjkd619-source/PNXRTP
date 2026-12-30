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
        int payloadStart = state.indexOf('{');
        if (payloadStart < 0) {
            if (state.indexOf('}') >= 0) {
                throw new IllegalArgumentException("Unexpected closing brace in Sponge block state: " + state);
            }
            return new String[]{state.trim(), null};
        }

        int depth = 0;
        char quote = 0;
        boolean escaped = false;
        int payloadEnd = -1;
        for (int i = payloadStart; i < state.length(); i++) {
            char c = state.charAt(i);
            if (quote != 0) {
                if (escaped) escaped = false;
                else if (c == '\\') escaped = true;
                else if (c == quote) quote = 0;
            } else if (c == '\'' || c == '"') {
                quote = c;
            } else if (c == '{') {
                depth++;
            } else if (c == '}') {
                if (--depth < 0) {
                    throw new IllegalArgumentException("Unexpected closing brace in Sponge block state: " + state);
                }
                if (depth == 0) {
                    payloadEnd = i + 1;
                    break;
                }
            }
        }
        if (payloadEnd < 0 || quote != 0 || escaped) {
            throw new IllegalArgumentException("Unterminated Sponge block-entity payload: " + state);
        }
        String suffix = state.substring(payloadEnd).trim();
        if (suffix.indexOf('{') >= 0 || suffix.indexOf('}') >= 0) {
            throw new IllegalArgumentException("Multiple Sponge block-entity payloads are not supported: " + state);
        }
        String normalized = (state.substring(0, payloadStart) + suffix).trim();
        if (normalized.isEmpty()) {
            throw new IllegalArgumentException("Sponge block state is missing its block identifier: " + state);
        }
        return new String[]{normalized, state.substring(payloadStart, payloadEnd)};
    }
}
