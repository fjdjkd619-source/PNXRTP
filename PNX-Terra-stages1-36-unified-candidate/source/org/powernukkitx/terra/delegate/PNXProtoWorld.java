package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.block.entity.BlockEntity;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.config.ConfigPack;
import com.dfsek.terra.api.entity.Entity;
import com.dfsek.terra.api.entity.EntityType;
import com.dfsek.terra.api.world.ServerWorld;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import com.dfsek.terra.api.world.chunk.generation.ProtoWorld;
import com.dfsek.terra.api.world.PlacementGuardHost;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;

public record PNXProtoWorld(ServerWorld serverWorld, int centerChunkX, int centerChunkZ)
        implements ProtoWorld, PlacementGuardHost {

    @Override
    public PlacementScope beginPlacement(String featureId, String structureId, Vector3Int origin, Rotation rotation) {
        if (!(serverWorld instanceof PNXServerWorld pnxWorld)) return PlacementScope.rejected();
        return pnxWorld.beginPlacement(featureId, structureId, origin, rotation);
    }

    @Override
    public PlacementScope beginNestedPlacement(String structureId) {
        if (!(serverWorld instanceof PNXServerWorld pnxWorld)) return PlacementScope.rejected();
        return pnxWorld.beginNestedPlacement(structureId);
    }

    @Override
    public int centerChunkX() {
        return centerChunkX;
    }

    @Override
    public int centerChunkZ() {
        return centerChunkZ;
    }

    @Override
    public ServerWorld getWorld() {
        return serverWorld;
    }

    @Override
    public void setBlockState(int x, int y, int z, BlockState blockState, boolean b) {
        serverWorld.setBlockState(x, y, z, blockState, b);
    }

    @Override
    public Entity spawnEntity(double x, double y, double z, EntityType entityType) {
        // Keep proto-world entity requests inside the active placement transaction.
        // PNXServerWorld returns a detached staged entity and publishes it only after
        // the durable journal commit; ordinary Entity.createEntity() would bypass that barrier.
        return serverWorld.spawnEntity(x, y, z, entityType);
    }

    @Override
    public BlockState getBlockState(int i, int i1, int i2) {
        return serverWorld.getBlockState(i, i1, i2);
    }

    @Override
    public BlockEntity getBlockEntity(int i, int i1, int i2) {
        return serverWorld.getBlockEntity(i, i1, i2);
    }

    @Override
    public ChunkGenerator getGenerator() {
        return serverWorld.getGenerator();
    }

    @Override
    public BiomeProvider getBiomeProvider() {
        return serverWorld.getBiomeProvider();
    }

    @Override
    public ConfigPack getPack() {
        return serverWorld.getPack();
    }

    @Override
    public long getSeed() {
        return getHandle().getSeed();
    }

    @Override
    public int getMaxHeight() {
        return serverWorld.getMaxHeight();
    }

    @Override
    public int getMinHeight() {
        return serverWorld.getMinHeight();
    }

    @Override
    public ServerWorld getHandle() {
        return serverWorld;
    }
}
