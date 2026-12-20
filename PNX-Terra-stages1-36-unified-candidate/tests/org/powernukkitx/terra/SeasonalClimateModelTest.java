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
        pinnedFallbackClimates();
        mappedBiomeClimateDrivesWeather();
        surfaceCycle();
        stormWindows();
        meadowCycle();
        var dawn = new SeasonalClimateModel.State(SeasonalClimateModel.Season.AUTUMN,
                SeasonalClimateModel.Weather.CLEAR, 0.4);
        int valley = 0, grove = 0;
        for (int x = -128; x < 128; x++) {
            if (SeasonalClimateModel.mist(dawn, "forest", .8, 0, 42, x, 1) == SeasonalClimateModel.Mist.VALLEY) valley++;
            if (SeasonalClimateModel.mist(dawn, "terra:ENCHANTED_GROVE", .8, 0, 42, x, 1) == SeasonalClimateModel.Mist.GROVE) grove++;
            check(SeasonalClimateModel.mist(dawn, "forest", .8, 6000, 42, x, 1) == SeasonalClimateModel.Mist.NONE, "midday mist");
        }
        check(valley > 0 && grove > valley && grove < 256, "regional mist");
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

    private static void surfaceCycle() {
        for (int cx = -16; cx <= 16; cx++) {
            boolean[] visited = new boolean[256];
            for (long tick = 0; tick < 4096; tick++) {
                if (((tick + 31L * cx - 17L) & 15) != 0) continue;
                int index = SeasonalClimateModel.surfaceColumn(tick, cx, -1);
                check(!visited[index], "duplicate column");
                visited[index] = true;
            }
            for (boolean hit : visited) check(hit, "missed column");
        }
        var winter = new SeasonalClimateModel.State(SeasonalClimateModel.Season.WINTER,
                SeasonalClimateModel.Weather.RAIN, -0.07);
        var summer = SeasonalClimateModel.resolve("taiga", 0.25, 0.8, 41L, 168000L, -2, 3);
        int snow = 0;
        for (int i = 1; i <= 6; i++) {
            snow = SeasonalClimateModel.nextCover(winter, snow, false, 0);
            check(snow == Math.min(i, 4), "snow depth");
        }
        for (int i = 3; i >= 0; i--) {
            snow = SeasonalClimateModel.nextCover(summer, snow, false, 0);
            check(snow == i, "gradual melt");
        }
        check(SeasonalClimateModel.nextCover(winter, 0, true, 0) == 5, "freeze");
        check(SeasonalClimateModel.nextCover(summer, 5, false, 0) == 0, "thaw");
        check(SeasonalClimateModel.nextCover(winter, 0, true, 12) == 0, "lit source");
        check(SeasonalClimateModel.nextCover(summer, -1, false, 0) == -1, "protected surface");
        for (int i = 0; i < 256; i++) {
            var dry = SeasonalClimateModel.resolve("dry", 0.25, 0, i, 504000L, -1, 0);
            check(SeasonalClimateModel.nextCover(dry, 0, false, 0) == 0, "dry snowfall");
            check(SeasonalClimateModel.resolve("surface", 0.25, 0.8, i, 504000L, -1, 0)
                    .equals(SeasonalClimateModel.resolve("taiga", 0.25, 0.8, i, 504000L, -1, 0)),
                    "player and surface weather disagree");
        }
    }

    private static void rejectsInvalidInputs() {
        expectIllegal(() -> SeasonalClimateModel.resolve(" ", 0L, 0L, 0, 0));
        expectIllegal(() -> SeasonalClimateModel.resolve("plains", 0L, -1L, 0, 0));
        expectIllegal(() -> SeasonalClimateModel.resolve("plains", Double.NaN, 0.5, 0L, 0L, 0, 0));
        expectIllegal(() -> SeasonalClimateModel.resolve("plains", 0.5, 1.1, 0L, 0L, 0, 0));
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

    private static void pinnedFallbackClimates() {
        record Profile(String id, double temperature, double downfall) {}
        for (var p : new Profile[]{new Profile("overworld:COLD_STEPPE", 0.25, 0.5),
                new Profile("MESQUITE_RIFTS", 1.5, 0.1), new Profile("DIKSAM_PLATEAU", 1.5, 0.1),
                new Profile("DRY_WOODLANDS", 0.9, 0.9)}) {
            for (int day = 0; day < 28; day += 7) {
                for (int x = -64; x < 64; x++) {
                    long time = day * 24_000L;
                    var actual = SeasonalClimateModel.resolve(p.id(), 17L, time, x, -3);
                    var expected = SeasonalClimateModel.resolve(p.id(), p.temperature(), p.downfall(), 17L, time, x, -3);
                    check(actual.equals(expected), "fallback mismatch for " + p.id());
                }
            }
        }
        long winter = 21 * 24_000L;
        check(SeasonalClimateModel.resolve("COLD_STEPPE", 17L, winter, 0, 0).effectiveTemperature() < 0,
                "cold steppe should freeze in winter");
        check(SeasonalClimateModel.resolve("COLD_STEPPE", 1.5, 0.1, 17L, winter, 0, 0).effectiveTemperature() > 0,
                "explicit Bedrock climate must override fallback");
    }

    private static void mappedBiomeClimateDrivesWeather() {
        Map<SeasonalClimateModel.Weather, Integer> wet = mappedRegionCounts("GALLERY_FOREST", 0.75, 0.8, 0);
        Map<SeasonalClimateModel.Weather, Integer> dry = mappedRegionCounts("RED_DRY_PALM_FOREST", 1.5, 0.1, 0);
        int wetRegions = wet.get(SeasonalClimateModel.Weather.RAIN) + wet.get(SeasonalClimateModel.Weather.THUNDER);
        int dryRegions = dry.get(SeasonalClimateModel.Weather.RAIN) + dry.get(SeasonalClimateModel.Weather.THUNDER);
        check(wetRegions > dryRegions * 3,
                "actual mapped downfall must make maritime wet regions substantially rainier than xeric regions");

        double summer = SeasonalClimateModel.resolve("minecraft:taiga", 0.25, 0.5, 51L,
                7L * 24_000L, 0, 0).effectiveTemperature();
        double winter = SeasonalClimateModel.resolve("minecraft:taiga", 0.25, 0.5, 51L,
                21L * 24_000L, 0, 0).effectiveTemperature();
        check(summer > winter, "mapped biome temperature must still receive the seasonal cycle");
        int summerWet = countMappedWetRegions(0.25, 0.5, 7);
        int winterWet = countMappedWetRegions(0.25, 0.5, 21);
        check(winterWet > summerWet,
                "a mild biome that crosses the freezing threshold in winter must receive more precipitation");
    }

    private static Map<SeasonalClimateModel.Weather, Integer> mappedRegionCounts(
            String biome, double temperature, double downfall, int firstDay) {
        Map<SeasonalClimateModel.Weather, Integer> counts = new EnumMap<>(SeasonalClimateModel.Weather.class);
        for (var weather : SeasonalClimateModel.Weather.values()) counts.put(weather, 0);
        long worldTime = (long) firstDay * 24_000L + 1_200L;
        for (int i = 0; i < 1_000; i++) {
            var state = SeasonalClimateModel.resolve(biome, temperature, downfall, 123_456L,
                    worldTime, i - 500, -8);
            counts.compute(state.weather(), (ignored, count) -> count + 1);
        }
        return counts;
    }

    private static int countMappedWetRegions(double temperature, double downfall, int firstDay) {
        Map<SeasonalClimateModel.Weather, Integer> counts = mappedRegionCounts(
                "minecraft:taiga", temperature, downfall, firstDay);
        return counts.get(SeasonalClimateModel.Weather.RAIN) + counts.get(SeasonalClimateModel.Weather.THUNDER);
    }

    private static void expectIllegal(Runnable action) {
        try {
            action.run();
            throw new AssertionError("invalid climate input accepted");
        } catch (IllegalArgumentException expected) {
            // expected
        }
    }

    private static void meadowCycle() {
        long time = 9 * 24000L;
        var summer = SeasonalClimateModel.resolve("surface", 1, 0, 31, time, 0, 0);
        var spring = new SeasonalClimateModel.State(SeasonalClimateModel.Season.SPRING, SeasonalClimateModel.Weather.RAIN, .7);
        var autumn = new SeasonalClimateModel.State(SeasonalClimateModel.Season.AUTUMN, SeasonalClimateModel.Weather.CLEAR, .6);
        check(SeasonalClimateModel.drought(summer, 1, 0, 31, time, 0, 0), "sustained heat");
        check(!SeasonalClimateModel.drought(summer, 1, 0, 31, 7 * 24000L, 0, 0), "premature drought");
        check(!SeasonalClimateModel.drought(summer, 1, .8, 31, time, 0, 0), "humid drought");
        check(SeasonalClimateModel.precipitation(summer, "ENCHANTED_GROVE") == null, "clear spores");
        check("minecraft:spore_blossom_shower_particle".equals(SeasonalClimateModel.precipitation(
                spring, "terra:ENCHANTED_GROVE_SUBTROPICAL")), "subtropical spores");
        check("minecraft:cherry_leaves_particle".equals(SeasonalClimateModel.precipitation(
                spring, "FANTASY_WHISPERING_VALLEYS")), "spring petals");
        check(SeasonalClimateModel.precipitation(spring, "CRYSTAL_HIGHLANDS") == null, "warm snow");
        check(SeasonalClimateModel.litterSeason(autumn), "autumn litter");
        check(!SeasonalClimateModel.litterSeason(summer), "summer litter");
        check(!SeasonalClimateModel.litterSeason(new SeasonalClimateModel.State(
                SeasonalClimateModel.Season.AUTUMN, SeasonalClimateModel.Weather.RAIN, .1)), "snow priority");
        check("minecraft:firefly_particle".equals(SeasonalClimateModel.ambient(
                summer, "ALIEN_MARSH", .8, 15000)), "wetland evening");
        check(SeasonalClimateModel.ambient(summer, "ALIEN_MARSH", .2, 15000) == null, "dry fireflies");
        check(SeasonalClimateModel.ambient(summer, "MARSH", .8, 6000) == null, "daylight fireflies");
        check(SeasonalClimateModel.ambient(autumn, "OAK_FOREST", .5, 4000) != null, "autumn leaves");
        check(SeasonalClimateModel.ambient(spring, "SAKURA_GROVE", .7, 4000) == null, "rain priority");
        int bare = 0, shoots = 0;
        for (int x = -512; x < 512; x++) {
            if (SeasonalClimateModel.meadow(summer, 0, 0, 31, x, 0, true) == 6) bare++;
            if (SeasonalClimateModel.meadow(spring, 0, .8, 31, x, 0, false) == 7) shoots++;
        }
        check(bare > 0 && bare < 200 && shoots > 0 && shoots < 110, "patch density");
        check(SeasonalClimateModel.meadow(spring, 6, .8, 31, 0, 0, false) == 0, "soil recovery");
        check(SeasonalClimateModel.meadow(summer, 7, .8, 31, 0, 0, false) == 7, "summer foliage");
        check(SeasonalClimateModel.meadow(autumn, 7, .8, 31, 0, 0, false) == 0, "autumn dieback");
    }

    private static void stormWindows() {
        int cold = 0, hot = 0;
        for (int x = -2048; x < 2048; x++) {
            var snow = SeasonalClimateModel.resolve("surface", -0.5, 1, 31L, 504000L, x, -1);
            var warm = SeasonalClimateModel.resolve("surface", 1, 1, 31L, 168000L, x, -1);
            if (snow.intense()) {
                cold++;
                check(snow.weather() == SeasonalClimateModel.Weather.RAIN, "cold thunder");
                check(SeasonalClimateModel.nextCover(snow, 0, false, 0) == 2, "storm depth");
                check(SeasonalClimateModel.nextCover(snow, 3, false, 0) == 4, "storm cap");
                check(SeasonalClimateModel.nextCover(snow, 0, false, 12) == 0, "lit surface");
                check(snow.equals(SeasonalClimateModel.resolve("surface", -0.5, 1, 31L, 504001L, x, -1)), "unstable window");
            }
            if (warm.intense()) {
                hot++;
                check(warm.weather() == SeasonalClimateModel.Weather.THUNDER, "warm storm");
            }
        }
        check(cold > 0 && hot > 0, "unreachable storms");
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
