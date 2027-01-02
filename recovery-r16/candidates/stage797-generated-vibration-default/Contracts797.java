package org.powernukkitx.terra.crosschunk.journal.pnx;

import java.io.IOException;
import java.util.Arrays;
import java.util.HexFormat;
import org.powernukkitx.blockentity.BlockEntityID;
import org.powernukkitx.level.vibration.VibrationListenerStorage;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent;

/** Real donor codec/core contracts; not a native chunk/world or runtime result. */
public final class Contracts797 {
    private static final String ACTUAL_WITNESS =
            "0a000008020069640b005363756c6b53656e736f7203010078f3ffffff03010079e6ffffff0301007a22feffff081200504e585465727261496e74656e744861736840006563663463383435313365623439623734376631316135363136666439636530353731396132653864363561383535343937393532323165373633313438653000";
    private static void require(boolean tested) {
        if (!tested) throw new AssertionError();
    }
    private static BlockEntityIntent fresh(String type, CompoundTag source) throws IOException {
        return GeneratedVibrationDefaults797.toIntent(-13, -26, -478, type, source);
    }
    private static BlockEntityIntent original(String type, CompoundTag source) throws IOException {
        return PnxBlockEntityNbtCodec.toIntent(-13, -26, -478, type, source);
    }
    private static CompoundTag decode(BlockEntityIntent i) throws IOException {
        return PnxBlockEntityNbtCodec.fromIntent(i);
    }
    private static void mustReject(CompoundTag nbt) {
        try {
            VibrationListenerStorage.getListener(nbt);
        } catch (IllegalStateException expected) {
            return;
        }
        throw new AssertionError("Native malformed listener unexpectedly accepted");
    }
    public static void main(String[] args) throws Exception {
        byte[] witness = HexFormat.of().parseHex(ACTUAL_WITNESS);
        BlockEntityIntent oldWitness = new BlockEntityIntent(-13, -26, -478, BlockEntityID.SCULK_SENSOR, witness);
        require(Arrays.equals(original(BlockEntityID.SCULK_SENSOR, new CompoundTag()).payload(), witness));
        CompoundTag old = decode(oldWitness);
        require(old.getTags().size() == 5 && !old.contains("VibrationListener"));
        mustReject(old);
        require(Arrays.equals(oldWitness.payload(), witness));

        for (String id : new String[]{BlockEntityID.SCULK_SENSOR, BlockEntityID.CALIBRATED_SCULK_SENSOR,
                BlockEntityID.SCULK_SHRIEKER}) {
            CompoundTag emptySource = new CompoundTag();
            BlockEntityIntent generated = fresh(id, emptySource);
            BlockEntityIntent nativeExpected = original(id, VibrationListenerStorage.createInitialData());
            require(emptySource.getTags().isEmpty() && Arrays.equals(generated.payload(), nativeExpected.payload()));
            require(generated.x() == -13 && generated.y() == -26 && generated.z() == -478 && id.equals(generated.type()));
            CompoundTag data = decode(generated);
            require(id.equals(data.getString("id")) && data.getInt("x") == -13 && data.getInt("y") == -26 && data.getInt("z") == -478);
            require(data.getTags().size() == 6);
            CompoundTag storedListener = VibrationListenerStorage.getListener(data);
            require(storedListener.equals(VibrationListenerStorage.createIdle())
                    && storedListener.getCompound("selector").getTags().isEmpty());
            require(!VibrationListenerStorage.hasScheduledVibration(data));
            if (BlockEntityID.SCULK_SENSOR.equals(id)) {
                System.out.println("P121_STAGE797_WITNESS_HASH " + data.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG));
            }
            data.getCompound("VibrationListener").putInt("event", 3);
            require(Arrays.equals(fresh(id, new CompoundTag()).payload(), nativeExpected.payload()));

            CompoundTag malformed = new CompoundTag().putCompound("VibrationListener", new CompoundTag());
            byte[] malformedBefore = PnxBlockEntityNbtCodec.encode(malformed);
            boolean refused = false;
            try { fresh(id, malformed); }
            catch (IOException expected) { refused = true; }
            require(refused && Arrays.equals(malformedBefore, PnxBlockEntityNbtCodec.encode(malformed)));
            BlockEntityIntent authoredMalformed = original(id, malformed);
            mustReject(decode(authoredMalformed)); // old malformed authored path stays fail-closed in native schema.
            require(Arrays.equals(authoredMalformed.payload(), original(id, malformed).payload()));
            CompoundTag authored = VibrationListenerStorage.createInitialData();
            authored.getCompound("VibrationListener").putInt("event", 6).putInt("ticks", 2)
                    .putCompound("pending", new CompoundTag().putFloat("distance", 2.0f).putLong("source", 0L)
                            .putInt("vibration", 6).putInt("x", -12).putInt("y", -25).putInt("z", -478));
            byte[] authoredBefore = PnxBlockEntityNbtCodec.encode(authored);
            BlockEntityIntent authoredIntent = original(id, authored);
            require(VibrationListenerStorage.hasScheduledVibration(decode(authoredIntent)));
            require(Arrays.equals(authoredBefore, PnxBlockEntityNbtCodec.encode(authored)));
            require(Arrays.equals(authoredIntent.payload(), original(id, authored).payload()));
            refused = false;
            try { fresh(id, authored); }
            catch (IOException expected) { refused = true; }
            require(refused && Arrays.equals(authoredBefore, PnxBlockEntityNbtCodec.encode(authored)));
        }
        for (String type : new String[]{"Bed", "Chest", "Beehive", "Sign", "MobSpawner", "SculkCatalyst", "UnknownType797"}) {
            CompoundTag empty = new CompoundTag();
            CompoundTag explicit = new CompoundTag().putString("Marker797", "unchanged");
            require(Arrays.equals(fresh(type, empty).payload(), original(type, empty).payload()));
            require(Arrays.equals(fresh(type, explicit).payload(), original(type, explicit).payload()));
        }
        require(Arrays.equals(oldWitness.payload(), witness));
        mustReject(decode(oldWitness)); // no rewrite or recovery-time fabrication.
        System.out.println("P121_STAGE797_GENERATED_VIBRATION_CONTRACTS_PASS actualWitness=133 types=3 otherTypes=7 authoredUnchanged=true historicalUnchanged=true noNative=true");
    }
}
