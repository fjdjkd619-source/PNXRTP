package org.powernukkitx.level.generator;

import org.junit.jupiter.api.Test;

/** Runs the integration contract against the Core produced by the actual overlay chain. */
public final class ReplayedBoundedGenerationTest {
    @Test
    public void verifiedAssemblySupportsTheBoundedDemandContract() throws Exception {
        BoundedGenerationDemandTest.main(new String[0]);
        PermanentGenerationFailureTest.main(new String[0]);
    }
}
