package org.powernukkitx.terra.crosschunk.validation;

import org.powernukkitx.terra.crosschunk.bounds.*;
import java.util.List;

public final class Stage31BoundsCatalogValidatorTest {
    public static void main(String[] args) {
        var good=new ScriptBoundsProfile("overworld","tree",new Bounds3i(-2,-4,-2,2,8,2),new Bounds3i(-3,-4,-3,3,8,3),100,100,0,List.of("leaf"),"audited script closure");
        if(!BoundsCatalogValidator.validate(List.of(good)).valid()) throw new AssertionError("valid static profile rejected");
        var duplicate=BoundsCatalogValidator.validate(List.of(good,good));
        if(duplicate.valid() || duplicate.errors().isEmpty()) throw new AssertionError("duplicate profile accepted");

        var bounded=new ScriptBoundsProfile("overworld","dynamic_root",
                new Bounds3i(-256,-256,-256,256,256,256),
                new Bounds3i(-257,-258,-257,257,258,257),
                2_000_000,2_000_000,128,List.of("*"),
                "RUNTIME_BOUNDED_FALLBACK; finite guard");
        if(!BoundsCatalogValidator.validate(List.of(bounded)).valid())
            throw new AssertionError("explicit runtime-bounded fallback rejected");
        if(!BoundsCatalogValidator.validateEnabled(List.of("overworld:dynamic_root"),List.of(bounded)).valid())
            throw new AssertionError("runtime-bounded root not admitted");

        var unsafeWildcard=new ScriptBoundsProfile("overworld","unsafe",
                new Bounds3i(-2,-2,-2,2,2,2),new Bounds3i(-3,-3,-3,3,3,3),
                100,100,0,List.of("*"),"static proof");
        if(BoundsCatalogValidator.validate(List.of(unsafeWildcard)).valid())
            throw new AssertionError("wildcard without runtime guard evidence accepted");

        var outsideEnvelope=new ScriptBoundsProfile("overworld","oversized",
                new Bounds3i(-257,-256,-256,257,256,256),
                new Bounds3i(-258,-258,-257,258,258,257),
                2_000_000,2_000_000,128,List.of("*"),
                "RUNTIME_BOUNDED_FALLBACK; finite guard");
        if(BoundsCatalogValidator.validate(List.of(outsideEnvelope)).valid())
            throw new AssertionError("runtime profile outside hard envelope accepted");

        var generatedProfiles = OrigenBoundsCatalog.allProfiles();
        if (!generatedProfiles.isEmpty()) {
            var generatedValidation = BoundsCatalogValidator.validateEnabled(
                    generatedProfiles.keySet(), generatedProfiles.values());
            if (!generatedValidation.valid())
                throw new AssertionError("generated Origen catalog invalid: " + generatedValidation.errors());
            long runtimeBounded = generatedProfiles.values().stream()
                    .filter(profile -> profile.evidence().contains("RUNTIME_BOUNDED_FALLBACK")).count();
            if (OrigenBoundsCatalog.allVerified().size() + runtimeBounded != generatedProfiles.size())
                throw new AssertionError("generated catalog static/runtime profile accounting mismatch");
        }
        System.out.println("Stage31BoundsCatalogValidatorTest: PASS");
    }
}
