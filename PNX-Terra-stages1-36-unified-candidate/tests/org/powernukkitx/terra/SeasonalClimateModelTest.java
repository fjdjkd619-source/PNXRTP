package org.powernukkitx.terra;

import java.util.EnumMap;
import java.util.Map;

public final class SeasonalClimateModelTest {
    public static void main(String[] args) {
        seasonsAdvanceInFourSevenDayBands();
        choicesAreDeterministicAndSpatiallyLocalized();
        seasonalTemperatureAndAridityChangeWeatherRates();
        nativeClimateOverridesMatchPinnedParents();
        nativeBatchBiomeClimateOverridesMatchPinnedParents();
        rejectsInvalidInputs();
        System.out.println("SeasonalClimateModelTest: PASS");
    }

    private static void seasonsAdvanceInFourSevenDayBands() {
        for (int yearDay = 0; yearDay < 28; yearDay++) {
            SeasonalClimateModel.Season expected = SeasonalClimateModel.Season.values()[yearDay / 7];
            var state = SeasonalClimateModel.resolve("minecraft:plains", 1234L, yearDay * 24_000L, 0, 0);
            check(state.season() == expected, "season boundary mismatch at year day " + yearDay);
        }
        double summer = SeasonalClimateModel.resolve("FROZEN_MARSH", 1L, 7 * 24_000L, 0, 0)
                .effectiveTemperature();
        double winter = SeasonalClimateModel.resolve("FROZEN_MARSH", 1L, 21 * 24_000L, 0, 0)
                .effectiveTemperature();
        check(summer > winter, "seasonal thermal cycle must warm summer relative to winter");
    }

    private static void choicesAreDeterministicAndSpatiallyLocalized() {
        var first = SeasonalClimateModel.resolve("ENCHANTED_GROVE", 77L, 1_234_567L, -4, 11);
        var repeated = SeasonalClimateModel.resolve("ENCHANTED_GROVE", 77L, 1_234_567L, -4, 11);
        check(first.equals(repeated), "same world/time/region must produce identical local weather");
        boolean distinctRegion = false;
        for (int x = -32; x <= 32 && !distinctRegion; x++) {
            var candidate = SeasonalClimateModel.resolve("ENCHANTED_GROVE", 77L, 1_234_567L, x, 11);
            distinctRegion = !candidate.weather().equals(first.weather());
        }
        check(distinctRegion, "weather should vary between some nearby regional cells");
    }

    private static void seasonalTemperatureAndAridityChangeWeatherRates() {
        Map<SeasonalClimateModel.Weather, Integer> humidSpring = regionCounts("MANGROVE_SWAMP", 0, 1_000);
        Map<SeasonalClimateModel.Weather, Integer> aridSummer = regionCounts("FANTASY_CANYONLANDS", 7, 1_000);
        int humidWet = humidSpring.get(SeasonalClimateModel.Weather.RAIN)
                + humidSpring.get(SeasonalClimateModel.Weather.THUNDER);
        int dryWet = aridSummer.get(SeasonalClimateModel.Weather.RAIN)
                + aridSummer.get(SeasonalClimateModel.Weather.THUNDER);
        check(humidWet > dryWet * 2, "humid spring should be materially wetter than arid summer");
        check(dryWet < 100, "arid summer must retain frequent dry weather");
    }

    private static Map<SeasonalClimateModel.Weather, Integer> regionCounts(String biome, int firstDay, int regionSamples) {
        Map<SeasonalClimateModel.Weather, Integer> counts = new EnumMap<>(SeasonalClimateModel.Weather.class);
        for (var weather : SeasonalClimateModel.Weather.values()) counts.put(weather, 0);
        long worldTime = (long) firstDay * 24_000L + 1_200L;
        for (int i = 0; i < regionSamples; i++) {
            var state = SeasonalClimateModel.resolve(biome, 123_456L, worldTime, i - regionSamples / 2, -8);
            counts.compute(state.weather(), (ignored, count) -> count + 1);
        }
        return counts;
    }

    private static void rejectsInvalidInputs() {
        expectIllegal(() -> SeasonalClimateModel.resolve(" ", 0L, 0L, 0, 0));
        expectIllegal(() -> SeasonalClimateModel.resolve("plains", 0L, -1L, 0, 0));
    }

    private static void nativeClimateOverridesMatchPinnedParents() {
        double temperateSpring = SeasonalClimateModel.resolve("minecraft:plains", 9L, 0L, 0, 0)
                .effectiveTemperature();
        double yellowstoneSpring = SeasonalClimateModel.resolve("YELLOWSTONE", 9L, 0L, 0, 0)
                .effectiveTemperature();
        double oakSavannaSpring = SeasonalClimateModel.resolve("OAK_SAVANNA", 9L, 0L, 0, 0)
                .effectiveTemperature();
        check(yellowstoneSpring == temperateSpring,
                "humid-continental Yellowstone must not be classified as cold boreal terrain");
        check(oakSavannaSpring == temperateSpring,
                "temperate-oceanic Oak Savanna must not be classified as arid tropical savanna");
    }

    private static void nativeBatchBiomeClimateOverridesMatchPinnedParents() {
        double gallerySummer = SeasonalClimateModel.resolve("GALLERY_FOREST", 17L, 7 * 24_000L, 0, 0)
                .effectiveTemperature();
        double dryPalmSummer = SeasonalClimateModel.resolve("RED_DRY_PALM_FOREST", 17L, 7 * 24_000L, 0, 0)
                .effectiveTemperature();
        check(dryPalmSummer > gallerySummer,
                "xeric red palm forest should have a higher effective temperature than maritime gallery forest");

        Map<SeasonalClimateModel.Weather, Integer> galleryWet = regionCounts("GALLERY_FOREST", 0, 1_000);
        Map<SeasonalClimateModel.Weather, Integer> dryPalmWet = regionCounts("RED_DRY_PALM_FOREST", 7, 1_000);
        int wetGalleryRegions = galleryWet.get(SeasonalClimateModel.Weather.RAIN)
                + galleryWet.get(SeasonalClimateModel.Weather.THUNDER);
        int wetDryPalmRegions = dryPalmWet.get(SeasonalClimateModel.Weather.RAIN)
                + dryPalmWet.get(SeasonalClimateModel.Weather.THUNDER);
        check(wetGalleryRegions > wetDryPalmRegions * 2,
                "maritime-wet gallery forest must receive substantially more precipitation than dry palm forest");
    }

    private static void expectIllegal(Runnable action) {
        try {
            action.run();
            throw new AssertionError("invalid climate input accepted");
        } catch (IllegalArgumentException expected) {
            // expected
        }
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
