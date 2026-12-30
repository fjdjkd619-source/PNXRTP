package com.dfsek.terra.api.world;

import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;

/** Compile-only mirror of the Terra Stage 15 SPI; production Terra must carry the same patch. */
public interface PlacementGuardHost {
    PlacementScope beginPlacement(String featureId, String structureId, Vector3Int origin, Rotation rotation);
    PlacementScope beginNestedPlacement(String structureId);

    interface PlacementScope extends AutoCloseable {
        boolean accepted();
        boolean commit();
        void abort();
        @Override void close();

        static PlacementScope rejected() {
            return new PlacementScope() {
                @Override public boolean accepted() { return false; }
                @Override public boolean commit() { return false; }
                @Override public void abort() { }
                @Override public void close() { }
            };
        }
    }
}
