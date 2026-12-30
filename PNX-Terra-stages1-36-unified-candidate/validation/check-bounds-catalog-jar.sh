#!/usr/bin/env bash
set -euo pipefail

ADAPTER_JAR=""
MINIMUM_PROFILES=228
while (($#)); do
  case "$1" in
    --adapter-jar) ADAPTER_JAR="${2:-}"; shift 2 ;;
    --minimum-profiles) MINIMUM_PROFILES="${2:-}"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$ADAPTER_JAR" && -s "$ADAPTER_JAR" ]] || {
  echo "A built PNX-Terra adapter JAR is required" >&2
  exit 2
}

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cat > "$WORK/BoundsCatalogJarProbe.java" <<'JAVA'
import org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog;

public final class BoundsCatalogJarProbe {
    public static void main(String[] args) {
        int minimum = Integer.parseInt(args[0]);
        int profiles = OrigenBoundsCatalog.allProfiles().size();
        int staticallyVerified = OrigenBoundsCatalog.allVerified().size();
        int maximumReach = OrigenBoundsCatalog.maxHorizontalReach();
        if (profiles < minimum) {
            throw new IllegalStateException("Expected at least " + minimum
                    + " packaged profiles, found " + profiles);
        }
        if (staticallyVerified <= 0 || staticallyVerified > profiles) {
            throw new IllegalStateException("Invalid statically verified profile count: "
                    + staticallyVerified + "/" + profiles);
        }
        if (maximumReach <= 0) {
            throw new IllegalStateException("Invalid maximum horizontal reach: " + maximumReach);
        }
        if (!"overworld".equals(OrigenBoundsCatalog.PACK_ID)) {
            throw new IllegalStateException("Unexpected packaged ConfigPack id: "
                    + OrigenBoundsCatalog.PACK_ID);
        }
        System.out.println("JAR_BOUNDS_CATALOG=PASS"
                + " profiles=" + profiles
                + " staticVerified=" + staticallyVerified
                + " runtimeBounded=" + (profiles - staticallyVerified)
                + " maxHorizontalReach=" + maximumReach
                + " packId=" + OrigenBoundsCatalog.PACK_ID);
    }
}
JAVA
javac -cp "$ADAPTER_JAR" -d "$WORK" "$WORK/BoundsCatalogJarProbe.java"
java -cp "$ADAPTER_JAR:$WORK" BoundsCatalogJarProbe "$MINIMUM_PROFILES"
