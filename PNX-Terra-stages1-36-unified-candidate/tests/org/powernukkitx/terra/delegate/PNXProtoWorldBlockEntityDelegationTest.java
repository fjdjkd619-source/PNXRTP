package org.powernukkitx.terra.delegate;

import com.dfsek.terra.api.block.entity.BlockEntity;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.PlacementGuardHost;
import com.dfsek.terra.api.world.ServerWorld;

import java.lang.reflect.Proxy;

public final class PNXProtoWorldBlockEntityDelegationTest {
    public static void main(String[] args) {
        BlockEntity expected = proxy(BlockEntity.class, (proxy, method, arguments) -> null);
        PlacementGuardHost.PlacementScope rootScope = proxy(PlacementGuardHost.PlacementScope.class,
                (proxy, method, arguments) -> false);
        PlacementGuardHost.PlacementScope nestedScope = proxy(PlacementGuardHost.PlacementScope.class,
                (proxy, method, arguments) -> false);
        ServerWorld serverWorld = (ServerWorld) Proxy.newProxyInstance(ServerWorld.class.getClassLoader(),
                new Class<?>[]{ServerWorld.class, PlacementGuardHost.class}, (proxy, method, arguments) ->
                switch (method.getName()) {
                    case "getBlockEntity" -> expected;
                    case "beginPlacement" -> rootScope;
                    case "beginNestedPlacement" -> nestedScope;
                    default -> null;
                });

        PNXProtoWorld world = new PNXProtoWorld(serverWorld, 0, 0);
        BlockEntity actual = world.getBlockEntity(4, 70, -8);
        if (actual != expected) {
            throw new AssertionError("ProtoWorld did not forward BlockEntity reads to its transactional ServerWorld");
        }
        if (!(world instanceof PlacementGuardHost)) {
            throw new AssertionError("ProtoWorld does not expose Terra's placement guard host contract");
        }
        if (world.beginPlacement("feature", "structure", Vector3Int.of(1, 2, 3), Rotation.NONE) != rootScope) {
            throw new AssertionError("ProtoWorld did not forward root placement scopes");
        }
        if (world.beginNestedPlacement("nested") != nestedScope) {
            throw new AssertionError("ProtoWorld did not forward nested placement scopes");
        }
        System.out.println("PNXProtoWorldBlockEntityDelegationTest: PASS");
    }

    @SuppressWarnings("unchecked")
    private static <T> T proxy(Class<T> type, java.lang.reflect.InvocationHandler handler) {
        return (T) Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[]{type}, handler);
    }
}
