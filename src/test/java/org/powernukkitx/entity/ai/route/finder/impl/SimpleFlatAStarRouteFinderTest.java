package org.powernukkitx.entity.ai.route.finder.impl;

import org.junit.jupiter.api.Test;
import org.powernukkitx.entity.ai.route.data.Node;
import org.powernukkitx.entity.ai.route.posevaluator.WalkingPosEvaluator;
import org.powernukkitx.math.Vector3;

import static org.junit.jupiter.api.Assertions.assertSame;

class SimpleFlatAStarRouteFinderTest {

    @Test
    void decreasingOpenNodeCostRestoresPriorityQueueOrder() {
        TestRouteFinder finder = new TestRouteFinder();
        Node expensive = new Node(new Vector3(0, 0, 0), null, 50, 0);
        Node middle = new Node(new Vector3(1, 0, 0), null, 30, 0);

        finder.add(expensive);
        finder.add(middle);
        finder.decrease(expensive, 10);

        assertSame(expensive, finder.poll(),
                "a decreased F score must be reflected by the open queue before the next poll");
    }

    private static final class TestRouteFinder extends SimpleFlatAStarRouteFinder {
        private TestRouteFinder() {
            super(new WalkingPosEvaluator(), null);
        }

        private void add(Node node) {
            offerOpenNode(node);
        }

        private void decrease(Node node, int newCost) {
            updateOpenNode(node, null, newCost);
        }

        private Node poll() {
            return pollOpenNode();
        }
    }
}
