# Standalone Core integration build matrix

The integration branch deliberately builds the three source trees with different Java runtimes.

| Component | Pinned source | Build runtime | Build invocation |
|---|---|---:|---|
| Terra 6.6.1 | `016961c19c41c2501737599175937ae40699beb1` | Java 21 | Terra's own Gradle wrapper; Bukkit-common shaded JAR |
| PowerNukkitX Core | `94366754702c88cdeea4a2f6316a6785c1099251` | Java 25 | Core Gradle 9.9.3 wrapper; `assemble buildForGithubAction` |
| PNX-Terra adapter | `74318b4a1eae95322550f12d5eb8a76d92a93731` | Java 25 | Core Gradle 9.9.3 wrapper with adapter project path and the freshly built Core JAR |

## Why the runtimes are split

The pinned Terra build's embedded Groovy/ASM cannot read Java 25 class files (major version 69). Building Terra under Java 25 fails before source compilation. Terra 6.6.1 is therefore built under Java 21. The standalone Core uses Java 25 and Gradle 9.9.3; the adapter must also compile under Java 25 because its compile classpath contains the Java 25 Core JAR.

The adapter build is invoked through the Core wrapper with `-p <adapter-directory>`; this avoids the older adapter wrapper's Gradle/Groovy runtime limitations while preserving the adapter's own project configuration.

## Verification boundary

The integration build runs source patch application, catalog/config validation, Terra assembly, Core assembly, and adapter assembly. It intentionally does not launch a server and does not claim runtime verification. Runtime acceptance remains a separate stage requiring actual world generation, chunk save/restart/replay, and entity/structure checks.
