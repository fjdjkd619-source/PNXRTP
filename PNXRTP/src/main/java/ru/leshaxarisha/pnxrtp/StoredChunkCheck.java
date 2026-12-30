package ru.leshaxarisha.pnxrtp;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.iq80.leveldb.DB;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.level.DimensionData;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.migration.leveldb.LevelDBMigrationVersionStore;
import org.powernukkitx.nbt.tag.CompoundTag;

final class StoredChunkCheck {
    enum Result { MISSING, INCOMPLETE, PERSISTED_DONE, HOLD, INVALID }
    static Result inspect(DB db, ReadOptions opts, DimensionData dim, PrefetchPlanner.Coord c) throws IOException {
        byte[] version = db.get(LevelDBKeyUtil.VERSION.getKey(c.x(),c.z(),dim),opts);
        byte[] finalized = db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(c.x(),c.z(),dim),opts);
        byte[] extra = db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.x(),c.z(),dim),opts);
        return classify(version, finalized, extra);
    }
    static Result classify(byte[] version, byte[] finalized, byte[] extra) throws IOException {
        if (version == null && finalized == null && extra == null) return Result.MISSING;
        if (version == null || version.length != 1 || version[0] != (byte)IChunk.VERSION || finalized == null || finalized.length != 4
                || extra == null || extra.length > 1048576) return Result.INVALID;
        final CompoundTag tag;
        try (var reader = NbtUtils.createReader(new ByteArrayInputStream(extra))) {
            Object value = reader.readTag();
            if (!(value instanceof NbtMap nbt)) return Result.INVALID;
            tag = CompoundTag.fromNetwork(nbt);
        }
        if (tag.contains(GenerationPublicationHold.EXTRA_DATA_KEY)) return Result.HOLD;
        if (tag.contains(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)) {
            if (!tag.containsString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)) return Result.INVALID;
            try {
                var receipt = GenerationEnvelopePhaseReceipt.decode(tag.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY));
                if (!receipt.phase().name().equals("SETTLED")) return Result.HOLD;
            } catch (IllegalArgumentException ex) { return Result.INVALID; }
        }
        if (!LevelDBMigrationVersionStore.isRuntimeCurrent(tag)) return Result.INVALID;
        int state = ByteBuffer.wrap(finalized).order(ByteOrder.LITTLE_ENDIAN).getInt();
        return switch (state) {
            case 0,1 -> Result.INCOMPLETE;
            case 2 -> Result.PERSISTED_DONE;
            default -> Result.INVALID;
        };
    }
}
