#!/usr/bin/env bash
# Mojang metadata only; no vanilla or Pastel textures are fetched.
set -euo pipefail
cd "$(dirname "$0")"
commit=8f675ac1018d3c170a8cc1027421275c7867ad2b
root="https://raw.githubusercontent.com/Mojang/bedrock-samples/$commit/resource_pack"
curl -fsSL "$root/textures/terrain_texture.json" -o terrain_reference.json
curl -fsSL "$root/blocks.json" -o blocks_reference.json
curl -fsSL "$root/textures/flipbook_textures.json" -o flipbook_reference.json
sha256sum -c <<'CHECKSUM'
86adf5ff88e83b863e682924f62e8fbccc2d6c7cf0503f9648cd729af1376086  terrain_reference.json
13151aec020c98a2b4419fbf13866725e56c7da2b9bca5d033558ed03182722a  blocks_reference.json
bc6e227e696002bcc39ce40bde6c4133a3687d08f732b89b054cd047c4fb54d2  flipbook_reference.json
CHECKSUM
