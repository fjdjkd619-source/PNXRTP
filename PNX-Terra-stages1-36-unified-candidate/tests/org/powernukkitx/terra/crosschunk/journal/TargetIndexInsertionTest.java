package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.util.*;

public final class TargetIndexInsertionTest {
    public static void main(String[] args) throws IOException {
        TreeSet<String> ids = new TreeSet<>();
        Random random = new Random(31337);
        byte[] entry = null;
        for (int i = 0; i < 512; i++) {
            byte[] raw = new byte[32];
            random.nextBytes(raw);
            String key = HexFormat.of().formatHex(raw);
            ids.add(key);
            entry = PlacementJournal.insertTargetId(entry, key);
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            try (DataOutputStream out = new DataOutputStream(bytes)) {
                out.writeInt(ids.size());
                for (String id : ids) out.writeUTF(id);
            }
            if (!Arrays.equals(entry, bytes.toByteArray())) throw new AssertionError(i);
            if (PlacementJournal.insertTargetId(entry, key) != null) throw new AssertionError("duplicate");
        }
        reject(Arrays.copyOf(entry, entry.length - 1), ids.first());
        reject(Arrays.copyOf(entry, entry.length + 1), ids.first());
        byte[] unordered = entry.clone();
        System.arraycopy(entry, 4, unordered, 70, 66);
        reject(unordered, ids.first());
        entry[entry.length - 1] = 'G';
        reject(entry, ids.first());
        System.out.println("TargetIndexInsertionTest PASS");
    }

    private static void reject(byte[] bytes, String key) {
        try {
            PlacementJournal.insertTargetId(bytes, key);
            throw new AssertionError("bad entry accepted");
        } catch (IOException expected) {
            // Expected even for corruption after a duplicate.
        }
    }
}
