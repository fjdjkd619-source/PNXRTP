package org.powernukkitx.terra;

import java.util.Locale;

/** Deterministic seasonal weather selection for a Terra biome and 256-block weather region. */
public final class SeasonalClimateModel {
    public static final long DAYS_PER_SEASON = 7;
    public static final long WEATHER_WINDOW_TICKS = 2_400;

    private SeasonalClimateModel() { }

    public enum Season { SPRING, SUMMER, AUTUMN, WINTER }
    public enum Weather { CLEAR, RAIN, THUNDER }

    public record State(Season season, Weather weather, double effectiveTemperature) { }

    public static State resolve(String biomeId, long worldSeed, long worldTime, int regionX, int regionZ) {
        if (biomeId == null || biomeId.isBlank()) throw new IllegalArgumentException("biomeId is blank");
        if (worldTime < 0) throw new IllegalArgumentException("worldTime must be non-negative");
        String id = biomeId.toLowerCase(Locale.ROOT);
        return resolve(id, classify(id), worldSeed, worldTime, regionX, regionZ);
    }

    /** Resolves weather from the climate values of the biome actually mapped to Bedrock. */
    public static State resolve(String biomeId, double baseTemperature, double downfall,
                                long worldSeed, long worldTime, int regionX, int regionZ) {
        if (biomeId == null || biomeId.isBlank()) throw new IllegalArgumentException("biomeId is blank");
        if (!Double.isFinite(baseTemperature) || baseTemperature < -1.0 || baseTemperature > 3.0) {
            throw new IllegalArgumentException("baseTemperature is outside supported Bedrock biome range");
        }
        if (!Double.isFinite(downfall) || downfall < 0.0 || downfall > 1.0) {
            throw new IllegalArgumentException("downfall must be between 0 and 1");
        }
        if (worldTime < 0) throw new IllegalArgumentException("worldTime must be non-negative");
        int rainChance = (int) Math.round(downfall * 75.0);
        boolean arid = downfall < 0.15 && baseTemperature > 0.5;
        Climate climate = new Climate(baseTemperature, rainChance, Math.min(25, rainChance / 3), arid);
        return resolve(biomeId.toLowerCase(Locale.ROOT), climate, worldSeed, worldTime, regionX, regionZ);
    }

    private static State resolve(String id, Climate climate, long worldSeed, long worldTime,
                                 int regionX, int regionZ) {
        long day = worldTime / 24_000L;
        long seasonIndex = (day / DAYS_PER_SEASON) & 3L;
        Season season = Season.values()[(int) seasonIndex];
        double temperature = climate.temperature + switch (season) {
            case SPRING -> 0.05;
            case SUMMER -> 0.28;
            case AUTUMN -> -0.04;
            case WINTER -> -0.32;
        };

        long weatherWindow = worldTime / WEATHER_WINDOW_TICKS;
        long sample = mix64(worldSeed
                ^ (long) regionX * 0x9E3779B97F4A7C15L
                ^ (long) regionZ * 0xC2B2AE3D27D4EB4FL
                ^ weatherWindow * 0x165667B19E3779F9L
                ^ (long) season.ordinal() * 0x85EBCA77C2B2AE63L
                ^ (long) id.hashCode() * 0x27D4EB2F165667C5L);
        int roll = (int) Long.remainderUnsigned(sample, 100);
        int rainChance = climate.rainChance + switch (season) {
            case SPRING -> 8;
            case SUMMER -> climate.arid ? -8 : -2;
            case AUTUMN -> 2;
            case WINTER -> temperature <= 0.15 ? 12 : -10;
        };
        if (roll >= clamp(rainChance, 0, 85)) return new State(season, Weather.CLEAR, temperature);
        int thunderChance = climate.thunderChance + switch (season) {
            case SPRING -> 1;
            case SUMMER -> 8;
            case AUTUMN -> -2;
            case WINTER -> -8;
        };
        int thunderRoll = (int) Long.remainderUnsigned(mix64(sample ^ 0xD6E8FEB86659FD93L), 100);
        Weather weather = thunderRoll < clamp(thunderChance, 0, 35) && temperature > -0.2
                ? Weather.THUNDER : Weather.RAIN;
        return new State(season, weather, temperature);
    }

    private static Climate classify(String id) {
        // These pinned native profiles use climate parents that their display names do not
        // reveal: Yellowstone is humid continental and Oak Savanna is temperate oceanic.
        if (has(id, "yellowstone", "oak_savanna")) {
            return new Climate(0.50, 34, 12, false);
        }
        // The red-palm child biome inherits its xeric climate and butte terrain
        // from DRY_PALM_FOREST; the child ID alone does not say "desert".
        if (has(id, "red_dry_palm_forest")) {
            return new Climate(0.86, 12, 3, true);
        }
        // Gallery forest is a pinned maritime-wet ecosystem with subtropical
        // vegetation; its ID does not contain the usual wet-climate keywords.
        if (has(id, "gallery_forest")) {
            return new Climate(0.66, 55, 17, false);
        }
        if (has(id, "frozen", "snow", "ice", "tundra", "glacier", "polar", "arctic")) {
            return new Climate(-0.72, 52, 3, false);
        }
        if (has(id, "desert", "arid", "xeric", "savanna", "badlands", "canyon", "steppe", "salt_flats")) {
            return new Climate(0.91, 10, 2, true);
        }
        if (has(id, "marsh", "swamp", "mangrove", "rainforest", "jungle", "wetland", "lush", "oasis")) {
            return new Climate(0.66, 57, 19, false);
        }
        if (has(id, "boreal", "taiga", "pine", "fir", "highlands", "mountain", "alpine")) {
            return new Climate(0.12, 38, 11, false);
        }
        if (has(id, "ocean", "coast", "archipelago", "sea_cave", "beach")) {
            return new Climate(0.42, 48, 15, false);
        }
        return new Climate(0.50, 34, 12, false);
    }

    private static boolean has(String value, String... needles) {
        for (String needle : needles) if (value.contains(needle)) return true;
        return false;
    }

    private static int clamp(int value, int min, int max) {
        return Math.max(min, Math.min(max, value));
    }

    private static long mix64(long value) {
        value = (value ^ (value >>> 30)) * 0xBF58476D1CE4E5B9L;
        value = (value ^ (value >>> 27)) * 0x94D049BB133111EBL;
        return value ^ (value >>> 31);
    }

    private record Climate(double temperature, int rainChance, int thunderChance, boolean arid) { }
}
