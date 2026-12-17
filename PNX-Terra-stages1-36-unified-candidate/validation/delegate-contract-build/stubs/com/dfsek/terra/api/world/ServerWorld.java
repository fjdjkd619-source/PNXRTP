package com.dfsek.terra.api.world;
import com.dfsek.terra.api.block.state.BlockState;
public interface ServerWorld {
  default void setBlockState(int x,int y,int z,BlockState state,boolean physics) { throw new UnsupportedOperationException(); }
  default BlockState getBlockState(int x,int y,int z) { throw new UnsupportedOperationException(); }
}
