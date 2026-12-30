#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
export PNX_JAVA="$ROOT/java25/bin/java"
cd -- "$ROOT/pnx.fix"
exec bash ./start-immutable-new-world.sh auto
