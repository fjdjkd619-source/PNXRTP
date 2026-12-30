#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
usage(){ echo "Usage: $0 --pnx DIR --terra DIR --adapter DIR [--pnx-ref SHA] [--exact-r16-inventory JSON]" >&2; exit 2; }

run_gradle_retry() {
  local workdir="$1"; shift
  local label="$1"; shift
  local attempt=1
  local max_attempts=6
  local status=0
  local logfile
  local -a base_command=("$@" --console=plain)
  while (( attempt <= max_attempts )); do
    local -a command=("${base_command[@]}")
    if (( attempt > 1 )); then command+=(--refresh-dependencies); fi
    logfile="${RUNNER_TEMP:-/tmp}/${label}-gradle-attempt-${attempt}.log"
    echo "[BUILD] ${label} attempt ${attempt}/${max_attempts}"
    set +e
    (cd "$workdir" && "${command[@]}") 2>&1 | tee "$logfile"
    status=${PIPESTATUS[0]}
    set -e
    if (( status == 0 )); then return 0; fi
    if (( attempt < max_attempts )) && grep -Eiq 'status code (502|503|504|429)|Bad Gateway|Service Unavailable|Gateway Timeout|Read timed out|Connection reset|Temporary failure in name resolution|SSL peer shut down|Remote host terminated the handshake|EOFException' "$logfile"; then
      echo "[BUILD] Transient repository/network failure in ${label}; retrying after backoff."
      sleep $((attempt * 15))
      attempt=$((attempt + 1))
      continue
    fi
    return "$status"
  done
  return "$status"
}
PNX=""; TERRA=""; ADAPTER=""; EXACT_INVENTORY=""
PNX_REF="${PNX_EXPECTED_REF:-94366754702c88cdeea4a2f6316a6785c1099251}"
while (($#)); do
  case "$1" in
    --pnx) PNX="${2:-}"; shift 2 ;;
    --terra) TERRA="${2:-}"; shift 2 ;;
    --adapter) ADAPTER="${2:-}"; shift 2 ;;
    --exact-r16-inventory) EXACT_INVENTORY="${2:-}"; [[ -s "$EXACT_INVENTORY" ]] || usage; EXACT_INVENTORY="$(realpath "$EXACT_INVENTORY")"; shift 2 ;;
    --pnx-ref) PNX_REF="${2:-}"; shift 2 ;;
    *) usage ;;
  esac
done
[[ -n "$PNX" && -n "$TERRA" && -n "$ADAPTER" ]] || usage
for dir in "$PNX" "$TERRA" "$ADAPTER"; do
  [[ -x "$dir/gradlew" ]] || { echo "Missing Gradle wrapper in $dir" >&2; exit 1; }
done
for spec in "$PNX:$PNX_REF:standalone PowerNukkitX Core" "$TERRA:016961c19c41c2501737599175937ae40699beb1:Terra 6.6.1" "$ADAPTER:74318b4a1eae95322550f12d5eb8a76d92a93731:PNX-Terra adapter"; do
  IFS=: read -r dir expected name <<< "$spec"
  actual="$(git -C "$dir" rev-parse HEAD)"
  [[ "$actual" == "$expected" ]] || { echo "$name ref mismatch; expected $expected got $actual" >&2; exit 1; }
done

# Terra 6.6.1's monorepo includes an optional Allay platform with an unpublished
# dependency at the pinned revision. Exclude only that unrelated platform.
grep -q 'includeImmediateChildren(file("platforms")' "$TERRA/settings.gradle.kts" || {
  echo "Unexpected Terra settings.gradle.kts layout; refusing to alter the build graph" >&2
  exit 1
}
grep -q 'type == "platform" && it.name == "allay"' "$TERRA/settings.gradle.kts" || \
  sed -i '/if (!it.isDirectory || !File(it, "build.gradle.kts").exists()) return@forEach/a\        if (type == "platform" && it.name == "allay") return@forEach' "$TERRA/settings.gradle.kts"

# Use Maven Central's canonical endpoint; the Google mirror intermittently closed
# verified TLS connections on this Android ARM64 network.
MAVEN_CENTRAL_MIRROR='https://repo.maven.apache.org/maven2/'
GOOGLE_MAVEN_MIRROR='https://maven-central.storage-download.googleapis.com/maven2/'
for settings_file in "$TERRA/settings.gradle.kts" "$PNX/settings.gradle.kts"; do
  [[ -f "$settings_file" ]] || { echo "Missing Gradle settings file: $settings_file" >&2; exit 1; }
  sed -i "s|$GOOGLE_MAVEN_MIRROR|$MAVEN_CENTRAL_MIRROR|g" "$settings_file"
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

# Avoid redundant versioned Kotlin JVM plugin resolution; kotlin-dsl already applies it.
TERRA_BUILDSRC="$TERRA/buildSrc/build.gradle.kts"
[[ -f "$TERRA_BUILDSRC" ]] || { echo "Missing Terra buildSrc build file" >&2; exit 1; }
python3 - "$TERRA_BUILDSRC" <<'PY'
import pathlib, sys
path = pathlib.Path(sys.argv[1])
content = path.read_text()
line = '    kotlin("jvm") version embeddedKotlinVersion'
if line in content:
    content = content.replace(line, '', 1)
path.write_text(content)
PY
sed -i "s|$GOOGLE_MAVEN_MIRROR|$MAVEN_CENTRAL_MIRROR|g" "$TERRA_BUILDSRC"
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

# Correct the pinned 1.21.5 VillagerType fallback: the map stores values, not RegistryKeys.
LIFECYCLE_BIOME_UTIL="$TERRA/platforms/mixin-lifecycle/src/main/java/com/dfsek/terra/lifecycle/util/LifecycleBiomeUtil.java"
[[ -f "$LIFECYCLE_BIOME_UTIL" ]] || { echo "Missing pinned Terra lifecycle biome utility" >&2; exit 1; }
grep -q 'import net.minecraft.registry.Registry;' "$LIFECYCLE_BIOME_UTIL" || {
  echo "Unexpected LifecycleBiomeUtil imports" >&2
  exit 1
}
if grep -q 'villagerMap.getOrDefault(vanilla, VillagerType.PLAINS)' "$LIFECYCLE_BIOME_UTIL"; then
  grep -q 'import net.minecraft.registry.Registries;' "$LIFECYCLE_BIOME_UTIL" || \
    sed -i '/import net.minecraft.registry.Registry;/a import net.minecraft.registry.Registries;' "$LIFECYCLE_BIOME_UTIL"
  sed -i 's/villagerMap.getOrDefault(vanilla, VillagerType.PLAINS)/villagerMap.getOrDefault(vanilla, Objects.requireNonNull(Registries.VILLAGER_TYPE.get(VillagerType.PLAINS)))/' "$LIFECYCLE_BIOME_UTIL"
elif grep -q 'villagerMap.getOrDefault(vanilla, Objects.requireNonNull(Registries.VILLAGER_TYPE.get(VillagerType.PLAINS)))' "$LIFECYCLE_BIOME_UTIL"; then
  grep -q 'import net.minecraft.registry.Registries;' "$LIFECYCLE_BIOME_UTIL" || {
    echo "Missing Registries import after compatibility patch" >&2
    exit 1
  }
else
  echo "Unexpected pinned Terra VillagerType fallback expression" >&2
  exit 1
fi

# Terra 6.6.1's pinned Gradle/Groovy toolchain cannot parse Java 25 class files.
# Build it under Java 21, then switch to Java 25 for the standalone Core and adapter.
[[ -n "${JAVA_HOME_21_X64:-}" ]] || { echo "Java 21 toolchain is required for Terra 6.6.1" >&2; exit 1; }
export JAVA_HOME="$JAVA_HOME_21_X64"
export PATH="$JAVA_HOME/bin:$PATH"
java -version

echo "[BUILD] Terra 6.6.1 Bukkit-common shaded artifact (Java 21)"
terra_tasks=(assemble :platforms:bukkit:common:shadowJar)
if [[ "${PNX_TERRA_STANDALONE_ONLY:-0}" == 1 ]]; then
  python3 "$ROOT/validation/prepare-pnx-only-terra-build.py" "$TERRA"
  terra_tasks=(:platforms:bukkit:common:shadowJar)
fi
run_gradle_retry "$TERRA" terra ./gradlew --daemon --build-cache --parallel --max-workers=2 "${terra_tasks[@]}" --stacktrace
TERRA_JARS=()
for jar in "$TERRA/platforms/bukkit/common/build/libs/"*+016961c19-shaded.jar; do
  [[ -f "$jar" ]] && TERRA_JARS+=("$jar")
done
[[ "${#TERRA_JARS[@]}" -eq 1 ]] || {
  echo "Expected exactly one Terra 6.6.1 shaded Bukkit-common jar, found ${#TERRA_JARS[@]}" >&2
  printf '%s\n' "${TERRA_JARS[@]}" >&2
  exit 1
}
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

# Build the exact standalone Core checkout with its Java 25 toolchain and patched
# Terra-facing APIs. The Core branch already owns its protocol/dependency baseline;
# do not transplant compatibility edits from the retired PNX 3.0.6 pipeline.
[[ -n "${JAVA_HOME_25_X64:-}" ]] || { echo "Java 25 toolchain is required for standalone Core" >&2; exit 1; }
export JAVA_HOME="$JAVA_HOME_25_X64"
export PATH="$JAVA_HOME/bin:$PATH"
java -version

echo "[BUILD] Standalone PowerNukkitX Core (Java 25)"
run_gradle_retry "$PNX" pnx ./gradlew --daemon --build-cache --parallel --max-workers=2 assemble buildForGithubAction test \
  --tests org.powernukkitx.level.generator.ReplayedBoundedGenerationTest \
  --tests org.powernukkitx.level.generator.DurableChunkPublicationTest \
  --tests org.powernukkitx.level.format.leveldb.FreshLevelDBCreationTest \
  --tests org.powernukkitx.level.OwnedNormalUpdateBatchTest \
  --tests org.powernukkitx.entity.HumanSkinStorageTest --stacktrace
PNX_BUILT_JAR="$PNX/build/powernukkitx.jar"
[[ -s "$PNX_BUILT_JAR" ]] || { echo "Missing standalone Core runnable JAR: $PNX_BUILT_JAR" >&2; exit 1; }

# Compile the adapter against the exact JAR just built, not a floating remote PNX snapshot.
ADAPTER_BUILD="$ADAPTER/build.gradle.kts"
[[ -f "$ADAPTER_BUILD" ]] || { echo "Missing adapter build file" >&2; exit 1; }
grep -Fq 'compileOnly(files(providers.gradleProperty("pnxJar").get()))' "$ADAPTER_BUILD" &&
  grep -Fq 'version.set("1.18.48")' "$ADAPTER_BUILD" || {
    echo "Missing standalone adapter toolchain patch. Apply the standalone stage chain first." >&2
    exit 1
  }

parity_opts=()
if [[ -n "${PNX_TERRA_EXACT_CATALOG:-}" ]]; then parity_opts+=(--catalog "$PNX_TERRA_EXACT_CATALOG"); fi
python3 "$ROOT/validation/audit-staged-adapter-parity.py" "$ADAPTER" --strict-release "${parity_opts[@]}"
echo "[BUILD] PNX-Terra adapter against standalone Core JAR"
run_gradle_retry "$ADAPTER" adapter "$PNX/gradlew" --daemon --build-cache --parallel --max-workers=2 -p "$ADAPTER" assemble shadowJar -PpnxJar="$PNX_BUILT_JAR" --stacktrace

ADAPTER_JAR="$ADAPTER/build/libs/PNX-Terra-1.0.0.jar"
[[ -s "$ADAPTER_JAR" ]] || {
  ADAPTER_JAR="$(find "$ADAPTER" -type f -path '*/build/libs/PNX-Terra-1.0.0.jar' -print -quit)"
}
[[ -n "$ADAPTER_JAR" && -s "$ADAPTER_JAR" ]] || { echo "Missing assembled PNX-Terra adapter JAR" >&2; exit 1; }

unzip -p "$PNX_BUILT_JAR" META-INF/MANIFEST.MF | grep -Fq 'Main-Class: org.powernukkitx.JarStart'
python3 "$ROOT/validation/verify-pinned-addon-bundle.py" "$ADAPTER_JAR"
python3 "$ROOT/validation/verify-adapter-shutdown.py" "$ADAPTER_JAR"
java -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/validation/ShippedJournalGuardProbe.java"
java -cp "$PNX_BUILT_JAR" "$ROOT/validation/ShippedEnvelopeHoldProbe.java"
java -cp "$PNX_BUILT_JAR" "$ROOT/validation/ShippedEnvelopePhaseProbe.java"
java -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/tests/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsTicketTest.java"
java -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/tests/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsOwnerClosureTest.java"
java -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/tests/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsInboundBoundaryTest.java"
java -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/tests/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsGroupReceiptTest.java"
java -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/tests/org/powernukkitx/terra/crosschunk/physics/InitialPhysicsBoundaryReceiptTest.java"
# The independent queue witness uses package-private proof records. Compile
# into a real classpath entry rather than a source-launcher classloader.
(
  proof_classes="$(mktemp -d "${RUNNER_TEMP:-/tmp}/native-scheduled-seal.XXXXXX")"
  trap 'rm -rf -- "$proof_classes"' EXIT
  javac --release 21 -Xlint:all,-removal -Werror -proc:none -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" -d "$proof_classes" "$ROOT/tests/org/powernukkitx/terra/crosschunk/physics/NativeScheduledSealProofTest.java"
  java -cp "$proof_classes:$ADAPTER_JAR:$PNX_BUILT_JAR" org.powernukkitx.terra.crosschunk.physics.NativeScheduledSealProofTest
)
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Djava.io.tmpdir="${RUNNER_TEMP:-$ROOT/validation}" -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/tests/org/powernukkitx/terra/crosschunk/physics/ColdBoundaryWalEvidenceTest.java"
java -Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true -Djava.io.tmpdir="${RUNNER_TEMP:-$ROOT/validation}" -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/tests/org/powernukkitx/terra/crosschunk/journal/DeterministicStructureLootTest.java"
java -XX:ActiveProcessorCount=2 -Xmx512m -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/tests/org/powernukkitx/terra/crosschunk/journal/pnx/PnxStructureLootTest.java"
java -XX:ActiveProcessorCount=2 -Xmx384m -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/validation/ShippedChunkAccessProbe.java"
java -XX:ActiveProcessorCount=2 -Xmx512m -cp "$ADAPTER_JAR:$PNX_BUILT_JAR" "$ROOT/validation/ShippedRegistryDelegateProbe.java"
if [[ -n "$EXACT_INVENTORY" ]]; then
  python3 "$ROOT/validation/verify-pack-block-states.py" --inventory "$EXACT_INVENTORY" --core "$PNX_BUILT_JAR" --adapter "$ADAPTER_JAR"
fi
echo "STANDALONE_CORE_INTEGRATION_BUILD=PASS"
echo "PNX_JAR=$PNX_BUILT_JAR"
echo "TERRA_JAR=${TERRA_JARS[0]}"
echo "ADAPTER_JAR=$ADAPTER_JAR"
