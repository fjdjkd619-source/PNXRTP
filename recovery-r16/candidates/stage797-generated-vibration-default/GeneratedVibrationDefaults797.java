package org.powernukkitx.terra.crosschunk.journal.pnx;

import org.powernukkitx.blockentity.BlockEntityID;
import org.powernukkitx.level.vibration.VibrationListenerStorage;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent;

import java.io.IOException;

/**
 * Supplies the native fresh listener data to GENERATED DEFAULT placement capture only.
 * Authored/staged NBT, decoding, replay and native factories never call this helper.
 */
public final class GeneratedVibrationDefaults797 {
    private GeneratedVibrationDefaults797() { }

    public static BlockEntityIntent toIntent(int x, int y, int z, String type, CompoundTag source) throws IOException {
        if (BlockEntityID.SCULK_SENSOR.equals(type) || BlockEntityID.CALIBRATED_SCULK_SENSOR.equals(type)
                || BlockEntityID.SCULK_SHRIEKER.equals(type)) {
            if (source == null || !source.getTags().isEmpty()) {
                throw new IOException("Fresh generated vibration listener requires empty source data");
            }
            return PnxBlockEntityNbtCodec.toIntent(x, y, z, type, VibrationListenerStorage.createInitialData());
        }
        return PnxBlockEntityNbtCodec.toIntent(x, y, z, type, source);
    }
}
