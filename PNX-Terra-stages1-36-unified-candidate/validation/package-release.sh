#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/dist}"
STATUS_DOCUMENT="$ROOT/../PROJECT_MASTER.md"
if [[ ! -f "$STATUS_DOCUMENT" ]] || ! grep -Fxq '**Production/release gate: ACCEPTED**' "$STATUS_DOCUMENT" || grep -Eq 'BLOCKED|not a complete integrated build|Do not deploy' "$STATUS_DOCUMENT"; then
  echo "Release refused: PROJECT_MASTER.md must explicitly accept production integration and contain no blocked status." >&2
  exit 1
fi
if [[ ! -f "$ROOT/validation/UPSTREAM-BUILD-PASS" || ! -f "$ROOT/validation/RUNTIME-CERTIFICATION-PASS" ]]; then
  echo "Release refused: upstream build and runtime certification markers are required." >&2
  exit 1
fi
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
(cd "$ROOT" && ./validation/run-core-tests.sh)
(cd "$ROOT" && find source -name '*.java' -print0 | sort -z | xargs -0 sha256sum > "$OUT/SOURCE-SHA256SUMS.txt")
(cd "$ROOT" && zip -qr "$OUT/PNX-Terra-integrated-release.zip" source patches tests validation)
(cd "$ROOT/.." && zip -q "$OUT/PNX-Terra-integrated-release.zip" PROJECT_MASTER.md GENERATOR_ARCHITECTURE.md GENERATOR_TECHNICAL_HISTORY.md GENERATOR_VALIDATION.md GENERATOR_TEST_EVIDENCE.md GENERATOR_REQUIREMENTS.md)
sha256sum "$OUT/PNX-Terra-integrated-release.zip" > "$OUT/PNX-Terra-integrated-release.zip.sha256"
echo "RELEASE_PACKAGE=PASS"
