package org.powernukkitx.entity;

import org.cloudburstmc.protocol.bedrock.data.skin.Skin;
import org.powernukkitx.nbt.tag.CompoundTag;

import java.nio.charset.StandardCharsets;

/** Optional login skin fields are absent on valid classic skins. Preserve
 * present fields verbatim and do not manufacture geometry or animation data. */
final class HumanSkinStorage {
    private HumanSkinStorage() {}

    static void writeOptionalFields(CompoundTag tag, Skin skin) {
        putStringIfPresent(tag, "CapeId", skin.getCapeId());
        var cape = skin.getCapeData();
        if (cape != null) {
            tag.putByteArray("CapeData", cape.getImage())
                    .putInt("CapeImageWidth", cape.getWidth())
                    .putInt("CapeImageHeight", cape.getHeight());
        }
        putUtf8IfPresent(tag, "GeometryData", skin.getGeometryData());
        putUtf8IfPresent(tag, "SkinAnimationData", skin.getAnimationData());
        putStringIfPresent(tag, "ArmSize", skin.getArmSize());
        putStringIfPresent(tag, "SkinColor", skin.getSkinColor());
        String playFab = skin.getPlayFabId();
        if (playFab != null && !playFab.isEmpty()) {
            tag.putString("PlayFabId", playFab);
        }
    }

    private static void putStringIfPresent(CompoundTag tag, String name, String value) {
        if (value != null) tag.putString(name, value);
    }

    private static void putUtf8IfPresent(CompoundTag tag, String name, String value) {
        if (value != null) tag.putByteArray(name, value.getBytes(StandardCharsets.UTF_8));
    }
}
