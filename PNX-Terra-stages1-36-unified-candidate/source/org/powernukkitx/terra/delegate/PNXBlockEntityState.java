package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.block.BlockType;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.block.state.properties.Property;

import java.util.Objects;

/** Terra block state that carries Sponge inline block-entity SNBT through placement. */
public final class PNXBlockEntityState implements BlockState {
    private final BlockState base;
    private final String snbt;

    public PNXBlockEntityState(BlockState base, String snbt) {
        this.base = Objects.requireNonNull(base, "base");
        if (snbt == null || snbt.isBlank()) throw new IllegalArgumentException("BlockEntity SNBT is empty");
        this.snbt = snbt;
    }

    public BlockState base() { return base; }
    public String snbt() { return snbt; }
    @Override public boolean matches(BlockState other) {
        return other instanceof PNXBlockEntityState state && base.matches(state.base) && snbt.equals(state.snbt);
    }
    @Override public <T extends Comparable<T>> boolean has(Property<T> property) { return base.has(property); }
    @Override public <T extends Comparable<T>> T get(Property<T> property) { return base.get(property); }
    @Override public <T extends Comparable<T>> BlockState set(Property<T> property, T value) {
        return new PNXBlockEntityState(base.set(property, value), snbt);
    }
    @Override public BlockType getBlockType() { return base.getBlockType(); }
    @Override public String getAsString(boolean properties) { return base.getAsString(properties); }
    @Override public boolean isAir() { return base.isAir(); }
    @Override public Object getHandle() { return base.getHandle(); }
}
