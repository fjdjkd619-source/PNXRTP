package org.powernukkitx.entity;

import java.nio.charset.StandardCharsets;
import java.util.Base64;
import org.cloudburstmc.protocol.bedrock.data.skin.ImageData;
import org.cloudburstmc.protocol.bedrock.data.skin.Skin;
import org.jose4j.jwt.JwtClaims;
import org.junit.jupiter.api.Test;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.network.process.auth.ClientSkinData;
import org.powernukkitx.utils.SkinUtils;
import static org.junit.jupiter.api.Assertions.*;

class HumanSkinStorageTest {
    @Test
    void validClassicClientSkinWithoutOptionalGeometryAndAnimationCanBeSaved() {
        var claims = new JwtClaims();
        claims.setStringClaim("SkinId", "ClassicOptionalFieldsFixture");
        claims.setClaim("SkinImageWidth", 64);
        claims.setClaim("SkinImageHeight", 64);
        claims.setStringClaim("SkinData", Base64.getEncoder().encodeToString(new byte[64 * 64 * 4]));
        claims.setStringClaim("SkinResourcePatch", Base64.getEncoder().encodeToString(
                "{\"geometry\":{\"default\":\"geometry.humanoid.custom\"}}".getBytes(StandardCharsets.UTF_8)));
        Skin skin = ClientSkinData.readSkin(claims);
        assertNotNull(skin);
        assertTrue(SkinUtils.isValid(skin));
        assertNull(skin.getGeometryData());
        assertEquals("", skin.getAnimationData());
        var nbt = new CompoundTag();
        assertDoesNotThrow(() -> HumanSkinStorage.writeOptionalFields(nbt, skin));
        assertFalse(nbt.contains("GeometryData"));
        assertArrayEquals(new byte[0], nbt.getByteArray("SkinAnimationData"));
    }

    @Test
    void presentOptionalSkinFieldsRemainByteExact() {
        var skin = Skin.builder().skinId("PopulatedFixture")
                .skinData(ImageData.of(64, 64, new byte[64 * 64 * 4]))
                .skinResourcePatch("{\"geometry\":{\"default\":\"geometry.humanoid.custom\"}}")
                .capeData(ImageData.EMPTY).capeId("cape-fixture")
                .geometryData("{\"geometry\":\"цветок\"}").animationData("{\"anim\":\"🌸\"}")
                .armSize("wide").skinColor("#C4B6D7").playFabId("local-fixture").build();
        var nbt = new CompoundTag();
        HumanSkinStorage.writeOptionalFields(nbt, skin);
        assertArrayEquals(skin.getGeometryData().getBytes(StandardCharsets.UTF_8), nbt.getByteArray("GeometryData"));
        assertArrayEquals(skin.getAnimationData().getBytes(StandardCharsets.UTF_8), nbt.getByteArray("SkinAnimationData"));
        assertEquals("cape-fixture", nbt.getString("CapeId"));
        assertEquals("local-fixture", nbt.getString("PlayFabId"));
        assertEquals("#C4B6D7", nbt.getString("SkinColor"));
        assertEquals("wide", nbt.getString("ArmSize"));
    }
}
