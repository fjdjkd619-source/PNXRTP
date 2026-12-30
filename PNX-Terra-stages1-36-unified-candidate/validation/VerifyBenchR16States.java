import org.powernukkitx.block.BlockBed;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import org.powernukkitx.terra.handles.PNXWorldHandle;

/** Extra native registry control for the exact bench pack; not placement/NBT persistence. */
public final class VerifyBenchR16States {
    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    public static void main(String[] args) throws Exception {
        VerifyPackBlockStates.main(args);
        var handle = new PNXWorldHandle();
        var bare = handle.createBlockState("minecraft:bed");
        require(((org.powernukkitx.block.BlockState) bare.getHandle()).toBlock() instanceof BlockBed,
                "Java mapping-table omission must resolve to a real native bed, not AIR");
        for (int direction = 0; direction < 4; direction++) {
            for (boolean head : new boolean[]{false, true}) {
                String input = "minecraft:bed[direction=" + direction + ",head_piece_bit=" + head
                        + ",occupied_bit=false]{color:14b}";
                var parsed = handle.createBlockState(input);
                require(parsed instanceof PNXBlockEntityState, "inline color payload lost: " + input);
                var block = ((org.powernukkitx.block.BlockState) parsed.getHandle()).toBlock();
                require(block instanceof BlockBed bed && bed.isHeadPiece() == head
                                && bed.getBlockFace().getHorizontalIndex() == direction && !bed.isOccupied(),
                        "incorrect Bedrock base state: " + input);
                require(SpongeSnbtParser.parseCompound(((PNXBlockEntityState) parsed).snbt()).getByte("color") == 14,
                        "incorrect inline bed color: " + input);
            }
        }
        System.out.println("BENCH_NATIVE_BED_STATE_PASS bare=1 directionalColorStates=8; no placement claim");
    }
}
