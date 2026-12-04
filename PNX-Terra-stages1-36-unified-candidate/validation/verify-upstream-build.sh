#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

run_gradle_retry() {
  local workdir="$1"; shift
  local label="$1"; shift
  local attempt=1 status=0 logfile
  local -a base_command=("$@")
  while (( attempt <= 3 )); do
    local -a command=("${base_command[@]}")
    if (( attempt > 1 )); then command+=(--refresh-dependencies); fi
    logfile="${RUNNER_TEMP:-/tmp}/${label}-gradle-attempt-${attempt}.log"
    echo "[BUILD] ${label} attempt ${attempt}/3"
    set +e
    (cd "$workdir" && "${command[@]}") 2>&1 | tee "$logfile"
    status=${PIPESTATUS[0]}
    set -e
    if (( status == 0 )); then return 0; fi
    if (( attempt < 3 )) && grep -Eiq 'status code (502|503|504|429)|Bad Gateway|Service Unavailable|Gateway Timeout|Read timed out|Connection reset|Temporary failure in name resolution' "$logfile"; then
      echo "[BUILD] Transient repository/network failure in ${label}; retrying after backoff."
      sleep $((attempt * 15))
      attempt=$((attempt + 1))
      continue
    fi
    return "$status"
  done
  return "$status"
}
usage(){ echo "Usage: $0 --pnx DIR --terra DIR --adapter DIR [--apply]" >&2; exit 2; }
PNX=""; TERRA=""; ADAPTER=""; PNX_REF="${PNX_EXPECTED_REF:-c57499365737654eca32df008751ef6bca5af142}"; APPLY=0
while (($#)); do case "$1" in
  --pnx) PNX="${2:-}"; shift 2;; --terra) TERRA="${2:-}"; shift 2;; --adapter) ADAPTER="${2:-}"; shift 2;; --pnx-ref) PNX_REF="${2:-}"; shift 2;; --apply) APPLY=1; shift;; *) usage;; esac; done
[[ -n "$PNX" && -n "$TERRA" && -n "$ADAPTER" ]] || usage
for dir in "$PNX" "$TERRA" "$ADAPTER"; do [[ -x "$dir/gradlew" ]] || { echo "Missing Gradle wrapper in $dir" >&2; exit 1; }; done
if (( APPLY )); then PNX_EXPECTED_REF="$PNX_REF" "$ROOT/apply-stages1-47.sh" --pnx "$PNX" --terra "$TERRA" --adapter "$ADAPTER" --pnx-ref "$PNX_REF"; fi
for spec in "$PNX:$PNX_REF:PowerNukkitX" "$TERRA:016961c19c41c2501737599175937ae40699beb1:Terra" "$ADAPTER:74318b4a1eae95322550f12d5eb8a76d92a93731:PNX-Terra"; do
  IFS=: read -r dir expected name <<< "$spec"
  actual="$(git -C "$dir" rev-parse HEAD)"
  [[ "$actual" == "$expected" ]] || { echo "$name ref mismatch; expected $expected got $actual" >&2; exit 1; }
done
# Terra's pinned monorepo auto-includes the optional Allay platform, whose
# org.allaymc:stateupdater:master-SNAPSHOT dependency is not published at the
# pinned revision. Exclude only that unrelated platform; retain the full Gradle
# build for Terra API, implementation, addons, Bukkit/NMS and Minestom projects.
grep -q 'includeImmediateChildren(file("platforms")' "$TERRA/settings.gradle.kts" || {
  echo "Unexpected Terra settings.gradle.kts layout; refusing to alter the build graph" >&2
  exit 1
}
grep -q 'type == "platform" && it.name == "allay"' "$TERRA/settings.gradle.kts" || \
  sed -i '/if (!it.isDirectory || !File(it, "build.gradle.kts").exists()) return@forEach/a\        if (type == "platform" && it.name == "allay") return@forEach' "$TERRA/settings.gradle.kts"
# Prefer Google's Maven Central mirror in CI to avoid transient Maven Central HTTP 429s.
MAVEN_CENTRAL_MIRROR='https://maven-central.storage-download.googleapis.com/maven2/'
for settings_file in "$TERRA/settings.gradle.kts" "$PNX/settings.gradle.kts"; do
  [[ -f "$settings_file" ]] || { echo "Missing Gradle settings file: $settings_file" >&2; exit 1; }
  if ! grep -q "$MAVEN_CENTRAL_MIRROR" "$settings_file"; then
    python3 - "$settings_file" "$MAVEN_CENTRAL_MIRROR" <<'PY'
import pathlib, sys
path = pathlib.Path(sys.argv[1])
mirror = sys.argv[2]
content = path.read_text()
content = content.replace("repositories {", 'repositories {\n        maven("' + mirror + '")')
path.write_text(content)
PY
  fi
done
TERRA_BUILDSRC="$TERRA/buildSrc/build.gradle.kts"
[[ -f "$TERRA_BUILDSRC" ]] || { echo "Missing Terra buildSrc build file" >&2; exit 1; }
# The kotlin-dsl plugin already applies Kotlin/JVM with Gradle's embedded Kotlin.
# The explicit versioned kotlin("jvm") plugin causes a redundant plugin-portal
# resolution (and an unnecessary Maven Central request) before the build can start.
python3 - "$TERRA_BUILDSRC" <<'PY'
import pathlib, sys
path = pathlib.Path(sys.argv[1])
content = path.read_text()
line = '    kotlin("jvm") version embeddedKotlinVersion'
if line in content:
    content = content.replace(line, '', 1)
elif 'kotlin("jvm") version embeddedKotlinVersion' in content:
    raise SystemExit("Unexpected formatting for redundant Kotlin JVM plugin declaration")
path.write_text(content)
PY
if ! grep -q "$MAVEN_CENTRAL_MIRROR" "$TERRA_BUILDSRC"; then
  python3 - "$TERRA_BUILDSRC" "$MAVEN_CENTRAL_MIRROR" <<'PY'
import pathlib, sys
path = pathlib.Path(sys.argv[1])
mirror = sys.argv[2]
content = path.read_text()
content = content.replace("repositories {", 'repositories {\n    maven("' + mirror + '")')
path.write_text(content)
PY
fi
# The pinned Terra revision targets Minecraft 1.21.5. In that mapping VillagerType.PLAINS
# is a RegistryKey<VillagerType>, while the biome-to-villager map stores VillagerType values.
# Resolve the key through the built-in registry before inserting the fallback value.
LIFECYCLE_BIOME_UTIL="$TERRA/platforms/mixin-lifecycle/src/main/java/com/dfsek/terra/lifecycle/util/LifecycleBiomeUtil.java"
[[ -f "$LIFECYCLE_BIOME_UTIL" ]] || { echo "Missing pinned Terra lifecycle biome utility" >&2; exit 1; }
grep -q 'import net.minecraft.registry.Registry;' "$LIFECYCLE_BIOME_UTIL" || { echo "Unexpected LifecycleBiomeUtil imports" >&2; exit 1; }
if grep -q 'villagerMap.getOrDefault(vanilla, VillagerType.PLAINS)' "$LIFECYCLE_BIOME_UTIL"; then
  grep -q 'import net.minecraft.registry.Registries;' "$LIFECYCLE_BIOME_UTIL" || \
    sed -i '/import net.minecraft.registry.Registry;/a import net.minecraft.registry.Registries;' "$LIFECYCLE_BIOME_UTIL"
  sed -i 's/villagerMap.getOrDefault(vanilla, VillagerType.PLAINS)/villagerMap.getOrDefault(vanilla, Objects.requireNonNull(Registries.VILLAGER_TYPE.get(VillagerType.PLAINS)))/' "$LIFECYCLE_BIOME_UTIL"
elif grep -q 'villagerMap.getOrDefault(vanilla, Objects.requireNonNull(Registries.VILLAGER_TYPE.get(VillagerType.PLAINS)))' "$LIFECYCLE_BIOME_UTIL"; then
  grep -q 'import net.minecraft.registry.Registries;' "$LIFECYCLE_BIOME_UTIL" || { echo "Missing Registries import after compatibility patch" >&2; exit 1; }
else
  echo "Unexpected pinned Terra VillagerType fallback expression" >&2
  exit 1
fi
# Build the exact Terra 6.6.1 Bukkit-common distribution consumed by the PNX adapter.
# The adapter uses org.powernukkitx:Terra:6.6.1-BETA, not Terra's internal com.dfsek.terra modules.
[[ -n "${JAVA_HOME_21_X64:-}" ]] || { echo "Java 21 toolchain is required for Terra 6.6.1" >&2; exit 1; }
[[ -n "${JAVA_HOME_21_X64:-}" ]] || { echo "Java 21 toolchain is required for Terra, PowerNukkitX and adapter compilation" >&2; exit 1; }
TERRA_JAVA_HOME="$JAVA_HOME_21_X64"
# The pinned upstream PNX/adapter Lombok annotation processor is incompatible with JDK 25.
# Compile with JDK 21; this does not change the produced server's ability to run on JDK 25.
PNX_JAVA_HOME="$JAVA_HOME_21_X64"
run_gradle_retry "$TERRA" terra env JAVA_HOME="$TERRA_JAVA_HOME" PATH="$TERRA_JAVA_HOME/bin:$PATH" ./gradlew --build-cache --parallel --max-workers=2 assemble :platforms:bukkit:common:shadowJar --stacktrace
mapfile -t TERRA_JARS < <(find "$TERRA/platforms/bukkit/common/build/libs" -maxdepth 1 -type f -name '*shaded.jar' | sort)
[[ "${#TERRA_JARS[@]}" -eq 1 ]] || { echo "Expected exactly one Terra 6.6.1 shaded Bukkit-common jar, found ${#TERRA_JARS[@]}" >&2; printf '%s\n' "${TERRA_JARS[@]}" >&2; exit 1; }
TERRA_M2="$HOME/.m2/repository/org/powernukkitx/Terra/6.6.1-BETA"
mkdir -p "$TERRA_M2"
cp "${TERRA_JARS[0]}" "$TERRA_M2/Terra-6.6.1-BETA.jar"
cat > "$TERRA_M2/Terra-6.6.1-BETA.pom" <<'POM'
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>org.powernukkitx</groupId>
  <artifactId>Terra</artifactId>
  <version>6.6.1-BETA</version>
  <packaging>jar</packaging>
</project>
POM
# The pinned PNX 3.0.6 source predates the official Beta8 camera API migration,
# but its floating Beta7-Debug-SNAPSHOT dependency now resolves without the legacy
# camera instruction classes. Apply the exact upstream PNX protocol-upgrade commit
# (camera API migration + matching Beta8 dependency pin) to this isolated build tree.
PNX_PROTOCOL_COMPAT_COMMIT="ff86b15d18e3699459c7913eb1ebec16521b7ad0"
git -C "$PNX" fetch --no-tags origin "$PNX_PROTOCOL_COMPAT_COMMIT"
# Replace only the six upstream-owned protocol/camera files with their exact contents
# from the official Beta8 migration commit. Stage 1–42 patches do not touch these files.
git -C "$PNX" checkout "$PNX_PROTOCOL_COMPAT_COMMIT" -- gradle/libs.versions.toml src/main/java/org/powernukkitx/camera/CameraProgressKeyFrame.java src/main/java/org/powernukkitx/camera/CameraRotationKeyFrame.java src/main/java/org/powernukkitx/camera/PlayerCamera.java src/main/java/org/powernukkitx/command/defaults/CameraCommand.java src/test/java/org/powernukkitx/utils/DefaultCameraPresetsTest.java
# Cloudburst Network's NetherNet child now accepts a provenance-bearing remote address.
# Keep the transport identity regression test aligned with that API while preserving
# the same signaled peer and local endpoint used by the test.
python3 - "$PNX/src/test/java/org/powernukkitx/network/TransportIdentityBindingTest.java" <<'PY'
import pathlib, sys
path = pathlib.Path(sys.argv[1])
content = path.read_text()
content = content.replace(
    "import org.cloudburstmc.netty.channel.nethernet.NetherNetChildChannel;\n",
    "import org.cloudburstmc.netty.channel.nethernet.AddressSource;\n"
    "import org.cloudburstmc.netty.channel.nethernet.NetherNetChildChannel;\n"
    "import org.cloudburstmc.netty.channel.nethernet.SourcedAddress;\n"
)
old = '''new NetherNetChildChannel(null, null,
            new InetSocketAddress("127.0.0.1", 51234), new InetSocketAddress("127.0.0.1", 19132));'''
new = '''new NetherNetChildChannel(null, null,
            new SourcedAddress(new InetSocketAddress("127.0.0.1", 51234), AddressSource.SIGNALING, null),
            new InetSocketAddress("127.0.0.1", 19132));'''
if old in content:
    content = content.replace(old, new)
elif new not in content:
    raise SystemExit("Unexpected NetherNetChildChannel test constructor; refusing unsafe rewrite")
if "import org.cloudburstmc.netty.channel.nethernet.SourcedAddress;" not in content:
    raise SystemExit("SourcedAddress import missing after compatibility rewrite")
path.write_text(content)
PY
# Keep snapshot dependencies on the repository's moving snapshot coordinates so Gradle
# resolves the currently published timestamp rather than an expired timestamped build.
sed -i 's/2.0.0.CR6-20261026.130552-16/2.0.0.CR6-SNAPSHOT/g' "$PNX/gradle/libs.versions.toml"
sed -i 's/0.24.6.0-20261023.142230-9/0.24.6.0-SNAPSHOT/g' "$PNX/gradle/libs.versions.toml"

# Keep the Java wrapper ABI aligned with the JNI binaries in arch-detect. The
# NetherNet transport also declares libdatachannel-java transitively; exclude
# that edge and bind the wrapper explicitly to the same snapshot as arch-detect.
# This mirrors the dependency arrangement used by other Cloudburst consumers.
python3 - "$PNX/build.gradle.kts" <<'PY'
import pathlib, re, sys
path = pathlib.Path(sys.argv[1])
content = path.read_text()
# Normalize the NetherNet bundle declaration, including safe re-runs after a
# transient build failure. Keep exactly one explicit Java wrapper dependency.
bundle = re.compile(
    r'(?m)^(?P<indent>[ \t]*)api\(libs\.bundles\.nethernet\)'
    r'(?:[ \t]*\{[ \t]*\n'
    r'[ \t]*exclude\(group = "dev\.opencollab", module = "libdatachannel-java"\)[ \t]*\n'
    r'[ \t]*\})?'
)
matches = list(bundle.finditer(content))
if len(matches) != 1:
    raise SystemExit(
        f"Expected exactly one NetherNet bundle declaration in {path}, found {len(matches)}"
    )
indent = matches[0].group("indent")
normalized_bundle = (
    f'{indent}api(libs.bundles.nethernet) {{\n'
    f'{indent}    exclude(group = "dev.opencollab", module = "libdatachannel-java")\n'
    f'{indent}}}'
)
content = bundle.sub(lambda _: normalized_bundle, content, count=1)
wrapper_line = f'{indent}api("dev.opencollab:libdatachannel-java:0.24.6.0-SNAPSHOT")'
content = re.sub(
    r'(?m)^[ \t]*api\("dev\.opencollab:libdatachannel-java:[^"]+"\)[ \t]*\n?',
    '',
    content,
)
anchor = normalized_bundle
if content.count(anchor) != 1:
    raise SystemExit("NetherNet dependency normalization did not produce one bundle block")
content = content.replace(anchor, anchor + "\n" + wrapper_line, 1)
explicit_count = content.count(wrapper_line)
if explicit_count != 1:
    declarations = [
        line.strip() for line in content.splitlines()
        if "libdatachannel-java" in line
    ]
    raise SystemExit(
        f"Expected one explicit libdatachannel wrapper in {path}, found {explicit_count}; "
        f"observed declarations={declarations}"
    )
path.write_text(content)
PY

# Add the current PNX-compatible RakNet transport version, superseding the obsolete
# 1.1.0.CR4-SNAPSHOT transitive edge from the protocol snapshot.
grep -q 'netty-transport-raknet:2.0.0.CR4-20260922.202324-5' "$PNX/build.gradle.kts" || \
  sed -i '/api(libs.bundles.nethernet)/a\    api("org.cloudburstmc.netty:netty-transport-raknet:2.0.0.CR4-20260922.202324-5")' "$PNX/build.gradle.kts"
# These legacy transitive artifacts are published outside Maven Central.
grep -q 'repo.minebench.de' "$PNX/settings.gradle.kts" || \
  sed -i '/maven("https:\/\/repo.powernukkitx.org\/releases")/a\        maven("https://repo.minebench.de/")' "$PNX/settings.gradle.kts"
# Cloudburst's immutable 2.0 release replaces the no-longer-published 2.0-SNAPSHOT.
grep -q 'force("org.cloudburstmc.math:immutable:2.0")' "$PNX/build.gradle.kts" || \
  sed -i '/cacheChangingModulesFor(10, TimeUnit.MINUTES)/a\        force("org.cloudburstmc.math:immutable:2.0")' "$PNX/build.gradle.kts"
# Publish the modified PNX API to Maven Local so the adapter compiles against the patched source, not a remote snapshot.
run_gradle_retry "$PNX" pnx env JAVA_HOME="$PNX_JAVA_HOME" PATH="$PNX_JAVA_HOME/bin:$PATH" ./gradlew --build-cache --parallel --max-workers=2 assemble buildForGithubAction publishToMavenLocal --stacktrace
# mavenLocal() is first in the adapter's repositories; both dependencies above are now the patched exact-ref builds.
# Compile the adapter against the exact PNX shaded output produced above.
# This avoids re-resolving the PNX POM's historical timestamped transitive snapshots
# (RakNet/libdatachannel/immutable) in a second, independent Gradle build. The PNX
# shaded JAR already contains those runtime classes; PNX remains compileOnly in adapter.
ADAPTER_BUILD="$ADAPTER/build.gradle.kts"
PNX_BUILT_JAR="$PNX/build/powernukkitx.jar"
[[ -s "$PNX_BUILT_JAR" ]] || { echo "Missing compiled PNX shaded JAR: $PNX_BUILT_JAR" >&2; exit 1; }
[[ -f "$ADAPTER_BUILD" ]] || { echo "Missing adapter build file" >&2; exit 1; }
python3 - "$ADAPTER_BUILD" <<'PY'
import pathlib, sys
path = pathlib.Path(sys.argv[1])
content = path.read_text()
old = 'compileOnly("org.powernukkitx:server:nightly-SNAPSHOT")'
new = 'compileOnly(files(providers.gradleProperty("pnxJar").get()))'
if old in content:
    content = content.replace(old, new, 1)
elif new not in content:
    raise SystemExit("Expected PNX compileOnly dependency not found; refusing unsafe rewrite")
path.write_text(content)
PY
run_gradle_retry "$ADAPTER" adapter env JAVA_HOME="$PNX_JAVA_HOME" PATH="$PNX_JAVA_HOME/bin:$PATH" "$PNX/gradlew" -p "$ADAPTER" --build-cache --parallel --max-workers=2 assemble shadowJar -PpnxJar="$PNX_BUILT_JAR" --stacktrace
echo "UPSTREAM_BUILD=PASS"
