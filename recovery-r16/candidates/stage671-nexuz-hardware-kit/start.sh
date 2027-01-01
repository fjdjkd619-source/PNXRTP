#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
: "${PNX_JAVA:=/home/container/java25/bin/java}"
export PNX_JAVA
exec bash "$ROOT/start-immutable-new-world.sh" "${1:-auto}"
