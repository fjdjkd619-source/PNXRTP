package org.powernukkitx.terra;

import java.util.Locale;

/** Deterministic seasonal weather selection for a Terra biome and 256-block weather region. */
public final class SeasonalClimateModel {
    public static final long DAYS_PER_SEASON = 7;
    public static final long WEATHER_WINDOW_TICKS = 2_400;

    private SeasonalClimateModel() { }

    public enum Season { SPRING, SUMMER, AUTUMN, WINTER }
    public enum Weather { CLEAR, RAIN, THUNDER }

    public record State(Season season, Weather weather, double effectiveTemperature, boolean intense) {
        public State(Season season, Weather weather, double effectiveTemperature) {
            this(season, weather, effectiveTemperature, false);
        }
    }

    public static State resolve(String biomeId, long worldSeed, long worldTime, int regionX, int regionZ) {
        if (biomeId == null || biomeId.isBlank()) throw new IllegalArgumentException("biomeId is blank");
        if (worldTime < 0) throw new IllegalArgumentException("worldTime must be non-negative");
        String id = biomeId.toLowerCase(Locale.ROOT);
        // Use pinned Terra parent values only when Bedrock did not supply a climate.
        // Match whole registry keys before broad keyword rules such as "steppe".
        return switch (id.substring(id.lastIndexOf(':') + 1)) {
            case "cold_steppe" -> resolve(id, 0.25, 0.5, worldSeed, worldTime, regionX, regionZ);
            case "mesquite_rifts", "diksam_plateau" ->
                    resolve(id, 1.5, 0.1, worldSeed, worldTime, regionX, regionZ);
            case "dry_woodlands" -> resolve(id, 0.9, 0.9, worldSeed, worldTime, regionX, regionZ);
            default -> resolve(classify(id), worldSeed, worldTime, regionX, regionZ);
        };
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
        return resolve(climate, worldSeed, worldTime, regionX, regionZ);
    }

    private static State resolve(Climate climate, long worldSeed, long worldTime,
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
                ^ (long) season.ordinal() * 0x85EBCA77C2B2AE63L);
        int roll = (int) Long.remainderUnsigned(sample, 100);
        int rainChance = climate.rainChance + switch (season) {
            case SPRING -> 8;
            case SUMMER -> climate.arid ? -8 : -2;
            case AUTUMN -> 2;
            case WINTER -> temperature <= 0.15 ? 12 : -10;
        };
        if (climate.rainChance == 0 || roll >= clamp(rainChance, 0, 85)) return new State(season, Weather.CLEAR, temperature);
        int thunderChance = climate.thunderChance + switch (season) {
            case SPRING -> 1;
            case SUMMER -> 8;
            case AUTUMN -> -2;
            case WINTER -> -8;
        };
        int thunderRoll = (int) Long.remainderUnsigned(mix64(sample ^ 0xD6E8FEB86659FD93L), 100);
        Weather weather = thunderRoll < clamp(thunderChance, 0, 35) && temperature > 0.15
                ? Weather.THUNDER : Weather.RAIN;
        // Separate draw keeps the frequency of wet windows unchanged.
        boolean intense = (temperature <= 0.05 || weather == Weather.THUNDER)
                && (mix64(sample ^ 0xA0761D6478BD642FL) & 3L) == 0;
        return new State(season, weather, temperature, intense);
    }

    enum Mist { NONE, VALLEY, GROVE, WHITEOUT }

    private static String region(String biome) {
        String id = biome.substring(biome.lastIndexOf(':') + 1).toUpperCase(Locale.ROOT);
        return switch (id) {
            case "ENCHANTED_GROVE_SUBTROPICAL" -> "ENCHANTED_GROVE";
            case "CRYSTAL_HIGHLANDS_MEDITERRANEAN" -> "CRYSTAL_HIGHLANDS";
            default -> id;
        };
    }

    static String precipitation(State state, String biome) {
        if (state.weather() == Weather.CLEAR) return null;
        if (state.intense() && state.effectiveTemperature() <= 0.05) return "minecraft:snowflake_particle";
        return switch (region(biome)) {
            case "ENCHANTED_GROVE" -> "minecraft:spore_blossom_shower_particle";
            case "FANTASY_WHISPERING_VALLEYS", "FANTASY_WHISPERING_PLAINS" ->
                    state.season() == Season.SPRING ? "minecraft:cherry_leaves_particle" : null;
            case "CRYSTAL_HIGHLANDS" -> state.effectiveTemperature() <= 0.15 ? "minecraft:snowflake_particle" : null;
            default -> null;
        };
    }

    static String ambient(State state, String biome, double humidity, long time) {
        if (state.weather() != Weather.CLEAR || state.effectiveTemperature() <= 0.15) return null;
        long clock = Math.floorMod(time, 24000L);
        if (clock >= 12500 && clock < 19000 && state.season() == Season.SUMMER
                && humidity >= 0.6 && state.effectiveTemperature() >= 0.55) {
            return switch (region(biome)) {
                case "ALIEN_MARSH", "MARSH", "SWAMP", "MANGROVE_SWAMP", "GALLERY_FOREST",
                        "ENCHANTED_GROVE" -> "minecraft:firefly_particle";
                default -> null;
            };
        }
        if (clock >= 12000) return null;
        return switch (region(biome)) {
            case "SAKURA_GROVE" -> state.season() == Season.SPRING ? "minecraft:cherry_leaves_particle" : null;
            case "OAK_FOREST", "DARK_FOREST", "FLOWERING_FOREST", "ENCHANTED_GROVE" ->
                    state.season() == Season.AUTUMN ? "minecraft:orange_poplar_leaves_particle" : null;
            default -> null;
        };
    }

    static Mist mist(State state, String biome, double humidity, long time, long seed, int rx, int rz) {
        if (state.intense() && state.effectiveTemperature() <= 0.05) return Mist.WHITEOUT;
        long clock = Math.floorMod(time, 24000L);
        if (state.weather() == Weather.THUNDER || (clock >= 2400 && clock < 21600)) return Mist.NONE;
        int roll = (int) mix64(seed ^ (long) rx * 0x9E3779B97F4A7C15L
                ^ (long) rz * 0xC2B2AE3D27D4EB4FL ^ ((time + 2400) / 24000L)) & 15;
        String id = region(biome);
        if (id.equals("ALIEN_MARSH") && humidity >= 0.6 && roll < 7) return Mist.GROVE;
        if (id.equals("CLOUD_FOREST") && roll < 12) return Mist.VALLEY;
        if ((id.equals("TIDAL_GROTTO_CLIFFS") || id.equals("TEMPERATE_SEA_ARCHES"))
                && state.effectiveTemperature() < 0.7 && roll < 6) return Mist.VALLEY;
        if (id.equals("ENCHANTED_GROVE") && roll < 10
                || id.equals("CRYSTAL_HIGHLANDS") && roll < 5) return Mist.GROVE;
        return humidity >= 0.65 && roll < (state.season() == Season.AUTUMN ? 8 : 4)
                ? Mist.VALLEY : Mist.NONE;
    }

    // A coprime stride visits all columns once per 4096 level ticks.
    static int surfaceColumn(long tick, int cx, int cz) {
        return (int) ((tick >>> 4) * 157 + cx * 73L + cz * 113L) & 255;
    }

    // Reconstruct dry history only on eligible grass. No per-chunk weather journal.
    static boolean drought(State now, double base, double humidity, long seed, long time, int rx, int rz) {
        if (now.season() != Season.SUMMER || now.weather() != Weather.CLEAR
                || humidity > 0.35 || now.effectiveTemperature() < 1.0 || time < 4 * WEATHER_WINDOW_TICKS) return false;
        for (int i = 1; i <= 4; i++) {
            State prior = resolve("surface", base, humidity, seed, time - i * WEATHER_WINDOW_TICKS, rx, rz);
            if (prior.season() != Season.SUMMER || prior.weather() != Weather.CLEAR) return false;
        }
        return true;
    }

    static boolean litterSeason(State state) {
        return state.season() == Season.AUTUMN && state.effectiveTemperature() > 0.15;
    }

    static boolean drySite(long seed, int x, int z) {
        return (mix64(seed ^ x * 0x9E3779B97F4A7C15L ^ z * 0xC2B2AE3D27D4EB4FL) & 7) == 0;
    }

    static int meadow(State state, int cover, double humidity, long seed, int x, int z, boolean drought) {
        if (cover == 6) return state.season() != Season.SUMMER || state.weather() != Weather.CLEAR ? 0 : 6;
        if (cover == 7) return drought || state.effectiveTemperature() <= 0.15
                || state.season() == Season.AUTUMN || state.season() == Season.WINTER ? 0 : 7;
        if (drought && drySite(seed, x, z)) return 6;

        if (state.season() == Season.SPRING && state.weather() != Weather.CLEAR
                && state.effectiveTemperature() > 0.15 && humidity >= 0.3 && (mix64(seed ^ x * 0x9E3779B97F4A7C15L ^ z * 0xC2B2AE3D27D4EB4FL) & 15) == 0) return 7;
        return 0;
    }

    // Zero denotes an untouched surface, 1..4 snow layers, 5 frozen source water.
    static int nextCover(State climate, int cover, boolean water, int light) {
        if (cover < 0 || cover > 5) return cover;
        double temperature = climate.effectiveTemperature();
        if (light > 11 || temperature > 0.15) return cover == 5 ? 0 : Math.max(0, cover - 1);
        if (water || cover == 5) return temperature <= 0.05 ? 5 : cover;
        return climate.weather() == Weather.CLEAR ? cover : Math.min(4, cover + (climate.intense() && temperature <= 0.05 ? 2 : 1));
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
