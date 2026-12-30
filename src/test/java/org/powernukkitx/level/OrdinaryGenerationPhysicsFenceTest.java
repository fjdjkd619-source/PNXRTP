package org.powernukkitx.level;

import org.junit.jupiter.api.Test;
import org.powernukkitx.level.format.Chunk;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

/** Regression: adjacent published chunks must not run ordinary native effects
 * on a Terra target between projection and the durable publication gate. */
final class OrdinaryGenerationPhysicsFenceTest {
    @Test void allOrdinaryPhysicsWaitsUntilDurablePublication() {
        Chunk chunk=mock(Chunk.class);
        when(chunk.isGenerationComplete()).thenReturn(false);
        when(chunk.isGenerationPublicationPending()).thenReturn(false);
        assertTrue(Level.defersOrdinaryChunkPhysics(chunk,true));
        // COMPLETE is internal until the acknowledgement is committed.
        when(chunk.isGenerationComplete()).thenReturn(true);
        when(chunk.isGenerationPublicationPending()).thenReturn(true);
        assertTrue(Level.defersOrdinaryChunkPhysics(chunk,true));
        when(chunk.isGenerationPublicationPending()).thenReturn(false);
        assertFalse(Level.defersOrdinaryChunkPhysics(chunk,true));
    }
    @Test void nonDurableGeneratorsKeepTheirLegacyRuleAndExplicitHolds() {
        Chunk chunk=mock(Chunk.class);
        assertFalse(Level.defersOrdinaryChunkPhysics(chunk,false));
        when(chunk.isGenerationPublicationPending()).thenReturn(true);
        assertTrue(Level.defersOrdinaryChunkPhysics(chunk,false));
    }
    @Test void completionStateMustBeReadBeforePublicationFlag() {
        Chunk chunk=mock(Chunk.class);
        when(chunk.isGenerationComplete()).thenReturn(true);
        when(chunk.isGenerationPublicationPending()).thenReturn(true);
        assertTrue(Level.defersOrdinaryChunkPhysics(chunk,true));
        var order=inOrder(chunk);
        order.verify(chunk).isGenerationComplete();
        order.verify(chunk).isGenerationPublicationPending();
    }
}
