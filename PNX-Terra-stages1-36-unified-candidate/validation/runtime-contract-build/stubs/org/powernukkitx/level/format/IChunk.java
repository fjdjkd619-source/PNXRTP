package org.powernukkitx.level.format;
public interface IChunk { int getX(); int getZ(); ChunkState getChunkState(); org.powernukkitx.level.generator.ChunkGenerationState getGenerationState(); void setChunkState(ChunkState state); void setChanged(); }
